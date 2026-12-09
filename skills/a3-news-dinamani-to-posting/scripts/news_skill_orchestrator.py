"""V1.3 independent News Skill pipeline; Posting Engine remains downstream."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import hashlib
from pathlib import Path
import tempfile
from typing import Callable, Protocol
from zoneinfo import ZoneInfo

from copy_builder import EditorialDraft, validate_copy_candidate
from compose_brand_image import render, sha256_file
from evaluate_and_deduplicate import (MAX_STORIES_PER_IST_DAY, EditorialDecision,
                                      select_new, story_fingerprint)
from feed_fetch_and_parse import FeedItem
from handoff_gate import provisional_test_sequence, stage_four_rows
from ledger_contract import (LedgerCapabilities, NEWS_SKILL_ACCEPTED_STATE,
                             RECONCILED_NO_EXTERNAL_EFFECT_STATE)
from sheets_adapter import NewsSkillPilotSheetContract


IST = ZoneInfo("Asia/Kolkata")
APPROVED_FEED = "https://www.dinamani.com/stories.rss"
BRANDS = ("MADURAI_TALK", "NEW_AREA_EXPRESS")
ACCOUNTS = ("ACC_01", "ACC_02", "ACC_03", "ACC_04")
FINAL_STORY_STATES = {NEWS_SKILL_ACCEPTED_STATE}
RESOLVED_STORY_STATES = FINAL_STORY_STATES | {RECONCILED_NO_EXTERNAL_EFFECT_STATE}


class NewsSkillError(RuntimeError):
    pass


class Ledger(Protocol):
    capabilities: LedgerCapabilities
    def acquire_writer_lease(self, operating_date_ist: str, slot: str, run_id: str) -> bool: ...
    def release_writer_lease(self, operating_date_ist: str, slot: str, run_id: str) -> None: ...
    def begin_run(self, operating_date_ist: str, slot: str, run_id: str) -> None: ...
    def used_fingerprints(self, operating_date_ist: str) -> set[str]: ...
    def accepted_story_count(self, operating_date_ist: str) -> int: ...
    def reserve_news_story(self, operating_date_ist: str, fingerprint: str, run_id: str,
                           slot: str, source_url: str, source_guid: str,
                           source_body_sha256: str): ...
    def journal(self, claim, slot: str, state: str, evidence: dict[str, str]) -> None: ...
    def story_states(self, operating_date_ist: str) -> dict[str, str]: ...


@dataclass(frozen=True)
class NewsSkillPilotServices:
    ledger: Ledger
    fetch_feed: Callable[[str], list[FeedItem]]
    editorial_decision: Callable[[FeedItem], EditorialDecision]
    available_fact_ids: Callable[[FeedItem], set[str]]
    draft_copy: Callable[[FeedItem, set[str]], EditorialDraft]
    verify_copy_claims: Callable[[FeedItem, EditorialDraft], bool]
    load_template: Callable[[str], object]
    render_headline: Callable[[object, str, Path], Path]
    upload_image: Callable[[str, str, str, Path, str], object]
    candidate_media_url: Callable[[object], str]
    pilot_sheet: NewsSkillPilotSheetContract
    append_and_readback: Callable[[NewsSkillPilotSheetContract, list[list[str]]], tuple[dict, list[list[str]]]]
    image_review_approved: Callable[[str, dict[str, str]], bool] | None = None
    require_image_review: bool = False
    cleanup: Callable[[], None] = lambda: None


@dataclass(frozen=True)
class NewsSkillPilotContext:
    operating_date_ist: str
    slot: str
    run_id: str
    feed_urls: tuple[str, ...]


def _base_result(disposition: str, context: NewsSkillPilotContext, **values) -> dict:
    result = {"disposition": disposition, "operating_date_ist": context.operating_date_ist,
              "slot": context.slot, "run_id": context.run_id,
              "public_posts": 0, "pe_consumer_status": "PENDING", "external_side_effects": 0}
    result.update(values)
    return result


def run_news_skill_nonpublishing_pilot(context: NewsSkillPilotContext,
                                        services: NewsSkillPilotServices,
                                        now: datetime | None = None) -> dict:
    """Select, draft, render, stage and read back private test rows without dispatch."""
    if context.slot not in {"T1", "T2", "T3", "T4"}:
        return _base_result("BLOCKED", context, reason="invalid IST trigger slot")
    if context.feed_urls != (APPROVED_FEED,):
        return _base_result("BLOCKED", context, reason="only the official Dinamani stories.rss feed is approved")
    observed = now or datetime.now(IST)
    if observed.tzinfo is None or observed.utcoffset() is None:
        return _base_result("BLOCKED", context, reason="trusted clock must be timezone-aware")
    if observed.astimezone(IST).date().isoformat() != context.operating_date_ist:
        return _base_result("BLOCKED", context, reason="operating date differs from the Asia/Kolkata date")
    if services.pilot_sheet.spreadsheet_id == "130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4":
        return _base_result("BLOCKED", context, reason="production Posting Engine registry is prohibited")
    blockers = services.ledger.capabilities.news_skill_blockers()
    if blockers:
        return _base_result("BLOCKED", context, blockers=list(blockers))
    if not services.pilot_sheet.verified_isolated or not services.pilot_sheet.verified_nonpublishing:
        return _base_result("BLOCKED", context, reason="disconnected nonpublishing test Sheet is not verified")
    if not services.ledger.acquire_writer_lease(context.operating_date_ist, context.slot, context.run_id):
        return _base_result("HELD_WRITER_LEASE", context, reason="another invocation owns the IST-day writer lease")

    external_effects = 0
    mutation_intent_started = False
    accepted: list[dict] = []
    try:
        services.ledger.begin_run(context.operating_date_ist, context.slot, context.run_id)
        prior_states = services.ledger.story_states(context.operating_date_ist)
        pending = {key: state for key, state in prior_states.items() if state not in RESOLVED_STORY_STATES}
        if pending:
            return _base_result("HELD_PENDING_RECONCILIATION", context,
                pending_story_count=len(pending), public_posts=0,
                reason="a reserved story has incomplete or uncertain provider-journal state")

        items = services.fetch_feed(APPROVED_FEED)
        candidates = [(item, services.editorial_decision(item)) for item in items]
        accepted_count = services.ledger.accepted_story_count(context.operating_date_ist)
        selected, rejected = select_new(candidates,
            services.ledger.used_fingerprints(context.operating_date_ist),
            accepted_count, observed.astimezone(IST), context.slot)
        if not selected:
            disposition = ("DAILY_QUOTA_EXHAUSTED"
                           if accepted_count >= MAX_STORIES_PER_IST_DAY else "NO_ELIGIBLE_STORY")
            return _base_result(disposition, context,
                                rejected_count=len(rejected), external_side_effects=0)

        prepared: list[dict] = []
        with tempfile.TemporaryDirectory(prefix="a3-news-pilot-") as temp_dir:
            root = Path(temp_dir)
            for item in selected:
                fingerprint = story_fingerprint(item)
                body_hash = hashlib.sha256(item.body.encode("utf-8")).hexdigest()
                fact_ids = services.available_fact_ids(item)
                draft = services.draft_copy(item, fact_ids)
                if services.verify_copy_claims(item, draft) is not True:
                    raise NewsSkillError("Every factual statement must be checked against the approved RSS evidence")
                copy = validate_copy_candidate(draft, item.link, item.body, fact_ids)
                image_paths: dict[str, Path] = {}
                image_hashes: dict[str, str] = {}
                story_root = root / fingerprint
                story_root.mkdir(parents=True, exist_ok=True)
                for brand in BRANDS:
                    template = services.load_template(brand)
                    image_path = services.render_headline(template, copy.headline, story_root / f"{brand}.png")
                    image_paths[brand] = image_path
                    image_hashes[brand] = sha256_file(image_path)
                if services.require_image_review:
                    if (services.image_review_approved is None or
                            services.image_review_approved(fingerprint, image_hashes) is not True):
                        return _base_result("CODEX_IMAGE_REVIEW_REQUIRED", context,
                            story_fingerprint=fingerprint, image_sha256=image_hashes,
                            story_reservations=0, external_side_effects=0,
                            reason="Codex visual approval must match both exact rendered PNG hashes before reservation")
                prepared.append({"item": item, "fingerprint": fingerprint, "body_hash": body_hash,
                                 "copy": copy, "image_paths": image_paths, "image_hashes": image_hashes})

            for prepared_story in prepared:
                item = prepared_story["item"]
                fingerprint = prepared_story["fingerprint"]
                body_hash = prepared_story["body_hash"]
                copy = prepared_story["copy"]
                image_paths = prepared_story["image_paths"]
                image_hashes = prepared_story["image_hashes"]
                claim = services.ledger.reserve_news_story(context.operating_date_ist, fingerprint,
                    context.run_id, context.slot, item.link, item.guid, body_hash)
                services.ledger.journal(claim, context.slot, "COPY_VERIFIED", {
                    "source_url": item.link, "source_guid": item.guid,
                    "source_body_sha256": body_hash,
                    "fact_ids": ",".join(sorted(copy.fact_ids)),
                    "headline_sha256": hashlib.sha256(copy.headline.encode("utf-8")).hexdigest(),
                    "caption_sha256": hashlib.sha256(copy.caption.encode("utf-8")).hexdigest(),
                    "image_sha256_madurai_talk": image_hashes["MADURAI_TALK"],
                    "image_sha256_new_area_express": image_hashes["NEW_AREA_EXPRESS"],
                    "codex_visual_review": str(services.require_image_review).lower(),
                })
                uploaded: dict[str, object] = {}
                media_by_brand: dict[str, str] = {}
                for brand in BRANDS:
                    image_path = image_paths[brand]
                    image_hash = image_hashes[brand]
                    services.ledger.journal(claim, context.slot, "DRIVE_UPLOAD_INTENT", {
                        "source_url": item.link, "brand": brand, "image_sha256": image_hash,
                        "codex_visual_review": str(services.require_image_review).lower(),
                    })
                    mutation_intent_started = True
                    asset = services.upload_image(brand, context.operating_date_ist,
                                                  fingerprint, image_path, image_hash)
                    uploaded[brand] = asset
                    external_effects += 1
                    services.ledger.journal(claim, context.slot, "DRIVE_ASSET_VERIFIED", {
                        "source_url": item.link, "brand": brand,
                        "drive_file_id": str(getattr(asset, "file_id", "")),
                        "image_sha256": image_hash,
                    })
                    mutation_intent_started = False
                    media_by_brand[brand] = services.candidate_media_url(asset)

                first_test_sequence = provisional_test_sequence(context.operating_date_ist, claim.story_ordinal)
                staged = stage_four_rows(first_test_sequence, media_by_brand, copy.caption, copy.hashtags)
                rows = [[row.post_id_candidate, row.account_id, row.media_link, row.caption,
                         row.hashtags, "", "reel", "", ""] for row in staged]
                services.ledger.journal(claim, context.slot, "ISOLATED_SHEET_APPEND_INTENT", {
                    "source_url": item.link, "provisional_ids": ",".join(row[0] for row in rows),
                    "media_url_status": "CANDIDATE_UNVERIFIED_BY_POSTING_ENGINE",
                })
                mutation_intent_started = True
                append_result, readback = services.append_and_readback(services.pilot_sheet, rows)
                normalized = [list(row) + [""] * (9 - len(row)) for row in readback]
                if normalized != rows:
                    services.ledger.journal(claim, context.slot, "UNCERTAIN_SHEET_READBACK", {
                        "source_url": item.link, "readback_rows": str(len(readback)),
                    })
                    return _base_result("UNCERTAIN_ISOLATED_SHEET_READBACK", context,
                        public_posts=0, external_side_effects=external_effects,
                        external_mutation_uncertain=True, drive_assets_staged=len(uploaded),
                        pe_rows_staged=0)
                external_effects += 1
                services.ledger.journal(claim, context.slot,
                    "NEWS_SKILL_ACCEPTED_PE_CONSUMER_PENDING", {
                        "source_url": item.link, "provisional_ids": ",".join(row[0] for row in rows),
                        "drive_file_ids": ",".join(str(getattr(uploaded[b], "file_id", "")) for b in BRANDS),
                        "sheet_readback_rows": str(len(readback)),
                        "append_reconciled": str(bool(append_result.get("reconciled", False))).lower(),
                    })
                mutation_intent_started = False
                accepted.append({"story_fingerprint": fingerprint,
                    "story_ordinal": claim.story_ordinal,
                    "drive_file_ids": [str(getattr(uploaded[b], "file_id", "")) for b in BRANDS],
                    "image_sha256": image_hashes,
                    "provisional_post_ids": [row[0] for row in rows], "rows_read_back": len(readback)})

        return _base_result("NEWS_SKILL_PILOT_ACCEPTED__PE_CONSUMER_PENDING", context,
            accepted_stories=accepted, rejected_count=len(rejected),
            drive_files_staged=sum(len(item["drive_file_ids"]) for item in accepted),
            isolated_rows_staged=sum(item["rows_read_back"] for item in accepted),
            external_side_effects_verified=external_effects,
            external_mutation_uncertain=False,
            production_post_id_allocator="PENDING_SHARED_POSTING_ENGINE_INTEGRATION")
    except Exception as exc:
        return _base_result("FAILED_CLOSED", context, reason_class=type(exc).__name__,
            public_posts=0, external_side_effects=external_effects,
            external_mutation_uncertain=mutation_intent_started,
            accepted_stories=accepted,
            reason="provider operation failed; inspect redacted provider evidence and reconcile before retry")
    finally:
        try:
            services.ledger.release_writer_lease(context.operating_date_ist, context.slot, context.run_id)
        except Exception:
            # The lease has a bounded expiry and remains fenced. Never hide the
            # primary run result with provider details from an auth exception.
            pass
        try:
            services.cleanup()
        except Exception:
            pass

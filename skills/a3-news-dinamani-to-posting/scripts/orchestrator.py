"""Dependency-injected, fail-closed V1.2 end-to-end nonpublishing orchestrator.

No concrete shared-ledger, PE consumer, or live copy model is bundled because
those owner-approved runtime services are not available in this repository.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Protocol
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

from copy_builder import EditorialDraft, validate_copy_candidate
from compose_brand_image import sha256_file
from evaluate_and_deduplicate import EditorialDecision, select_new, story_fingerprint
from feed_fetch_and_parse import FeedItem
from handoff_gate import stage_four_rows
from ledger_contract import LedgerCapabilities, SharedAtomicLedger
from sheets_adapter import EXPECTED_HEADERS, IsolatedPilotContract


ACCOUNTS = ("ACC_01", "ACC_02", "ACC_03", "ACC_04")
BRANDS = ("MADURAI_TALK", "NEW_AREA_EXPRESS")
IST = ZoneInfo("Asia/Kolkata")


@dataclass(frozen=True)
class PilotReadiness:
    published_revision_id: str | None
    observed_current: bool
    network_policy_enforced: bool
    google_identity_verified: bool
    feed_allowlist_verified: bool
    template_bytes_verified: bool
    safe_areas_measured: bool
    drive_test_folder_isolated: bool
    pe_contract_verified: bool
    image_status_reel_verified: bool
    consumer_media_url_verified: bool
    pe_pilot_target_isolated: bool
    pe_pilot_target_nonpublishing: bool
    ledger_capabilities: LedgerCapabilities | None

    def pilot_blockers(self) -> tuple[str, ...]:
        checks = (
            (bool(self.published_revision_id) and self.observed_current,
             "current published Cloud revision is not verified"),
            (self.network_policy_enforced, "Cloud egress policy is not verified enforced"),
            (self.google_identity_verified, "read-only Google identity is not verified"),
            (self.feed_allowlist_verified, "approved exact Dinamani feed allowlist is not verified"),
            (self.template_bytes_verified, "original template bytes/hash/dimensions are not verified"),
            (self.safe_areas_measured, "template safe areas have not been measured"),
            (self.drive_test_folder_isolated, "dedicated nonpublic Drive test folder is not verified"),
            (self.pe_contract_verified, "Posting Engine consumer contract is not verified"),
            (self.image_status_reel_verified, "STATUS=reel static-image handling is not verified"),
            (self.consumer_media_url_verified, "PE consumer download URL is not verified"),
            (self.pe_pilot_target_isolated, "isolated PE pilot target is not verified"),
            (self.pe_pilot_target_nonpublishing, "PE pilot target is not proven nonpublishing"),
        )
        blockers = [reason for passed, reason in checks if not passed]
        if self.ledger_capabilities is None:
            blockers.append("approved shared atomic ledger is not configured")
        else:
            blockers.extend(self.ledger_capabilities.production_blockers())
        return tuple(blockers)


class TemplateAsset(Protocol):
    brand: str
    path: object
    sha256: str
    size: tuple[int, int]
    safe_box: object
    protected_boxes: tuple[object, ...]
    tamil_font: object


@dataclass(frozen=True)
class PilotServices:
    readiness: PilotReadiness
    ledger: SharedAtomicLedger
    fetch_feed: Callable[[str], list[FeedItem]]
    editorial_decision: Callable[[FeedItem], EditorialDecision]
    available_fact_ids: Callable[[FeedItem], set[str]]
    draft_copy: Callable[[FeedItem, set[str]], EditorialDraft]
    load_template: Callable[[str], TemplateAsset]
    render_headline: Callable[[TemplateAsset, str, object], object]
    upload_image: Callable[[str, str, str, object, str], object]
    verified_media_url: Callable[[object], str]
    pe_contract: IsolatedPilotContract
    append_and_readback: Callable[[IsolatedPilotContract, list[list[str]]], tuple[dict, list[list[str]]]]


@dataclass(frozen=True)
class PilotContext:
    operating_date_ist: str
    slot: str
    run_id: str
    feed_urls: tuple[str, ...]
    source_rights_public_authorized: bool = False


def run_nonpublishing_pilot(context: PilotContext, services: PilotServices,
                            now: datetime | None = None) -> dict:
    """Execute one isolated story only after all safety, state, and PE gates pass.

    This function never targets the production registry and never publishes.
    Caller-supplied clients must already be bound to verified isolated targets.
    """
    if context.slot not in {"T1", "T2", "T3", "T4"}:
        return {"disposition": "BLOCKED", "reason": "invalid IST slot", "external_side_effects": 0}
    blockers = services.readiness.pilot_blockers()
    if blockers:
        return {"disposition": "BLOCKED", "blockers": list(blockers), "external_side_effects": 0}
    if services.ledger.capabilities.production_blockers():
        return {"disposition": "BLOCKED", "blockers": list(services.ledger.capabilities.production_blockers()),
                "external_side_effects": 0}
    if services.pe_contract.spreadsheet_id == "130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4":
        return {"disposition": "BLOCKED", "reason": "production registry is prohibited for a pilot", "external_side_effects": 0}
    if services.pe_contract.headers != tuple(EXPECTED_HEADERS):
        return {"disposition": "BLOCKED", "reason": "pilot headers do not match exact A:I contract", "external_side_effects": 0}
    if (not services.pe_contract.verified_isolated or not services.pe_contract.verified_nonpublishing or
            not services.pe_contract.isolation_evidence):
        return {"disposition": "BLOCKED", "reason": "pilot target is not proven isolated and nonpublishing", "external_side_effects": 0}
    if (services.pe_contract.verified_status_token != "reel" or
            not services.pe_contract.verified_image_status_compatibility):
        return {"disposition": "BLOCKED", "reason": "STATUS=reel is not verified safe for static images", "external_side_effects": 0}
    if (services.pe_contract.account_ids != ACCOUNTS or
            not services.pe_contract.verified_sequential_allocator or
            not services.pe_contract.consumer_media_url_contract):
        return {"disposition": "BLOCKED", "reason": "account, sequential ID, or media URL contract is incomplete", "external_side_effects": 0}

    observed = now or datetime.now(IST)
    if observed.tzinfo is None or observed.utcoffset() is None:
        return {"disposition": "BLOCKED", "reason": "trusted clock must be timezone-aware", "external_side_effects": 0}
    if observed.astimezone(IST).date().isoformat() != context.operating_date_ist:
        return {"disposition": "BLOCKED", "reason": "operating date differs from trusted Asia/Kolkata date", "external_side_effects": 0}

    if not services.ledger.acquire_writer_lease(context.operating_date_ist, context.slot, context.run_id):
        return {"disposition": "HELD_WRITER_LEASE", "external_side_effects": 0}
    try:
        return _run_under_writer_lease(context, services, observed)
    finally:
        services.ledger.release_writer_lease(context.operating_date_ist, context.slot, context.run_id)


def _run_under_writer_lease(context: PilotContext, services: PilotServices, observed: datetime) -> dict:
    services.ledger.begin_run(context.operating_date_ist, context.slot, context.run_id)
    if services.ledger.has_uncertain_mutations(context.operating_date_ist):
        return {"disposition": "HELD_UNCERTAIN_PRIOR_MUTATION", "external_side_effects": 0}

    candidates: list[tuple[FeedItem, EditorialDecision]] = []
    for feed_url in context.feed_urls:
        candidates.extend((item, services.editorial_decision(item)) for item in services.fetch_feed(feed_url))
    current_time = observed.astimezone(IST)
    selected, rejected = select_new(
        candidates, services.ledger.used_fingerprints(context.operating_date_ist),
        services.ledger.accepted_story_count(context.operating_date_ist), current_time, context.slot)
    if not selected:
        return {"disposition": "NO_ELIGIBLE_STORY", "rejected_count": len(rejected), "external_side_effects": 0}

    item = selected[0]  # V1.1 commissioning pilot is deliberately one story.
    fingerprint = story_fingerprint(item)
    fact_ids = services.available_fact_ids(item)
    draft = services.draft_copy(item, fact_ids)
    copy = validate_copy_candidate(draft, item.link, item.body, fact_ids)
    reservation = services.ledger.reserve_story(context.operating_date_ist, fingerprint, context.run_id, 4)
    services.ledger.transition(reservation, "PREPARED", {"source_url": item.link, "fingerprint": fingerprint})

    local_images: dict[str, object] = {}
    for brand in BRANDS:
        template = services.load_template(brand)
        # V1.1 requires headline-only image text. No full caption enters the PNG.
        local_images[brand] = services.render_headline(template, copy.headline, "")

    uploaded: dict[str, object] = {}
    media_by_brand: dict[str, str] = {}
    for brand in BRANDS:
        asset_name = f"a3_{context.operating_date_ist}_{fingerprint[:20]}_{brand.lower()}.png"
        services.ledger.transition(reservation, f"DRIVE_{brand}_PRE_DISPATCH", {
            "source_url": item.link, "fingerprint": fingerprint, "asset_name": asset_name,
        })
        try:
            image_path = local_images[brand]
            asset = services.upload_image(brand, context.operating_date_ist, fingerprint,
                                          image_path, sha256_file(image_path))
            uploaded[brand] = asset
            media_url = services.verified_media_url(asset)
            parsed_media_url = urlparse(media_url) if isinstance(media_url, str) else None
            if (parsed_media_url is None or parsed_media_url.scheme != "https" or
                    not parsed_media_url.hostname or parsed_media_url.username is not None or
                    parsed_media_url.password is not None):
                raise ValueError("consumer media URL was not a verified HTTPS URL")
            media_by_brand[brand] = media_url
            services.ledger.transition(reservation, f"DRIVE_{brand}_READBACK_VERIFIED", {
                "source_url": item.link, "fingerprint": fingerprint,
                "drive_file_id": str(getattr(asset, "file_id", "")),
                "image_sha256": str(getattr(asset, "sha256", sha256_file(image_path))),
                "media_host": parsed_media_url.hostname,
            })
        except Exception:
            services.ledger.transition(reservation, "UNCERTAIN", {
                "source_url": item.link, "fingerprint": fingerprint,
                "failed_stage": f"DRIVE_{brand}",
                "verified_brands": ",".join(uploaded),
            })
            return {
                "disposition": "UNCERTAIN_DRIVE_STAGE",
                "operating_date_ist": context.operating_date_ist,
                "slot": context.slot, "run_id": context.run_id,
                "story_fingerprint": fingerprint,
                "failed_brand": brand, "verified_brands": list(uploaded),
                "drive_file_ids": [str(getattr(uploaded[name], "file_id", "")) for name in BRANDS if name in uploaded],
                "public_posts": 0, "external_side_effects_verified": len(uploaded),
                "external_mutation_uncertain": True,
            }

    try:
        staged = stage_four_rows(reservation.first_post_sequence, media_by_brand, copy.caption, copy.hashtags)
        rows = [[row.post_id_candidate, row.account_id, row.media_link, row.caption, row.hashtags,
                 "", "reel", "", ""] for row in staged]
    except Exception:
        services.ledger.transition(reservation, "DRIVE_STAGED_PE_ROW_VALIDATION_FAILED", {
            "source_url": item.link, "fingerprint": fingerprint,
            "failed_stage": "PE_ROW_VALIDATION", "drive_files_staged": str(len(uploaded)),
        })
        return {
            "disposition": "HELD_PE_ROW_VALIDATION",
            "operating_date_ist": context.operating_date_ist,
            "slot": context.slot, "run_id": context.run_id,
            "story_fingerprint": fingerprint,
            "drive_file_ids": [str(getattr(uploaded[brand], "file_id", "")) for brand in BRANDS],
            "public_posts": 0, "drive_files_staged": len(uploaded),
            "external_side_effects_verified": len(uploaded),
            "external_mutation_uncertain": False,
        }
    services.ledger.transition(reservation, "PE_PRE_DISPATCH", {"source_url": item.link, "fingerprint": fingerprint})
    try:
        append_result, readback = services.append_and_readback(services.pe_contract, rows)
    except Exception:
        services.ledger.transition(reservation, "UNCERTAIN", {
            "source_url": item.link, "fingerprint": fingerprint,
            "failed_stage": "PE_APPEND_OR_READBACK", "drive_files_staged": str(len(uploaded)),
        })
        return {
            "disposition": "UNCERTAIN_PE_APPEND_OR_READBACK",
            "operating_date_ist": context.operating_date_ist,
            "slot": context.slot, "run_id": context.run_id,
            "story_fingerprint": fingerprint,
            "post_ids": [row[0] for row in rows],
            "drive_file_ids": [str(getattr(uploaded[brand], "file_id", "")) for brand in BRANDS],
            "public_posts": 0, "drive_files_staged": len(uploaded),
            "external_side_effects_verified": len(uploaded),
            "potential_pe_rows": len(rows), "external_mutation_uncertain": True,
        }
    normalized_readback = []
    readback_shape_valid = True
    try:
        for observed_row in readback:
            if not isinstance(observed_row, (list, tuple)) or len(observed_row) > len(EXPECTED_HEADERS):
                readback_shape_valid = False
                break
            normalized_readback.append(list(observed_row) + [""] * (len(EXPECTED_HEADERS) - len(observed_row)))
    except TypeError:
        readback_shape_valid = False
    if not readback_shape_valid or normalized_readback != rows:
        services.ledger.transition(reservation, "UNCERTAIN", {
            "source_url": item.link, "fingerprint": fingerprint,
            "failed_stage": "PE_EXACT_READBACK", "readback_rows": str(len(readback)),
            "drive_files_staged": str(len(uploaded)),
        })
        return {
            "disposition": "UNCERTAIN_PE_READBACK_MISMATCH",
            "operating_date_ist": context.operating_date_ist,
            "slot": context.slot, "run_id": context.run_id,
            "story_fingerprint": fingerprint,
            "post_ids": [row[0] for row in rows],
            "drive_file_ids": [str(getattr(uploaded[brand], "file_id", "")) for brand in BRANDS],
            "readback_rows": len(readback), "public_posts": 0,
            "drive_files_staged": len(uploaded), "external_side_effects_verified": len(uploaded),
            "potential_pe_rows": len(rows), "external_mutation_uncertain": True,
        }
    services.ledger.transition(reservation, "PILOT_READBACK_VERIFIED", {
        "source_url": item.link,
        "fingerprint": fingerprint,
        "post_ids": ",".join(row[0] for row in rows),
        "drive_file_ids": ",".join(str(getattr(uploaded[brand], "file_id", "")) for brand in BRANDS),
        "readback_rows": str(len(readback)),
    })
    return {
        "disposition": "ISOLATED_NONPUBLISHING_PILOT_READBACK_VERIFIED",
        "operating_date_ist": context.operating_date_ist,
        "slot": context.slot,
        "run_id": context.run_id,
        "story_fingerprint": fingerprint,
        "post_ids": [row[0] for row in rows],
        "drive_file_ids": [str(getattr(uploaded[brand], "file_id", "")) for brand in BRANDS],
        "image_sha256": {brand: str(getattr(uploaded[brand], "sha256", "")) for brand in BRANDS},
        "rows_read_back": len(readback),
        "public_posts": 0,
        "drive_files_staged": 2,
        "pe_rows_staged": 4,
        "external_side_effects_verified": 6,
        "external_mutation_uncertain": False,
        "append_reconciled": bool(append_result.get("reconciled", False)) if isinstance(append_result, dict) else False,
    }

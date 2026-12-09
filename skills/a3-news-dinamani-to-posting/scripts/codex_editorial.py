"""Validated structured editorial output supplied by the active Codex agent.

This module deliberately contains no model client. Codex performs selection,
verification, and Tamil drafting in its own agent context; this adapter binds
that work to the exact RSS item and checks the cited evidence before the
deterministic News Skill pipeline can use it.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import re
import unicodedata
from typing import Any

from copy_builder import CopyError, EditorialDraft, validate_copy_candidate
from evaluate_and_deduplicate import EditorialDecision, normalize_url, normalized_title
from feed_fetch_and_parse import FeedItem
from news_skill_orchestrator import APPROVED_FEED


SCHEMA_VERSION = "a3-news-codex-editorial-v1"
MAX_ARTIFACT_BYTES = 262_144
_FACT_ID = re.compile(r"[A-Z][A-Z0-9_]{1,47}\Z")
_GEOGRAPHIES = {"Tamil Nadu", "Chennai", "Madurai", "Direct national public impact"}
_CATEGORIES = {"civic", "public_service", "social_welfare", "government", "public_interest_politics"}


class CodexEditorialError(ValueError):
    """Raised for an invalid or stale Codex editorial artifact."""


def _only_keys(value: dict[str, Any], required: set[str], label: str) -> None:
    if set(value) != required:
        raise CodexEditorialError(f"{label} keys differ from the accepted schema")


def _normalized(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def _body_sha256(item: FeedItem) -> str:
    return hashlib.sha256(item.body.encode("utf-8")).hexdigest()


def _published_utc(item: FeedItem) -> str:
    return item.published_at.astimezone(timezone.utc).isoformat()


@dataclass(frozen=True)
class _Record:
    source_url: str
    source_guid: str
    source_title: str
    source_published_at_utc: str
    source_body_sha256: str
    fingerprint: str
    decision: EditorialDecision
    fact_records: tuple[tuple[str, str, str], ...]
    draft: EditorialDraft | None


class CodexEditorialArtifact:
    """Map Codex decisions and copy to exact source bodies with evidence checks."""

    def __init__(self, payload: dict[str, Any]):
        _only_keys(payload, {"schema_version", "editorial_agent", "reviewed_at_utc",
                             "source_feed_url", "records"}, "artifact")
        if payload["schema_version"] != SCHEMA_VERSION:
            raise CodexEditorialError("Unsupported Codex editorial schema version")
        if payload["editorial_agent"] != "Codex":
            raise CodexEditorialError("Editorial output must come from the active Codex agent")
        if payload["source_feed_url"] != APPROVED_FEED:
            raise CodexEditorialError("Only the approved Dinamani RSS feed is accepted")
        reviewed_at = payload["reviewed_at_utc"]
        if not isinstance(reviewed_at, str):
            raise CodexEditorialError("A timezone-aware review timestamp is required")
        try:
            parsed_reviewed_at = datetime.fromisoformat(reviewed_at.replace("Z", "+00:00"))
        except ValueError as exc:
            raise CodexEditorialError("Review timestamp must be ISO-8601") from exc
        if parsed_reviewed_at.tzinfo is None or parsed_reviewed_at.utcoffset() is None:
            raise CodexEditorialError("Review timestamp must include a timezone")

        raw_records = payload["records"]
        if not isinstance(raw_records, list) or not raw_records or len(raw_records) > 80:
            raise CodexEditorialError("Artifact must contain 1..80 feed-item decisions")
        records: dict[tuple[str, str, str, str, str], _Record] = {}
        for raw in raw_records:
            if not isinstance(raw, dict):
                raise CodexEditorialError("Each editorial record must be an object")
            _only_keys(raw, {"source", "decision", "facts", "copy", "review"}, "record")
            source = raw["source"]
            decision = raw["decision"]
            review = raw["review"]
            if not all(isinstance(section, dict) for section in (source, decision, review)):
                raise CodexEditorialError("Source, decision, and review sections must be objects")
            _only_keys(source, {"url", "guid", "title", "published_at_utc", "body_sha256"}, "source")
            _only_keys(decision, {"eligible", "geography", "category", "rationale"}, "decision")
            _only_keys(review, {"eligibility_review_complete", "claim_review_complete",
                                "rights_scope"}, "review")
            for key in ("url", "guid", "title", "published_at_utc", "body_sha256"):
                if not isinstance(source[key], str) or not source[key].strip():
                    raise CodexEditorialError(f"Source field {key} must be nonempty text")
            if not re.fullmatch(r"[0-9a-f]{64}", source["body_sha256"]):
                raise CodexEditorialError("Source body digest must be lowercase SHA-256")
            if type(decision["eligible"]) is not bool:
                raise CodexEditorialError("Eligibility must be a Boolean")
            if (not isinstance(decision["geography"], str) or
                    not isinstance(decision["category"], str) or
                    not isinstance(decision["rationale"], str) or
                    not decision["rationale"].strip()):
                raise CodexEditorialError("A reasoned geography, category, and rationale are required")
            if (review["eligibility_review_complete"] is not True or
                    review["claim_review_complete"] is not True or
                    review["rights_scope"] != "PRIVATE_NONPUBLISHING_ONLY"):
                raise CodexEditorialError("Codex must finish both reviews and restrict output to private use")
            published_at = source["published_at_utc"]
            try:
                parsed_published_at = datetime.fromisoformat(published_at.replace("Z", "+00:00"))
            except ValueError as exc:
                raise CodexEditorialError("Source publication time must be ISO-8601") from exc
            if parsed_published_at.tzinfo is None or parsed_published_at.utcoffset() is None:
                raise CodexEditorialError("Source publication time must include a timezone")
            parsed_published_at = parsed_published_at.astimezone(timezone.utc)
            canonical_published_at = parsed_published_at.isoformat()

            if decision["eligible"]:
                if decision["geography"] not in _GEOGRAPHIES or decision["category"] not in _CATEGORIES:
                    raise CodexEditorialError("Eligible decision is outside the approved geography/category scope")
            elif raw["facts"] or raw["copy"] is not None:
                raise CodexEditorialError("Rejected stories cannot carry public copy")

            facts_value = raw["facts"]
            if not isinstance(facts_value, list):
                raise CodexEditorialError("Facts must be a list")
            facts: list[tuple[str, str, str]] = []
            fact_ids: set[str] = set()
            for fact in facts_value:
                if not isinstance(fact, dict):
                    raise CodexEditorialError("Fact evidence must be an object")
                _only_keys(fact, {"id", "claim", "evidence"}, "fact")
                fact_id, claim, evidence = fact["id"], fact["claim"], fact["evidence"]
                if (not isinstance(fact_id, str) or not _FACT_ID.fullmatch(fact_id) or
                        fact_id in fact_ids):
                    raise CodexEditorialError("Fact IDs must be unique canonical tokens")
                if (not isinstance(claim, str) or not claim.strip() or
                        not isinstance(evidence, str) or len(evidence.strip()) < 12):
                    raise CodexEditorialError("Each fact requires a claim and a source excerpt")
                fact_ids.add(fact_id)
                facts.append((fact_id, claim.strip(), evidence.strip()))

            copy_value = raw["copy"]
            draft: EditorialDraft | None = None
            if decision["eligible"]:
                if not isinstance(copy_value, dict) or not facts:
                    raise CodexEditorialError("Eligible stories require fact records and a copy draft")
                _only_keys(copy_value, {"headline", "supporting_text", "caption", "hashtags",
                                       "grounded_fact_ids"}, "copy")
                string_fields = ("headline", "supporting_text", "caption", "hashtags")
                if any(not isinstance(copy_value[field], str) for field in string_fields):
                    raise CodexEditorialError("All copy fields must be text")
                grounded = copy_value["grounded_fact_ids"]
                if (not isinstance(grounded, list) or
                        any(not isinstance(fact_id, str) for fact_id in grounded) or
                        len(grounded) != len(set(grounded)) or set(grounded) != fact_ids):
                    raise CodexEditorialError("Every fact record must be referenced exactly once by the copy")
                draft = EditorialDraft(copy_value["headline"], copy_value["supporting_text"],
                                       copy_value["caption"], copy_value["hashtags"], tuple(grounded))
            elif copy_value is not None:
                raise CodexEditorialError("Rejected stories cannot carry copy")

            fingerprint_key = (source["url"], source["guid"], source["title"],
                               canonical_published_at, source["body_sha256"])
            if fingerprint_key in records:
                raise CodexEditorialError("Duplicate source item in the artifact")
            placeholder = EditorialDecision(bool(decision["eligible"]), decision["geography"],
                                              decision["category"], decision["rationale"])
            normalized_url = normalize_url(source["url"])
            fingerprint = hashlib.sha256((normalized_url + "\n" +
                                          normalized_title(source["title"])).encode("utf-8")).hexdigest()
            records[fingerprint_key] = _Record(
                source["url"], source["guid"], source["title"], canonical_published_at,
                source["body_sha256"], fingerprint, placeholder, tuple(facts), draft)
        self._records = records

    @classmethod
    def from_json(cls, encoded: str) -> "CodexEditorialArtifact":
        if not isinstance(encoded, str) or len(encoded.encode("utf-8")) > MAX_ARTIFACT_BYTES:
            raise CodexEditorialError("Editorial artifact exceeds the supported size")
        try:
            payload = json.loads(encoded)
        except (TypeError, ValueError, json.JSONDecodeError) as exc:
            raise CodexEditorialError("Editorial artifact is not valid JSON") from exc
        if not isinstance(payload, dict):
            raise CodexEditorialError("Editorial artifact root must be an object")
        return cls(payload)

    def _record_for(self, item: FeedItem) -> _Record | None:
        key = (item.link, item.guid, item.title, _published_utc(item), _body_sha256(item))
        return self._records.get(key)

    def editorial_decision(self, item: FeedItem) -> EditorialDecision:
        record = self._record_for(item)
        if record is None:
            return EditorialDecision(False, "Tamil Nadu", "civic",
                                     "No Codex review exactly matches this RSS item")
        if record.decision.eligible:
            if record.draft is None:
                return EditorialDecision(False, record.decision.geography, record.decision.category,
                                         "Codex artifact lacks the eligible story's copy")
            body = _normalized(item.body)
            if not all(_normalized(evidence) in body
                       for _fact_id, _claim, evidence in record.fact_records):
                return EditorialDecision(False, record.decision.geography, record.decision.category,
                                         "Codex fact evidence does not match the RSS body")
            try:
                validate_copy_candidate(record.draft, item.link, item.body,
                    {fact_id for fact_id, _claim, _evidence in record.fact_records})
            except CopyError:
                return EditorialDecision(False, record.decision.geography, record.decision.category,
                                         "Codex copy failed deterministic format and grounding gates")
        return record.decision

    def available_fact_ids(self, item: FeedItem) -> set[str]:
        record = self._record_for(item)
        return {fact_id for fact_id, _claim, _evidence in record.fact_records} if record else set()

    def draft_copy(self, item: FeedItem, fact_ids: set[str]) -> EditorialDraft:
        record = self._record_for(item)
        if record is None or record.draft is None:
            raise CodexEditorialError("No eligible Codex draft exactly matches this RSS body")
        if set(record.draft.grounded_fact_ids) != fact_ids:
            raise CodexEditorialError("Pipeline fact IDs differ from the Codex-reviewed evidence IDs")
        return record.draft

    def verify_copy_claims(self, item: FeedItem, draft: EditorialDraft) -> bool:
        record = self._record_for(item)
        if record is None or record.draft != draft:
            return False
        if set(draft.grounded_fact_ids) != {fact_id for fact_id, _claim, _evidence in record.fact_records}:
            return False
        body = _normalized(item.body)
        return all(_normalized(evidence) in body for _fact_id, _claim, evidence in record.fact_records)

    def reviewed_fingerprints(self) -> set[str]:
        """Return source fingerprints for auditable artifact-to-feed reconciliation."""
        return {record.fingerprint for record in self._records.values()}

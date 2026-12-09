from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from codex_editorial import CodexEditorialArtifact, CodexEditorialError
from codex_image_review import CodexImageReview, CodexImageReviewError
from feed_fetch_and_parse import FeedItem
from live_provider_factory import _load_copy_provider
from news_skill_orchestrator import APPROVED_FEED
from posting_engine_adapter import (PostingEngineContractError, PostingEngineEvidence,
                                    build_production_rows)
from sheets_adapter import EXPECTED_HEADERS


def _source_item(body: str | None = None) -> FeedItem:
    text = body or (
        "சென்னை மண்டல வானிலை ஆய்வு மையம் வெளியிட்ட தகவலின்படி, தமிழகத்தின் ஓரிரு இடங்களில் "
        "டிசம்பர் 11 முதல் 13 வரை குறைந்தபட்ச வெப்பநிலை 1 முதல் 2 டிகிரி செல்சியஸ் வரை "
        "குறையக்கூடும். இதர பகுதிகளில் பெரும்பாலும் வறண்ட வானிலை நிலவும் என்று முன்னறிவிப்பில் தெரிவிக்கப்பட்டுள்ளது."
    )
    return FeedItem(
        title="தமிழகத்தில் டிச. 11 முதல் குளிர் அதிகரிக்க வாய்ப்பு",
        link="https://www.dinamani.com/tamilnadu/2026/Dec/09/weather-test",
        description="",
        body=text,
        published_at=datetime(2026, 12, 9, 9, 0, tzinfo=timezone.utc),
        guid="codex-weather-guid",
        feed_url=APPROVED_FEED,
    )


def _artifact(item: FeedItem | None = None, evidence: str | None = None) -> str:
    item = item or _source_item()
    excerpt = evidence or "டிசம்பர் 11 முதல் 13 வரை குறைந்தபட்ச வெப்பநிலை 1 முதல் 2 டிகிரி செல்சியஸ் வரை குறையக்கூடும்"
    payload = {
        "schema_version": "a3-news-codex-editorial-v1",
        "editorial_agent": "Codex",
        "reviewed_at_utc": "2026-12-09T12:00:00+00:00",
        "source_feed_url": APPROVED_FEED,
        "records": [{
            "source": {
                "url": item.link,
                "guid": item.guid,
                "title": item.title,
                "published_at_utc": item.published_at.isoformat(),
                "body_sha256": hashlib.sha256(item.body.encode("utf-8")).hexdigest(),
            },
            "decision": {
                "eligible": True,
                "geography": "Tamil Nadu",
                "category": "public_service",
                "rationale": "சமீபத்திய வானிலை முன்னறிவிப்பு தமிழக மக்களுக்கு நேரடி பொது பயன்பாடு கொண்டது.",
            },
            "facts": [{
                "id": "MINIMUM_TEMP_DROP",
                "claim": "டிசம்பர் 11 முதல் 13 வரை சில இடங்களில் குறைந்தபட்ச வெப்பநிலை குறையலாம்.",
                "evidence": excerpt,
            }],
            "copy": {
                "headline": "தமிழகத்தில் டிச. 11 முதல் குளிர் அதிகரிக்க வாய்ப்பு",
                "supporting_text": "",
                "caption": "வானிலை மையத்தின் கணிப்பில், டிசம்பர் 11–13 இடையே தமிழகத்தில் சில பகுதிகளின் குறைந்தபட்ச வெப்பநிலை 1–2°C வரை தாழக்கூடும் என தெரிவிக்கப்பட்டுள்ளது. Source: Dinamani",
                "hashtags": "#வானிலை #தமிழ்நாடு #குளிர்",
                "grounded_fact_ids": ["MINIMUM_TEMP_DROP"],
            },
            "review": {
                "eligibility_review_complete": True,
                "claim_review_complete": True,
                "rights_scope": "PRIVATE_NONPUBLISHING_ONLY",
            },
        }],
    }
    return json.dumps(payload, ensure_ascii=False)


class CodexEditorialArtifactTests(unittest.TestCase):
    def test_codex_artifact_is_bound_to_rss_body_and_has_grounded_copy(self):
        item = _source_item()
        provider = CodexEditorialArtifact.from_json(_artifact(item))
        decision = provider.editorial_decision(item)
        self.assertTrue(decision.eligible)
        draft = provider.draft_copy(item, provider.available_fact_ids(item))
        self.assertTrue(provider.verify_copy_claims(item, draft))
        self.assertEqual(provider.reviewed_fingerprints(), {
            __import__("evaluate_and_deduplicate").story_fingerprint(item)
        })

    def test_source_body_change_makes_artifact_ineligible_before_reservation(self):
        item = _source_item()
        provider = CodexEditorialArtifact.from_json(_artifact(item))
        changed = _source_item(item.body + " புதிய உரை.")
        self.assertFalse(provider.editorial_decision(changed).eligible)
        self.assertEqual(provider.available_fact_ids(changed), set())

    def test_evidence_not_found_in_source_is_ineligible(self):
        item = _source_item()
        provider = CodexEditorialArtifact.from_json(_artifact(item, "குறையக்கூடாத ஆதாரமற்ற கூற்று"))
        self.assertFalse(provider.editorial_decision(item).eligible)

    def test_external_or_malformed_artifact_schema_fails_closed(self):
        payload = json.loads(_artifact())
        payload["external_model"] = "unrequested"
        with self.assertRaises(CodexEditorialError):
            CodexEditorialArtifact(payload)
        payload = json.loads(_artifact())
        payload["editorial_agent"] = "external service"
        with self.assertRaises(CodexEditorialError):
            CodexEditorialArtifact(payload)

    def test_codex_provider_does_not_need_copy_provider_environment_binding(self):
        class Provider:
            editorial_decision = available_fact_ids = draft_copy = verify_copy_claims = lambda *args: None
        provider = Provider()
        with patch.dict(os.environ, {}, clear=True):
            self.assertIs(_load_copy_provider(provider), provider)


class CodexImageReviewTests(unittest.TestCase):
    def _payload(self):
        checks = {
            "brand_correct": True,
            "tamil_headline_legible": True,
            "no_clipping_or_overlap": True,
            "inside_approved_safe_area": True,
            "protected_brand_regions_unchanged": True,
        }
        return {
            "schema_version": "a3-news-codex-image-review-v1",
            "editorial_agent": "Codex",
            "reviewed_at_utc": "2026-12-09T12:00:00Z",
            "stories": [{
                "story_fingerprint": "a" * 64,
                "images": {
                    "MADURAI_TALK": {"sha256": "b" * 64, "approved": True, **checks},
                    "NEW_AREA_EXPRESS": {"sha256": "c" * 64, "approved": True, **checks},
                },
            }],
        }

    def test_review_approves_only_exact_hashes_for_both_brands(self):
        review = CodexImageReview(self._payload())
        self.assertTrue(review.approves("a" * 64,
            {"MADURAI_TALK": "b" * 64, "NEW_AREA_EXPRESS": "c" * 64}))
        self.assertFalse(review.approves("a" * 64,
            {"MADURAI_TALK": "b" * 64, "NEW_AREA_EXPRESS": "d" * 64}))

    def test_failed_visual_check_cannot_be_approved(self):
        payload = self._payload()
        payload["stories"][0]["images"]["NEW_AREA_EXPRESS"]["no_clipping_or_overlap"] = False
        with self.assertRaises(CodexImageReviewError):
            CodexImageReview(payload)


class ProductionAdapterTests(unittest.TestCase):
    def evidence(self, **overrides):
        values = dict(
            spreadsheet_id="130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4",
            tab="Sheet1",
            sheet_id=1370093261,
            headers=tuple(EXPECTED_HEADERS),
            status_token="REEL",
            status_accepts_static_png=False,
            account_mapping_verified=False,
            media_url_host="media.example.test",
            media_url_verified_from_consumer=False,
            shared_id_allocator_verified=False,
            dispatch_disabled=False,
        )
        values.update(overrides)
        return PostingEngineEvidence(**values)

    def test_unverified_contract_blocks_even_candidate_row_serialization(self):
        with self.assertRaisesRegex(PostingEngineContractError, "static-PNG handling"):
            build_production_rows(1, self.evidence(),
                {"MADURAI_TALK": "https://media.example.test/a.png",
                 "NEW_AREA_EXPRESS": "https://media.example.test/b.png"},
                "தமிழ் செய்தி. Source: Dinamani", "#செய்தி #தமிழ்நாடு #மக்கள்")

    def test_complete_contract_serializes_uppercase_reel_without_writing(self):
        evidence = self.evidence(status_accepts_static_png=True,
            account_mapping_verified=True, media_url_verified_from_consumer=True,
            shared_id_allocator_verified=True, dispatch_disabled=True)
        rows = build_production_rows(21, evidence,
            {"MADURAI_TALK": "https://media.example.test/a.png",
             "NEW_AREA_EXPRESS": "https://media.example.test/b.png"},
            "தமிழ் செய்தி. Source: Dinamani", "#செய்தி #தமிழ்நாடு #மக்கள்")
        self.assertEqual([row[0] for row in rows], ["POST_021", "POST_022", "POST_023", "POST_024"])
        self.assertEqual([row[1] for row in rows], ["ACC_01", "ACC_02", "ACC_03", "ACC_04"])
        self.assertTrue(all(row[6] == "REEL" for row in rows))
        self.assertTrue(all(row[5] == row[7] == row[8] == "" for row in rows))


if __name__ == "__main__":
    unittest.main()

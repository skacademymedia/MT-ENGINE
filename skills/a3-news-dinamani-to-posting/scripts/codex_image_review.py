"""Source-independent visual-review artifact bound to exact rendered PNG bytes."""
from __future__ import annotations

from datetime import datetime
import json
import re
from typing import Any


SCHEMA_VERSION = "a3-news-codex-image-review-v1"
MAX_REVIEW_BYTES = 65_536
BRANDS = ("MADURAI_TALK", "NEW_AREA_EXPRESS")
_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_VISUAL_CHECKS = {"brand_correct", "tamil_headline_legible", "no_clipping_or_overlap",
                  "inside_approved_safe_area", "protected_brand_regions_unchanged"}


class CodexImageReviewError(ValueError):
    pass


class CodexImageReview:
    def __init__(self, payload: dict[str, Any]):
        if set(payload) != {"schema_version", "editorial_agent", "reviewed_at_utc", "stories"}:
            raise CodexImageReviewError("Image review root keys differ from the accepted schema")
        if payload["schema_version"] != SCHEMA_VERSION or payload["editorial_agent"] != "Codex":
            raise CodexImageReviewError("Image review must use the Codex review schema")
        timestamp = payload["reviewed_at_utc"]
        if not isinstance(timestamp, str):
            raise CodexImageReviewError("Image review timestamp is required")
        try:
            parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        except ValueError as exc:
            raise CodexImageReviewError("Image review timestamp must be ISO-8601") from exc
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise CodexImageReviewError("Image review timestamp must include a timezone")
        stories = payload["stories"]
        if not isinstance(stories, list) or not stories or len(stories) > 5:
            raise CodexImageReviewError("Image review must contain 1..5 story records")
        approvals: dict[str, dict[str, str]] = {}
        for story in stories:
            if not isinstance(story, dict) or set(story) != {"story_fingerprint", "images"}:
                raise CodexImageReviewError("Each image review story needs a fingerprint and image map")
            fingerprint = story["story_fingerprint"]
            if not isinstance(fingerprint, str) or not _SHA256.fullmatch(fingerprint) or fingerprint in approvals:
                raise CodexImageReviewError("Story fingerprints must be unique SHA-256 values")
            images = story["images"]
            if not isinstance(images, dict) or set(images) != set(BRANDS):
                raise CodexImageReviewError("Both approved brand images must be reviewed")
            approvals[fingerprint] = {}
            for brand in BRANDS:
                review = images[brand]
                if not isinstance(review, dict) or set(review) != _VISUAL_CHECKS | {"sha256", "approved"}:
                    raise CodexImageReviewError("Image review record has unsupported fields")
                digest = review["sha256"]
                if not isinstance(digest, str) or not _SHA256.fullmatch(digest):
                    raise CodexImageReviewError("Image review must bind the exact rendered SHA-256")
                if review["approved"] is not True or any(review[key] is not True for key in _VISUAL_CHECKS):
                    raise CodexImageReviewError("Every visual review gate must pass before upload")
                approvals[fingerprint][brand] = digest
        self._approvals = approvals

    @classmethod
    def from_json(cls, encoded: str) -> "CodexImageReview":
        if not isinstance(encoded, str) or len(encoded.encode("utf-8")) > MAX_REVIEW_BYTES:
            raise CodexImageReviewError("Image review artifact exceeds the supported size")
        try:
            payload = json.loads(encoded)
        except (TypeError, ValueError, json.JSONDecodeError) as exc:
            raise CodexImageReviewError("Image review artifact is not valid JSON") from exc
        if not isinstance(payload, dict):
            raise CodexImageReviewError("Image review artifact root must be an object")
        return cls(payload)

    def approves(self, fingerprint: str, hashes_by_brand: dict[str, str]) -> bool:
        recorded = self._approvals.get(fingerprint)
        return recorded is not None and recorded == hashes_by_brand and set(hashes_by_brand) == set(BRANDS)

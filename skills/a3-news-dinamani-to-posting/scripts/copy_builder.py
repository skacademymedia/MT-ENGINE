"""Deterministic Tamil copy gate; it validates reviewed draft input but never invents facts."""
from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata


class CopyError(ValueError):
    pass


@dataclass(frozen=True)
class EditorialDraft:
    headline: str
    supporting_text: str
    caption: str
    hashtags: str
    grounded_fact_ids: tuple[str, ...]


@dataclass(frozen=True)
class CopyCandidate:
    headline: str
    supporting_text: str
    caption: str
    hashtags: str
    fact_ids: tuple[str, ...]
    disposition: str = "EDITORIAL_AND_RIGHTS_REVIEW_REQUIRED"


def _normalize(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def _has_tamil(text: str) -> bool:
    return any("\u0b80" <= char <= "\u0bff" for char in text)


def validate_copy_candidate(draft: EditorialDraft, source_url: str, source_body: str,
                            available_fact_ids: set[str]) -> CopyCandidate:
    """Check only objective gates. Semantic accuracy and rights still need authoritative review."""
    if not draft.headline.strip() or not draft.supporting_text.strip() or not draft.caption.strip():
        raise CopyError("Headline, supporting text, and caption are required")
    if not _has_tamil(draft.headline) or not _has_tamil(draft.supporting_text) or not _has_tamil(draft.caption):
        raise CopyError("Public Tamil headline, support, and caption must contain Tamil script")
    if not draft.grounded_fact_ids or not set(draft.grounded_fact_ids).issubset(available_fact_ids):
        raise CopyError("Every factual claim must reference an available internal evidence ID")
    output = " ".join((draft.headline, draft.supporting_text, draft.caption, draft.hashtags))
    if source_url and source_url in output:
        raise CopyError("Source URL must remain internal")
    if re.search(r"https?://|www\.", output, flags=re.I):
        raise CopyError("Public text cannot contain a source or external URL")
    normalized_body = _normalize(source_body)
    normalized_output = _normalize(output)
    if len(normalized_body) >= 80:
        # Reject any exact 80-character source span reused in the public copy.
        for offset in range(0, len(normalized_body) - 79, 20):
            if normalized_body[offset:offset + 80] in normalized_output:
                raise CopyError("Public copy contains a long verbatim source passage")
    return CopyCandidate(draft.headline.strip(), draft.supporting_text.strip(), draft.caption.strip(),
                         draft.hashtags.strip(), tuple(draft.grounded_fact_ids))

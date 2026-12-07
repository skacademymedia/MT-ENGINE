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
    """Check V1.1 format and objective gates; this never establishes factual accuracy or rights."""
    if not draft.headline.strip() or not draft.caption.strip():
        raise CopyError("Tamil headline and detailed caption are required")
    if not _has_tamil(draft.headline) or not _has_tamil(draft.caption):
        raise CopyError("Public headline and caption must contain Tamil script")
    if draft.supporting_text.strip() and not _has_tamil(draft.supporting_text):
        raise CopyError("Optional internal supporting text must contain Tamil script")
    if not draft.grounded_fact_ids or not set(draft.grounded_fact_ids).issubset(available_fact_ids):
        raise CopyError("Every factual claim must reference an available internal evidence ID")
    if draft.caption.count("Source: Dinamani") != 1 or not draft.caption.rstrip().endswith("Source: Dinamani"):
        raise CopyError("Caption must end with exactly one 'Source: Dinamani' acknowledgment")
    hashtag_pattern = r"\s*#[\w\u0B80-\u0BFF]+(?:\s+#[\w\u0B80-\u0BFF]+){2}\s*"
    if not re.fullmatch(hashtag_pattern, draft.hashtags, flags=re.UNICODE):
        raise CopyError("HASHTAGS must contain exactly three hashtag tokens")
    tags = re.findall(r"#[\w\u0B80-\u0BFF]+", draft.hashtags, flags=re.UNICODE)
    if len({tag.casefold() for tag in tags}) != 3:
        raise CopyError("HASHTAGS must be three distinct tokens")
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

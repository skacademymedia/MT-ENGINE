"""Fail-closed production row serializer for the downstream Posting Engine.

This module only prepares candidate rows. It intentionally contains no
production registry write method; the live consumer contract and a safe
nonpublishing dispatch hold must be proven before one is added.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
from urllib.parse import urlparse

from ledger_contract import format_post_id
from sheets_adapter import EXPECTED_HEADERS, EXPECTED_ACCOUNT_IDS, PRODUCTION_SPREADSHEET_ID


PRODUCTION_TAB = "Sheet1"
PRODUCTION_SHEET_ID = 1370093261
ACCOUNT_TO_BRAND = {
    "ACC_01": "MADURAI_TALK",
    "ACC_02": "MADURAI_TALK",
    "ACC_03": "NEW_AREA_EXPRESS",
    "ACC_04": "NEW_AREA_EXPRESS",
}


class PostingEngineContractError(ValueError):
    pass


@dataclass(frozen=True)
class PostingEngineEvidence:
    spreadsheet_id: str
    tab: str
    sheet_id: int
    headers: tuple[str, ...]
    status_token: str | None
    status_accepts_static_png: bool
    account_mapping_verified: bool
    media_url_host: str | None
    media_url_verified_from_consumer: bool
    shared_id_allocator_verified: bool
    dispatch_disabled: bool

    def blockers(self) -> tuple[str, ...]:
        result: list[str] = []
        if self.spreadsheet_id != PRODUCTION_SPREADSHEET_ID:
            result.append("production spreadsheet identity differs")
        if self.tab != PRODUCTION_TAB or self.sheet_id != PRODUCTION_SHEET_ID:
            result.append("production tab identity differs")
        if self.headers != tuple(EXPECTED_HEADERS):
            result.append("production A:I header contract differs")
        if self.status_token != "REEL":
            result.append("uppercase STATUS=REEL is not confirmed by the consumer")
        if not self.status_accepts_static_png:
            result.append("Posting Engine has not confirmed static-PNG handling for REEL")
        if not self.account_mapping_verified:
            result.append("four account mappings are not verified against the consumer")
        if not self.media_url_host or not self.media_url_verified_from_consumer:
            result.append("consumer-retrievable media URL contract is not verified")
        if not self.shared_id_allocator_verified:
            result.append("a globally shared sequential POST_ID allocator is not verified")
        if not self.dispatch_disabled:
            result.append("nonpublishing dispatch hold is not verified")
        return tuple(result)


def build_production_rows(first_sequence: int, evidence: PostingEngineEvidence,
                          media_by_brand: dict[str, str], caption: str,
                          hashtags: str) -> list[list[str]]:
    """Prepare exact A:I production candidates after every live contract gate passes.

    This function has no network access and never appends to a Sheet. It refuses
    to serialize rows while any dispatch, status, media, mapping, or allocator
    prerequisite remains unverified.
    """
    blockers = evidence.blockers()
    if blockers:
        raise PostingEngineContractError("production integration is blocked: " + "; ".join(blockers))
    if set(media_by_brand) != {"MADURAI_TALK", "NEW_AREA_EXPRESS"}:
        raise PostingEngineContractError("exactly one verified PNG URL per brand is required")
    if not isinstance(first_sequence, int) or isinstance(first_sequence, bool) or first_sequence < 1:
        raise PostingEngineContractError("first POST_ID sequence must be an allocated positive integer")
    if caption.count("Source: Dinamani") != 1 or not caption.rstrip().endswith("Source: Dinamani"):
        raise PostingEngineContractError("caption must end with exactly one Source: Dinamani acknowledgment")
    tags = re.findall(r"#[\w\u0B80-\u0BFF]+", hashtags, flags=re.UNICODE)
    if len(tags) != 3 or len({tag.casefold() for tag in tags}) != 3:
        raise PostingEngineContractError("exactly three distinct topical hashtags are required")
    if re.sub(r"#[\w\u0B80-\u0BFF]+", "", hashtags, flags=re.UNICODE).strip():
        raise PostingEngineContractError("HASHTAGS must contain only three hashtag tokens")
    for brand, url in media_by_brand.items():
        parsed = urlparse(url)
        if (parsed.scheme != "https" or parsed.hostname != evidence.media_url_host or
                parsed.username is not None or parsed.password is not None or not parsed.path):
            raise PostingEngineContractError("media URL does not match the verified consumer contract")
    rows: list[list[str]] = []
    for offset, account_id in enumerate(EXPECTED_ACCOUNT_IDS):
        brand = ACCOUNT_TO_BRAND[account_id]
        rows.append([format_post_id(first_sequence + offset), account_id,
                     media_by_brand[brand], caption, hashtags, "", "REEL", "", ""])
    return rows

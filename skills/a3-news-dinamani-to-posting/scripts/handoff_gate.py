"""Sequential PE row staging/reconciliation; production allocation remains ledger-owned."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import Enum
from ledger_contract import format_post_id


ACCOUNTS = {
    "ACC_01": "MADURAI_TALK",
    "ACC_02": "MADURAI_TALK",
    "ACC_03": "NEW_AREA_EXPRESS",
    "ACC_04": "NEW_AREA_EXPRESS",
}


class Disposition(str, Enum):
    READY_FOR_CONTRACT_REVIEW = "READY_FOR_CONTRACT_REVIEW"
    HOLD_PARTIAL_OR_UNCERTAIN = "HOLD_PARTIAL_OR_UNCERTAIN"
    RECONCILED = "RECONCILED"


@dataclass(frozen=True)
class StagedRow:
    post_id_candidate: str
    account_id: str
    media_link: str
    caption: str
    hashtags: str


def post_id_for_sequence(sequence: int) -> str:
    """Format an ID already atomically leased by the shared ledger."""
    return format_post_id(sequence)


def provisional_test_sequence(operating_date_ist: str, story_ordinal: int) -> int:
    """Stable date-scoped isolated ID range; never a production allocation."""
    try:
        day = date.fromisoformat(operating_date_ist)
    except (TypeError, ValueError) as exc:
        raise ValueError("operating date must use YYYY-MM-DD") from exc
    if day.isoformat() != operating_date_ist or not 1 <= story_ordinal <= 5:
        raise ValueError("provisional test IDs require a canonical date and story ordinal 1..5")
    return int("9" + day.strftime("%Y%m%d")) * 100 + (story_ordinal - 1) * 4 + 1


def stage_four_rows(first_post_sequence: int, media_by_brand: dict[str, str],
                    caption: str, hashtags: str) -> list[StagedRow]:
    if set(media_by_brand) != {"MADURAI_TALK", "NEW_AREA_EXPRESS"}:
        raise ValueError("exactly the two approved brand assets are required")
    if caption.count("Source: Dinamani") != 1 or not caption.rstrip().endswith("Source: Dinamani"):
        raise ValueError("caption must end with exactly one Source: Dinamani acknowledgment")
    tags = hashtags.split()
    if len(tags) != 3 or any(not tag.startswith("#") for tag in tags) or len({x.casefold() for x in tags}) != 3:
        raise ValueError("exactly three distinct hashtags are required")
    return [StagedRow(post_id_for_sequence(first_post_sequence + offset), account,
                      media_by_brand[brand], caption, hashtags)
            for offset, (account, brand) in enumerate(ACCOUNTS.items())]


def reconcile(expected_ids: set[str], observed_ids: set[str], uncertain: bool = False) -> Disposition:
    if uncertain or not observed_ids.issubset(expected_ids):
        return Disposition.HOLD_PARTIAL_OR_UNCERTAIN
    if observed_ids == expected_ids:
        return Disposition.RECONCILED
    return Disposition.HOLD_PARTIAL_OR_UNCERTAIN

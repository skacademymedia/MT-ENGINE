"""Pure PE staging/reconciliation logic; no API writer is provided."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import hashlib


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


def candidate_post_id(operating_date_ist: str, fingerprint: str, account_id: str) -> str:
    """Stable candidate only; do not write before PE confirms its ID grammar."""
    material = f"{operating_date_ist}|{fingerprint}|{account_id}".encode()
    return "A3-" + hashlib.sha256(material).hexdigest()[:24].upper()


def stage_four_rows(operating_date_ist: str, fingerprint: str, media_by_brand: dict[str, str],
                    caption: str, hashtags: str) -> list[StagedRow]:
    if set(media_by_brand) != {"MADURAI_TALK", "NEW_AREA_EXPRESS"}:
        raise ValueError("exactly the two approved brand assets are required")
    if not caption.strip():
        raise ValueError("factual caption is required")
    return [StagedRow(candidate_post_id(operating_date_ist, fingerprint, account), account,
                      media_by_brand[brand], caption, hashtags)
            for account, brand in ACCOUNTS.items()]


def reconcile(expected_ids: set[str], observed_ids: set[str], uncertain: bool = False) -> Disposition:
    if uncertain or not observed_ids.issubset(expected_ids):
        return Disposition.HOLD_PARTIAL_OR_UNCERTAIN
    if observed_ids == expected_ids:
        return Disposition.RECONCILED
    return Disposition.HOLD_PARTIAL_OR_UNCERTAIN

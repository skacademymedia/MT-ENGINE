"""Contracts for an approved shared atomic ledger; no production backend is bundled."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


class LedgerError(RuntimeError):
    pass


NEWS_SKILL_ACCEPTED_STATE = "NEWS_SKILL_ACCEPTED_PE_CONSUMER_PENDING"
RECONCILED_NO_EXTERNAL_EFFECT_STATE = "RECONCILED_NO_EXTERNAL_EFFECT"


def format_post_id(sequence: int) -> str:
    if not isinstance(sequence, int) or sequence < 1:
        raise LedgerError("POST_ID sequence must be a positive integer")
    return f"POST_{sequence:03d}"


def parse_post_id(value: str) -> int:
    import re
    match = re.fullmatch(r"POST_([0-9]{3,})", value)
    if not match:
        raise LedgerError("POST_ID must match POST_001, POST_002, ..., POST_1000, ...")
    sequence = int(match.group(1))
    if sequence < 1 or format_post_id(sequence) != value:
        raise LedgerError("POST_ID is not in canonical zero-padded form")
    return sequence


@dataclass(frozen=True)
class LedgerCapabilities:
    shared_across_cloud_tasks: bool
    atomic_story_claim: bool
    atomic_global_post_id_sequence: bool
    durable_pre_dispatch_journal: bool
    uncertainty_reconciliation: bool
    all_pe_writers_share_allocator: bool
    atomic_run_lease: bool = False

    def news_skill_blockers(self) -> tuple[str, ...]:
        """Capabilities needed by the News Skill before PE ID allocation exists."""
        checks = (
            (self.shared_across_cloud_tasks, "ledger is not shared across Cloud task invocations"),
            (self.atomic_story_claim, "daily story claims are not serialized atomically"),
            (self.atomic_run_lease, "a concurrent invocation can enter the same ledger window"),
            (self.durable_pre_dispatch_journal, "provider intents and outcomes are not durably journaled"),
            (self.uncertainty_reconciliation, "uncertain provider writes cannot be held for reconciliation"),
        )
        return tuple(reason for passed, reason in checks if not passed)

    def production_blockers(self) -> tuple[str, ...]:
        checks = (
            (self.atomic_run_lease, "a concurrent invocation can enter the same ledger window"),
            (self.shared_across_cloud_tasks, "ledger is not shared across Cloud tasks"),
            (self.atomic_story_claim, "story quota claims are not atomic"),
            (self.atomic_global_post_id_sequence, "POST_ID allocation is not globally atomic"),
            (self.durable_pre_dispatch_journal, "pre-dispatch intent is not durably journaled"),
            (self.uncertainty_reconciliation, "uncertain provider writes cannot be reconciled"),
            (self.all_pe_writers_share_allocator, "other Posting Engine writers do not share the ID allocator"),
        )
        return tuple(reason for passed, reason in checks if not passed)


@dataclass(frozen=True)
class StoryReservation:
    operating_date_ist: str
    fingerprint: str
    run_id: str
    story_ordinal: int
    first_post_sequence: int
    post_ids: tuple[str, ...]


class SharedAtomicLedger(Protocol):
    """Implementation must satisfy `capabilities.production_blockers() == ()`."""

    capabilities: LedgerCapabilities

    def acquire_writer_lease(self, operating_date_ist: str, slot: str, run_id: str) -> bool: ...

    def release_writer_lease(self, operating_date_ist: str, slot: str, run_id: str) -> None: ...

    def begin_run(self, operating_date_ist: str, slot: str, run_id: str) -> None: ...

    def has_uncertain_mutations(self, operating_date_ist: str) -> bool: ...

    def used_fingerprints(self, operating_date_ist: str) -> set[str]: ...

    def accepted_story_count(self, operating_date_ist: str) -> int: ...

    def reserve_story(self, operating_date_ist: str, fingerprint: str, run_id: str,
                      account_count: int = 4) -> StoryReservation: ...

    def transition(self, reservation: StoryReservation, state: str, evidence: dict[str, str]) -> None: ...

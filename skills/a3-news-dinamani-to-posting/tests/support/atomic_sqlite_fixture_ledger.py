"""Local SQLite fixture for testing atomic invariants; never suitable for Cloud production."""
from __future__ import annotations

from pathlib import Path
import sqlite3

from ledger_contract import LedgerCapabilities, StoryReservation, format_post_id


class AtomicSQLiteFixtureLedger:
    capabilities = LedgerCapabilities(
        shared_across_cloud_tasks=False,
        atomic_story_claim=True,
        atomic_global_post_id_sequence=True,
        durable_pre_dispatch_journal=True,
        uncertainty_reconciliation=True,
        all_pe_writers_share_allocator=False,
        atomic_run_lease=True,
    )

    def __init__(self, path: Path):
        self.path = path
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(self.path, timeout=30, isolation_level=None)
        connection.execute("PRAGMA busy_timeout = 30000")
        return connection

    def _initialize(self):
        with self._connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS run_invocations (
                    operating_date_ist TEXT NOT NULL,
                    slot TEXT NOT NULL,
                    run_id TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'STARTED',
                    PRIMARY KEY (operating_date_ist, slot, run_id)
                );
                CREATE TABLE IF NOT EXISTS writer_leases (
                    operating_date_ist TEXT NOT NULL,
                    slot TEXT NOT NULL,
                    run_id TEXT NOT NULL,
                    PRIMARY KEY (operating_date_ist)
                );
                CREATE TABLE IF NOT EXISTS sequence_state (
                    singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
                    next_sequence INTEGER NOT NULL
                );
                INSERT OR IGNORE INTO sequence_state(singleton, next_sequence) VALUES (1, 1);
                CREATE TABLE IF NOT EXISTS story_reservations (
                    operating_date_ist TEXT NOT NULL,
                    fingerprint TEXT NOT NULL,
                    run_id TEXT NOT NULL,
                    story_ordinal INTEGER NOT NULL,
                    first_post_sequence INTEGER NOT NULL,
                    account_count INTEGER NOT NULL,
                    state TEXT NOT NULL DEFAULT 'RESERVED',
                    PRIMARY KEY (operating_date_ist, fingerprint),
                    UNIQUE (operating_date_ist, story_ordinal)
                );
                CREATE TABLE IF NOT EXISTS leased_post_ids (
                    sequence INTEGER PRIMARY KEY,
                    post_id TEXT NOT NULL UNIQUE,
                    operating_date_ist TEXT NOT NULL,
                    fingerprint TEXT NOT NULL,
                    account_index INTEGER NOT NULL,
                    state TEXT NOT NULL DEFAULT 'RESERVED',
                    UNIQUE (operating_date_ist, fingerprint, account_index),
                    FOREIGN KEY (operating_date_ist, fingerprint)
                        REFERENCES story_reservations(operating_date_ist, fingerprint)
                );
                CREATE TABLE IF NOT EXISTS dispatch_journal (
                    operating_date_ist TEXT NOT NULL,
                    fingerprint TEXT NOT NULL,
                    state TEXT NOT NULL,
                    evidence_json TEXT NOT NULL DEFAULT '{}',
                    PRIMARY KEY (operating_date_ist, fingerprint),
                    FOREIGN KEY (operating_date_ist, fingerprint)
                        REFERENCES story_reservations(operating_date_ist, fingerprint)
                );
            """)

    def begin_run(self, operating_date_ist: str, slot: str, run_id: str) -> None:
        with self._connect() as db:
            db.execute("INSERT OR IGNORE INTO run_invocations(operating_date_ist,slot,run_id) VALUES(?,?,?)",
                       (operating_date_ist, slot, run_id))

    def acquire_writer_lease(self, operating_date_ist: str, slot: str, run_id: str) -> bool:
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                db.execute("INSERT INTO writer_leases(operating_date_ist,slot,run_id) VALUES(?,?,?)",
                           (operating_date_ist, slot, run_id))
                db.execute("COMMIT")
                return True
            except sqlite3.IntegrityError:
                db.execute("ROLLBACK")
                return False
            except Exception:
                if db.in_transaction:
                    db.execute("ROLLBACK")
                raise

    def release_writer_lease(self, operating_date_ist: str, slot: str, run_id: str) -> None:
        with self._connect() as db:
            db.execute("DELETE FROM writer_leases WHERE operating_date_ist=? AND slot=? AND run_id=?",
                       (operating_date_ist, slot, run_id))

    def has_uncertain_mutations(self, operating_date_ist: str) -> bool:
        with self._connect() as db:
            row = db.execute("SELECT 1 FROM dispatch_journal WHERE operating_date_ist=? AND state IN ('PRE_DISPATCH','DISPATCHING','PARTIAL','UNCERTAIN') LIMIT 1",
                             (operating_date_ist,)).fetchone()
            return row is not None

    def used_fingerprints(self, operating_date_ist: str) -> set[str]:
        with self._connect() as db:
            return {row[0] for row in db.execute(
                "SELECT fingerprint FROM story_reservations WHERE operating_date_ist=?", (operating_date_ist,))}

    def accepted_story_count(self, operating_date_ist: str) -> int:
        with self._connect() as db:
            return db.execute("SELECT COUNT(*) FROM story_reservations WHERE operating_date_ist=?",
                              (operating_date_ist,)).fetchone()[0]

    def reserve_story(self, operating_date_ist: str, fingerprint: str, run_id: str,
                      account_count: int = 4) -> StoryReservation:
        if account_count != 4:
            raise ValueError("A3 PE handoff reserves exactly four account IDs per story")
        db = self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            existing = db.execute(
                "SELECT story_ordinal,first_post_sequence,account_count FROM story_reservations WHERE operating_date_ist=? AND fingerprint=?",
                (operating_date_ist, fingerprint)).fetchone()
            if existing:
                ordinal, first, existing_count = existing
                if existing_count != account_count:
                    raise ValueError("Existing reservation has a different account count")
            else:
                count = db.execute("SELECT COUNT(*) FROM story_reservations WHERE operating_date_ist=?",
                                   (operating_date_ist,)).fetchone()[0]
                if count >= 5:
                    raise ValueError("daily unique-story quota exhausted")
                ordinal = count + 1
                first = db.execute("SELECT next_sequence FROM sequence_state WHERE singleton=1").fetchone()[0]
                db.execute("INSERT INTO story_reservations(operating_date_ist,fingerprint,run_id,story_ordinal,first_post_sequence,account_count) VALUES(?,?,?,?,?,?)",
                           (operating_date_ist, fingerprint, run_id, ordinal, first, account_count))
                for index in range(account_count):
                    sequence = first + index
                    db.execute("INSERT INTO leased_post_ids(sequence,post_id,operating_date_ist,fingerprint,account_index) VALUES(?,?,?,?,?)",
                               (sequence, format_post_id(sequence), operating_date_ist, fingerprint, index))
                db.execute("UPDATE sequence_state SET next_sequence=? WHERE singleton=1", (first + account_count,))
                db.execute("INSERT INTO dispatch_journal(operating_date_ist,fingerprint,state) VALUES(?,?,'RESERVED')",
                           (operating_date_ist, fingerprint))
            db.execute("COMMIT")
            return StoryReservation(operating_date_ist, fingerprint, run_id, ordinal, first,
                                    tuple(format_post_id(first + i) for i in range(account_count)))
        except Exception:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise
        finally:
            db.close()

    def transition(self, reservation: StoryReservation, state: str, evidence: dict[str, str]) -> None:
        import json
        with self._connect() as db:
            db.execute("UPDATE story_reservations SET state=? WHERE operating_date_ist=? AND fingerprint=?",
                       (state, reservation.operating_date_ist, reservation.fingerprint))
            db.execute("INSERT INTO dispatch_journal(operating_date_ist,fingerprint,state,evidence_json) VALUES(?,?,?,?) ON CONFLICT(operating_date_ist,fingerprint) DO UPDATE SET state=excluded.state,evidence_json=excluded.evidence_json",
                       (reservation.operating_date_ist, reservation.fingerprint, state,
                        json.dumps(evidence, sort_keys=True)))
            db.execute("UPDATE leased_post_ids SET state=? WHERE operating_date_ist=? AND fingerprint=?",
                       (state, reservation.operating_date_ist, reservation.fingerprint))


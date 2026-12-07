# Shared Ledger and Recovery Test Report — V1.1

**Status:** Offline invariants pass; production shared ledger and cross-writer allocator are absent.

## Implemented contract

`scripts/ledger_contract.py` defines capability gates and methods for an atomic per-date writer lease, atomic story reservation, global sequential PE ID allocation, durable transition journal, and uncertainty reconciliation. The orchestrator acquires the date lease before touching feed/provider services and releases it in `finally`. It records `PRE_DISPATCH`, `PE_PRE_DISPATCH`, `UNCERTAIN`, and verified readback states.

The pilot reserves four sequential IDs for one story and renders/uploads one image per brand. Canonical IDs use `POST_001` through `POST_999`, then `POST_1000` without reusing or accepting noncanonical padding.

## Offline test fixture

`tests/support/atomic_sqlite_fixture_ledger.py` is intentionally local-only. Its capability report explicitly says it is not shared across Cloud tasks and not shared with other PE writers. Tests do not establish production durability, permissions, failover, or cross-service consistency.

Tests use separate fixture ledger instances against one temporary SQLite file to model independent invocations:

- Four concurrent T1–T4 lease attempts on the same IST date: exactly one obtains the lease; a later invocation obtains it after release.
- Eight concurrent independent reservation clients: exactly five unique stories are accepted, twenty unique sequential IDs are reserved, and no ID repeats.
- Restart: the next instance sees the five accepted stories and repeats a story reservation with the same four IDs; the following date advances the sequence.
- Crash/uncertainty: a durable `PRE_DISPATCH` record blocks new work until the fixture is explicitly transitioned to verified readback.
- Orchestrator fake-services pilot: exactly two assets and four exact rows, owner account IDs, blank F/H/I, `STATUS=reel`, and no public post. Lease conflict/preflight tests prove no external operation occurs.
- Adapter fakes cover complete idempotent row reconciliation, partial readback hold, and uncertain append behavior.

## Limits and recovery rule

These are deterministic unit tests, not four Cloud processes or real Google API failure tests. No approved backend was available to test atomicity across sessions and other PE writers. A production ledger must have a fenced, atomic, durable lease; story quota and ID uniqueness must include every writer; transitions must survive restart; and an owner-controlled recovery path must verify abandoned leases and ambiguous Drive/PE mutations before releasing holds. Never blindly retry an uncertain external mutation.

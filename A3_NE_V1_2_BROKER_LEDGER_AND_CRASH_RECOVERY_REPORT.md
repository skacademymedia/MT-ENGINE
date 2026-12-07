# A3 News Engine V1.2 — Broker Ledger and Crash-Recovery Report

**Status:** `CONTRACT_AND_OFFLINE_FIXTURE_ONLY`<br>
**Production shared ledger:** not connected<br>
**Production POST_ID allocator:** not verified

## Repository/runtime discovery

The skill defines a `SharedAtomicLedger` contract and a test-only SQLite fixture. The contract requires an atomic run lease, shared cross-task story claim, globally atomic sequential ID allocation, durable pre-dispatch journal, uncertainty reconciliation, and coordination with every Posting Engine writer. The fixture tests do not establish those properties for Redis/Broker or another production service.

Current Cloud runtime status has no configured Broker identity, endpoint variable, secret, or private portal. No Broker API/auth/ACL documentation, persistence/HA/backup/restore evidence, TLS endpoint, or private route was found in the selected repository or connected resources. Redis has not been exposed, probed, or contacted.

## Implemented software boundary

`scripts/ledger_contract.py` declares capability checks and story reservations. The orchestrator records pre-dispatch intent, per-brand Drive stages, PE intent, exact readback, and uncertain outcomes. A failure after a possible provider mutation becomes an uncertainty hold; retries require reconciliation. The local fixture exercises concurrent reservations, the five-story quota, sequential IDs, restart/idempotency, and uncertain mutation holds. Full test suite result: 63 passed.

These tests are unit/integration-fixture evidence only. They do not prove cross-process Broker atomicity, production durability, failover, recovery, ACL isolation, or that every legacy PE writer shares the same ID source.

## Owner action to unblock D1

Provide the approved Broker operator documentation and an owner-created, narrowly scoped News Skill profile with only the required lease, daily quota, global sequence, journal, and reconciliation operations. Supply the authenticated HTTPS gateway name and least-privileged identity through the secure Cloud binding. Provide evidence for Redis/Broker persistence, HA, backup/restore and failover behavior, plus a private TLS route from this Cloud runtime. Confirm through the actual PE owner that all writers of the target registry use the same allocator. Do not open Redis to the public Internet or create a public unauthenticated Broker route.

Codex can then implement the documented adapter, run concurrent/crash/timeout tests against an isolated Broker namespace, and preserve the production write gate until all acceptance conditions pass.

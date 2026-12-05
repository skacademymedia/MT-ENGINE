# A3 News Engine Codex Skill Specification V1.0

## Scope and status

This is an offline-verifiable implementation of a single Codex skill at `skills/a3-news-dinamani-to-posting/`. Its task is to evaluate Dinamani RSS candidates, draft factual Tamil copy, create two template-faithful PNGs, and stage four account-specific Posting Engine rows. Production integration is disabled. Current status: `ENGINEERING_PARTIALLY_COMPLETE`.

## Run interface

Inputs: trusted clock-derived IST date, slot T1–T4, stable run ID, mode, and versioned source, rights, brand, account, Posting Engine, and shared-ledger contract references. The CLI currently supports fixture-only dry runs and a hard production block. Output includes disposition, observed IST time, fixture digest, parsed counts, and explicit zero external side effects. The future run record must also capture selected fingerprints, quota before/after, sources, image and Drive evidence, row IDs/readback, uncertainty, version and build hash, without secrets.

## Processing

1. Read shared ledger and obtain a single-writer lease.
2. Fetch approved Dinamani feeds only; parse RSS 2.0, `content:encoded`, timezone-aware `pubDate`, title, canonical URL and provenance. Never fetch source article HTML.
3. Evaluate freshness (24 hours, IST-aware), geography, topic, exclusions and evidence sufficiency. Reject future, stale, duplicate, or unsupported items.
4. Select at most five distinct topics across all daily slots. Deduplicate canonical URL plus normalized headline/event identity.
5. Draft short Tamil headline/support/caption from source evidence; avoid unsupported facts; keep citations internal. Rights must be established before external publication.
6. Verify exact template bytes, hash, square dimensions, mapped brand, safe area and font/shaper. Render once per brand. Inspect fit and file integrity.
7. Upload immutable PNGs and verify Drive readback/consumer URL.
8. Stage exactly four deterministic PE row candidates, verify account/status/ID/queue contract, use approved nonpublishing pilot, and reconcile complete readback.
9. Record every durable state transition; on uncertainty hold and reconcile.

## Safety invariants

- No alternate publishers; no article-page scraping; no template overwrites.
- Five unique selected stories maximum per IST date, not per run or account.
- Two branded images and no more than four account rows per selected story.
- No guessed account/status/schema/scheduling behavior.
- No public sharing change without explicit narrow authorization.
- No unattended schedule or registry writer before proven cloud execution and isolated pilot.
- No paid model call or live post without separately authorized gates.

For exact unresolved contracts, see `A3_NE_SKILL_OWNER_DECISION_AND_PENDING_ITEMS_V1.0.md` and the package references.

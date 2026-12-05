# A3 News Engine — Consolidated Reports V1.0

This document combines the complete contents of the eight V1.0 engineering reports listed below. Individual source reports remain in the repository.

## Contents

1. [A3 News Engine Codex Skill Specification V1.0](#a3-news-engine-codex-skill-specification-v10) — `A3_NE_CODEX_NEWS_SKILL_SPEC_V1.0.md`
2. [A3 NE Dinamani Source and Content Policy V1.0](#a3-ne-dinamani-source-and-content-policy-v10) — `A3_NE_DINAMANI_SOURCE_AND_CONTENT_POLICY_V1.0.md`
3. [A3 NE Template Composition and Image QA V1.0](#a3-ne-template-composition-and-image-qa-v10) — `A3_NE_TEMPLATE_COMPOSITION_AND_IMAGE_QA_V1.0.md`
4. [A3 NE Posting Engine Handoff Contract V1.0](#a3-ne-posting-engine-handoff-contract-v10) — `A3_NE_POSTING_ENGINE_HANDOFF_CONTRACT_V1.0.md`
5. [A3 NE Cloud Automation and State Contract V1.0](#a3-ne-cloud-automation-and-state-contract-v10) — `A3_NE_CLOUD_AUTOMATION_AND_STATE_CONTRACT_V1.0.md`
6. [A3 NE Skill Test Report V1.0](#a3-ne-skill-test-report-v10) — `A3_NE_SKILL_TEST_REPORT_V1.0.md`
7. [A3 NE Skill Deployment and Release Report V1.0](#a3-ne-skill-deployment-and-release-report-v10) — `A3_NE_SKILL_DEPLOYMENT_AND_RELEASE_REPORT_V1.0.md`
8. [A3 NE Skill Owner Decisions and Pending Items V1.0](#a3-ne-skill-owner-decisions-and-pending-items-v10) — `A3_NE_SKILL_OWNER_DECISION_AND_PENDING_ITEMS_V1.0.md`

---

## A3 News Engine Codex Skill Specification V1.0

Source report: `A3_NE_CODEX_NEWS_SKILL_SPEC_V1.0.md`

### Scope and status

This is an offline-verifiable implementation of a single Codex skill at `skills/a3-news-dinamani-to-posting/`. Its task is to evaluate Dinamani RSS candidates, draft factual Tamil copy, create two template-faithful PNGs, and stage four account-specific Posting Engine rows. Production integration is disabled. Current status: `ENGINEERING_PARTIALLY_COMPLETE`.

### Run interface

Inputs: trusted clock-derived IST date, slot T1–T4, stable run ID, mode, and versioned source, rights, brand, account, Posting Engine, and shared-ledger contract references. The CLI currently supports fixture-only dry runs and a hard production block. Output includes disposition, observed IST time, fixture digest, parsed counts, and explicit zero external side effects. The future run record must also capture selected fingerprints, quota before/after, sources, image and Drive evidence, row IDs/readback, uncertainty, version and build hash, without secrets.

### Processing

1. Read shared ledger and obtain a single-writer lease.
2. Fetch approved Dinamani feeds only; parse RSS 2.0, `content:encoded`, timezone-aware `pubDate`, title, canonical URL and provenance. Never fetch source article HTML.
3. Evaluate freshness (24 hours, IST-aware), geography, topic, exclusions and evidence sufficiency. Reject future, stale, duplicate, or unsupported items.
4. Select at most five distinct topics across all daily slots. Deduplicate canonical URL plus normalized headline/event identity.
5. Draft short Tamil headline/support/caption from source evidence; avoid unsupported facts; keep citations internal. Rights must be established before external publication.
6. Verify exact template bytes, hash, square dimensions, mapped brand, safe area and font/shaper. Render once per brand. Inspect fit and file integrity.
7. Upload immutable PNGs and verify Drive readback/consumer URL.
8. Stage exactly four deterministic PE row candidates, verify account/status/ID/queue contract, use approved nonpublishing pilot, and reconcile complete readback.
9. Record every durable state transition; on uncertainty hold and reconcile.

### Safety invariants

- No alternate publishers; no article-page scraping; no template overwrites.
- Five unique selected stories maximum per IST date, not per run or account.
- Two branded images and no more than four account rows per selected story.
- No guessed account/status/schema/scheduling behavior.
- No public sharing change without explicit narrow authorization.
- No unattended schedule or registry writer before proven cloud execution and isolated pilot.
- No paid model call or live post without separately authorized gates.

For exact unresolved contracts, see `A3_NE_SKILL_OWNER_DECISION_AND_PENDING_ITEMS_V1.0.md` and the package references.

---

## A3 NE Dinamani Source and Content Policy V1.0

Source report: `A3_NE_DINAMANI_SOURCE_AND_CONTENT_POLICY_V1.0.md`

**Source scope:** Dinamani RSS 2.0 only; prioritize Tamil Nadu, Chennai and Madurai. National government items qualify only when directly useful to these audiences. No international news.

**Allow:** factual political information/direct public impact, government schemes and notifications, civic or public-service changes, social welfare, and useful non-sensational information. **Exclude:** murder/crime, sexual assault, conspiracy, celebrities/entertainment, general sports, unrelated business/technology.

Use `content:encoded` as the reporting body where present; do not request article pages. Preserve exact feed URL, source item URL, GUID, feed observation time, publication timestamp and source text digest internally. Normalize source publication time to UTC for comparisons and operating date to `Asia/Kolkata`. Reject future timestamps and content outside the approved 24-hour window. Duplicate detection uses canonical source URL and normalized title/event identity; substantive-update policy is not approved.

Tamil copy must be grounded in source text. Do not invent facts, figures, quotes, schemes, deadlines, or legal effect. Keep source citations internal. Public output excludes source attribution/URL unless the rights contract requires it. No source license or republication permission was found, so all public use remains blocked.

Implementation and evidence: `skills/a3-news-dinamani-to-posting/references/DINAMANI_SOURCE_AND_RIGHTS_CONTRACT.md`. The fixture is synthetic and is not evidence that any feed exists.

---

## A3 NE Template Composition and Image QA V1.0

Source report: `A3_NE_TEMPLATE_COMPOSITION_AND_IMAGE_QA_V1.0.md`

The owner prompt identifies exact MT and NAE Drive files and says 1254×1254 PNG. It also requires preserving all artwork and placing text only in measured safe zones. The live bytes, SHA-256, dimensions, safe regions, and folder permissions were not read because the browser could not reach Google (`ERR_TUNNEL_CONNECTION_FAILED`) and no Drive connector is available.

The renderer requires a verified expected hash, dimensions, safe box, and Tamil font. It uses Pillow RAQM/HarfBuzz/FriBidi. Current local environment evidence: Pillow 13.0.0, RAQM/FreeType/HarfBuzz/FriBidi available, Noto Sans Tamil at `/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf`. The local font is not bundled.

Offline tests use synthetic 600×600 and 400×400 plain-color backgrounds, not approved templates. They check Tamil glyph rendering, safe-zone placement, hash failure, and overlong-copy refusal. No sample is a production brand asset. Real template review and measured safe-area contract remain blocked on Drive read access.

---

## A3 NE Posting Engine Handoff Contract V1.0

Source report: `A3_NE_POSTING_ENGINE_HANDOFF_CONTRACT_V1.0.md`

Owner-specified target: spreadsheet `130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4`, `Sheet1` / gid `1370093261`, columns A:I: `POST_ID`, `PE_ACCOUNT_ID`, `MEDIA_LINK`, `CAPTION`, `HASHTAGS`, `MUSIC`, `STATUS`, `COMPLETED_AT`, `COMPLETION_EVIDENCE`.

The owner prompt reports prior read-only observations; live state was not independently verified here. No writes were attempted. The browser's Google Sheets request failed with `ERR_TUNNEL_CONNECTION_FAILED`; there is no Sheets connector. Status values, ID grammar, account registry, scheduling semantics, protected ranges, writer/consumer logic, and safe test mechanism are unknown. Do not guess them. Do not add columns or treat `COMPLETED_AT`/`COMPLETION_EVIDENCE` as builder fields.

The prompt's intended mapping is ACC_01/02 to MT and ACC_03/04 to NAE. This is not verified against the PE account registry. `handoff_gate.py` stages four deterministic candidate IDs for offline testing only; the `A3-` grammar is unapproved and must not be written. There is no registry writer or Google API operation in this package.

---

## A3 NE Cloud Automation and State Contract V1.0

Source report: `A3_NE_CLOUD_AUTOMATION_AND_STATE_CONTRACT_V1.0.md`

Desired daily local triggers: T1 09:00, T2 13:00, T3 18:00, T4 21:00 in `Asia/Kolkata`. All share one maximum of five unique topics per IST day. Runs require deterministic identities, a durable shared ledger, atomic lease, and reconciliation across retries/restarts.

Current Cloud environment status is running. This session exposes environment status and onboarding configuration tools but no scheduled-task creation API, Google Drive/Sheets integration, or durable shared store. No automation was created. Do not count a local timer, ChatGPT reminder, schedule string, or skill folder as cloud execution.

The production ledger must persist date+topic fingerprints, source provenance, slot/run state, assets, media URLs, deterministic PE rows/readbacks, quota, uncertain external mutations, and reconciliation state. Local files/SQLite can support offline unit tests only and are not suitable as the production source of truth for independent invocations.

Use an actually supported cloud executor that attaches this skill and secure Google access. Keep schedules disabled until cloud-runtime tests, isolated PE pilot, and explicit owner go-live authorization. See package reference for the full gate.

---

## A3 NE Skill Test Report V1.0

Source report: `A3_NE_SKILL_TEST_REPORT_V1.0.md`

Run date: 2026-12-05. Scope: offline fixtures only; no paid API, external write, Drive upload, registry append, or social post.

### Environment

- Python 3.12.14
- Pillow 13.0.0
- Pillow RAQM, FreeType, HarfBuzz, FriBidi: available
- Noto Sans Tamil: `/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf`
- Tests: Python `unittest`, 18 executed, 18 passed.

### Commands and outcomes

`python3 -m unittest discover -s skills/a3-news-dinamani-to-posting/tests -v` — PASS, 18 tests.

`python3 skills/a3-news-dinamani-to-posting/scripts/run_once.py --mode DRY_RUN --fixture skills/a3-news-dinamani-to-posting/tests/fixtures/dinamani_sample.xml --slot T1 --run-id offline-T1` — PASS, one synthetic RSS item parsed, body present, disposition `OFFLINE_FIXTURE_PARSED`, `external_side_effects: 0`. Fixture SHA-256: `9c957f787c3e29740d9aef3680e1c04861c2d18fc05936054000b9433cca7afe`.

Production-mode gate test — PASS as a block: exit code 3 and disposition `BLOCKED` because integrations and contracts are not configured.

### Coverage

- RSS 2.0, namespaced `content:encoded` and Tamil text; rejects a non-Dinamani feed host and missing article body.
- Future-dated items and explicitly excluded editorial decisions rejected.
- Same event with tracking query does not consume another topic; five-story cap remains shared across slots/retries. A lock-protected in-memory fixture ledger was raced across four workers and capped at five; this demonstrates offline logic only, not cross-session cloud durability.
- Four staged account candidates reuse the correct brand fixture URLs; incomplete/uncertain readback is held.
- Tamil RAQM rendering fits inside a synthetic safe box; mismatched source hash and overlong text are rejected.
- Fixture runner performs zero external side effects; production mode fails closed.

### Visual artifact

[Synthetic Tamil render](skills/a3-news-dinamani-to-posting/artifacts/synthetic_tamil_render.png) visually shows legible Tamil shaping and safe-box placement on a synthetic navy/gold fixture. It is not the MT or NAE template and is not publication material.

### Not verified

Real Dinamani feeds, reuse rights, exact template bytes/safe zones, Google Drive/Sheets access, PE account/status/ID/queue contract, a durable shared ledger across cloud runs, cloud skill registration, cloud scheduler, integration pilot, and any live publication. The browser's attempt to read the exact supplied registry returned `ERR_TUNNEL_CONNECTION_FAILED`; no Google connector was available.

---

## A3 NE Skill Deployment and Release Report V1.0

Source report: `A3_NE_SKILL_DEPLOYMENT_AND_RELEASE_REPORT_V1.0.md`

### Build

- Skill package: `skills/a3-news-dinamani-to-posting/` in `/workspace/MT-ENGINE`.
- Package version: V1.0; skill ID `a3-news-dinamani-to-posting`.
- Python helper scripts, synthetic RSS fixture, Tamil-renderer fixture, references, and offline tests are present.
- Recreated `/workspace/.venvs/a3-ne-skill` from the pinned lock in an isolated venv and verified Pillow 13.0.0 with RAQM; installation used normal TLS verification.
- Current checkout was empty/unborn at task start. `origin` is `https://github.com/skacademymedia/MT-ENGINE.git`; `main` had no ref and fetch failed with “couldn't find remote ref main”. The initial implementation is now committed and pushed as the first `main` commit. The final commit SHA is reported in the handoff; remote `refs/heads/main` was read back and matched the pushed local SHA.

### Runtime and release state

- Current Cloud environment is running.
- Python/Pillow/Tamil shaping capability and 18 offline tests passed; see the test report.
- The skill is a real package in the selected repository checkout, but no executor skill registry is exposed in this session, so installed/registered skill discovery was not demonstrated.
- No scheduler API, Google Drive/Sheets connector, or shared durable ledger is exposed. No task IDs exist; no schedule was created.
- Production mode is guarded to return `BLOCKED`. No uploads, business-sheet writes, paid calls, or social posts were performed.
- Live browser read of the provided registry failed with `ERR_TUNNEL_CONNECTION_FAILED`; no live template/feed readback was completed.

### Environment setup draft

Environment configuration draft saved (revision 3):

- `install_script`: tested venv installation using pinned `requirements.lock`.
- `start_skill`: existing-checkout tests and fixture dry-run instructions; explicitly prohibits laptop schedules/worktrees and preserves production gate.
- restricted egress additions: `dinamani.com`, `www.dinamani.com`, `docs.google.com`, `drive.google.com`, `www.googleapis.com`, `oauth2.googleapis.com`, `sheets.googleapis.com`.
- draft status `saved`; `requires_publish: true`.

The running environment still reports the original restricted policy. Draft save does not apply the changes. Review/save and publish in environment settings, then retry live reads. A `GOOGLE_APPLICATION_CREDENTIALS` environment variable and its referenced file are present, but the credential was not read or exercised against Google APIs; existing bindings should be reused and tested after network changes apply.

### Release disposition

`ENGINEERING_PARTIALLY_COMPLETE`. Do not mark `BUILD_COMPLETE_AWAITING_GO_LIVE` because live source/template/PE checks, cloud runtime persistence, and safe isolated integration pilot have not passed. Do not enable unattended production schedules.

Exact owner actions are listed in `A3_NE_SKILL_OWNER_DECISION_AND_PENDING_ITEMS_V1.0.md`.

---

## A3 NE Skill Owner Decisions and Pending Items V1.0

Source report: `A3_NE_SKILL_OWNER_DECISION_AND_PENDING_ITEMS_V1.0.md`

The checkout was empty/unborn and `origin` initially had no `main` ref. The new skill and reports are now committed and pushed to `skacademymedia/MT-ENGINE` `main`. The prompt's referenced loaders, environment documents, News Engine/Broker code, and Posting Engine consumer sources are still not present in the workspace.

### Minimal owner inputs needed to proceed beyond the safe offline build

1. **Source rights + feed source of truth:** provide the approved Dinamani RSS inventory and the specific license/permission or legal basis for derivative public posts, including attribution requirements. Until then, no public outputs.
2. **Posting Engine contract:** provide current consumer documentation/read-only access evidence for this workbook: accepted account IDs/mapping, exact `POST_ID` format/uniqueness scope, allowed incoming `STATUS`, queue/publish behavior, and a truly isolated/nonpublishing pilot path. Do not send test rows to the live registry.
3. **State and scheduler:** identify the already approved atomic durable ledger/lease and a cloud scheduler that invokes the persistent skill with Google connectors. If none exists, choose an approved minimal platform/resource. No new backend or always-on service has been provisioned.
4. **Canonical source material:** attach or point to the approved News Engine loaders, environment documents, Broker rules, and Posting Engine source/consumer contracts so the remaining integrations can be grounded in the actual system.

#### Copy/paste question for the News Engine engineering assistant

“Please return source paths and current authoritative read-only evidence for: (a) Dinamani RSS URLs and approved reuse/attribution rights; (b) MT_CONTENT_REGISTRY's four-account intake, POST_ID grammar, allowed STATUS, dispatch/scheduling behavior and safe isolated pilot; (c) approved durable quota/lock/journal implementation; and (d) a cloud executor/API that runs a persistent Codex skill at 09:00/13:00/18:00/21:00 Asia/Kolkata. Explicitly identify unknowns; do not infer contracts.”

No ChatGPT or engineering-assistant connector was available, so no separate conversation was initiated.

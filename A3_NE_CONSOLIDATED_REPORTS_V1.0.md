# A3 News Engine — Consolidated Reports V1.0

This file combines the complete contents of 9 V1.0 engineering reports listed below. Individual source reports remain in the repository.

## Contents

1. [A3 News Engine Codex Skill Specification V1.0](#a3-news-engine-codex-skill-specification-v10) — `A3_NE_CODEX_NEWS_SKILL_SPEC_V1.0.md`
2. [A3 NE Dinamani Source and Content Policy V1.0](#a3-ne-dinamani-source-and-content-policy-v10) — `A3_NE_DINAMANI_SOURCE_AND_CONTENT_POLICY_V1.0.md`
3. [A3 NE Template Composition and Image QA V1.0](#a3-ne-template-composition-and-image-qa-v10) — `A3_NE_TEMPLATE_COMPOSITION_AND_IMAGE_QA_V1.0.md`
4. [A3 NE Posting Engine Handoff Contract V1.0](#a3-ne-posting-engine-handoff-contract-v10) — `A3_NE_POSTING_ENGINE_HANDOFF_CONTRACT_V1.0.md`
5. [A3 NE Cloud Automation and State Contract V1.0](#a3-ne-cloud-automation-and-state-contract-v10) — `A3_NE_CLOUD_AUTOMATION_AND_STATE_CONTRACT_V1.0.md`
6. [A3 NE Skill Test Report V1.0](#a3-ne-skill-test-report-v10) — `A3_NE_SKILL_TEST_REPORT_V1.0.md`
7. [A3 NE Skill Deployment and Release Report V1.0](#a3-ne-skill-deployment-and-release-report-v10) — `A3_NE_SKILL_DEPLOYMENT_AND_RELEASE_REPORT_V1.0.md`
8. [A3 NE Skill Owner Decisions and Pending Items V1.0](#a3-ne-skill-owner-decisions-and-pending-items-v10) — `A3_NE_SKILL_OWNER_DECISION_AND_PENDING_ITEMS_V1.0.md`
9. [A3 News Engine — Blocker Closure and Implementation Report V1.0](#a3-news-engine-blocker-closure-and-implementation-report-v10) — `A3_NE_BLOCKER_CLOSURE_AND_IMPLEMENTATION_REPORT_V1.0.md`

---

## A3 News Engine Codex Skill Specification V1.0

Source report: `A3_NE_CODEX_NEWS_SKILL_SPEC_V1.0.md`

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

---

## A3 NE Dinamani Source and Content Policy V1.0

Source report: `A3_NE_DINAMANI_SOURCE_AND_CONTENT_POLICY_V1.0.md`

# A3 NE Dinamani Source and Content Policy V1.0

**Source scope:** Dinamani RSS 2.0 only; prioritize Tamil Nadu, Chennai and Madurai. National government items qualify only when directly useful to these audiences. No international news.

**Allow:** factual political information/direct public impact, government schemes and notifications, civic or public-service changes, social welfare, and useful non-sensational information. **Exclude:** murder/crime, sexual assault, conspiracy, celebrities/entertainment, general sports, unrelated business/technology.

Use `content:encoded` as the reporting body where present; do not request article pages. Preserve exact feed URL, source item URL, GUID, feed observation time, publication timestamp and source text digest internally. Normalize source publication time to UTC for comparisons and operating date to `Asia/Kolkata`. Reject future timestamps and content outside the approved 24-hour window. Duplicate detection uses canonical source URL and normalized title/event identity; substantive-update policy is not approved.

Tamil copy must be grounded in source text. Do not invent facts, figures, quotes, schemes, deadlines, or legal effect. Keep source citations internal. Public output excludes source attribution/URL unless the rights contract requires it. No source license or republication permission was found, so all public use remains blocked.

Implementation and evidence: `skills/a3-news-dinamani-to-posting/references/DINAMANI_SOURCE_AND_RIGHTS_CONTRACT.md`. The fixture is synthetic and is not evidence that any feed exists.

---

## A3 NE Template Composition and Image QA V1.0

Source report: `A3_NE_TEMPLATE_COMPOSITION_AND_IMAGE_QA_V1.0.md`

# A3 NE Template Composition and Image QA V1.0

The owner prompt identifies exact MT and NAE Drive files and says 1254×1254 PNG. It also requires preserving all artwork and placing text only in measured safe zones. The live bytes, SHA-256, dimensions, safe regions, and folder permissions were not read because the browser could not reach Google (`ERR_TUNNEL_CONNECTION_FAILED`) and no Drive connector is available.

The renderer requires a verified expected hash, dimensions, safe box, and Tamil font. It uses Pillow RAQM/HarfBuzz/FriBidi. Current local environment evidence: Pillow 13.0.0, RAQM/FreeType/HarfBuzz/FriBidi available, Noto Sans Tamil at `/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf`. The local font is not bundled.

Offline tests use synthetic 600×600 and 400×400 plain-color backgrounds, not approved templates. They check Tamil glyph rendering, safe-zone placement, hash failure, and overlong-copy refusal. No sample is a production brand asset. Real template review and measured safe-area contract remain blocked on Drive read access.

---

## A3 NE Posting Engine Handoff Contract V1.0

Source report: `A3_NE_POSTING_ENGINE_HANDOFF_CONTRACT_V1.0.md`

# A3 NE Posting Engine Handoff Contract V1.0

Owner-specified target: spreadsheet `130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4`, `Sheet1` / gid `1370093261`, columns A:I: `POST_ID`, `PE_ACCOUNT_ID`, `MEDIA_LINK`, `CAPTION`, `HASHTAGS`, `MUSIC`, `STATUS`, `COMPLETED_AT`, `COMPLETION_EVIDENCE`.

The owner prompt reports prior read-only observations; live state was not independently verified here. No writes were attempted. The browser's Google Sheets request failed with `ERR_TUNNEL_CONNECTION_FAILED`; there is no Sheets connector. Status values, ID grammar, account registry, scheduling semantics, protected ranges, writer/consumer logic, and safe test mechanism are unknown. Do not guess them. Do not add columns or treat `COMPLETED_AT`/`COMPLETION_EVIDENCE` as builder fields.

The prompt's intended mapping is ACC_01/02 to MT and ACC_03/04 to NAE. This is not verified against the PE account registry. `handoff_gate.py` stages four deterministic candidate IDs for offline testing only; the `A3-` grammar is unapproved and must not be written. There is no registry writer or Google API operation in this package.

---

## A3 NE Cloud Automation and State Contract V1.0

Source report: `A3_NE_CLOUD_AUTOMATION_AND_STATE_CONTRACT_V1.0.md`

# A3 NE Cloud Automation and State Contract V1.0

Desired daily local triggers: T1 09:00, T2 13:00, T3 18:00, T4 21:00 in `Asia/Kolkata`. All share one maximum of five unique topics per IST day. Runs require deterministic identities, a durable shared ledger, atomic lease, and reconciliation across retries/restarts.

Current Cloud environment status is running. This session exposes environment status and onboarding configuration tools but no scheduled-task creation API, Google Drive/Sheets integration, or durable shared store. No automation was created. Do not count a local timer, ChatGPT reminder, schedule string, or skill folder as cloud execution.

The production ledger must persist date+topic fingerprints, source provenance, slot/run state, assets, media URLs, deterministic PE rows/readbacks, quota, uncertain external mutations, and reconciliation state. Local files/SQLite can support offline unit tests only and are not suitable as the production source of truth for independent invocations.

Use an actually supported cloud executor that attaches this skill and secure Google access. Keep schedules disabled until cloud-runtime tests, isolated PE pilot, and explicit owner go-live authorization. See package reference for the full gate.

---

## A3 NE Skill Test Report V1.0

Source report: `A3_NE_SKILL_TEST_REPORT_V1.0.md`

# A3 NE Skill Test Report V1.0

Run date: 2026-12-06 (Asia/Calcutta). Scope: offline fixtures and mocked Google REST responses only; no paid API call, real Google request, Drive upload, registry append, or social post.

## Environment

- Python 3.12.14
- Pillow 13.0.0
- google-auth 2.63.3; Requests 2.34.2
- Pillow RAQM, FreeType, HarfBuzz, FriBidi: available
- Noto Sans Tamil: `/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf`
- Tests: Python `unittest`, 41 executed, 41 passed.
- A clean virtual environment installed the exact `requirements.lock`; `pip check` passed. The runtime variable `GOOGLE_APPLICATION_CREDENTIALS` was set and its referenced file existed, but neither the file contents nor credentials were read. Cloud environment status reported no bound secret/runtime-variable metadata, and the identity was not exercised.

## Commands and outcomes

`/workspace/.venvs/a3-ne-lock-validation/bin/python -m unittest discover -s skills/a3-news-dinamani-to-posting/tests -v` — PASS, 41 tests.

`python3 -m venv /workspace/.venvs/a3-ne-lock-validation && /workspace/.venvs/a3-ne-lock-validation/bin/python -m pip install --requirement skills/a3-news-dinamani-to-posting/requirements.lock` — PASS with normal TLS verification. The full 41-test suite then passed under that clean environment. `pip check` — PASS, no broken requirements.

`/workspace/.venvs/a3-ne-lock-validation/bin/python skills/a3-news-dinamani-to-posting/scripts/run_once.py --mode DRY_RUN --fixture skills/a3-news-dinamani-to-posting/tests/fixtures/dinamani_sample.xml --slot T1 --run-id blocker-closure-T1` — PASS, one synthetic RSS item parsed, body present, disposition `OFFLINE_FIXTURE_PARSED`, `external_side_effects: 0`. Fixture SHA-256: `9c957f787c3e29740d9aef3680e1c04861c2d18fc05936054000b9433cca7afe`.

Production-mode gate test — PASS as a block: exit code 3 and disposition `BLOCKED` because integrations and contracts are not configured. Live feed mode with the deliberately empty source manifest returns `BLOCKED` before making a request. The exact authorized Google and Dinamani destinations were not contacted: current published Cloud revision 1 has an enforced restricted policy without those destinations. The saved configuration draft remains unpublished.

## Coverage

- RSS 2.0, namespaced `content:encoded` and Tamil text; rejects a non-Dinamani feed host and missing article body.
- Live RSS adapter rejects unlisted URLs, redirects, oversized responses and unexpected content types using injected fake transports.
- Future-dated items and explicitly excluded editorial decisions rejected.
- Same event with tracking query does not consume another topic; five-story cap remains shared across slots/retries. A lock-protected in-memory fixture ledger was raced across four workers and capped at five; this demonstrates offline logic only, not cross-session cloud durability.
- Four staged account candidates reuse the correct brand fixture URLs; incomplete/uncertain readback is held.
- Copy safety validator requires Tamil text and known internal fact IDs, rejects public URLs and long verbatim source spans, and always leaves editorial/rights review required. This is not an implemented or invoked generative copy model.
- Drive adapter tests template SHA/MIME/dimension checks, deterministic upload/readback reconciliation, duplicate reuse, and uncertain mutations with fake sessions. They do not test real Drive access.
- Sheets adapter tests header readback and isolated-pilot gating, rejects the production spreadsheet ID before network access, and holds uncertain append/readback results. They do not test real Posting Engine semantics.
- Template grid-preview helper validates an injected test hash and marks safe-area measurement as unconfirmed; no live branded safe areas are claimed.
- Tamil RAQM rendering fits inside a synthetic safe box; mismatched source hash and overlong text are rejected.
- Fixture runner performs zero external side effects; production mode fails closed.

## Visual artifact

[Synthetic Tamil render](skills/a3-news-dinamani-to-posting/artifacts/synthetic_tamil_render.png) visually shows legible Tamil shaping and safe-box placement on a synthetic navy/gold fixture. It is not the MT or NAE template and is not publication material.

## Not verified

Real Dinamani feeds, reuse rights, exact template bytes/safe zones, Google Drive/Sheets API access, PE account/status/ID/queue contract, a durable shared ledger across cloud runs, cloud skill registration, cloud scheduler, integration pilot, and any live publication. Cloud status shows published revision 1, whose enforced restricted policy lacks the Google and Dinamani destinations; network calls to those services were intentionally not attempted. No live credentials were printed or exercised.

---

## A3 NE Skill Deployment and Release Report V1.0

Source report: `A3_NE_SKILL_DEPLOYMENT_AND_RELEASE_REPORT_V1.0.md`

# A3 NE Skill Deployment and Release Report V1.0

## Build

- Skill package: `skills/a3-news-dinamani-to-posting/` in `/workspace/MT-ENGINE`.
- Package version: V1.0; skill ID `a3-news-dinamani-to-posting`.
- Helpers include strict RSS fetch/parse, editorial-copy checks, Tamil RAQM rendering, Drive template/download/upload/readback, Sheets header inspection and isolated-pilot gating, plus offline fixtures/tests.
- Google dependencies are pinned in `requirements.lock`; a fresh venv installed the lock with standard TLS verification and passed the 41-test suite.
- This closure pass started from verified local/remote HEAD `2bb75e88d2a86c5664e2931f6f3d0b824759283b`. The final implementation and report commit is recorded in the task handoff after push/readback.

## Runtime and release state

- Current Cloud environment is running.
- Python/Pillow/Tamil shaping capability and 41 offline/mocked tests passed; see the test report.
- The skill is a real package in the selected repository checkout, but no executor skill registry is exposed in this session, so installed/registered skill discovery was not demonstrated.
- Authenticated Google REST adapters are implemented but uninvoked. The variable `GOOGLE_APPLICATION_CREDENTIALS` and its file are present, but credentials were not read or exercised.
- The `GOOGLE_APPLICATION_CREDENTIALS` variable was set and its target file existed; current environment status listed no bound runtime variables, secrets, or outbound identities. Credential content and access were not tested.
- No scheduler API, Google Drive/Sheets connector, authoritative PE consumer source, or shared durable ledger is exposed. No task IDs exist; no schedule was created.
- Production mode is guarded to return `BLOCKED`. No uploads, business-sheet writes, paid calls, or social posts were performed.
- No live template/feed/registry readback was completed. Current published revision 1 has enforced restricted egress with no custom allowed hosts and does not include Google or Dinamani. This executor did not test blocked destinations.

## Environment setup draft

At the start of this continuation, environment configuration draft revision 5 was saved but not published. It is based on the runtime's published revision 1:

- `install_script`: installs the full pinned `requirements.lock` using normal TLS verification.
- `start_skill`: existing-checkout tests and fixture dry-run instructions; explicitly prohibits laptop schedules/worktrees and preserves production gate.
- restricted egress additions: `dinamani.com`, `www.dinamani.com`, `docs.google.com`, `drive.google.com`, `www.googleapis.com`, `oauth2.googleapis.com`, `sheets.googleapis.com`.
- draft status `saved`; `requires_publish: true`.

The runtime's `source_config_version_id` and `latest_published_config_version_id` are both `8a4f5691036244854ef0022f9deefed72fdee4348d123790c1e22c37e337e804~cecfgver_6b1442c06ad08193893812864d05acb0`; observed spec revision is `1`, `observations_current: true`, network policy is `enforced`, and custom `allowed_hosts` is empty. The draft is revision `5`, based on that published revision, with custom egress rules listed above. No publish/promote or fresh-task API is available. The owner must review/save and Publish in environment settings, then start a fresh task from that version. Draft updates do not apply the settings to this runtime.

After the initial implementation push, draft readback revision `6` confirmed the same restricted egress and setup scripts with repository pin `72be2768773ca23296771ea529d34dba7002423e`. The closure and Tamil drafting updates are pushed as a follow-up source commit, and the saved repository pin is refreshed to that final verified commit. The final draft still requires owner publication; it does not alter this running revision.

## Release disposition

`ENGINEERING_PARTIALLY_COMPLETE`. REST adapters and offline acceptance checks advanced; `BUILD_COMPLETE_AWAITING_GO_LIVE` is not supported because live source/template/PE checks, cloud runtime persistence, approved durable state, isolated pilot, and scheduler evidence have not passed. Do not enable unattended production schedules. See `A3_NE_BLOCKER_CLOSURE_AND_IMPLEMENTATION_REPORT_V1.0.md` for the blocker matrix and next actions.

Exact owner actions are listed in `A3_NE_SKILL_OWNER_DECISION_AND_PENDING_ITEMS_V1.0.md`.

---

## A3 NE Skill Owner Decisions and Pending Items V1.0

Source report: `A3_NE_SKILL_OWNER_DECISION_AND_PENDING_ITEMS_V1.0.md`

# A3 NE Skill Owner Decisions and Pending Items V1.0

## Current disposition

The safe engineering continuation is implemented in the selected `skacademymedia/MT-ENGINE` checkout and passes the 41-test offline/mocked suite. The live release remains blocked. The exact owner-provided Google IDs, A:I headers, template dimensions, and hashes are recorded as supplied facts; this executor has not independently read those Google resources or their bytes.

The current Cloud task cannot publish its saved environment draft or start a fresh task. Its runtime is on published revision 1. The saved draft contains the Google/Dinamani egress additions and is updated to the verified continuation commit, but remains unpublished.

## Exact owner actions

1. **Publish the Cloud setup:** In the Cloud environment settings for this task, review/save the latest configuration draft, then publish it. Start a fresh task from that published version. This is required before authorized live DNS, Dinamani RSS, or Google API checks can run. The current task has no publish or task-creation action.
2. **Provide source and rights evidence:** Supply the approved exact Dinamani RSS URLs and the reuse/derivative-posting permission and attribution terms. The manifest remains empty and publication is disabled until these facts are established.
3. **Provide the actual Posting Engine contract and safe pilot target:** Connect or attach the current consumer code/docs and a verified isolated nonpublishing registry path. Required facts are the four `PE_ACCOUNT_ID`s and account mapping, accepted `POST_ID` grammar and uniqueness scope, accepted inbound `STATUS`, registry reader/duplicate behavior, dispatch trigger/schedule, and consumer-supported media URL form. The production registry must not be used for test rows.
4. **Identify the approved shared state and scheduler:** Provide an authorized atomic durable ledger/lease and a supported cloud scheduler that invokes this skill with the required providers. No local file or SQLite database will be treated as cross-run production state.
5. **Provide canonical implementation sources if they are not included in the fresh checkout:** News Engine loaders, Broker/rules, Posting Engine reader/consumer and trigger code, and environment/runtime documentation. The current checkout contains no such source files.

## Engineering decision on unresolved contracts

The safe decision is to fail closed rather than infer an ID, status, media URL, write destination, rights grant, scheduler, or ledger. A production-sheet append or public post would not be a valid substitute for the requested isolated pilot. The current environment exposes no separate ChatGPT engineering-discussion connector; this implementation used the available engineering model and verified evidence, with unknowns recorded rather than fabricated.

## Prior work and provenance

The original checkout was already initialized at `2bb75e88d2a86c5664e2931f6f3d0b824759283b`, and the matching remote `main` had been verified in the previous deployment. This continuation adds the adapter package and closure evidence. The final source revision is identified in the task handoff and Cloud draft after commit/push verification.

---

## A3 News Engine — Blocker Closure and Implementation Report V1.0

Source report: `A3_NE_BLOCKER_CLOSURE_AND_IMPLEMENTATION_REPORT_V1.0.md`

# A3 News Engine — Blocker Closure and Implementation Report V1.0

**Disposition:** `ENGINEERING_PARTIALLY_COMPLETE`
**Run date:** 2026-12-06 (Asia/Calcutta)
**Repository:** `skacademymedia/MT-ENGINE`, checkout `/workspace/MT-ENGINE`

## Closure summary

The continuation implemented guarded RSS, Google Drive, Google Sheets, template-inspection, and copy-validation interfaces and expanded the offline suite to 41 passing tests. It confirmed that this Cloud task is still running published environment revision 1 while the saved configuration draft contains the requested restricted egress changes and verified source pin. The available tools can read and save configuration drafts but cannot publish the environment or start a new task. No Google or Dinamani request was made from this runtime.

The owner-provided spreadsheet ID, tab, headers, template IDs, dimensions, and checksums are recorded in the code as supplied facts. They are not live readbacks. Actual Posting Engine source, template bytes, approved feed URLs and rights, a safe pilot registry, approved durable state, and a scheduler remain unavailable. Production mode continues to fail closed.

## Blocker closure matrix

| Workstream | Status | Evidence and implementation | Remaining action |
|---|---|---|---|
| Cloud environment publication | **Blocked by owner UI** | Current runtime status is current and running on observed revision 1, with restricted egress enforced and no custom allowed hosts. The saved draft contains Dinamani, Google Drive/Sheets, Google API and OAuth host rules and is pinned to the verified continuation commit. Runtime `source_config_version_id` and `latest_published_config_version_id` still identify revision 1; draft readback reports `requires_publish: true`. No publish/promote or fresh-task tool is available. | In Cloud environment settings, review/save the latest draft, Publish it, then start a fresh task from that version. |
| Repository source discovery | **Blocked by missing source** | Search of the selected checkout found no approved News Engine loaders, Broker rules, PE consumer/trigger code, environment documents, or registry reader. The supplied prompt provides a spreadsheet identity and header list only. | Attach/connect the canonical sources in the next task so the contracts can be read rather than inferred. |
| Dinamani RSS and rights | **Code prepared; inputs blocked** | Strict live adapter requires exact URLs in `references/dinamani_feeds.json`, accepts HTTPS on Dinamani hosts, rejects redirects and unlisted URLs, caps responses at 5 MB, requires XML, and never fetches article pages. The approved URL manifest is deliberately empty. | Provide the approved RSS URL inventory, rights basis for derivative/public use, and attribution terms. Until then the feed and publication gate remain closed. |
| Template retrieval and safe areas | **Adapter prepared; live verification blocked** | `drive_adapter.py` reads a manifest, validates PNG MIME, exact SHA-256 and 1254×1254 dimensions, and downloads the bytes. `inspect_template.py` creates a coordinate-grid preview but returns `safe_area: null`; measured protected/safe boxes are not guessed. | After publishing the Cloud config, read the actual two source files and verify their hashes/dimensions. Measure and owner-review safe areas before rendering production assets. |
| Google identity and live API access | **Not tested** | ADC-backed REST clients are implemented with read-only and mutation scopes. The environment variable `GOOGLE_APPLICATION_CREDENTIALS` was present and its target file existed, but the contents and identity were not read. Cloud status reported no bound variables, secrets, or outbound identities. No API request was attempted under the old network policy. | In the fresh published task, test read-only Drive/Sheets access with the configured identity and least required scope. Do not copy credential values into chat or files. |
| Posting Engine contract | **Blocked by missing consumer evidence** | `sheets_adapter.py` reads spreadsheet metadata and validates the reported A:I headers. A write is refused for production spreadsheet ID `130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4`; pilot writes require an isolated target, verified hold status, account IDs, POST_ID regex, media URL contract, four rows, and exact readback. No such full contract or target was found. | Supply consumer source/docs and an isolated nonpublishing registry path. Verify account IDs, POST_ID grammar and uniqueness, accepted STATUS, reader behavior, dispatch trigger, and media URL format before any pilot write. |
| Copy creation | **Drafting contract plus safety validation; no live generation** | `TAMIL_COPY_DRAFTING_PROMPT.md` tells the skill model to draft only from supplied internal fact records, retain uncertainty, avoid source phrasing, and hold when facts are weak. `copy_builder.py` validates Tamil text and internal fact references, rejects public URLs and long verbatim spans, and always returns `EDITORIAL_AND_RIGHTS_REVIEW_REQUIRED`. No source facts were available and no copy was generated in this pass. | Run the drafting step only after feed and rights gates clear; review semantic accuracy, attribution, and editorial suitability before public output. |
| Drive asset upload | **Adapter only; not invoked** | Deterministic PNG naming, approved folder IDs from the manifest, duplicate query, upload, media-byte readback, and uncertain-mutation handling are implemented and tested with fake responses. No real upload or sharing permission change occurred. | Exercise only after template/asset approval and live identity verification. Use a PE-supported media URL; `webViewLink` is intentionally not treated as a direct media URL. |
| Posting Engine row writer | **Isolated pilot gate only** | An isolated four-row append/readback adapter exists. It refuses the reported production spreadsheet ID before networking and refuses incomplete or unverified pilot contracts. No registry write occurred. | Discover the live consumer contract and isolated target, then run a controlled nonpublishing pilot and reconcile exact readback. |
| Cross-run quota and idempotency | **Blocked by missing shared service** | Offline fixture tests verify a lock-protected five-story cap across simulated concurrent slots/retries. This state is in-memory test logic, not persistent cloud state. No approved atomic ledger/lease or recovery contract is exposed. | Identify an authorized shared durable store and verify atomic claim, daily quota, crash recovery, uncertainty journal and cross-run reconciliation. Local files/SQLite are not acceptable production state. |
| Cloud scheduling | **Blocked by missing scheduler** | Tool discovery returned no scheduler, scheduled-work creator, executor skill registry, or provider connector for Google. No trigger was created; no schedule IDs exist. | Identify a supported persistent Cloud scheduler and execution target that mounts this skill, its integrations, and the approved ledger. Create T1 09:00, T2 13:00, T3 18:00, T4 21:00 `Asia/Kolkata` only after all acceptance gates pass. |
| Live pilot and publication | **Not run; disabled** | No test rows, Drive uploads, paid model calls, or social posts were made. Production mode returns `BLOCKED` with exit code 3. | Keep disabled until source rights, live adapters, actual PE contract, isolated pilot, durable-state tests, and scheduler verification pass. Owner go-live authorization remains separate. |

## Adapter interfaces implemented

- **Feed reader:** `scripts/feed_fetch_and_parse.py` — exact-manifest HTTPS fetch; host, redirect, content-type, and size checks; RSS 2.0 parsing; no article-page fetch.
- **Google authentication:** `scripts/google_api.py` — ADC-based `AuthorizedSession`; credentials and tokens are never printed.
- **Drive:** `scripts/drive_adapter.py` — template download verification, deterministic PNG upload/query/reconciliation, media-byte readback, and a hard refusal to guess the consumer media link.
- **Sheets:** `scripts/sheets_adapter.py` — metadata/header readback and isolated pilot append/readback with verified-contract requirements and a production-registry write ban.
- **Template inspection:** `scripts/inspect_template.py` — hash/dimension verification and coordinate-grid preview; no automatic safe-area guess.
- **Copy safety:** `scripts/copy_builder.py` — validation and editorial/rights hold only; it is not a generative copy service.
- **Copy drafting contract:** `references/TAMIL_COPY_DRAFTING_PROMPT.md` — constrained instructions for a skill model to create an internal candidate from fact records; generation remains conditional on source and rights approval.

## Verification evidence

- A clean virtual environment installed `requirements.lock` with TLS verification enabled; `pip check` reported no broken requirements.
- `python -m unittest discover -s skills/a3-news-dinamani-to-posting/tests -v` — **41 tests passed**. Google and Drive behavior uses fakes; these are not live API tests.
- Fixture dry run parsed one synthetic item, emitted `OFFLINE_FIXTURE_PARSED`, and reported `external_side_effects: 0`; fixture SHA-256 was `9c957f787c3e29740d9aef3680e1c04861c2d18fc05936054000b9433cca7afe`.
- Production-mode gate returned `BLOCKED` and exit code `3`. Empty unapproved feed manifest blocks before network access.
- No Google, Dinamani, or public social endpoint was contacted. No Drive or Sheets mutations occurred.

## Source, deployment, and final release gates

The continuation began from commit `2bb75e88d2a86c5664e2931f6f3d0b824759283b`, whose matching GitHub `HEAD` was read with `git ls-remote`. The updated source is committed and pushed as described in the task handoff, and the saved Cloud draft is pinned to the verified source commit. The current task itself remains on its existing published Cloud snapshot until the owner publishes a revised configuration and opens a fresh task.

No cloud schedule identifiers or isolated pilot results exist. The goal state `BUILD_COMPLETE_AWAITING_GO_LIVE` is not supported yet. The release disposition is `ENGINEERING_PARTIALLY_COMPLETE` until the live access, contract, rights, safe pilot, persistent-state, and scheduling gates in the matrix are verified.

## Decision record

For every unresolved contract, the engineering decision was to fail closed rather than infer source URLs, rights, safe zones, account IDs, POST_IDs, STATUS tokens, media-link format, ledger semantics, or scheduler support. The current task has no separate ChatGPT engineering-discussion connector; questions that require owner knowledge are listed in the pending-items report.

---

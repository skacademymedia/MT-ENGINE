# A3 News Engine — Consolidated Reports V1.3

**Current disposition:** `SKILL_BUILD_COMPLETE` for the engineering core; Google authorization, live isolated pilot, ChatGPT Work binding, PE consumer acceptance, and public go-live remain separate gates.

This archive retains the complete V1.0–V1.2 consolidated evidence as historical context, then appends the current V1.3 implementation/acceptance report and exact owner actions. V1.3 supersedes older statements where the approved execution prompt changed the boundary (private pilot handoff allowed, PE integration remains separate, no Broker dependency).

# A3 News Engine — Consolidated Reports V1.2

**Current disposition:** `ENGINEERING_PARTIALLY_COMPLETE`. This archive contains the V1.1/V1.0 historical consolidated reports and the eight V1.2 canonical evidence reports. V1.2 supersedes earlier mutable status claims.

## Contents

1. V1.1 and V1.0 historical reports
2. V1.2 owner decisions and implementation matrix
3. V1.2 Google auth and Drive access
4. V1.2 PE image handoff and pilot
5. V1.2 Broker ledger and crash recovery
6. V1.2 cloud trigger binding
7. V1.2 Dinamani factual reuse and copy QA
8. V1.2 end-to-end implementation and acceptance
9. V1.2 owner-only actions


---

# V1.1 and V1.0 Historical Reports

# A3 News Engine — Consolidated Reports V1.1

**Historical disposition: `ENGINEERING_PARTIALLY_COMPLETE`.** This file contains the seven V1.1 evidence reports and complete V1.0 consolidated archive. Its live status is superseded by the V1.2 acceptance evidence in [A3_NE_CONSOLIDATED_REPORTS_V1.2.md](A3_NE_CONSOLIDATED_REPORTS_V1.2.md) and the eight canonical V1.2 reports. V1.0 and V1.1 statements are historical snapshots where they differ from V1.2.

## V1.1 contents

1. [OWNER DECISIONS V1.1](#report-1)
2. [LIVE API READBACK REPORT](#report-2)
3. [PE CONSUMER CONTRACT VERIFICATION](#report-3)
4. [SHARED LEDGER AND RECOVERY TEST REPORT](#report-4)
5. [ISOLATED REAL PILOT REPORT](#report-5)
6. [CLOUD SCHEDULE BINDING REPORT](#report-6)
7. [END TO END IMPLEMENTATION REPORT](#report-7)

## V1.1 evidence reports

<a id="report-1"></a>

### V1.1 report: OWNER_DECISIONS_V1.1.md

#### A3 News Engine — Owner Decisions V1.1

**Decision record date:** 2026-12-07 (Asia/Kolkata)<br>
**Authority:** `A3_NE_CODEX_OWNER_DECISIONS_AND_END_TO_END_IMPLEMENTATION_V1_1.md` supplied for this task<br>
**Implementation disposition:** `ENGINEERING_PARTIALLY_COMPLETE`

## Authorized business and technical choices

- Use Dinamani RSS 2.0 only and read the `content:encoded` body. Do not fetch article pages. Prioritize Tamil Nadu, Chennai, and Madurai; accept relevant factual government, civic, public-interest, and social-welfare reporting. Apply the exclusion list in `references/BUSINESS_RULES.md`.
- Produce two square brand images per accepted story, each with only a concise grounded Tamil headline. Put detail in one original Tamil caption. Append exactly one `Source: Dinamani` suffix and produce exactly three topical hashtags.
- Preserve original MT and NAE template art. Their supplied Drive IDs, names, dimensions, checksums, and folder IDs are owner-supplied claims until live bytes and metadata can be read.
- Use exactly the owner-provided A:I sheet schema. Account IDs are `ACC_01` (MT Instagram), `ACC_02` (MT Facebook), `ACC_03` (NAE Instagram), and `ACC_04` (NAE Facebook). Allocate globally sequential IDs as `POST_001`, `POST_002`, …, with no reuse. Keep `MUSIC`, `COMPLETED_AT`, and `COMPLETION_EVIDENCE` blank. Set `STATUS=reel` only after proving that the consumer accepts static-image assets with this token.
- Limit processing to five unique stories per Asia/Kolkata date across T1–T4. Each story reserves four PE IDs, two images, and one event identity.
- The owner-specified daily slots are 09:00, 13:00, 18:00, and 21:00 Asia/Kolkata. The owner reports an already-created paused ChatGPT automation `Automation_383b60619d848191b8396604d2464b10`. No duplicate will be created; its runtime binding and state must be independently read back before any activation.

## Rights and authorization boundary

The owner authorizes source implementation, tests, authorized read-only live checks, safe nonpublishing pilots after proving isolation, and commit/push with readback. The owner does not authorize production PE rows, public posting, or schedule activation. Public use remains held until a defensible rights basis is recorded and separate go-live authorization is provided. Attribution alone is not a rights grant.

## Engineering decisions applied

- Fail closed on invalid ADC, unknown original template bytes, absent isolated Drive/PE targets, unknown image/status semantics, missing shared durable state, or unverifiable schedule binding.
- Keep the local SQLite ledger strictly test-only. Add an explicit atomic writer-lease requirement and test that separate local fixture clients cannot concurrently enter one IST date.
- Implement the orchestrator as dependency-injected, so verified provider adapters can be attached without fabricating credentials, external services, or contracts.
- Continue independent technical work and document all unverified inputs instead of treating owner-reported spreadsheet/template facts as live evidence.

<a id="report-2"></a>

### V1.1 report: LIVE_API_READBACK_REPORT.md

#### Live API Readback Report — V1.1

**Date:** 2026-12-07 (Asia/Kolkata)<br>
**Status:** Dinamani feed read-only PASS; Google identity/API read-only acceptance FAIL; no mutations.

## Cloud environment

An earlier task readback showed revision 3; the latest continuation readback replaces that state. `cloud_environment.environment_status` returned connected/running with `observations_current=true`, matching observed spec revision 5. Both `source_config_version_id` and `latest_published_config_version_id` identify the published version ending `cecfgver_6b169722e05c8193ac21ea8327569243`. Restricted network policy is `enforced`. Its custom host allowlist includes `dinamani.com`, `www.dinamani.com`, `docs.google.com`, `drive.google.com`, `www.googleapis.com`, `sheets.googleapis.com`, and `oauth2.googleapis.com`. Status lists no runtime variables, secrets, or outbound identities. The Cloud version is current, but no Google identity is bound.

## Dinamani source/index/feed

- Publisher homepage `https://www.dinamani.com/` was inspected read-only. Its official `application/rss+xml` alternate is `https://www.dinamani.com/stories.rss`.
- The feed returned HTTP 200, `application/xml; charset=utf-8`, RSS 2.0. Three observations recorded 31, 30, and 29 items as the publisher feed changed. All items in each readback had title/link/time and `content:encoded`; parser counts matched raw counts.
- Final rerun: `LIVE_READ_ONLY`, run ID `v11-final-live-read`, observed `2026-12-07T16:06:39+05:30`, manifest `2026-12-07-v1`, 1 feed, 32 parsed items, 32 items with approved body, fingerprint-set SHA-256 `f9bc68416015ac117e9b42102a22559b74dee0b8c15502c96cbb2a42883dbae7`, 0 external side effects. An immediate follow-up transfer check returned HTTP 200, the same 32 parsed items, and 225,012 response bytes.
- No article-page URL was requested and no feed text or personal credential data was emitted by the runner.

## Google and credentials

- The configured `GOOGLE_APPLICATION_CREDENTIALS` target was present but the ADC loader rejected it before an authenticated Google API request: invalid credential type (`None`). Credential contents were not read or printed.
- An unauthenticated Sheets read request to the owner-supplied spreadsheet URL reached Google over HTTPS and returned HTTP 403 `PERMISSION_DENIED`; no workbook metadata, headers, rows, or permission identity were obtained.
- Owner-provided Drive file-view URLs returned HTTP 200 HTML. The Drive download route returned HTTP 303 to `drive.usercontent.google.com`, which is not in the enforced allowlist. No redirect was followed, no allowlist expansion was made, and no template bytes were downloaded.
- No authenticated Drive/Sheets read, Drive upload, Sheets write, or sharing change was performed.

## Rights review

`https://www.dinamani.com/terms-of-use` returned HTTP 200. The reviewed terms describe publisher rights to host publisher-generated content on Dinamani sites and a copyright-protection notice. The reviewed page did not grant this user republication, syndication, or derivative-copy rights. The feed is verified as a source endpoint; public reuse rights remain `UNVERIFIED`.

## Acceptance result

P01 is **partial / not accepted**: current published Cloud revision and Dinamani HTTPS/RSS access are verified, but authenticated read-only Google access is not. The shortest next step is to bind a valid authorized ADC identity in Cloud environment settings (do not send credentials in chat), then rerun Drive and Sheets read-only checks. If using Drive's shared-file download redirect, separately review narrowly scoped access to `drive.usercontent.google.com`; authenticated API access remains preferable.

## Revision 5 continuation check

On the newly published revision 5, read-only run `spec5-live-read` at `2026-12-07T17:08:10+05:30` parsed 32 feed items, all with approved body fields; fingerprint-set SHA-256 was `1f5a61b2a701c59877e2f5bae2f278d436f28f99547dffc175e132bf1f20a897`. It performed zero external side effects. The same revision's read-only Google check returned ADC `DefaultCredentialsError`, unauthenticated Sheets HTTP 403, and Drive download HTTP 303 to `drive.usercontent.google.com`; no redirect was followed and no metadata or file bytes were read. The 56-test suite passed on this checkout after the revision restart.

<a id="report-3"></a>

### V1.1 report: PE_CONSUMER_CONTRACT_VERIFICATION.md

#### Posting Engine Consumer Contract Verification — V1.1

**Status:** Owner format captured and enforced in code; actual consumer contract not verified. No production or pilot registry write occurred.

## Owner-specified contract

- Spreadsheet: `130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4`, tab `Sheet1`, gid `1370093261`.
- Exact A:I header order: `POST_ID | PE_ACCOUNT_ID | MEDIA_LINK | CAPTION | HASHTAGS | MUSIC | STATUS | COMPLETED_AT | COMPLETION_EVIDENCE`.
- Account mapping: `ACC_01` MT Instagram; `ACC_02` MT Facebook; `ACC_03` NAE Instagram; `ACC_04` NAE Facebook.
- Sequential global IDs: `POST_001` onward, unique across all PE writers.
- Caption has one `Source: Dinamani` suffix and three hashtags. Column F blank, G `reel`, H/I blank.
- `MEDIA_LINK` must download the exact PNG from the consumer path; a Drive view URL is insufficient unless proven.

## Evidence assessment

| Contract item | Result | Evidence |
|---|---|---|
| Spreadsheet identity, tab, gid | Owner supplied | No live metadata readback; ADC invalid and unauthenticated read returned 403. |
| A:I headers and current rows | Unknown | No authenticated workbook access; no write. |
| Four account IDs and brand/platform mapping | Owner decision | No live account registry/consumer readback. |
| `POST_###` grammar | Implemented as requested | Local formatter/parser tests cover `POST_001`, `POST_999`, and `POST_1000`; no proof that every other PE writer shares its allocator. |
| `STATUS=reel` for static PNG | Unknown / hard gate | No consumer source in repository and no isolated consumer to test. Code refuses an unverified pilot contract. |
| Media URL retrieval | Unknown / hard gate | No consumer access path; no actual Drive asset upload. Code refuses to equate `webViewLink` with a direct image URL. |
| Dispatch cadence/duplicate handling | Unknown | No PE reader, trigger, dispatch source, or safe target discovered. |
| Completion and music columns | Enforced in candidate rows | Offline tests assert F/H/I are blank; no live write. |

## Repository discovery and disposition

The selected repository contains no PE reader/consumer, account registry, dispatcher, schedule trigger, schema source, or source proving global ID allocation. The production registry ID is hard-rejected by `sheets_adapter.py` before network access. The isolated pilot writer requires a separate proven nonpublishing destination and exact readback. Do not insert test data into the production sheet.

## Required evidence to clear

Provide read-only access to the PE consumer and account registry plus an isolated no-dispatch test path. Verify static-image compatibility of literal `reel`, consumer-side media download, exact headers, duplicate handling, dispatch hold, and all-writer ID allocation before any pilot append.

<a id="report-4"></a>

### V1.1 report: SHARED_LEDGER_AND_RECOVERY_TEST_REPORT.md

#### Shared Ledger and Recovery Test Report — V1.1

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

<a id="report-5"></a>

### V1.1 report: ISOLATED_REAL_PILOT_REPORT.md

#### Isolated Real Pilot Report — V1.1

**Disposition:** `BLOCKED_BEFORE_EXTERNAL_MUTATIONS`<br>
**Run ID:** `v11-pilot-final`<br>
**Public posts:** 0<br>
**Drive uploads / PE rows:** 0 / 0

## Preflight result

`NONPUBLISHING_PILOT` exited with code 5 and reported:

1. No live `PilotServices` provider is configured.
2. ADC identity is invalid; authenticated Drive/Sheets access is unavailable.
3. Original template bytes and measured safe areas are not verified.
4. No proven isolated nonpublishing Drive folder or PE test target is configured.
5. PE consumer media URL semantics and static-image handling of `STATUS=reel` are unverified.
6. No approved cross-task shared atomic ledger or global sequential allocator is connected.

The mode exited before any external side effect. No real Drive upload, registry append, paid API call, or social publish was attempted.

## What the software pilot proves

The dependency-injected orchestrator has an offline acceptance test using fake services: it validates a Tamil caption with one source acknowledgment and exactly three hashtags, renders headline-only brand assets through a fake renderer, computes their byte hashes, simulates two uploads, builds four exact rows, checks the isolated target contract, records ledger transitions and readback, and reports zero public posts. This is integration wiring evidence only. Fake URLs/assets/sheets are not live service evidence.

Actual source RSS read-only testing is separately reported in `LIVE_API_READBACK_REPORT.md`. It proves feed availability, not image rights or permission to publish.

## Next safe pilot sequence

After valid ADC and read-only metadata checks: verify exact source template hashes and safe areas; obtain a dedicated nonpublic Drive folder and isolated no-dispatch PE target; prove consumer image URL behavior and `reel` compatibility; connect the approved shared ledger and all-writer ID allocator; then run one story with exact upload and four-row byte/value readback. Keep rights and public publishing gates separate. Do not use the production registry as a test path.

<a id="report-6"></a>

### V1.1 report: CLOUD_SCHEDULE_BINDING_REPORT.md

#### Cloud Schedule Binding Report — V1.1

**Status:** Binding not verifiable; existing owner-reported task remains untouched. No schedule created, duplicated, or activated.

## Owner-reported automation

- Automation ID: `Automation_383b60619d848191b8396604d2464b10`.
- Owner reports it contains all four daily times and is paused pending acceptance.
- Required slots: 09:00, 13:00, 18:00, and 21:00 Asia/Kolkata.

## Tool and repository discovery

Available Cloud tools can read current environment status and save configuration drafts. They do not expose automation lookup, schedule state, task prompt, skill-runner binding, execution history, activation, or supported bridge APIs. The repository contains no scheduler integration. Thus the automation's existence, paused status, time zone, prompt, attached code revision, identity, ledger connection, retries/overlap rules, and permission scope remain owner-reported rather than verified.

The latest readback shows published Cloud spec revision 5, current and running with enforced restricted egress, but no Google identity, secrets, or runtime variables. It does not prove that the ChatGPT automation can execute the skill or use this environment.

## Safety decision

Do not create a duplicate and do not activate the existing automation. Before activation, read back the task, verify it launches this exact repository and skill version with approved identity and shared state, prove stable idempotency under retries/overlap, and demonstrate the isolated end-to-end pilot. Keep public posting disabled pending separate go-live authorization.

## Next step

Use a supported schedule/automation management surface to read the existing task and its runtime binding. If direct invocation of the Codex Cloud skill is unsupported, identify a supported bridge and submit that specific configuration for review; do not invent a local timer or relay mechanism.

<a id="report-7"></a>

### V1.1 report: END_TO_END_IMPLEMENTATION_REPORT.md

#### A3 News Engine — End-to-End Implementation Report V1.1

**Date:** 2026-12-07 (Asia/Kolkata)<br>
**Disposition:** `ENGINEERING_PARTIALLY_COMPLETE`<br>
**Public posts:** 0<br>
**Implementation:** existing `skacademymedia/MT-ENGINE`, `skills/a3-news-dinamani-to-posting/`

## Delivered in this pass

- Versioned and read-only verified the official Dinamani RSS endpoint at `https://www.dinamani.com/stories.rss`; recorded dynamic counts and source terms findings.
- Implemented the dependency-injected end-to-end one-story nonpublishing orchestrator with readiness gates, trusted IST-date check, atomic lease contract, story and ID reservation, headline-only two-brand rendering, deterministic Drive handoff, four PE rows, exact readback, and uncertainty journaling.
- Added a shared-ledger protocol, canonical global sequential ID formatting, a test-only SQLite quota/sequence/lease/journal fixture, and tests for four independent lease attempts, eight independent reservation clients, restart/idempotency, and uncertain recovery.
- Tightened copy and PE validation to require Tamil headline/caption, one `Source: Dinamani`, exactly three distinct hashtags, the four owner account IDs, `POST_###` IDs, literal `reel`, and blank Music/completion cells.
- Tightened Drive uploads to require explicit isolated destination evidence and exact readback. Added live-read-only, pilot-preflight, and hard production-block modes.
- Updated skill/docs with the V1.1 requirements, verified current Cloud revision, and exact integration blockers.
- Ran the full test suite: **56 tests passed**. `pip check` found no broken requirements; `compileall` and `git diff --check` passed.

## Actual read-only run

`LIVE_READ_ONLY` run ID `v11-final-live-read` read one allowlisted Dinamani feed at 16:06 IST on 2026-12-07. It parsed 32 items, each with approved RSS body, emitted fingerprint-set digest `f9bc68416015ac117e9b42102a22559b74dee0b8c15502c96cbb2a42883dbae7`, and performed zero external side effects. An immediate follow-up read returned the same 32 items in 225,012 bytes. Earlier counts of 31, 30, and 29 were recorded as normal publisher-feed turnover, not parsing loss.

## Acceptance matrix

| Gate | Result | Evidence / blocker |
|---|---|---|
| P01 Cloud and authorized read-only APIs | **Partial / fail** | Latest published revision 5 is current and enforced; Dinamani feed works. On revision 5 ADC returns `DefaultCredentialsError`; unauthenticated Sheets read returns 403. |
| P02 Source | **Partial** | Official RSS endpoint and `content:encoded` validated. Rights for public reuse remain unverified. |
| P03 Templates | **Blocked** | Original PNG bytes/hash/brand/dimensions and measured safe areas unavailable. |
| P04 Caption | **Code-tested** | Validator enforces Tamil and exact suffix/hashtags; no live article caption generated or editorially approved. |
| P05 PE consumer | **Blocked** | Exact owner row format implemented, but actual schema, `reel` image behavior, media download, and dispatch contract unknown. |
| P06 Shared ledger | **Offline only** | Fixture tests quota/leases/sequential IDs/restart. No cross-task production ledger or all-writer sequence. |
| P07 Isolated real pilot | **Blocked before mutations** | No live providers, verified test folders, or isolated PE consumer. Zero uploads/writes. |
| P08 Orchestrator | **Software wiring pass; live acceptance fail** | Injected fake-service end-to-end test passes; no live `PilotServices` provider is configured. |
| P09 Scheduler | **Blocked** | Existing automation ID is owner-reported; no schedule lookup or execution-binding API. No duplicate task created. |
| P10 Release | **Held** | No public posts. No separate go-live authorization; rights/integrations remain unresolved. |

## Exact blockers to finish live technical acceptance

1. Bind a valid authorized Google identity through Cloud settings; do not send the secret in chat. Re-run Drive and Sheets read-only checks.
2. Read actual templates and measure safe areas; verify owner-specified folders and a nonpublic test destination.
3. Provide access to the PE consumer/account registry and an isolated no-dispatch target. Prove `reel` is image-safe and test the actual media download path.
4. Connect an approved shared atomic ledger and global `POST_ID` allocator used by every PE writer, with crash/uncertain-write recovery.
5. Read back the existing paused automation and prove it binds to this Cloud skill/runtime and services.
6. Record a defensible Dinamani rights basis for any public reuse. Keep public publishing disabled until the owner separately authorizes go-live.

## Release and repository readback

Implementation commit `7c824a6b52c19af82b81182581e081c02b1054fb` (`Implement guarded A3 News Engine V1.1 pipeline`) was pushed to `origin main`. A post-push `git ls-remote origin refs/heads/main` returned the same SHA. The commit includes the orchestrator, adapter/copy changes, tests, package docs, seven V1.1 reports, and consolidated archive.

The release-evidence commit `57e1192bfc43726224039f5ef6e158635c01fadf` was also pushed and read back from `origin main`. Workspace traversal found one project checkout at `/workspace/MT-ENGINE` with an unambiguous GitHub origin; `.venvs` are dependency environments, `attachments` are task inputs, `/workspace/.git` is empty metadata rather than a checkout, and the remaining directories are support/cache areas.

Cloud onboarding draft revision 2 had been saved and read back with the repository pin `57e1192bfc43726224039f5ef6e158635c01fadf`; that draft was based on published revision 3. The later environment publication is now verified as revision 5 below.

## Latest revision 5 continuation check

After the environment restarted, status reported observed/current spec revision 5 with source and latest-published version matching `cecfgver_6b169722e05c8193ac21ea8327569243`. Restricted egress remains enforced for the expected Dinamani/Google hosts, but outbound identities, secrets, and runtime variables remain empty. Revision 5 read-only RSS run `spec5-live-read` at 17:08 IST parsed 32 items with approved body fields and zero side effects; digest `1f5a61b2a701c59877e2f5bae2f278d436f28f99547dffc175e132bf1f20a897`. Google ADC returned `DefaultCredentialsError`; unauthenticated Sheets returned 403; Drive download redirected to `drive.usercontent.google.com` (not followed). The 56 offline tests passed again. PE consumer, verified templates, shared production ledger, and schedule binding remain unavailable.

After the live check, onboarding draft revision 3 was saved for review with the repository pinned to `79364807d21a24fdbfc00b94db0d524444f6d2a0` and one additional restricted hostname, `drive.usercontent.google.com`, because the owner-provided Drive download endpoint returned HTTP 303 to that exact host. Existing egress entries and setup instructions were preserved; no secrets were added. The draft readback reports `requires_publish=true`. The running revision 5 remains unchanged and still does not permit that redirect host, so no retry or template download was attempted.

## V1.1 current task verification addendum — 2026-12-07 17:20 IST

This addendum supersedes earlier V1.1 live-read timestamps where they differ. The current Cloud environment reports connected/running, current observations, and enforced restricted egress on published spec revision 5. The source and latest-published version IDs match (`cecfgver_6b169722e05c8193ac21ea8327569243`). Draft revision 4 adds `drive.usercontent.google.com`, but the running policy excludes it; no later publication was observed.

The current checkout and `origin main` both read back as `93f7005ace45a25d3a09e3257db8991e06ed10b5` before this documentation update. A fresh Dinamani `LIVE_READ_ONLY` run at `2026-12-07T17:20:52.834921+05:30` parsed 33 items, all with approved body fields, with fingerprint-set SHA-256 `4b921af6a4a99b591c3f38e80aeac0791e8307eb22b8e140c30024788a5f79ef` and zero external side effects.

Google read-only acceptance remains blocked. The shell's `GOOGLE_APPLICATION_CREDENTIALS` target is present and readable, but both Sheets and Drive adapter initialization fail with `DefaultCredentialsError`; credential contents were not inspected. Cloud status lists no runtime variables, secrets, or outbound identities. An unauthenticated Sheets metadata GET returned HTTP 403. Both template download routes returned HTTP 303 to `drive.usercontent.google.com`; neither redirect was followed and no template metadata or bytes were obtained.

The full Python suite passed all 56 tests. `NONPUBLISHING_PILOT` exited 5 before mutations with `public_posts=0` and `external_side_effects=0`. `AUTHORIZED_PRODUCTION` exited 3 with the same zero counts. No schedule was created or activated. The existing automation's paused state and Cloud execution binding remain owner-reported and unverified because no schedule lookup/binding tool is available. Actual PE consumer behavior, an isolated PE destination, original template/safe areas, a shared production ledger/global allocator, and a defensible public reuse rights basis also remain unverified. The goal can only be released as `ENGINEERING_PARTIALLY_COMPLETE`; no public posting is authorized or performed.

## Historical V1.0 consolidated report

## A3 News Engine — Consolidated Reports V1.0

This file combines the complete contents of 9 V1.0 engineering reports listed below. Individual source reports remain in the repository.

### Contents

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

### A3 News Engine Codex Skill Specification V1.0

Source report: `A3_NE_CODEX_NEWS_SKILL_SPEC_V1.0.md`

## A3 News Engine Codex Skill Specification V1.0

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

### A3 NE Dinamani Source and Content Policy V1.0

Source report: `A3_NE_DINAMANI_SOURCE_AND_CONTENT_POLICY_V1.0.md`

## A3 NE Dinamani Source and Content Policy V1.0

**Source scope:** Dinamani RSS 2.0 only; prioritize Tamil Nadu, Chennai and Madurai. National government items qualify only when directly useful to these audiences. No international news.

**Allow:** factual political information/direct public impact, government schemes and notifications, civic or public-service changes, social welfare, and useful non-sensational information. **Exclude:** murder/crime, sexual assault, conspiracy, celebrities/entertainment, general sports, unrelated business/technology.

Use `content:encoded` as the reporting body where present; do not request article pages. Preserve exact feed URL, source item URL, GUID, feed observation time, publication timestamp and source text digest internally. Normalize source publication time to UTC for comparisons and operating date to `Asia/Kolkata`. Reject future timestamps and content outside the approved 24-hour window. Duplicate detection uses canonical source URL and normalized title/event identity; substantive-update policy is not approved.

Tamil copy must be grounded in source text. Do not invent facts, figures, quotes, schemes, deadlines, or legal effect. Keep source citations internal. Public output excludes source attribution/URL unless the rights contract requires it. No source license or republication permission was found, so all public use remains blocked.

Implementation and evidence: `skills/a3-news-dinamani-to-posting/references/DINAMANI_SOURCE_AND_RIGHTS_CONTRACT.md`. The fixture is synthetic and is not evidence that any feed exists.

---

### A3 NE Template Composition and Image QA V1.0

Source report: `A3_NE_TEMPLATE_COMPOSITION_AND_IMAGE_QA_V1.0.md`

## A3 NE Template Composition and Image QA V1.0

The owner prompt identifies exact MT and NAE Drive files and says 1254×1254 PNG. It also requires preserving all artwork and placing text only in measured safe zones. The live bytes, SHA-256, dimensions, safe regions, and folder permissions were not read because the browser could not reach Google (`ERR_TUNNEL_CONNECTION_FAILED`) and no Drive connector is available.

The renderer requires a verified expected hash, dimensions, safe box, and Tamil font. It uses Pillow RAQM/HarfBuzz/FriBidi. Current local environment evidence: Pillow 13.0.0, RAQM/FreeType/HarfBuzz/FriBidi available, Noto Sans Tamil at `/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf`. The local font is not bundled.

Offline tests use synthetic 600×600 and 400×400 plain-color backgrounds, not approved templates. They check Tamil glyph rendering, safe-zone placement, hash failure, and overlong-copy refusal. No sample is a production brand asset. Real template review and measured safe-area contract remain blocked on Drive read access.

---

### A3 NE Posting Engine Handoff Contract V1.0

Source report: `A3_NE_POSTING_ENGINE_HANDOFF_CONTRACT_V1.0.md`

## A3 NE Posting Engine Handoff Contract V1.0

Owner-specified target: spreadsheet `130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4`, `Sheet1` / gid `1370093261`, columns A:I: `POST_ID`, `PE_ACCOUNT_ID`, `MEDIA_LINK`, `CAPTION`, `HASHTAGS`, `MUSIC`, `STATUS`, `COMPLETED_AT`, `COMPLETION_EVIDENCE`.

The owner prompt reports prior read-only observations; live state was not independently verified here. No writes were attempted. The browser's Google Sheets request failed with `ERR_TUNNEL_CONNECTION_FAILED`; there is no Sheets connector. Status values, ID grammar, account registry, scheduling semantics, protected ranges, writer/consumer logic, and safe test mechanism are unknown. Do not guess them. Do not add columns or treat `COMPLETED_AT`/`COMPLETION_EVIDENCE` as builder fields.

The prompt's intended mapping is ACC_01/02 to MT and ACC_03/04 to NAE. This is not verified against the PE account registry. `handoff_gate.py` stages four deterministic candidate IDs for offline testing only; the `A3-` grammar is unapproved and must not be written. There is no registry writer or Google API operation in this package.

---

### A3 NE Cloud Automation and State Contract V1.0

Source report: `A3_NE_CLOUD_AUTOMATION_AND_STATE_CONTRACT_V1.0.md`

## A3 NE Cloud Automation and State Contract V1.0

Desired daily local triggers: T1 09:00, T2 13:00, T3 18:00, T4 21:00 in `Asia/Kolkata`. All share one maximum of five unique topics per IST day. Runs require deterministic identities, a durable shared ledger, atomic lease, and reconciliation across retries/restarts.

Current Cloud environment status is running. This session exposes environment status and onboarding configuration tools but no scheduled-task creation API, Google Drive/Sheets integration, or durable shared store. No automation was created. Do not count a local timer, ChatGPT reminder, schedule string, or skill folder as cloud execution.

The production ledger must persist date+topic fingerprints, source provenance, slot/run state, assets, media URLs, deterministic PE rows/readbacks, quota, uncertain external mutations, and reconciliation state. Local files/SQLite can support offline unit tests only and are not suitable as the production source of truth for independent invocations.

Use an actually supported cloud executor that attaches this skill and secure Google access. Keep schedules disabled until cloud-runtime tests, isolated PE pilot, and explicit owner go-live authorization. See package reference for the full gate.

---

### A3 NE Skill Test Report V1.0

Source report: `A3_NE_SKILL_TEST_REPORT_V1.0.md`

## A3 NE Skill Test Report V1.0

Run date: 2026-12-06 (Asia/Calcutta). Scope: offline fixtures and mocked Google REST responses only; no paid API call, real Google request, Drive upload, registry append, or social post.

### Environment

- Python 3.12.14
- Pillow 13.0.0
- google-auth 2.63.3; Requests 2.34.2
- Pillow RAQM, FreeType, HarfBuzz, FriBidi: available
- Noto Sans Tamil: `/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf`
- Tests: Python `unittest`, 41 executed, 41 passed.
- A clean virtual environment installed the exact `requirements.lock`; `pip check` passed. The runtime variable `GOOGLE_APPLICATION_CREDENTIALS` was set and its referenced file existed, but neither the file contents nor credentials were read. Cloud environment status reported no bound secret/runtime-variable metadata, and the identity was not exercised.

### Commands and outcomes

`/workspace/.venvs/a3-ne-lock-validation/bin/python -m unittest discover -s skills/a3-news-dinamani-to-posting/tests -v` — PASS, 41 tests.

`python3 -m venv /workspace/.venvs/a3-ne-lock-validation && /workspace/.venvs/a3-ne-lock-validation/bin/python -m pip install --requirement skills/a3-news-dinamani-to-posting/requirements.lock` — PASS with normal TLS verification. The full 41-test suite then passed under that clean environment. `pip check` — PASS, no broken requirements.

`/workspace/.venvs/a3-ne-lock-validation/bin/python skills/a3-news-dinamani-to-posting/scripts/run_once.py --mode DRY_RUN --fixture skills/a3-news-dinamani-to-posting/tests/fixtures/dinamani_sample.xml --slot T1 --run-id blocker-closure-T1` — PASS, one synthetic RSS item parsed, body present, disposition `OFFLINE_FIXTURE_PARSED`, `external_side_effects: 0`. Fixture SHA-256: `9c957f787c3e29740d9aef3680e1c04861c2d18fc05936054000b9433cca7afe`.

Production-mode gate test — PASS as a block: exit code 3 and disposition `BLOCKED` because integrations and contracts are not configured. Live feed mode with the deliberately empty source manifest returns `BLOCKED` before making a request. The exact authorized Google and Dinamani destinations were not contacted: current published Cloud revision 1 has an enforced restricted policy without those destinations. The saved configuration draft remains unpublished.

### Coverage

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

### Visual artifact

[Synthetic Tamil render](skills/a3-news-dinamani-to-posting/artifacts/synthetic_tamil_render.png) visually shows legible Tamil shaping and safe-box placement on a synthetic navy/gold fixture. It is not the MT or NAE template and is not publication material.

### Not verified

Real Dinamani feeds, reuse rights, exact template bytes/safe zones, Google Drive/Sheets API access, PE account/status/ID/queue contract, a durable shared ledger across cloud runs, cloud skill registration, cloud scheduler, integration pilot, and any live publication. Cloud status shows published revision 1, whose enforced restricted policy lacks the Google and Dinamani destinations; network calls to those services were intentionally not attempted. No live credentials were printed or exercised.

---

### A3 NE Skill Deployment and Release Report V1.0

Source report: `A3_NE_SKILL_DEPLOYMENT_AND_RELEASE_REPORT_V1.0.md`

## A3 NE Skill Deployment and Release Report V1.0

### Build

- Skill package: `skills/a3-news-dinamani-to-posting/` in `/workspace/MT-ENGINE`.
- Package version: V1.0; skill ID `a3-news-dinamani-to-posting`.
- Helpers include strict RSS fetch/parse, editorial-copy checks, Tamil RAQM rendering, Drive template/download/upload/readback, Sheets header inspection and isolated-pilot gating, plus offline fixtures/tests.
- Google dependencies are pinned in `requirements.lock`; a fresh venv installed the lock with standard TLS verification and passed the 41-test suite.
- This closure pass started from verified local/remote HEAD `2bb75e88d2a86c5664e2931f6f3d0b824759283b`. The final implementation and report commit is recorded in the task handoff after push/readback.

### Runtime and release state

- Current Cloud environment is running.
- Python/Pillow/Tamil shaping capability and 41 offline/mocked tests passed; see the test report.
- The skill is a real package in the selected repository checkout, but no executor skill registry is exposed in this session, so installed/registered skill discovery was not demonstrated.
- Authenticated Google REST adapters are implemented but uninvoked. The variable `GOOGLE_APPLICATION_CREDENTIALS` and its file are present, but credentials were not read or exercised.
- The `GOOGLE_APPLICATION_CREDENTIALS` variable was set and its target file existed; current environment status listed no bound runtime variables, secrets, or outbound identities. Credential content and access were not tested.
- No scheduler API, Google Drive/Sheets connector, authoritative PE consumer source, or shared durable ledger is exposed. No task IDs exist; no schedule was created.
- Production mode is guarded to return `BLOCKED`. No uploads, business-sheet writes, paid calls, or social posts were performed.
- No live template/feed/registry readback was completed. Current published revision 1 has enforced restricted egress with no custom allowed hosts and does not include Google or Dinamani. This executor did not test blocked destinations.

### Environment setup draft

At the start of this continuation, environment configuration draft revision 5 was saved but not published. It is based on the runtime's published revision 1:

- `install_script`: installs the full pinned `requirements.lock` using normal TLS verification.
- `start_skill`: existing-checkout tests and fixture dry-run instructions; explicitly prohibits laptop schedules/worktrees and preserves production gate.
- restricted egress additions: `dinamani.com`, `www.dinamani.com`, `docs.google.com`, `drive.google.com`, `www.googleapis.com`, `oauth2.googleapis.com`, `sheets.googleapis.com`.
- draft status `saved`; `requires_publish: true`.

The runtime's `source_config_version_id` and `latest_published_config_version_id` are both `8a4f5691036244854ef0022f9deefed72fdee4348d123790c1e22c37e337e804~cecfgver_6b1442c06ad08193893812864d05acb0`; observed spec revision is `1`, `observations_current: true`, network policy is `enforced`, and custom `allowed_hosts` is empty. The draft is revision `5`, based on that published revision, with custom egress rules listed above. No publish/promote or fresh-task API is available. The owner must review/save and Publish in environment settings, then start a fresh task from that version. Draft updates do not apply the settings to this runtime.

After the initial implementation push, draft readback revision `6` confirmed the same restricted egress and setup scripts with repository pin `72be2768773ca23296771ea529d34dba7002423e`. The closure and Tamil drafting updates are pushed as a follow-up source commit, and the saved repository pin is refreshed to that final verified commit. The final draft still requires owner publication; it does not alter this running revision.

### Release disposition

`ENGINEERING_PARTIALLY_COMPLETE`. REST adapters and offline acceptance checks advanced; `BUILD_COMPLETE_AWAITING_GO_LIVE` is not supported because live source/template/PE checks, cloud runtime persistence, approved durable state, isolated pilot, and scheduler evidence have not passed. Do not enable unattended production schedules. See `A3_NE_BLOCKER_CLOSURE_AND_IMPLEMENTATION_REPORT_V1.0.md` for the blocker matrix and next actions.

Exact owner actions are listed in `A3_NE_SKILL_OWNER_DECISION_AND_PENDING_ITEMS_V1.0.md`.

---

### A3 NE Skill Owner Decisions and Pending Items V1.0

Source report: `A3_NE_SKILL_OWNER_DECISION_AND_PENDING_ITEMS_V1.0.md`

## A3 NE Skill Owner Decisions and Pending Items V1.0

### Current disposition

The safe engineering continuation is implemented in the selected `skacademymedia/MT-ENGINE` checkout and passes the 41-test offline/mocked suite. The live release remains blocked. The exact owner-provided Google IDs, A:I headers, template dimensions, and hashes are recorded as supplied facts; this executor has not independently read those Google resources or their bytes.

The current Cloud task cannot publish its saved environment draft or start a fresh task. Its runtime is on published revision 1. The saved draft contains the Google/Dinamani egress additions and is updated to the verified continuation commit, but remains unpublished.

### Exact owner actions

1. **Publish the Cloud setup:** In the Cloud environment settings for this task, review/save the latest configuration draft, then publish it. Start a fresh task from that published version. This is required before authorized live DNS, Dinamani RSS, or Google API checks can run. The current task has no publish or task-creation action.
2. **Provide source and rights evidence:** Supply the approved exact Dinamani RSS URLs and the reuse/derivative-posting permission and attribution terms. The manifest remains empty and publication is disabled until these facts are established.
3. **Provide the actual Posting Engine contract and safe pilot target:** Connect or attach the current consumer code/docs and a verified isolated nonpublishing registry path. Required facts are the four `PE_ACCOUNT_ID`s and account mapping, accepted `POST_ID` grammar and uniqueness scope, accepted inbound `STATUS`, registry reader/duplicate behavior, dispatch trigger/schedule, and consumer-supported media URL form. The production registry must not be used for test rows.
4. **Identify the approved shared state and scheduler:** Provide an authorized atomic durable ledger/lease and a supported cloud scheduler that invokes this skill with the required providers. No local file or SQLite database will be treated as cross-run production state.
5. **Provide canonical implementation sources if they are not included in the fresh checkout:** News Engine loaders, Broker/rules, Posting Engine reader/consumer and trigger code, and environment/runtime documentation. The current checkout contains no such source files.

### Engineering decision on unresolved contracts

The safe decision is to fail closed rather than infer an ID, status, media URL, write destination, rights grant, scheduler, or ledger. A production-sheet append or public post would not be a valid substitute for the requested isolated pilot. The current environment exposes no separate ChatGPT engineering-discussion connector; this implementation used the available engineering model and verified evidence, with unknowns recorded rather than fabricated.

### Prior work and provenance

The original checkout was already initialized at `2bb75e88d2a86c5664e2931f6f3d0b824759283b`, and the matching remote `main` had been verified in the previous deployment. This continuation adds the adapter package and closure evidence. The final source revision is identified in the task handoff and Cloud draft after commit/push verification.

---

### A3 News Engine — Blocker Closure and Implementation Report V1.0

Source report: `A3_NE_BLOCKER_CLOSURE_AND_IMPLEMENTATION_REPORT_V1.0.md`

## A3 News Engine — Blocker Closure and Implementation Report V1.0

**Disposition:** `ENGINEERING_PARTIALLY_COMPLETE`
**Run date:** 2026-12-06 (Asia/Calcutta)
**Repository:** `skacademymedia/MT-ENGINE`, checkout `/workspace/MT-ENGINE`

### Closure summary

The continuation implemented guarded RSS, Google Drive, Google Sheets, template-inspection, and copy-validation interfaces and expanded the offline suite to 41 passing tests. It confirmed that this Cloud task is still running published environment revision 1 while the saved configuration draft contains the requested restricted egress changes and verified source pin. The available tools can read and save configuration drafts but cannot publish the environment or start a new task. No Google or Dinamani request was made from this runtime.

The owner-provided spreadsheet ID, tab, headers, template IDs, dimensions, and checksums are recorded in the code as supplied facts. They are not live readbacks. Actual Posting Engine source, template bytes, approved feed URLs and rights, a safe pilot registry, approved durable state, and a scheduler remain unavailable. Production mode continues to fail closed.

### Blocker closure matrix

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

### Adapter interfaces implemented

- **Feed reader:** `scripts/feed_fetch_and_parse.py` — exact-manifest HTTPS fetch; host, redirect, content-type, and size checks; RSS 2.0 parsing; no article-page fetch.
- **Google authentication:** `scripts/google_api.py` — ADC-based `AuthorizedSession`; credentials and tokens are never printed.
- **Drive:** `scripts/drive_adapter.py` — template download verification, deterministic PNG upload/query/reconciliation, media-byte readback, and a hard refusal to guess the consumer media link.
- **Sheets:** `scripts/sheets_adapter.py` — metadata/header readback and isolated pilot append/readback with verified-contract requirements and a production-registry write ban.
- **Template inspection:** `scripts/inspect_template.py` — hash/dimension verification and coordinate-grid preview; no automatic safe-area guess.
- **Copy safety:** `scripts/copy_builder.py` — validation and editorial/rights hold only; it is not a generative copy service.
- **Copy drafting contract:** `references/TAMIL_COPY_DRAFTING_PROMPT.md` — constrained instructions for a skill model to create an internal candidate from fact records; generation remains conditional on source and rights approval.

### Verification evidence

- A clean virtual environment installed `requirements.lock` with TLS verification enabled; `pip check` reported no broken requirements.
- `python -m unittest discover -s skills/a3-news-dinamani-to-posting/tests -v` — **41 tests passed**. Google and Drive behavior uses fakes; these are not live API tests.
- Fixture dry run parsed one synthetic item, emitted `OFFLINE_FIXTURE_PARSED`, and reported `external_side_effects: 0`; fixture SHA-256 was `9c957f787c3e29740d9aef3680e1c04861c2d18fc05936054000b9433cca7afe`.
- Production-mode gate returned `BLOCKED` and exit code `3`. Empty unapproved feed manifest blocks before network access.
- No Google, Dinamani, or public social endpoint was contacted. No Drive or Sheets mutations occurred.

### Source, deployment, and final release gates

The continuation began from commit `2bb75e88d2a86c5664e2931f6f3d0b824759283b`, whose matching GitHub `HEAD` was read with `git ls-remote`. The updated source is committed and pushed as described in the task handoff, and the saved Cloud draft is pinned to the verified source commit. The current task itself remains on its existing published Cloud snapshot until the owner publishes a revised configuration and opens a fresh task.

No cloud schedule identifiers or isolated pilot results exist. The goal state `BUILD_COMPLETE_AWAITING_GO_LIVE` is not supported yet. The release disposition is `ENGINEERING_PARTIALLY_COMPLETE` until the live access, contract, rights, safe pilot, persistent-state, and scheduling gates in the matrix are verified.

### Decision record

For every unresolved contract, the engineering decision was to fail closed rather than infer source URLs, rights, safe zones, account IDs, POST_IDs, STATUS tokens, media-link format, ledger semantics, or scheduler support. The current task has no separate ChatGPT engineering-discussion connector; questions that require owner knowledge are listed in the pending-items report.

---


---

# A3 News Engine V1.2 — Owner Decisions and Implementation Matrix

**Date:** 2026-12-07 (Asia/Kolkata)<br>
**Repository:** `skacademymedia/MT-ENGINE`<br>
**Verdict:** `ENGINEERING_PARTIALLY_COMPLETE`<br>
**Public posts:** 0

This records the owner-approved V1.2 requirements and what was built or verified in this pass. The source authority is the user-provided V1.2 implementation specification. Code line references refer to this commit's files.

## Decisions and implementation

| Owner decision | Implementation / evidence | Status |
|---|---|---|
| Dinamani official RSS only; use `content:encoded`; no article-page scraping | `skills/a3-news-dinamani-to-posting/scripts/feed_fetch_and_parse.py`; allowlisted endpoint in `references/dinamani_feeds.json`; runner fetches only listed feed URLs (`scripts/run_once.py`). Final clean-checkout read at 18:58 IST: 33 parsed, 32 with usable approved body, 1 rejected, 0 side effects. | Implemented; one item rejected |
| Four daily slots at 09:00, 13:00, 18:00, 21:00 IST; max five distinct stories/day | Slots are constrained to T1–T4 in `scripts/run_once.py:129`; IST operations in `scripts/orchestrator.py:25,148`; shared-ledger contract describes quota (`scripts/ledger_contract.py:30-80`). Runtime schedule and production shared quota are not connected. | Code contract only |
| One story -> two branded square images -> four PE rows | Two-brand orchestration and four-row assembly: `scripts/orchestrator.py:148-222`; exact handoff validation: `scripts/sheets_adapter.py:93-125`. Fake-service integration tests pass. | Offline wiring verified |
| Use original MT/NAE templates; headline only in images; preserve artwork and safe zones | Verified PNG hashes/dimensions and measured candidate regions are in `references/templates.json:1-40`. Renderer enforces a nonempty supporting-text rejection and measured safe/protected boxes in `scripts/compose_brand_image.py:59-99`. Actual-source template renders were visually inspected; owner safe-area review is pending. | Bytes/render verified; owner review pending |
| Detailed factual Tamil caption, exactly three hashtags, one `Source: Dinamani` | Validator in `scripts/copy_builder.py` enforces Tamil, cited internal fact IDs, one terminal source acknowledgment, three distinct hashtags, URL exclusion, and long-span copying checks. Real RSS-derived draft and internal QA are documented in `A3_NE_V1_2_DINAMANI_FACTUAL_REUSE_AND_COPY_QA_REPORT.md`. | Draft checks pass; editorial/rights review required |
| Exact A:I schema; ACC_01–ACC_04; literal `STATUS=reel`; blank MUSIC/completion columns | `scripts/sheets_adapter.py:13-15,37-48,93-125`; `scripts/orchestrator.py:220-222`. Actual PE account mapping and static-image compatibility are not verified. | Owner format implemented; consumer unverified |
| Global continuous POST_ID allocation across every writer | Canonical ID formatter/parser and production capability gates in `scripts/ledger_contract.py:12-48`; orchestrator consumes a shared-ledger protocol. No connected Broker allocator or PE registry read exists. | Contract only; production uniqueness unproven |
| Downloadable Drive media URL; no unbounded redirects or public sharing | `scripts/drive_adapter.py:21-25,100-128,210-230` limits redirect count/hosts and rejects unsafe URLs; PE validator does not equate a Drive view link with a consumer URL (`scripts/sheets_adapter.py:109-115`). | Code hardened; no consumer download test |
| Reuse A3 HTTPS Broker/Redis under a new least-privilege durable profile | Contract in `scripts/ledger_contract.py`; persistent/atomic requirements in `references/CLOUD_TRIGGER_AND_STATE_CONTRACT.md`. No Broker endpoint, auth profile, persistence proof, or network route is present. | Blocked on infrastructure evidence |
| Existing four-slot ChatGPT automation only; do not duplicate or activate | Existing ID is documented in `references/CLOUD_TRIGGER_AND_STATE_CONTRACT.md:12`; schedule lookup/binding tools are absent and browser UI inspection failed. No schedule mutation occurred. | Owner-reported only; unchanged |
| Safe nonpublishing pilot first; public posting separately authorized | `scripts/run_once.py:22,141-154` code-controls the production gate; no provider factory is installed. Pilot preflight and production gate both returned blocked with zero effects/posts. | No live pilot; release held |
| Rotate exposed OAuth secrets; keep credentials out of code/logs | No secret values were written into source or reports. Environment status has no outbound identities, secrets, or runtime variables. Authenticated ADC initialization fails with `DefaultCredentialsError`. | Owner rotation and secure binding required |

## Acceptance gates

| Gate | Result | Evidence summary |
|---|---|---|
| R1 published Cloud revision / allowlist | **PASS** | Current connected environment, observed spec revision 7, observations current, restricted policy enforced, source config equals latest published config. |
| R2 authenticated Google read-only access | **FAIL** | No bound identity; ADC initialization returns `DefaultCredentialsError`; unauthenticated Drive/Sheets metadata returns HTTP 403. |
| R3 live Dinamani feed and provenance | **PARTIAL** | 33 RSS entries parsed; 32 usable body records and 1 rejected; timestamped, fingerprinted, read-only; zero side effects. |
| R4 original template bytes, hashes, dimensions, safe areas | **PARTIAL** | Direct owner-ID downloads yielded expected PNG hashes and 1254x1254 images; Drive API/canonical library metadata unverified; candidate safe areas measured but owner approval pending. |
| R5 factual Tamil headline/caption + three hashtags | **PARTIAL** | One RSS-derived draft passed deterministic schema/provenance checks; human editorial and rights approval pending. |
| R6 branded static PNG generation and visual check | **PASS for internal render** | Both actual template byte sets were rendered and visually checked; no uploads/public release. Owner safe-area approval remains pending under R4. |
| R7 isolated Drive upload/reuse/readback | **NOT TESTED** | No authenticated Drive identity or confirmed isolated destination; uploads: 0. |
| R8 actual/staging PE media retrieval | **NOT TESTED** | Consumer and downloadable URL semantics unavailable. |
| R9 `reel` static-image behavior / account map | **NOT TESTED** | No PE source or staging consumer; owner mapping is not live-verified. |
| R10 four sequential isolated A:I rows and readback | **NOT TESTED** | Pilot provider unavailable; no Sheet rows written. |
| R11 production shared ledger/global allocator and crash recovery | **NOT TESTED** | Offline fixture tests pass; production Broker and cross-writer allocator absent. |
| R12 existing scheduled executor binding | **NOT TESTED** | Automation ID/time/state are owner-reported; no supported scheduler readback/binding interface. |
| R13 no production mutations/publications/paid calls | **PASS** | 0 public posts, 0 Drive uploads, 0 PE rows, 0 external mutation side effects; production gate blocked. |
| R14 fresh checkout, pushed commit and remote readback | **PASS** | `525aa4352a9f666b6d096e0019f9eb66c170ac8e` pushed and returned by `git ls-remote`; depth-1 clean clone matched that SHA, passed 63 tests, `pip check`, `compileall`, and `git diff --check`. |
| R15 credential rotation, least privilege, TLS/private Broker | **FAIL / PENDING OWNER** | No identity/vault binding, rotation proof, Broker TLS route, or protected operation profile. |

## Implementation map

- Orchestration and recovery: `skills/a3-news-dinamani-to-posting/scripts/orchestrator.py:29-275`.
- Run modes, structured output, local audit and write gate: `skills/a3-news-dinamani-to-posting/scripts/run_once.py:22-234`.
- Template measurement: `skills/a3-news-dinamani-to-posting/references/templates.json`.
- Copy validation: `skills/a3-news-dinamani-to-posting/scripts/copy_builder.py`.
- Drive redirect and upload checks: `skills/a3-news-dinamani-to-posting/scripts/drive_adapter.py`.
- Row contract and exact readback: `skills/a3-news-dinamani-to-posting/scripts/sheets_adapter.py`.
- Broker/ledger contract: `skills/a3-news-dinamani-to-posting/scripts/ledger_contract.py`.


---

# A3 News Engine V1.2 — Google Auth and Drive Access Report

**Date:** 2026-12-07 (Asia/Kolkata)<br>
**Status:** `AUTHENTICATED_GOOGLE_ACCESS_BLOCKED`<br>
**Credential values:** not inspected, printed, copied, or committed.

## Cloud identity and egress

The current Cloud status readback is connected/running with current observations on **spec revision 7**. The source configuration version matches the latest published version, ending `cecfgver_6b16a3fa6c288193af4394171febf626`. Restricted egress is enforced. Custom allowed hosts include Dinamani, Google Drive/API, Sheets API, OAuth, and `drive.usercontent.google.com`; that final host is present because observed Drive media downloads redirected there. No outbound identities, runtime variables, or secret bindings are configured.

This verifies the current environment configuration and egress policy. It does not establish Google identity or API permissions.

## Read-only API checks

- Google ADC initialization failed with `DefaultCredentialsError`; only the exception class was retained. An earlier sanitized metadata probe found an unrecognized top-level credential type. No secret value or credential path is included here.
- Unauthenticated Drive metadata for both supplied image IDs returned HTTP 403.
- Unauthenticated Sheets metadata for the template workbook and PE workbook returned HTTP 403.
- No authenticated metadata, spreadsheet values, template library membership, file ACL, upload, sharing change, or Sheet write was performed.
- Two owner-specific OAuth client secrets were previously present in conversation and are treated as exposed per the V1.2 instruction. They are not repeated here. Cloud status has no secret binding and no rotation evidence.

## Original template byte checks

The owner-supplied Drive IDs were downloaded through bounded HTTPS redirect handling. The downloaded PNG hashes/dimensions match the owner-provided manifest, but these direct bytes do **not** substitute for authenticated Drive metadata or the canonical `TEMPLATE_LIBRARY` identity check.

| Brand | Expected file ID (manifest) | SHA-256 | Dimensions | Bytes |
|---|---|---|---:|---:|
| Maduravoyal Talk | `1kiRFDK40PgAa8IaltSQfltL-Ve0LY3Ag` | `897c7c67d6b0e24c81ce14cae8dab7bb919d9adc1e02ff96de10041cf6372477` | 1254×1254 | 1,619,409 |
| New Area Express | `1X9P_sh6JwnvYtSAlOiiB6xKxR2aBGfCh` | `1b027159bf13c4615d0b3018240074433335dad20b645e2078e6e9f6c2adfb9a` | 1254×1254 | 1,369,826 |

No source template was overwritten. Actual-byte Tamil headline renders were generated into private `/tmp` review files. Both were visually inspected: Tamil shaping is readable and centered in the blank panel; logos, borders, and footer artwork remain visible; no clipping/overlap was observed. Candidate safe boxes are recorded in `skills/a3-news-dinamani-to-posting/references/templates.json`; owner approval is still pending.

## Exact owner actions

1. In Google Cloud Console, select the project containing the two job-specific OAuth clients. Open **APIs & Services → Credentials**, open each affected OAuth client, rotate/reset its client secret, and retire the old value after the approved runtime has moved to the replacement. Do not paste either value into chat or the repository.
2. In Codex Cloud environment settings, bind the replacement credentials through the secure secret facility or select a supported Cloud identity. Use renewable ADC-compatible authorization; a client secret alone is not ADC. Grant the identity only `drive.readonly` and `spreadsheets.readonly` for initial metadata checks.
3. Grant that principal access to the exact source files and template workbook. Have Codex verify authenticated metadata and `TEMPLATE_LIBRARY` membership before any write scope is considered.
4. After the read-only verification, create/identify a dedicated nonpublic Drive test folder and isolated spreadsheet, then bind write scopes only for the approved pilot. Keep media private unless the actual PE consumer’s authorized download path is verified.

No production write should occur before these steps and the remaining PE/Broker gates clear.


---

# A3 News Engine V1.2 — PE Image Handoff and Pilot Report

**Status:** `PILOT_BLOCKED_BEFORE_MUTATION`<br>
**Public posts:** 0<br>
**Drive uploads / PE rows:** 0 / 0

## Implemented row and image contract

The skill validates the owner-specified nine columns in exact order: `POST_ID, PE_ACCOUNT_ID, MEDIA_LINK, CAPTION, HASHTAGS, MUSIC, STATUS, COMPLETED_AT, COMPLETION_EVIDENCE`. Candidate rows use the four owner-provided IDs in order (`ACC_01` through `ACC_04`), literal `STATUS=reel`, exactly three distinct hashtags, one terminal `Source: Dinamani`, and blank `MUSIC`, `COMPLETED_AT`, and `COMPLETION_EVIDENCE` fields. IDs are formatted `POST_001` onward; production uniqueness is delegated to the required shared allocator. These checks are implemented in `scripts/sheets_adapter.py` and `scripts/handoff_gate.py`.

The owner-provided mapping is represented in code but has not been verified against the actual Posting Engine registry/consumer. No Posting Engine source, account registry, dispatch reader, static-image `reel` behavior, or safe staging target is available in this repository or current tools. The actual PE spreadsheet remains hard-blocked as a pilot target.

## Actual template renders

Both owner-ID template byte sets were rendered locally with a real RSS-derived Tamil headline. Outputs are 1254×1254 PNGs and are stored only under `/tmp/a3-v12-real-story/` in this environment; they are not repository assets and were not uploaded.

| Brand | Output SHA-256 | Bytes | Dimensions |
|---|---|---:|---:|
| Maduravoyal Talk | `ea231c997f604f28ab129c758d240710aee77fe1b1c5e2a11949b515bcc5452d` | 1,328,837 | 1254×1254 |
| New Area Express | `26dede175678f8600cbb6ff47a6017f4cfaa98dacd26926e366c775723f4ca73` | 1,076,005 | 1254×1254 |

Visual review found intact brand marks/borders/footer, readable headline text, and no visible clipping or overlap. The renderer accepts headline-only text and rejects a nonempty supporting-text argument. The candidate safe boxes have not received owner approval.

## Pilot attempt

`NONPUBLISHING_PILOT` run `a3-v12-final-clean-pilot-blocked` on the clean pushed revision exited 5 before provider construction completed because no verified `PilotServices` provider factory is installed. The redacted run manifest reports `BLOCKED`, `public_posts=0`, and `external_side_effects=0`. No Drive API upload or PE write was attempted. This is a blocked pilot preflight, not an end-to-end live pilot. The separate production-gate run exited 3 with the code-controlled gate closed and also reported zero effects/posts.

The code path also fail-closes when the test target is not proven isolated/nonpublishing, `reel` static-image compatibility is not verified, account mapping or consumer media URL is missing, or the global allocator/shared ledger is not production-capable. Production mode is separately disabled by a code-controlled gate.

## Required evidence to run the pilot

1. Read-only PE consumer/account contract proving exact account IDs, A:I headers, static-image compatibility for literal `reel`, and a consumer-fetchable HTTPS media URL.
2. A dedicated no-dispatch test sheet and isolated nonpublic Drive folder, with access evidence and no route to production dispatch.
3. Valid secure Google identity and narrow pilot write scopes.
4. Approved shared atomic Broker ledger and a single ID allocator shared by every PE writer.
5. Exact append/readback for one story: two uploaded image bytes verified, four unique sequential IDs, exact A:I rows, blank F/H/I, and no dispatch/publication.

Until those prerequisites are verified, no rows are written.


---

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


---

# A3 News Engine V1.2 — Cloud Trigger Binding Report

**Status:** `EXISTING_AUTOMATION_BINDING_UNVERIFIED`<br>
**Schedule mutations:** none

## Owner-reported automation

- ID: `Automation_383b60619d848191b8396604d2464b10`
- Title: `A3 News Engine Four Daily Slots`
- Owner-reported state: paused
- Owner-reported schedule: 09:00, 13:00, 18:00, and 21:00 `Asia/Kolkata`

No duplicate automation was created, and the existing task was not edited, activated, or deleted.

## Verification performed

Available task tools expose current Cloud environment status and configuration, but no automation lookup, task-definition readback, run history, execution binding, or activation API. The ChatGPT schedule UI could not be reached from the Cloud browser (`ERR_TUNNEL_CONNECTION_FAILED`); a follow-up inspection was denied by the browser URL security policy. No alternative browser or unsupported endpoint was used.

The current Cloud environment is revision 7 and connected, but this alone does not prove that the scheduled automation invokes this repository/skill or inherits its identity, Broker route, and code version. The automation ID, state, prompt, times, retry behavior, and execution binding therefore remain owner-reported, not independently verified.

## Required owner action

Use a supported ChatGPT schedule management surface to open the existing automation by ID and export or expose its task definition, schedule/time zone, pause state, and execution-target/binding details. Keep it paused. If it cannot invoke this Codex Cloud skill, provide the supported bridge or approve a specific trigger integration as a separate decision; do not silently replace the platform or make a duplicate. Before activation, run the exact existing schedule path once in nonpublishing mode and record the bound code revision, identity, shared ledger, and run manifest.

No next-run time is asserted because no scheduler readback was available.


---

# A3 News Engine V1.2 — Dinamani Factual Reuse and Copy QA Report

**Disposition:** `INTERNAL_EDITORIAL_DRAFT_ONLY`<br>
**Public reuse rights:** `UNVERIFIED`<br>
**Article-page requests:** 0

## Source and collection

The skill uses the official Dinamani RSS 2.0 feed `https://www.dinamani.com/stories.rss` and parses `content:encoded`; it does not fetch article pages. The final clean-checkout read at 18:58 IST on 2026-12-07 parsed 33 entries. Thirty-two had a usable body after the parser removed markup/script/style content; one entry was rejected for missing usable approved body. The fingerprint-set digest is `67f7e7df4d28b0b42b5ec78344c5374bce5b742828180aa8ad0c448bcd14d658`. Run ID `a3-v12-final-clean-check`; the run had zero external side effects. Counts are dynamic because the publisher feed updates.

## Example internal draft

The candidate uses a recent Tamil Nadu education order described in a Dinamani RSS item published at `2026-12-07T18:12:03+05:30`. The internal fact record covered: the Plus 1 arrear exam ending from March 2027; treatment of specified 2018–2026 Plus 1 cases that passed Plus 2; and a separate 2018–2025 rule for remaining Plus 2 subjects. No article page was requested. Internal provenance retained the source URL (`https://www.dinamani.com/tamilnadu/2026/Dec/07/plus-1-arrear-exam-system-abolished-tamil-nadu-government-issues-go`), GUID digest `06ed9ef6c8d864bd188a07a1d420e8c1b311e05e37c2f08a3fa51e6b6f7f4f8b`, body digest `eb18f0ee24f411cdf5452b7a98a68f6ca7bb5246d65c768d9f7c0956314c1d54`, and publication timestamp. Raw feed article text is not included in this report.

**Headline:** `பிளஸ் 1 நிலுவைத் தேர்வு மார்ச் 2027 முதல் நிறுத்தம்`

**Caption candidate:**

> தமிழ்நாடு அரசின் அரசாணைப்படி, பிளஸ் 1-இல் தேர்ச்சி பெறாதவர்களுக்கான நிலுவைத் தேர்வு முறை மார்ச் 2027 முதல் ரத்து செய்யப்படுகிறது. 2018–2026 காலத்தில் பிளஸ் 1 பொதுத் தேர்வில் தோல்வியடைந்தோ வருகை தராமலோ இருந்தாலும் பிளஸ் 2 பொதுத் தேர்வில் தேர்ச்சி பெற்றவர்கள், மேல்நிலைப் பொதுத் தேர்வில் தேர்ச்சி பெற்றவர்களாகக் கருதப்படுவர்; அவர்கள் உயர்கல்விச் சேர்க்கைக்குத் தகுதி பெறுவார்கள். 2018–2025 காலத்தில் பிளஸ் 1-இல் தேர்ச்சி பெறாமலோ வருகை தராமலோ இருந்து, பிளஸ் 2-இலும் தேர்ச்சி பெறாத அல்லது வராதவர்கள், இனி தேர்ச்சி பெறாத அல்லது எழுதாத பிளஸ் 2 பாடங்களில் மட்டும் தேர்வெழுதி, தேர்ச்சி பெற்றால் தனித்தேர்வர் விதிகளின்படி மேல்நிலைத் தேர்வில் தேர்ச்சி பெற்றவர்களாக அறிவிக்கப்படுவர். Source: Dinamani

**HASHTAGS:** `#தமிழ்நாடு #பள்ளிக்கல்வி #பிளஸ்1`

The candidate is in original wording, has one source acknowledgment, three distinct tags, and cites internal RSS-derived fact IDs. Deterministic checks reject absent Tamil, malformed citations/tags, URLs, unknown fact IDs, and long exact source spans. This validates format and provenance linkage; it is not an independent editor's certification of translation, legal effect, or public reuse rights. Keep it internal until editorial review.

## Rights boundary

The official Terms of Use page returned HTTP 200. The reviewed terms state publisher content is protected; they do not grant an identified syndication or republication license for this use. The owner's direction to generate new factual reporting and include attribution is followed, but attribution does not grant rights. No source photograph or article prose is reused. Public release remains held until a defensible rights basis and separate go-live authorization are documented.


---

# A3 News Engine V1.2 — End-to-End Implementation and Acceptance Report

**Date:** 2026-12-07 (Asia/Kolkata)<br>
**Verdict:** `ENGINEERING_PARTIALLY_COMPLETE`<br>
**Production/public posts:** 0<br>
**Duplicate schedules / activation:** 0 / 0

## Delivered

- Extended the existing one-story orchestration with per-brand Drive pre-dispatch/readback journaling, partial upload evidence, media URL validation, exact PE readback comparison, and fail-closed uncertainty states.
- Hardened Drive redirects to a bounded set of Google HTTPS hosts and rejected redirected write outcomes as uncertain.
- Added measured safe/protected candidate boxes to the template manifest, required headline-only image copy, and rendered a real internal story headline onto both original template byte sets.
- Reworked the command runner to require a verified injected provider factory for pilot mode, hard-disable production writes in code, reject fixture-based production activation, and emit redacted atomic JSON/human-readable run audits with repository state.
- Added tests for exact readback mismatch, partial image staging, redirect/host constraints, renderer input constraints, provider gating, and audit file handling.
- Preserved earlier V1.1 reports and added V1.2 implementation, integration, acceptance, and owner-action reports.

## Execution method

- **Harness:** ran the existing suite plus the added end-to-end and safety-gate tests as acceptance gates.
- **Bees:** independent read-only investigations covered Google/template access, PE consumer requirements, Broker state, schedule binding, and RSS/copy rights.
- **Butterfly:** cross-checked claimed environment, feed, template, API, and consumer boundaries against independent readbacks and the implementation contracts.
- **ButterBee:** one root writer integrated shared code and documentation; no concurrent infrastructure or production mutations were made.

## Verification

- Test suite in temporary `/tmp` virtual environment: **63 passed**.
- `pip check`: no broken requirements.
- `compileall`: passed for `scripts` and `tests`.
- `git diff --check`: passed before final reports; rerun after report creation.
- Cloud status: current revision 7; source version matches latest published version; restricted egress enforced.
- Final clean-checkout Dinamani read-only run (`a3-v12-final-clean-check`, 18:58 IST): 33 parsed, 32 approved-body entries, 1 rejected item, 0 side effects; fingerprint-set digest `67f7e7df4d28b0b42b5ec78344c5374bce5b742828180aa8ad0c448bcd14d658`.
- Actual source template bytes: 2 manifest SHA-256 matches, each 1254×1254; local Tamil headline renders visually checked for both brands.
- ADC/API: `DefaultCredentialsError`; unauthenticated Drive/Sheets metadata checks each returned HTTP 403.
- Nonpublishing pilot: blocked before provider construction; 0 uploads, 0 PE rows, 0 public posts.
- Authorized production mode: blocked by code-controlled gate; 0 external effects and 0 public posts.
- Nonpublishing pilot preflight (`a3-v12-final-clean-pilot-blocked`): exit 5 because no verified provider factory is installed; zero external effects/posts.

## Acceptance matrix

| Gate | Result | Evidence / blocker |
|---|---|---|
| R1 | **PASS** | Current effective Cloud spec revision 7, observations current, restricted allowlist enforced. |
| R2 | **FAIL** | No Google identity bound; ADC failure; Drive/Sheets metadata HTTP 403. |
| R3 | **PARTIAL** | Final clean-checkout live official RSS parsed; 32/33 have usable body; one item rejected. |
| R4 | **PARTIAL** | PNG bytes/hashes/dimensions verified against supplied manifest; API metadata/library membership and owner safe-area approval not verified. |
| R5 | **PARTIAL** | Candidate Tamil copy and exactly three tags passed deterministic source/fact format checks; editor/rights clearance pending. |
| R6 | **PASS — internal only** | Both branded original templates rendered with candidate; visual check passed; not approved for public release. |
| R7 | **NOT TESTED** | No authenticated isolated Drive upload/readback. |
| R8 | **NOT TESTED** | No actual/staging PE media fetch. |
| R9 | **NOT TESTED** | Static-image `reel` behavior and account IDs are not verified against consumer. |
| R10 | **NOT TESTED** | No isolated four-row sheet append/readback. |
| R11 | **NOT TESTED** | Offline SQLite fixture only; no shared Broker, durability, or all-writer ID proof. |
| R12 | **NOT TESTED** | Existing task and execution binding cannot be read by available tools. |
| R13 | **PASS** | No production rows, public posts, uploads, schedule changes, or paid provider calls. |
| R14 | **PASS** | Commit `525aa4352a9f666b6d096e0019f9eb66c170ac8e` was pushed and read back from `origin/main`; a clean depth-1 clone at that SHA passed 63 tests, `pip check`, `compileall`, and `git diff --check`. The final live-read manifest reported `working_tree_clean=true`. |
| R15 | **FAIL / OWNER ACTION** | Credential rotation/binding, least-privilege proof, TLS Broker route, and private access are absent. |

## Remaining blockers

Google credential rotation and secure identity binding; authenticated read-only Google API/TEMPLATE_LIBRARY verification; owner safe-area review; isolated Drive and no-dispatch PE resources; actual PE account/status/media/ID contract; approved shared Broker adapter, durability and private route; schedule readback/binding; and defensible rights/public go-live authorization. Exact owner steps are in `A3_NE_V1_2_OWNER_ONLY_ACTIONS.md`.

Do not represent unit fakes or a local render as a live integration. Keep the production write gate off and the existing schedule paused until the blocking evidence and separate owner release are in place.


---

# A3 News Engine V1.2 — Owner-Only Actions

This list contains external actions that require an owner or system operator. No action below authorizes public posting or schedule activation.

## Google credential rotation and secure identity

1. In Google Cloud Console, select the project that owns the two job OAuth clients. Go to **APIs & Services → Credentials**. Open each affected OAuth client, rotate/reset its client secret, and retire the exposed value after migration.
2. In Codex Cloud environment settings, bind the replacement through the secure Secrets facility or configure an approved renewable Cloud identity. Do not paste secrets, refresh tokens, or private keys into chat, reports, environment variables in repository files, or commits.
3. Start with read-only access: Drive metadata/media and Sheets metadata/values. Grant only the intended identity access to the named files/folders/workbooks. An OAuth client secret alone is not an authenticated ADC principal.
4. Ask Codex to read back Drive file metadata and `TEMPLATE_LIBRARY` membership, then verify the PE workbook metadata before enabling any write scope.

## Template approval and staging resources

1. Review the measured safe/protected coordinates in `skills/a3-news-dinamani-to-posting/references/templates.json` against the original MT and NAE templates; approve or provide corrected bounds. Current candidate boxes are MT safe `[100,445,1154,1015)`, protected `[0,0,1254,400)` and `[0,1050,1254,1254)`; NAE safe `[100,465,1154,1015)`, protected `[0,0,1254,440)` and `[0,1040,1254,1254)` (half-open pixel bounds).
2. Identify a dedicated nonpublic Drive test folder and an isolated Sheet with dispatch disabled. Confirm no production consumer can poll the test sheet.
3. Provide the actual PE consumer contract or repository access and prove `STATUS=reel` accepts a static PNG, the exact four account IDs map to the stated brand/platform pairs, and the consumer can download the selected private media URL.

## Broker and global ID service

Provide the Broker operator API, authentication/ACL, durability/HA/restore/failover evidence, owner-approved HTTPS endpoint, private TLS route, and a least-privileged News Skill profile. Confirm every writer of the target registry uses the same atomic POST_ID allocator. Do not expose Redis publicly or open a private port as a shortcut.

## Existing schedule

Use the supported schedule-management UI to read the existing automation `Automation_383b60619d848191b8396604d2464b10`. Confirm its state, four IST trigger times, exact prompt, code/runtime binding, identity, and run history. Keep it paused and do not create a duplicate. If it cannot call this skill, decide whether to approve a documented bridge as a separate change.

## Rights and eventual release

Obtain a documented rights basis for public reuse of the proposed fact-based reporting and image treatment, or direct the team to continue holding content. After all technical acceptance gates pass, issue a separate explicit go-live authorization. Neither the V1.2 implementation authorization nor attribution alone authorizes public publishing.


---

# A3 News Engine V1.3 — Implementation and Acceptance

**Result:** Engineering path implemented; real Google pilot and ChatGPT scheduled execution remain blocked on owner-only secure bindings and an unavailable supported Work-to-code execution interface. No production rows or public posts were created.

## Starting point and changes

- Continued from the verified V1.2 source commit `65041cc1fc6daada3bfa4005ea9ccaf6700febcb`; the inspected remote `main` matched before edits.
- Added an explicit Google authorized-user credential loader with token refresh support. It rejects client-ID/client-secret-only JSON and does not fall back to the unrecognized ADC file.
- Added a live provider factory that requires distinct CODEX SHEETS and CODEX DRIVE credentials, checks the template library and production registry read-only, verifies private pilot folder/file ACLs, validates template bytes, and fails closed without a trusted fact-grounded copy provider.
- Added a V1.3 News Skill orchestrator for official Dinamani RSS only, a durable five-story-per-IST-day reservation contract, idempotent provider journaling, two headline-only branded images, two private Drive uploads, and four provisional A:I test rows with exact readback.
- Added a Google Apps Script ledger using `LockService.getScriptLock()`, one daily writer lease with fencing tokens, atomic story claims, a five-story cap, and durable run/source/provider state. Redis and Broker are not dependencies.
- Added an isolated-only Sheet writer with deterministic date-scoped provisional IDs (`POST_9YYYYMMDD01` plus four sequential account IDs per story), literal `STATUS=reel`, exactly three distinct hashtags, and blank `MUSIC`, `COMPLETED_AT`, and `COMPLETION_EVIDENCE`. Its candidate Drive URL and static-PNG `reel` behavior remain explicitly unverified by the Posting Engine.
- Marked the two measured template safe areas approved for internal pilot use only, as authorized in V1.3. Public reuse and go-live remain separate.
- Added exact setup, deployment, recovery, and owner-action guidance. Production writes remain disabled in code.

## Verified evidence

| Gate | Status | Evidence |
|---|---|---|
| V1.2 baseline | Passed | Starting commit inspected; the inherited 63-test suite passed before edits. |
| V1.3 code tests | Passed | Pinned `/workspace/.venvs/a3-ne-skill` ran `python -m unittest discover -s skills/a3-news-dinamani-to-posting/tests`: **75 passed**. |
| Python syntax / Apps Script source | Passed | `py_compile` passed for all Python scripts; `node --check` accepted `apps_script/Code.gs`; Apps Script manifest parsed as JSON. A Node mock simulation of the exact Apps Script source passed ping, overlap lease, five-story cap, duplicate idempotency, state readback, and stale-fence rejection. The mock does not establish live Sheets persistence or cross-instance behavior. |
| Cloud development setup | Passed | Locked requirements were already present in the pinned venv; Tamil font resolved to `/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf`; fixture smoke run parsed one item with zero side effects. |
| Live source | Read-only passed with rejected item | 2026-12-07 22:00 IST: one official feed, 34 items parsed, 33 with approved `content:encoded` bodies, one body rejected, zero external side effects. Fingerprint-set SHA-256: `2d777986c339708f39ad0a19a0c00e67f869191a0f4cabcc3804473d99353162`. No article pages were fetched. |
| OAuth endpoint reachability | Network reached endpoint | Unauthenticated `GET https://oauth2.googleapis.com/token` returned HTTP 404. This proves endpoint reachability only, not OAuth or Google API authorization. |
| Real Google identity | Blocked | Factory-backed pilot returned `GoogleCredentialBindingError`; required Sheets/Drive authorized-user bindings are absent. Zero external mutations. |
| Apps Script durable ledger | Code implemented, live deployment pending | Local contract tests pass. No owner ledger sheet, script property, deployed API executable, or authenticated execution has been supplied/read back. |
| Real image render and Drive upload | Blocked | Live OAuth and private test-folder bindings are absent. No V1.3 Drive file or live template render is claimed. |
| Isolated four-account Sheet handoff | Code implemented, live write pending | Contract tests verify four exact A:I rows, candidate URL shape, `STATUS=reel`, blank completion columns, and production-target refusal. No live test sheet write occurred. |
| ChatGPT Work scheduled execution | Blocked | No supported scheduled-task lookup, skill binding, execution-history, or activation tools are exposed. Browser access to Google sign-in returned `ERR_TUNNEL_CONNECTION_FAILED`. The existing task ID and paused state remain owner-reported; it was not changed and no duplicate was created. |
| Posting Engine | Pending downstream | Its reader/dispatch consumer, static-PNG `reel` behavior, candidate Drive URL access, and shared global ID allocator remain unverified. |
| Public go-live | Not authorized | No public social posts or production registry writes occurred. Separate owner authorization is still required. |

## Acceptance status

- `SKILL_BUILD_COMPLETE` — engineering components and local verification are present.
- `GOOGLE_AUTH_BLOCKED` — rotate the exposed client secrets, complete owner consent, and bind refreshable authorized-user JSON through the secure Cloud settings.
- `NONPUBLISHING_PILOT_BLOCKED` — the OAuth identity, private Drive test folders, disconnected pilot Sheet, private Apps Script ledger, and a supported fact-checking copy provider are not yet bound. The live run stopped before any mutation.
- `CHATGPT_SCHEDULE_BINDING_BLOCKED` — preserve the existing owner-reported four-slot task paused until the account UI proves it can execute this skill in a persistent Cloud environment.
- `PE_CONSUMER_PENDING` — even after a News Skill pilot passes, production ingestion still requires PE-specific acceptance.
- `PUBLIC_GO_LIVE_NOT_AUTHORIZED` — production remains disabled.

## Remote and environment state

The code was authored in the existing `/workspace/MT-ENGINE` checkout. A remote push/readback is recorded in the final session completion message. The current published Cloud configuration was observed at revision 9 with restricted egress, but it lacks Google login and Apps Script hosts plus runtime credentials. A separate configuration draft adds only the required Google and ChatGPT hosts and named secret/runtime requirements; saving it does not publish or apply it. The user must review, save, and publish the draft before the owner-only OAuth and browser steps can run in the environment.

See [`A3_NE_V1_3_OWNER_ONLY_ACTIONS.md`](A3_NE_V1_3_OWNER_ONLY_ACTIONS.md) for exact remaining actions and [`skills/a3-news-dinamani-to-posting/references/V1.3_LIVE_SETUP_AND_LEDGER.md`](skills/a3-news-dinamani-to-posting/references/V1.3_LIVE_SETUP_AND_LEDGER.md) for the implementation setup contract.


---

# A3 News Engine V1.3 — Owner Actions

The engineering work is implemented and the offline suite passes, but the real Google pilot cannot start until the user-owned OAuth and isolated resource bindings are completed. Do not paste credentials into this chat.

## 1. Rotate and consent to Google OAuth

The CODEX SHEETS and CODEX DRIVE client secrets were exposed earlier in the conversation. In Google Cloud Console → **APIs & Services → Credentials**, rotate each secret and revoke its exposed predecessor. Verify the OAuth client application types and registered redirects before using either client.

Enable **Google Drive API**, **Google Sheets API**, and **Apps Script API** in the project used by the code. Confirm the resource-owning Google account can grant these scopes:

- CODEX SHEETS: `https://www.googleapis.com/auth/spreadsheets` and `https://www.googleapis.com/auth/script.projects`
- CODEX DRIVE: `https://www.googleapis.com/auth/drive.readonly` and `https://www.googleapis.com/auth/drive.file`

The secure runtime needs refreshable OAuth `authorized_user` credentials, not client ID/secret JSON alone. If the clients are Desktop OAuth clients, use the Google Cloud SDK interactive consent flow on your device and keep the resulting files private:

```sh
umask 077
gcloud auth application-default login --client-id-file="/secure/path/CODEX_SHEETS_client.json" --scopes="https://www.googleapis.com/auth/spreadsheets,https://www.googleapis.com/auth/script.projects"
cp ~/.config/gcloud/application_default_credentials.json /secure/path/CODEX_SHEETS.authorized_user.json
gcloud auth application-default login --client-id-file="/secure/path/CODEX_DRIVE_client.json" --scopes="https://www.googleapis.com/auth/drive.readonly,https://www.googleapis.com/auth/drive.file"
cp ~/.config/gcloud/application_default_credentials.json /secure/path/CODEX_DRIVE.authorized_user.json
```

If either client is a Web application client, stop before running those commands. Use its registered redirect URI and an approved OAuth web-server flow; the current environment has no verified redirect callback. Do not use an unregistered URI or paste token data into chat.

After reviewing and publishing the saved Cloud environment draft, open environment settings and enter each JSON file directly into the corresponding secure secret binding: `A3_NE_CODEX_SHEETS_OAUTH_JSON` and `A3_NE_CODEX_DRIVE_OAUTH_JSON`. Do not put these in ordinary environment variables.

## 2. Create isolated, private Google resources

Create two new private Drive test folders, one per brand. Do not reuse production upload folders. Create a disconnected Google spreadsheet with title prefix `A3 NEWS SKILL PILOT - NONPUBLISHING`, tab `Sheet1`, and row 1 set to `POST_ID | PE_ACCOUNT_ID | MEDIA_LINK | CAPTION | HASHTAGS | MUSIC | STATUS | COMPLETED_AT | COMPLETION_EVIDENCE`. Do not attach PE triggers, polling, or production linkage. Create a separate private ledger spreadsheet with title prefix `A3 NEWS SKILL LEDGER - PRIVATE`.

Enter these nonsecret runtime bindings in Cloud settings after the draft is published:

- `A3_NE_PILOT_DRIVE_FOLDER_MADURAI_TALK`
- `A3_NE_PILOT_DRIVE_FOLDER_NEW_AREA_EXPRESS`
- `A3_NE_PILOT_SHEET_ID`
- `A3_NE_PILOT_SHEET_TAB` = `Sheet1`
- `A3_NE_PILOT_SHEET_ISOLATION_EVIDENCE` = `OWNER_CONFIRMED_DISCONNECTED_NONPUBLISHING`
- `A3_NE_LEDGER_SCRIPT_ID` (after deployment below)

The isolation value is an owner attestation. Set it only after confirming the pilot sheet cannot reach a production dispatch path. The code also blocks the known production registry ID and requires the test title marker.

## 3. Deploy the Apps Script ledger

In `script.google.com`, create a private project, copy `skills/a3-news-dinamani-to-posting/apps_script/Code.gs` and `appsscript.json`, link the project to the Cloud project containing CODEX SHEETS, and enable Apps Script API. Create the script property `A3_NE_LEDGER_SPREADSHEET_ID` with the private ledger spreadsheet ID.

Deploy a new version as an **API executable**, accessible only to the owner, and authorize the spreadsheet scope. Do not deploy a public web app. Add the resulting Apps Script project ID as `A3_NE_LEDGER_SCRIPT_ID`. The first ledger ping creates/validates the `A3_NE_LEDGER` tab.

## 4. Supply a supported copy-provider binding

The live factory deliberately has no canned Tamil copy and no undocumented model endpoint. It requires a trusted installed provider with editorial classification, RSS fact extraction, Tamil drafting, and a `verify_copy_claims(item, draft)` method that returns true only when every factual statement is supported by the approved RSS body.

No supported ChatGPT Work-to-Python provider binding is exposed by the current tools, and the existing scheduled task has not been inspected through its owner account. Do not set `A3_NE_COPY_PROVIDER` to an improvised API or module. The supported ChatGPT execution bridge/provider must be established and verified before this factory can produce a live pilot.

## 5. Verify the existing ChatGPT task, without changing it

In the same ChatGPT account, open the existing scheduled task `Automation_383b60619d848191b8396604d2464b10`. Keep it paused. Confirm its four daily IST triggers (09:00, 13:00, 18:00, 21:00), task prompt, attached skill or code execution target, Google permissions, and run history. The current environment exposes no scheduled-task lookup/binding tool, and its browser request to Google sign-in failed with `ERR_TUNNEL_CONNECTION_FAILED`; the task identity, state and binding remain owner-reported.

If the task UI offers a documented Cloud Work skill execution binding, attach this skill only after all runtime resources are available and run one manual nonpublishing pilot through that exact binding. If it does not offer that binding, leave the task paused and provide the supported execution option shown by the account UI. Do not create a duplicate task or substitute a local timer, GitHub Actions, or another scheduler.

## Gates that remain separate

- A successful private News Skill pilot ends at `NEWS_SKILL_PILOT_ACCEPTED__PE_CONSUMER_PENDING`.
- The Posting Engine still must verify `STATUS=reel` static-PNG handling, its authenticated media URL access, dispatch hold, and the global sequential `POST_ID` allocator before production ingestion.
- Public posting requires a later, separate explicit owner go-live authorization.


---

# V1.3 Live Setup and Durable Ledger

This guide enables only a **private, nonpublishing News Skill pilot**. It does not activate ChatGPT scheduling, connect the Posting Engine consumer, or enable public posting.

## 1. Rotate the exposed OAuth client secrets

The earlier CODEX SHEETS and CODEX DRIVE client secrets were pasted into the conversation. Treat both as exposed and rotate them before unattended use.

1. Open Google Cloud Console → **APIs & Services → Credentials** in the project containing the two job-specific clients.
2. Open **CODEX SHEETS** and **CODEX DRIVE** separately. Check each client's application type and redirect configuration. Create a replacement secret, then revoke/delete the exposed secret. Do not paste either value into chat, a task prompt, source, or a report.
3. Under **APIs & Services → Library**, enable **Google Drive API**, **Google Sheets API**, and **Apps Script API** in the Cloud project used by the Apps Script executable.
4. Under **Google Auth Platform** (or **APIs & Services → OAuth consent screen**), confirm the authorized account can grant the scopes listed below and is allowed as a test user if the app is in testing.

The code requires two refreshable OAuth **authorized-user** JSON credentials; a client ID/client secret file by itself is rejected. Expected fields include `type: authorized_user`, client ID, rotated client secret, refresh token, and `token_uri: https://oauth2.googleapis.com/token`.

If a client is an installed/Desktop OAuth client, Google's supported Cloud SDK consent flow can create its authorized-user ADC file on the owner's device. For CODEX SHEETS use `https://www.googleapis.com/auth/spreadsheets` and `https://www.googleapis.com/auth/script.projects`; for CODEX DRIVE use `https://www.googleapis.com/auth/drive.readonly` and `https://www.googleapis.com/auth/drive.file`. Authenticate the resource-owning Google user and preserve the resulting refreshable JSON securely. If either client is a Web application type, use its registered redirect URI and an approved OAuth web-server flow instead; do not try an unregistered redirect or use an OAuth Playground workaround.

In Cloud environment settings, enter the two resulting JSON documents directly into their secure secret fields after the draft is published:

- `A3_NE_CODEX_SHEETS_OAUTH_JSON`
- `A3_NE_CODEX_DRIVE_OAUTH_JSON`

Do not store them in the repository, a regular runtime variable, task text, shell history, or this chat. The runtime validates the credential type and refresh token, then relies on Google authorization/API readback to prove the grants.

## 2. Create isolated Google pilot resources

Use the owner account that will authorize the OAuth clients.

1. Create two **new private Drive folders**, one for each brand's test PNGs. Do not use the existing production upload folders. Keep sharing limited to the authorized pilot user and do not enable anyone-with-link or domain-wide sharing.
2. Create a separate spreadsheet whose title begins exactly `A3 NEWS SKILL PILOT - NONPUBLISHING`. Add a tab named `Sheet1`, set row 1 to `POST_ID | PE_ACCOUNT_ID | MEDIA_LINK | CAPTION | HASHTAGS | MUSIC | STATUS | COMPLETED_AT | COMPLETION_EVIDENCE`, keep it private, and do not attach Posting Engine polling, Apps Script dispatch, automations, or production registry links.
3. Create a separate private ledger spreadsheet whose title begins exactly `A3 NEWS SKILL LEDGER - PRIVATE`. Do not reuse the production registry or pilot Sheet as the ledger. Keep it accessible only to the owner/authorized runtime identity.
4. In Cloud settings, bind these nonsecret values: the two test Drive folder IDs, the isolated pilot Sheet ID, its tab (`Sheet1`), and the Apps Script project ID. Set `A3_NE_PILOT_SHEET_ISOLATION_EVIDENCE` to `OWNER_CONFIRMED_DISCONNECTED_NONPUBLISHING` only after checking the Sheet is disconnected as described above.

The live factory separately verifies both template PNG hashes and dimensions, template-library membership in the `TEMPLATE_LIBRARY` tab, private folder and uploaded-file ACLs, the exact read-only PE workbook/tab ID/header contract, and isolated test-sheet naming/headers before returning mutation-capable providers.

## 3. Deploy the shared durable ledger

The files in `apps_script/` implement one short Apps Script execution per ledger operation. Each operation takes a `LockService.getScriptLock()` lock. Under that lock the script stores a single-writer lease with a monotonically increasing fencing token, appends idempotent story reservations, enforces five unique story fingerprints per IST date, and journals provider intents and outcomes. External Drive/Sheets calls happen outside the lock. A stale worker is rejected on its next ledger call; unresolved reservations remain held for reconciliation.

1. In `script.google.com`, create a private Apps Script project and copy `apps_script/Code.gs` and `apps_script/appsscript.json` into it.
2. Link it to the standard Cloud project used by CODEX SHEETS. Enable Apps Script API for that project, and ensure the OAuth account can access the private ledger spreadsheet.
3. In project settings, add script property `A3_NE_LEDGER_SPREADSHEET_ID` with the ID of the dedicated `A3 NEWS SKILL LEDGER - PRIVATE…` spreadsheet.
4. Deploy a new **API executable** version, accessible only to the owner, and authorize its spreadsheet scope. Do not deploy a public web app. Add the returned script project ID as `A3_NE_LEDGER_SCRIPT_ID` in the runtime variables.
5. The first authenticated `ping` creates/validates the `A3_NE_LEDGER` tab and its event headers. The client accepts the ledger only after the deployed response reports the V1 schema, script lock, IST timezone, and private ledger title.

The API executable must be redeployed after future code changes. The Python client uses the pinned production deployment (`devMode=false`) and does not call an un-deployed editor version.

## 4. Original copy provider contract

`live_provider_factory:create_news_skill_pilot_services` does not invent a model endpoint or use canned captions. It requires a trusted installed editorial provider with these methods:

- `editorial_decision(item)` returns the policy and geography classification.
- `available_fact_ids(item)` returns facts supported by the approved RSS `content:encoded` body.
- `draft_copy(item, fact_ids)` returns a Tamil headline, substantive original Tamil caption, exactly three topical hashtags, and source credit.
- `verify_copy_claims(item, draft)` returns true only after checking every factual statement against that RSS evidence; uncertainty must return false.

The ChatGPT Work scheduled task has not been shown to execute this Python factory or supply this provider. Do not point `A3_NE_COPY_PROVIDER` to an improvised model service. A supported Cloud Work-to-skill execution bridge and its authenticated provider remain a separate blocker until verified in the owner account.

## 5. Pilot output limits

- The pilot reads only `https://www.dinamani.com/stories.rss`; it does not fetch article pages or use source photos.
- It renders one Tamil headline per original template, uploads two PNGs to verified private test folders, and stages four exact A:I rows into the disconnected test Sheet.
- The isolated sheet receives deterministic date-scoped provisional IDs beginning `POST_9YYYYMMDD01`, with four sequential test IDs per story. They are not globally allocated IDs.
- `MEDIA_LINK` uses an explicit Drive download URL candidate. It remains unverified for the actual Posting Engine consumer. The accepted outcome is `NEWS_SKILL_PILOT_ACCEPTED__PE_CONSUMER_PENDING`.
- `STATUS=reel` is recorded as the owner-requested test input. It is not evidence that the PE consumer accepts static PNGs.
- Music, completion time, and completion evidence stay blank. Public posts remain zero.
- If a provider mutation is uncertain, the daily reservation is retained and the next run stops for readback/reconciliation; it never blindly retries.

The code's production mode remains disabled. Do not unpause the existing four-slot ChatGPT task or enable public posting as part of this setup.


---

# Integration Adapter Status — V1.3

This status describes the V1.3 code and current evidence. Historical V1.2/V1.1 run reports are retained under `reports/` and the consolidated archive.

## Dinamani RSS

`scripts/feed_fetch_and_parse.py` accepts the versioned official RSS allowlist, disables redirects, checks XML type and a 5 MB bound, parses RSS 2.0 plus `content:encoded`, and never fetches an item URL. The V1.3 pilot requires only `https://www.dinamani.com/stories.rss`. A live read on 2026-12-07 at 22:00 IST parsed 34 items, of which 33 had approved RSS bodies; one item without a usable body was excluded. No article page was fetched.

## Copy and composition

`scripts/copy_builder.py` validates Tamil copy, evidence IDs, one `Source: Dinamani` suffix, exactly three distinct hashtags, URL exclusion, and long source-span overlap. `scripts/live_provider_factory.py` requires a trusted editorial provider to classify stories, extract supported fact IDs, draft original Tamil copy, and verify every factual claim. No ChatGPT Work-to-Python provider binding is available here, so no live draft was generated or accepted. Internal drafting is authorized; public reuse remains separate.

`scripts/compose_brand_image.py` retains the original template bytes and shapes Tamil headlines inside approved safe zones. V1.3 marks the measured zones approved for internal pilot only. Real template retrieval/rendering for this run remains blocked by missing OAuth. The existing synthetic render tests pass; no V1.3 live image is claimed.

## Google Drive and Sheets

`scripts/google_api.py` provides explicit refreshable `authorized_user` credential loading for separate CODEX DRIVE and CODEX SHEETS bindings. It rejects client-secret-only JSON and does not fall back to malformed ADC. `scripts/drive_adapter.py` verifies template hashes/dimensions, checks private pilot folder/file ACLs, uploads deterministic PNGs, and verifies byte readback. `scripts/sheets_adapter.py` verifies template-library membership and production workbook metadata read-only, retains the strict production/PE adapter, and adds a separate disconnected test-sheet writer with exact four-row readback.

The runtime has no usable OAuth bindings or owner-created pilot folders/Sheet, so authenticated Google metadata, file ACLs, upload, and row-write tests were not executed. The factory-backed pilot stopped with `GoogleCredentialBindingError` before any external mutation. The OAuth token endpoint was reachable (unauthenticated GET returned 404), which is not proof of authorization.

## Durable News Skill state

`apps_script/Code.gs` uses `LockService.getScriptLock()` and a private ledger Sheet for date-scoped fencing, a one-writer lease, atomic unique story claims, a five-story daily quota, source hashes, idempotency keys, and provider outcome journal. `scripts/apps_script_ledger.py` accepts only a deployed contract response and advertises News Skill capabilities separately from global PE IDs. Redis and Broker are not dependencies.

Python and Node mock tests exercise the client and ledger logic, including quota, duplicate, lease, and stale-fence behavior. No Apps Script deployment or real Sheet persistence/cross-run verification exists yet. Pending or uncertain reservations fail closed for manual reconciliation.

## News Skill orchestrator and PE handoff

`scripts/news_skill_orchestrator.py` is independent from PE dispatch. After all owner-bound resources and the fact-checking copy provider are available, it reserves up to the remaining daily quota, journals before Drive/Sheet side effects, renders two headline-only PNGs per story, uploads privately, and stages four exact A:I test rows. Test IDs are date-scoped provisional values; the test `MEDIA_LINK` is a Drive download candidate. The accepted disposition is `NEWS_SKILL_PILOT_ACCEPTED__PE_CONSUMER_PENDING` after exact row readback.

The PE reader/dispatch consumer is not in this repository. Its ability to accept private media URLs, static PNGs under `STATUS=reel`, and global sequential IDs is still pending. No production sheet write or public social post occurred.

## Cloud setup and schedule

The current published environment is restricted and running but lacks OAuth secret bindings plus `accounts.google.com` and `script.googleapis.com` in its allowed hosts. A draft will preserve current hosts and add the minimum Google/ChatGPT destinations with secure secret requirements. Draft saves require owner review and publication before those changes apply.

The tools expose no ChatGPT scheduled-task lookup, skill binding, run history, or activation API. The existing task ID and four-slot paused state remain owner-reported; no task was changed, duplicated, or activated. The browser login attempt returned `ERR_TUNNEL_CONNECTION_FAILED`.


---

# Posting Engine Registry Contract — V1.3

## V1.3 scope split

The V1.1 owner-specified **production** A:I contract below remains the downstream Posting Engine contract. V1.3 adds an independent News Skill test-sheet adapter and does not change PE polling, dispatch, or production code.

- `SheetsClient.append_isolated_group` remains the strict PE-contract path; it requires verified status/media compatibility and a shared production ID allocator.
- `SheetsClient.append_news_skill_test_rows` writes only to a separately named and owner-attested disconnected nonpublishing test Sheet. It validates the exact four account rows, `STATUS=reel`, three distinct hashtags, blank F/H/I, provisional date-scoped `POST_9YYYYMMDD01` IDs, and exact A:I readback.
- The pilot's `https://drive.google.com/uc?export=download&id=...` URL is a candidate only. It is not evidence the actual PE can retrieve the private file. Literal `reel` is a test input and does not prove static-PNG support.
- V1.3 pilot IDs are local to the isolated test sheet and are not globally allocated or valid production `POST_ID`s. The global allocator still must be coordinated with all production writers.
- The accepted News Skill result is `NEWS_SKILL_PILOT_ACCEPTED__PE_CONSUMER_PENDING`; a later, separate PE intake test is required before production ingestion.

## Owner-specified destination and columns

Spreadsheet ID: `130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4`; tab `Sheet1`, gid `1370093261`. Exact A:I headers:

`POST_ID | PE_ACCOUNT_ID | MEDIA_LINK | CAPTION | HASHTAGS | MUSIC | STATUS | COMPLETED_AT | COMPLETION_EVIDENCE`

The ID, tab, gid, and headers are owner instructions, not live metadata readback. An unauthenticated Google Sheets API request returned HTTP 403; the configured ADC identity failed before an authenticated call. This implementation did not read or write the production sheet.

## Authoritative writer format

| Column | V1.1 rule |
|---|---|
| A `POST_ID` | Globally sequential `POST_001`, `POST_002`, …; use at least three-digit padding, then natural width (`POST_1000`). Never reuse IDs or assume this skill is the only writer. Allocation must be atomic and shared with every other PE writer. |
| B `PE_ACCOUNT_ID` | `ACC_01` MT Instagram; `ACC_02` MT Facebook; `ACC_03` NAE Instagram; `ACC_04` NAE Facebook. Owner-confirmed mapping; live registry/consumer readback is still required. |
| C `MEDIA_LINK` | Actual consumer-retrievable image download URL after Drive upload and byte readback. Verify from the consumer access path. `webViewLink` is not presumed valid; do not fabricate a download URL. |
| D `CAPTION` | Detailed, original Tamil factual account with the single suffix `Source: Dinamani`. |
| E `HASHTAGS` | Exactly three relevant, nonmisleading topical hashtags. |
| F `MUSIC` | Blank. |
| G `STATUS` | Exact lowercase `reel`, only after verifying the consumer accepts this token for static-image files. If incompatible, stop and propose a minimum consumer change for separate approval. |
| H `COMPLETED_AT` | Blank; PE consumer owned. |
| I `COMPLETION_EVIDENCE` | Blank; PE consumer owned. |

## Safety and implementation

`scripts/sheets_adapter.py` hard-blocks the owner-reported production spreadsheet ID before writes. The strict PE-bound writer requires a distinct isolated target, exact headers/account IDs, verified `reel` static-image compatibility, a shared sequential allocator, consumer media URL semantics, and exact readback. The separate News Skill test writer requires a disconnected owner-attested target and exact row readback, but deliberately does not claim those PE facts. Both paths reconcile complete existing rows, refuse partial/ambiguous state, and leave columns F, H, and I blank.

`scripts/handoff_gate.py` creates local row candidates and date-scoped provisional IDs for private tests. `scripts/news_skill_orchestrator.py` executes the independent News Skill handoff after its own readiness and ledger gates. It never invokes the PE or publishes. Tests use fake services and prove local validation and fail-closed behavior, not the actual Posting Engine consumer.

## Unverified consumer facts

The repository contains no PE reader, consumer, dispatch, trigger, or registry source. The live registry metadata, account mapping, global `POST_ID` uniqueness scope, `reel` image compatibility, dispatch cadence, duplicate handling, failure behavior, and direct media URL contract remain unverified. No actual isolated target has yet been owner-bound. Do not write test rows to the production sheet.

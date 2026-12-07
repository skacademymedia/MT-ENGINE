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

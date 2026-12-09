# A3 News Engine Codex-Native Integration Report

**Observed:** 2026-12-09 UTC  
**Repository:** `skacademymedia/MT-ENGINE`  
**Branch:** `recovery/a3-v1.4-deployment-id-fix`

## Executive result

The Codex-native editorial path is implemented and exercised in the current agent context. It validates Codex-authored, RSS-bound copy and passes it to the existing Python pipeline without an external model service or `A3_NE_COPY_PROVIDER`. The run reached the live ledger and stopped at the existing five-story daily quota before reservation, uploads, Sheet writes, or public posting.

The prior private acceptance remains intact: five accepted stories, ten verified private branded PNGs, and twenty isolated pilot rows. Posting Engine production integration and Codex Cloud scheduling are not accepted: the live registry contract, downstream media access, shared post-ID allocator, dispatch hold, and a genuine scheduled Codex execution could not be verified with the available read-only evidence and current tool surface.

## Evidence and completed work

- Cloud runtime status at 2026-12-09 12:40 UTC: running, connected, current observed revision 41, matching its published configuration version.
- Actual process environment check: Sheets OAuth JSON, Drive OAuth JSON, and ledger deployment ID are present; `A3_NE_COPY_PROVIDER` is absent. Secret values were not printed or recorded.
- The existing OAuth bindings had previously passed real token refresh and authenticated Drive, Sheets, and Apps Script ledger calls as `skacademymedia@gmail.com`. Read-only Sheets access confirmed the production registry spreadsheet metadata and headers.
- Current Codex-native pipeline run `codex-native-final-20261209` (`NONPUBLISHING_PILOT`, 2026-12-09 18:07–18:08 IST) returned `DAILY_QUOTA_EXHAUSTED`, with five accepted ledger stories, zero uncertainty, zero public posts, and zero external side effects. No sixth reservation was attempted.
- Candidate source-bound editorial artifact for the Dinamani weather warning passed source identity, body-digest, evidence, copy, and freshness checks. It was distinct from accepted stories. The quota gate prevented image creation and further pilot work.
- Post-run readback recorded at 2026-12-09 12:08:24 UTC: ledger ping passed; five accepted ledger entries, all `NEWS_SKILL_ACCEPTED_PE_CONSUMER_PENDING`; production registry had one header row and zero data rows; isolated pilot sheet retained exactly twenty data rows; no new candidate Drive files existed in either brand folder.
- The repository's documented offline suite passed: 91 tests, `python3 -m unittest discover -s tests -v`.
- Implemented strict source-bound Codex editorial validation, hash-bound image review, pre-reservation quota handling, a private preview path, and a production row serializer that fails closed until consumer-contract evidence exists. The production adapter has no registry write method.

## Required status

| Requirement | Status | Evidence / limitation |
|---|---|---|
| `CODEX_NATIVE_EDITORIAL_READY` | PASS for interactive Codex-agent execution | Codex produced and validated the RSS-bound artifact; the live pipeline consumed it without an external model. A separate scheduled agent turn was not tested. |
| `EXTERNAL_LLM_REQUIRED` | NO | Codex-native path works with `A3_NE_COPY_PROVIDER` absent. |
| `COPY_PROVIDER_DEPENDENCY_RESOLVED` | PASS for the Codex-native path | Structured artifact injection is available; legacy provider configuration is optional for this path. |
| `POSTING_ENGINE_REGISTRY_VERIFIED` | PARTIAL | Live registry ID `130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4`, title `MT_CONTENT_REGISTRY`, tab `Sheet1` (gid `1370093261`), expected A:I headers, and zero data rows were read. The actual Posting Engine consumer contract is not available. |
| `MEDIA_LINK_CONTRACT_VERIFIED` | NO | No downstream consumer fetch/access test; private Drive links are not assumed compatible. |
| `SHARED_POST_ID_ALLOCATOR_READY` | NO | The News Engine ledger's story quota is verified; a cross-writer Posting Engine post-ID allocator is not. |
| `UPPERCASE_STATUS_CONTRACT_VERIFIED` | NO | Owner requested `STATUS=REEL`; actual interpretation and static-PNG routing were not verified. Adapter serialization remains gated. |
| `PRODUCTION_HANDOFF_READY` | NO | Consumer, media, allocator, account mapping, and dispatch safety evidence are incomplete. No production registry write was made. |
| `CODEX_IN_CHAT_SCHEDULING_SUPPORTED` | NO evidence in this task | Current tool surface exposes no Codex schedule create/list/trigger API. The paused readiness automation is not evidence of a Codex agent execution. |
| `FOUR_SLOT_SCHEDULE_CONFIGURED` | NO | The 09:00, 13:00, 18:00, and 21:00 IST slots were not configured here. |
| `CLOUD_ENVIRONMENT_ATTACHED_TO_SCHEDULE` | UNKNOWN | No task-to-environment schedule binding is exposed for inspection. |
| `SCHEDULED_AGENT_EXECUTION_VERIFIED` | NO | No scheduled or controlled schedule-triggered Codex execution occurred. |
| `DAILY_QUOTA_ENFORCED` | PASS | Live ledger contained five accepted stories; the attempted run stopped before reservation. |
| `FULL_NONPUBLISHING_ACCEPTANCE` | PARTIAL | The original private five-story pilot remains accepted. This requested production-registry and scheduling end-to-end acceptance is incomplete. |
| `SOURCE_REUSE_RIGHTS_VERIFIED` | NO | No documentary evidence establishing public reuse rights was found in the reviewed package. |
| `PUBLIC_POSTING_AUTHORIZED` | NO | Public posting remains gated; no post was created. |
| `FINAL_ENGINEERING_STATUS` | PARTIAL / BLOCKED | Codex-native editorial and quota-safe private execution are implemented. Production Posting Engine integration and genuine four-slot Codex scheduling remain blocked on verified contracts and an available scheduling capability. |

## Exact remaining engineering actions

1. Provide read access to the actual Posting Engine consumer implementation or authoritative contract. Verify uppercase `REEL`, static PNG handling, downstream media URL accessibility, all four account mappings, shared ID allocation/collision behavior, and a nonpublishing dispatch hold.
2. After those gates pass, perform an idempotent controlled registry integration, then read back and reconcile every row against the five existing pilot story and ledger identifiers. Do not duplicate or rewrite accepted stories.
3. Provide a Codex-native scheduled-task interface that can bind the same Cloud environment, repository revision, skill, and OAuth bindings. Configure the four IST slots with the shared ledger and prove one controlled nonpublishing invocation starts Codex reasoning and executes the tools. The current task exposes no schedule-management API.
4. Establish source reuse rights before any public publication.

## Preserved boundaries

The existing five-story daily quota and accepted private artifacts were preserved. No quota reset, sixth reservation, production registry write, Posting Engine state change, scheduler activation, or public Instagram/Facebook post occurred.

## Evidence files

- [`codex_native_pipeline_run.json`](/workspace/A3_NEWS_ENGINE_CODEX_NATIVE_INTEGRATION_2026-12-09/evidence/codex_native_pipeline_run.json)
- [`codex_native_pipeline_audit.txt`](/workspace/A3_NEWS_ENGINE_CODEX_NATIVE_INTEGRATION_2026-12-09/evidence/codex_native_pipeline_audit.txt)
- [`codex_editorial_weather_candidate.json`](/workspace/A3_NEWS_ENGINE_CODEX_NATIVE_INTEGRATION_2026-12-09/evidence/codex_editorial_weather_candidate.json)
- [`post_run_live_readback.json`](/workspace/A3_NEWS_ENGINE_CODEX_NATIVE_INTEGRATION_2026-12-09/evidence/post_run_live_readback.json)

## December 9 Apps Script scope closure update

The updated Sheets authorized-user value was present in Cloud revision 44, structurally valid, and refreshed successfully. The OAuth refresh response confirmed all requested scopes: `spreadsheets`, `script.projects`, `script.deployments`, and `script.processes`. Authenticated read-only checks returned HTTP 200 for Sheets metadata, Apps Script project GET, deployments.list, and processes.list. `processes.list` returned one record with `pageSize=1`; the earlier 403 is resolved.

Read-only ledger ping/state still shows five accepted stories for 2026-12-09 IST, all accepted and `uncertain=false`. The isolated Sheet has twenty data rows matching the acceptance manifest. All ten private PNGs (five per brand) were re-downloaded and match the accepted SHA-256 values, file metadata, parent folders, and private ACL. No quota mutation, pilot write, production registry write, schedule change, or public post occurred.

The remaining production blockers are separate: the actual Posting Engine contract and dispatch hold, shared production ID allocation, downstream media access and uppercase `REEL` semantics, a genuine Codex Cloud scheduled-agent capability, and documentary source reuse rights remain unverified. Full sanitized results are in [`apps_script_processes_scope_closure.json`](/workspace/A3_NEWS_ENGINE_CODEX_NATIVE_INTEGRATION_2026-12-09/evidence/apps_script_processes_scope_closure.json).

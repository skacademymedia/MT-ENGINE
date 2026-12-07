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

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

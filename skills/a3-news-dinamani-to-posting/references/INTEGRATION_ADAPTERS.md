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

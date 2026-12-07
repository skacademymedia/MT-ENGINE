# Integration Adapter Status — V1.1

## Dinamani RSS

`scripts/feed_fetch_and_parse.py` accepts the exact versioned allowlist at `references/dinamani_feeds.json`, validates HTTPS and Dinamani hostnames, disables redirects, checks XML content type and a 5 MB bound, parses RSS 2.0 and timezone-aware `pubDate`, reads `content:encoded`, and never fetches an item URL. The official homepage RSS alternate and the live feed were read-only verified. Feed turnover was 31 → 30 → 29 items across three observations; all required fields were present and parser counts matched raw counts. Rights remain unresolved.

## Copy and composition

`scripts/copy_builder.py` validates a Tamil headline and detailed caption, one exact `Source: Dinamani` suffix, three distinct hashtags, internal fact IDs, and source overlap constraints. It always retains editorial/rights hold. `scripts/compose_brand_image.py` requires verified source bytes, exact hash/dimensions, measured safe and protected boxes, and a Tamil shaping font; image output is headline-only. Real template files and safe areas have not been verified.

## Google Drive

`scripts/google_api.py` loads ADC without printing token contents. During this task, the local ADC provider rejected the configured credential target as invalid before making an authenticated Google API call. The environment status lists no runtime variables, secrets, or outbound identities. Owner-provided Drive file-view URLs returned HTML; the Drive download URL redirected to `drive.usercontent.google.com`, which is not in the enforced allowlist. No template bytes, folder metadata, upload, or sharing changes were made.

`scripts/drive_adapter.py` verifies template ID/hash/MIME/dimensions, uploads deterministic PNGs only when an explicit isolated nonpublic destination contract is supplied, reconciles deterministic names, and verifies byte readback. It never changes sharing permissions. A Drive `webViewLink` is not assumed to be the PE's direct media URL.

## Google Sheets and PE

`scripts/sheets_adapter.py` requires exact A:I headers, the four owner account IDs, sequential `POST_###` syntax, blank completion/music columns, literal `STATUS=reel`, and a verified isolated nonpublishing pilot contract. It reconciles exact existing rows and refuses partial or ambiguous handoffs. It hard-blocks the owner-reported production spreadsheet before network access. Offline tests use fakes only. The unauthenticated live Sheets endpoint returned HTTP 403; actual workbook metadata, headers, consumer behavior, and test destination remain unknown.

## Orchestrator and ledger

`scripts/orchestrator.py` implements the fail-closed service-injected one-story workflow, including readiness gates, trusted IST date, daily ledger reservation, headline-only render, two-brand upload, four-row handoff, exact readback state, and uncertainty journaling. No concrete live provider bundle is configured. `scripts/ledger_contract.py` defines the required production contract. `tests/support/atomic_sqlite_fixture_ledger.py` supplies offline quota, sequence, concurrency, idempotency, and recovery tests only; it is explicitly not shared across Cloud tasks and is not coordinated with all PE writers.

## Cloud schedule

The configured skill package lives in the repository, but no scheduler lookup, automation query, activation, or skill-to-schedule binding API is exposed here. The owner-reported automation ID is not an independently verified service readback. No schedule was created or changed.

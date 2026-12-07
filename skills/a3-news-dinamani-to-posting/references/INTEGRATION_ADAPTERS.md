# Integration Adapter Status — V1.2

## Dinamani RSS

`scripts/feed_fetch_and_parse.py` accepts the exact versioned allowlist at `references/dinamani_feeds.json`, validates HTTPS and Dinamani hostnames, disables redirects, checks XML content type and a 5 MB bound, parses RSS 2.0 and timezone-aware `pubDate`, reads `content:encoded`, and never fetches an item URL. The official homepage RSS alternate and live feed were read-only verified on revision 7. The final clean-checkout 18:58 IST runner parsed 33 items, of which 32 had usable `content:encoded` bodies; one empty-body item is excluded by eligibility. Terms review did not establish public reuse rights.

## Copy and composition

`scripts/copy_builder.py` validates a Tamil headline and detailed caption, one exact `Source: Dinamani` suffix, three distinct hashtags, internal fact IDs, and source overlap constraints. It retains editorial/rights review. `scripts/compose_brand_image.py` requires verified source bytes, exact hash/dimensions, measured safe and protected boxes, and RAQM Tamil shaping; any supporting text in the image is rejected. Actual owner-ID template PNG bytes matched the manifest hashes and dimensions. Safe boxes are measured in `references/templates.json`; visual synthetic renders passed clipping/brand review, with owner approval still pending.

## Google Drive

`scripts/google_api.py` loads ADC without printing token contents. On published revision 7 the local credential file is readable but has no recognized ADC type; both read-only adapters fail with `DefaultCredentialsError`. The environment status lists no runtime variables, secrets, or outbound identities. Direct unauthenticated Sheets and Drive metadata calls returned 403. Template bytes were independently obtained from owner-provided file IDs through a bounded Google-host redirect; no authenticated metadata, folder ACL, upload, or sharing change was verified or attempted.

`scripts/drive_adapter.py` verifies template ID/hash/MIME/dimensions, restricts media redirects to a bounded chain on approved HTTPS Google hosts, uploads deterministic PNGs only when an explicit isolated nonpublic destination contract is supplied, reconciles deterministic names, and verifies byte readback. Upload redirects become uncertain holds. It never changes sharing permissions. A Drive `webViewLink` is not assumed to be the PE's direct media URL.

## Google Sheets and PE

`scripts/sheets_adapter.py` requires exact A:I headers, the four owner account IDs, sequential `POST_###` syntax, blank completion/music columns, literal `STATUS=reel`, and a verified isolated nonpublishing pilot contract. It reconciles exact existing rows and refuses partial or ambiguous handoffs. It hard-blocks the owner-reported production spreadsheet before writes. The V1.2 runner independently checks exact readback equality and does not emit raw provider responses. Unauthenticated metadata for the template library and PE workbook returned 403; actual headers, consumer behavior, and an isolated test destination remain unknown.

## Orchestrator and ledger

`scripts/run_once.py` can invoke a trusted installed `PilotServices` factory only in nonpublishing pilot mode and writes redacted machine/human audit records. No factory is registered in this runtime. `scripts/orchestrator.py` provides the service-injected one-story workflow, per-brand upload journaling, exact readback validation, and partial/uncertain outcomes. `scripts/ledger_contract.py` defines the required production contract. `tests/support/atomic_sqlite_fixture_ledger.py` supplies offline quota, sequence, concurrency, idempotency, and recovery tests only; it is explicitly not shared across Cloud tasks and is not coordinated with all PE writers.

## Cloud schedule

The configured skill package lives in the repository, but no scheduler lookup, automation query, activation, or skill-to-schedule binding API is exposed here. The owner-reported automation ID remains unverified; ChatGPT UI access from the Cloud browser was blocked by the tunnel/security policy. No schedule was created, changed, duplicated, or activated.

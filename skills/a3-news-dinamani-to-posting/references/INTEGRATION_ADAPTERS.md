# Integration Adapter Status

This package now contains authenticated REST adapter code. The active Cloud environment is still on the old restricted published revision, so no Google or Dinamani endpoints were requested and no credential was exercised.

## Dinamani RSS

`scripts/feed_fetch_and_parse.py` requires an exact manifest URL, accepts HTTPS Dinamani hostnames only, disables redirects, validates XML content type, enforces a 5 MB limit, parses RSS 2.0 and timezone-aware `pubDate`, and never fetches an item URL. `references/dinamani_feeds.json` is empty until the owner supplies the approved feed inventory. Rights remain a separate gate.

## Google Drive

`scripts/google_api.py` loads Application Default Credentials through `google-auth`; it never prints tokens. `scripts/drive_adapter.py` reads file metadata and content, verifies the owner-supplied template ID/hash/MIME/dimensions, uploads immutable PNGs only to the two listed brand folders, reconciles deterministic names before upload, and verifies downloaded bytes after upload. It never changes sharing permissions. A timeout is surfaced as an uncertain mutation. `webViewLink` is not treated as a direct `MEDIA_LINK`.

`scripts/inspect_template.py` makes a coordinate-grid preview from the verified original. Safe areas and protected regions must be measured from that preview; none are inferred or recorded yet.

## Google Sheets

`scripts/sheets_adapter.py` can read spreadsheet/tab metadata and verify the A:I header. The isolated pilot writer refuses the production spreadsheet ID and requires explicit verified isolation, hold status, account IDs, ID grammar, and media URL semantics. The only writer test uses a fake isolated endpoint. No production append or real Sheets read occurred.

## Missing integration contracts

- The live PE account registry, status token, POST_ID grammar, dispatch/scheduling behavior, reader duplicate semantics, and direct media URL format.
- An approved isolated nonpublishing destination and confirmed permissions.
- An approved atomic durable ledger and single-writer lease.
- A supported cloud scheduler that invokes this persistent skill.
- Dinamani feed URLs and republication rights.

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

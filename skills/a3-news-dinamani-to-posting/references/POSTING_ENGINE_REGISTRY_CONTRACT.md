# Posting Engine Registry Contract — V1.3

## Latest live destination evidence (2026-12-09)

- The existing production workbook was read authenticated and read-only. Its title is `MT_CONTENT_REGISTRY`, its spreadsheet ID matches the owner-supplied ID, `Sheet1` has gid `1370093261`, and the A:I headers match the contract below.
- The live registry contains zero data rows. No existing ID collision check or dispatch behavior can be inferred from an empty sheet.
- The connected Drive search found no accessible Apps Script named Posting Engine and no Apps Script full-text match for `MT_CONTENT_REGISTRY`; only the A3 ledger script was found among A3-named scripts.
- No production write was made. The actual consumer, account registry, downstream media fetch identity, shared allocator, accepted status semantics, and dispatch hold remain unverified.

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

The ID, tab, gid, and headers now have authenticated read-only metadata and values evidence. No write was attempted.

## Authoritative writer format

| Column | V1.1 rule |
|---|---|
| A `POST_ID` | Globally sequential `POST_001`, `POST_002`, …; use at least three-digit padding, then natural width (`POST_1000`). Never reuse IDs or assume this skill is the only writer. Allocation must be atomic and shared with every other PE writer. |
| B `PE_ACCOUNT_ID` | `ACC_01` MT Instagram; `ACC_02` MT Facebook; `ACC_03` NAE Instagram; `ACC_04` NAE Facebook. Owner-confirmed mapping; live registry/consumer readback is still required. |
| C `MEDIA_LINK` | Actual consumer-retrievable image download URL after Drive upload and byte readback. Verify from the consumer access path. `webViewLink` is not presumed valid; do not fabricate a download URL. |
| D `CAPTION` | Detailed, original Tamil factual account with the single suffix `Source: Dinamani`. |
| E `HASHTAGS` | Exactly three relevant, nonmisleading topical hashtags. |
| F `MUSIC` | Blank. |
| G `STATUS` | The latest owner instruction requests uppercase `REEL`. Its consumer meaning remains unknown. Verify whether it is a workflow token or a media-type/router value, then prove that the consumer accepts static PNGs. If `REEL` routes to a video-only API, stop and propose a minimum consumer change for approval. Historical isolated pilot rows remain lowercase `reel` and do not verify production behavior. |
| H `COMPLETED_AT` | Blank; PE consumer owned. |
| I `COMPLETION_EVIDENCE` | Blank; PE consumer owned. |

## Safety and implementation

`scripts/sheets_adapter.py` hard-blocks the production spreadsheet ID before writes. The isolated pilot writer remains restricted to a disconnected owner-attested target and keeps the existing lowercase pilot token. `scripts/posting_engine_adapter.py` can serialize uppercase `REEL` candidate rows only after the live status, static-PNG, account mapping, media URL, shared sequential allocator, and dispatch-hold evidence gates pass. It has no production registry write method. The test adapter reconciles complete rows, refuses partial/ambiguous state, and leaves columns F, H, and I blank.

`scripts/handoff_gate.py` creates local row candidates and date-scoped provisional IDs for private tests. `scripts/news_skill_orchestrator.py` executes the independent News Skill handoff after its own readiness and ledger gates. It never invokes the PE or publishes. Tests use fake services and prove local validation and fail-closed behavior, not the actual Posting Engine consumer.

## Unverified consumer facts

The repository contains no PE reader, consumer, dispatch, trigger, or registry source. The authenticated live workbook proves its current identity, headers, and empty data range, but account mapping, global `POST_ID` uniqueness scope, `REEL` image compatibility, dispatch cadence, duplicate handling, failure behavior, and direct media URL contract remain unverified. Do not write test rows to the production sheet.

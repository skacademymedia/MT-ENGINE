# Posting Engine Registry Contract — V1.1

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

`scripts/sheets_adapter.py` hard-blocks the owner-reported production spreadsheet ID before network access. A pilot writer additionally requires a distinct isolated target, evidence it cannot publish, exact headers, exact account IDs, `reel` static-image compatibility, sequential allocator, media URL semantics, and exact readback. It reconciles complete existing rows, refuses partial/ambiguous state, and never sets columns F, H, or I.

`scripts/handoff_gate.py` creates only local row candidates. `scripts/orchestrator.py` calls an injected pilot interface after readiness and ledger gates; no live provider is configured. Tests use fake services and prove local validation and fail-closed behavior, not the actual Posting Engine consumer.

## Unverified consumer facts

The repository contains no PE reader, consumer, dispatch, trigger, or registry source. The live registry metadata and rows, account IDs, `POST_ID` global uniqueness scope, `reel` image compatibility, dispatch cadence, duplicate handling, failure behavior, and direct media URL contract are unknown. No safe isolated PE target was provided or discovered. Do not write test rows to the production sheet.

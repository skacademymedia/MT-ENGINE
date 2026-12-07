# Posting Engine Consumer Contract Verification — V1.1

**Status:** Owner format captured and enforced in code; actual consumer contract not verified. No production or pilot registry write occurred.

## Owner-specified contract

- Spreadsheet: `130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4`, tab `Sheet1`, gid `1370093261`.
- Exact A:I header order: `POST_ID | PE_ACCOUNT_ID | MEDIA_LINK | CAPTION | HASHTAGS | MUSIC | STATUS | COMPLETED_AT | COMPLETION_EVIDENCE`.
- Account mapping: `ACC_01` MT Instagram; `ACC_02` MT Facebook; `ACC_03` NAE Instagram; `ACC_04` NAE Facebook.
- Sequential global IDs: `POST_001` onward, unique across all PE writers.
- Caption has one `Source: Dinamani` suffix and three hashtags. Column F blank, G `reel`, H/I blank.
- `MEDIA_LINK` must download the exact PNG from the consumer path; a Drive view URL is insufficient unless proven.

## Evidence assessment

| Contract item | Result | Evidence |
|---|---|---|
| Spreadsheet identity, tab, gid | Owner supplied | No live metadata readback; ADC invalid and unauthenticated read returned 403. |
| A:I headers and current rows | Unknown | No authenticated workbook access; no write. |
| Four account IDs and brand/platform mapping | Owner decision | No live account registry/consumer readback. |
| `POST_###` grammar | Implemented as requested | Local formatter/parser tests cover `POST_001`, `POST_999`, and `POST_1000`; no proof that every other PE writer shares its allocator. |
| `STATUS=reel` for static PNG | Unknown / hard gate | No consumer source in repository and no isolated consumer to test. Code refuses an unverified pilot contract. |
| Media URL retrieval | Unknown / hard gate | No consumer access path; no actual Drive asset upload. Code refuses to equate `webViewLink` with a direct image URL. |
| Dispatch cadence/duplicate handling | Unknown | No PE reader, trigger, dispatch source, or safe target discovered. |
| Completion and music columns | Enforced in candidate rows | Offline tests assert F/H/I are blank; no live write. |

## Repository discovery and disposition

The selected repository contains no PE reader/consumer, account registry, dispatcher, schedule trigger, schema source, or source proving global ID allocation. The production registry ID is hard-rejected by `sheets_adapter.py` before network access. The isolated pilot writer requires a separate proven nonpublishing destination and exact readback. Do not insert test data into the production sheet.

## Required evidence to clear

Provide read-only access to the PE consumer and account registry plus an isolated no-dispatch test path. Verify static-image compatibility of literal `reel`, consumer-side media download, exact headers, duplicate handling, dispatch hold, and all-writer ID allocation before any pilot append.

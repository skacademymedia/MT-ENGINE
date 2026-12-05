# A3 NE Posting Engine Handoff Contract V1.0

Owner-specified target: spreadsheet `130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4`, `Sheet1` / gid `1370093261`, columns A:I: `POST_ID`, `PE_ACCOUNT_ID`, `MEDIA_LINK`, `CAPTION`, `HASHTAGS`, `MUSIC`, `STATUS`, `COMPLETED_AT`, `COMPLETION_EVIDENCE`.

The owner prompt reports prior read-only observations; live state was not independently verified here. No writes were attempted. The browser's Google Sheets request failed with `ERR_TUNNEL_CONNECTION_FAILED`; there is no Sheets connector. Status values, ID grammar, account registry, scheduling semantics, protected ranges, writer/consumer logic, and safe test mechanism are unknown. Do not guess them. Do not add columns or treat `COMPLETED_AT`/`COMPLETION_EVIDENCE` as builder fields.

The prompt's intended mapping is ACC_01/02 to MT and ACC_03/04 to NAE. This is not verified against the PE account registry. `handoff_gate.py` stages four deterministic candidate IDs for offline testing only; the `A3-` grammar is unapproved and must not be written. There is no registry writer or Google API operation in this package.

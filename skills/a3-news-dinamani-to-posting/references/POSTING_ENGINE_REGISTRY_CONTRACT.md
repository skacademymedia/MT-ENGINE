# Posting Engine Registry Contract

## Destination named by owner

Spreadsheet ID: `130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4`; tab `Sheet1`, gid `1370093261`; headers reported in the owner prompt as `POST_ID`, `PE_ACCOUNT_ID`, `MEDIA_LINK`, `CAPTION`, `HASHTAGS`, `MUSIC`, `STATUS`, `COMPLETED_AT`, `COMPLETION_EVIDENCE` (A:I).

The continuation prompt reports that the engineering discussion verified these headers and found empty data rows. The current executor has not made a live readback: the running Cloud revision is still the original restricted revision and no Sheets connector is exposed. Current rows, data validation, protections, writer rules, and consumer behavior therefore remain unverified here.

## Unresolved, do not guess

- Whether the registry accepts all four account IDs `ACC_01`–`ACC_04` and maps them to the stated brands/platforms.
- Exact `POST_ID` syntax and uniqueness scope. `handoff_gate.py` creates stable *candidates* for local comparison only; they are not confirmed valid IDs.
- Exact `STATUS` token and transition semantics. No value is written or proposed.
- Whether the engine queues records and when it publishes. The sheet has no scheduling-time column; no per-row posting times are invented.
- Write authorization, atomicity, readback access, and the supported safe/nonpublishing intake path.
- Whether one malformed/partial four-row group can dispatch. Partial or uncertain readback must be held and reconciled.

## Adapter status

`scripts/sheets_adapter.py` now implements authenticated metadata/header readback and a gated isolated-pilot append with readback. It hard-rejects the production spreadsheet ID and refuses writes unless a verified isolated target, hold status, account mapping, ID grammar, and media URL semantics are supplied. It has only been tested with offline fakes. It does not implement the production writer.

## Safe intended row grouping

If the authoritative contract confirms the mappings, the staged group is ACC_01 + ACC_02 using one MT media URL, and ACC_03 + ACC_04 using one NAE media URL, with the same factual caption unless the consumer requires an approved narrow variant. `COMPLETED_AT` and `COMPLETION_EVIDENCE` are reserved for the PE consumer. No production writer is implemented.

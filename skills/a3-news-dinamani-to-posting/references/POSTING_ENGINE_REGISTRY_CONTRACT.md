# Posting Engine Registry Contract

## Destination named by owner

Spreadsheet ID: `130UarXIOs1UUDbIjBL83HrUCPuVLGWmE_x7igrrEjd4`; tab `Sheet1`, gid `1370093261`; headers reported in the owner prompt as `POST_ID`, `PE_ACCOUNT_ID`, `MEDIA_LINK`, `CAPTION`, `HASHTAGS`, `MUSIC`, `STATUS`, `COMPLETED_AT`, `COMPLETION_EVIDENCE` (A:I).

These are prompt-provided prior observations, not a live readback in this run. Google Sheets was not reachable from the browser (Chrome reported `ERR_TUNNEL_CONNECTION_FAILED`), and no Sheets connector is present. Current rows, data validation, protections, writer rules, and consumer behavior are therefore unverified.

## Unresolved, do not guess

- Whether the registry accepts all four account IDs `ACC_01`–`ACC_04` and maps them to the stated brands/platforms.
- Exact `POST_ID` syntax and uniqueness scope. `handoff_gate.py` creates stable *candidates* for local comparison only; they are not confirmed valid IDs.
- Exact `STATUS` token and transition semantics. No value is written or proposed.
- Whether the engine queues records and when it publishes. The sheet has no scheduling-time column; no per-row posting times are invented.
- Write authorization, atomicity, readback access, and the supported safe/nonpublishing intake path.
- Whether one malformed/partial four-row group can dispatch. Partial or uncertain readback must be held and reconciled.

## Safe intended row grouping

If the authoritative contract confirms the mappings, the staged group is ACC_01 + ACC_02 using one MT media URL, and ACC_03 + ACC_04 using one NAE media URL, with the same factual caption unless the consumer requires an approved narrow variant. `COMPLETED_AT` and `COMPLETION_EVIDENCE` are reserved for the PE consumer. No writer is implemented.

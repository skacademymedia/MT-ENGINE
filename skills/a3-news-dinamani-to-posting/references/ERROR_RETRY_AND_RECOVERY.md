# Error, Retry, and Recovery Contract

- Every story key is deterministic from operating date and canonical identity. Every account candidate is deterministic from that identity and account. The candidate format is provisional until the Posting Engine confirms its ID grammar.
- Before a production upload or append, query the durable ledger and provider by the same logical key. After success, verify the saved resource and record provider IDs.
- A timeout after upload/append is an uncertain mutation. Reconcile by deterministic key and provider ID; do not retry under a new name or ID. If absence cannot be proved, hold for owner recovery.
- An incomplete four-account readback is held. Do not mark the group accepted unless the PE contract defines a supported gate or all rows are safely reconciled.
- Do not change existing status values or mark completion. No `STATUS` semantics are verified.
- Image/template/hash/font/fit errors are terminal for that asset until a bounded, documented correction. No corrupt image is handed off. The exact retry ceiling from the missing approved loader remains unresolved; do not retry paid services.
- Missed or delayed triggers do not increase the daily allowance. Retries reuse the original logical run/story identities.
- Production mode fails closed while external connectors and shared ledger are absent.

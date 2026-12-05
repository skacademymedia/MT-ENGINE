# A3 NE Cloud Automation and State Contract V1.0

Desired daily local triggers: T1 09:00, T2 13:00, T3 18:00, T4 21:00 in `Asia/Kolkata`. All share one maximum of five unique topics per IST day. Runs require deterministic identities, a durable shared ledger, atomic lease, and reconciliation across retries/restarts.

Current Cloud environment status is running. This session exposes environment status and onboarding configuration tools but no scheduled-task creation API, Google Drive/Sheets integration, or durable shared store. No automation was created. Do not count a local timer, ChatGPT reminder, schedule string, or skill folder as cloud execution.

The production ledger must persist date+topic fingerprints, source provenance, slot/run state, assets, media URLs, deterministic PE rows/readbacks, quota, uncertain external mutations, and reconciliation state. Local files/SQLite can support offline unit tests only and are not suitable as the production source of truth for independent invocations.

Use an actually supported cloud executor that attaches this skill and secure Google access. Keep schedules disabled until cloud-runtime tests, isolated PE pilot, and explicit owner go-live authorization. See package reference for the full gate.

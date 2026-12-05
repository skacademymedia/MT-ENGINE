# Cloud Trigger and State Contract

## Desired trigger slots

| Slot | Time | Timezone |
|---|---:|---|
| T1 | 09:00 | Asia/Kolkata |
| T2 | 13:00 | Asia/Kolkata |
| T3 | 18:00 | Asia/Kolkata |
| T4 | 21:00 | Asia/Kolkata |

All four slots share one five-story daily quota and the same rules. Each invocation needs a stable `run_id`, operating date derived from current IST, and a single-writer lease.

## Current evidence and limits

The current Cloud environment is running on published source revision `...cecfgver_6b1442c06ad08193893812864d05acb0`. Draft revision 5 contains the Google/Dinamani allowlist and repository pin but is unpublished. Available tools can read/update drafts but cannot publish, promote, apply the network change, or create a new task. No cloud scheduler, scheduled-task creator, Google Drive/Sheets connector, or durable shared-state service is exposed in this session. No schedules, task IDs, trigger invocation, or cross-session ledger have been created or verified. A local filesystem or SQLite file would not prove state shared across four independent cloud sessions and is not used as a production ledger.

## Required ledger contract

Before production, provide an owner-approved durable store with atomic transactions or a verified single-writer mechanism. It must persist `(IST date, canonical story fingerprint)`, run/slot state, selected/terminal state, both brand asset IDs and final URLs, four deterministic candidate post IDs and acknowledgements, daily unique-story count capped at five, uncertain mutations, retry/reconciliation decisions, and owner-only recovery. The historical Broker lock alone is insufficient unless its atomicity and authorization are verified. No new backend is provisioned by this package.

## Schedule gate

Use a supported cloud executor that actually attaches this skill, secure connectors, Tamil image runtime, and the shared ledger. Four local schedules or one verified four-occurrence schedule are acceptable. Do not substitute laptop jobs, chat reminders, the unfinished n8n engine, or an unapproved always-on server. Keep schedules disabled until integration pilot and explicit owner go-live authorization.

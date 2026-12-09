# Cloud Trigger and State Contract — V1.4

## Owner-specified schedule

| Slot | Time | Timezone |
|---|---:|---|
| T1 | 09:00 | Asia/Kolkata |
| T2 | 13:00 | Asia/Kolkata |
| T3 | 18:00 | Asia/Kolkata |
| T4 | 21:00 | Asia/Kolkata |

The owner reports one existing paused ChatGPT task named `A3 News Engine Four Daily Slots`. Do not create a duplicate, change it, or activate it. This task's tools expose no Codex schedule creation, lookup, binding, history, or activation API. The automation's identity, current state, four time triggers, runtime connection, prompt, overlap/retry behavior, and permissions are not independently verified.

## Current Cloud evidence

On 2026-12-09 the selected environment was connected and running with current observed spec revision 41. Restricted egress is enforced for the approved Dinamani and Google hosts. Runtime bindings for both OAuth values, the ledger deployment, private pilot folders, and isolated Sheet were reported ready by environment status and exercised by authenticated Google/Apps Script calls. The shell had no `A3_NE_COPY_PROVIDER`; Codex-native artifact mode completed without it. These facts establish runtime readiness for this interactive turn. They do not establish that any scheduled task is attached to this environment.

## Required shared ledger

The deployed Apps Script `LockService` ledger was live-verified for News Engine story quota, leases, idempotency, and recovery. On 2026-12-09 it reports five accepted stories and no uncertainty; the fifth-story quota is full. It does not provide the Posting Engine's globally shared `POST_ID` allocator and does not authorize production registry rows. Each Codex invocation must read the current ledger state and stop at five without a new story reservation.

`scripts/ledger_contract.py` describes the required state. Local SQLite remains test-only and cannot substitute for the live shared story ledger or any Posting Engine ID allocator.

## Schedule binding and activation gates

Before scheduling, a supported Codex-native scheduled-task surface must prove that it can launch the actual Codex agent with this exact workspace, repository branch/commit, skill, Google bindings, and execution history. A controlled trigger must confirm editorial reasoning, Python use, ledger access, and nonpublishing outputs. No such scheduling or task-binding API is exposed in the current tool set, and this task did not attempt to create or modify a schedule. Do not substitute reminders, messages, local timers, GitHub Actions, n8n, or another external runner.

Keep any existing automation and public posting controls unchanged until source rights, actual Posting Engine contract, shared production ID allocator, dispatch hold, and a genuine Codex scheduled execution all pass. A separate owner go-live authorization remains required after acceptance.

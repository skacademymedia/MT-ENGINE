# Cloud Trigger and State Contract — V1.2

## Owner-specified schedule

| Slot | Time | Timezone |
|---|---:|---|
| T1 | 09:00 | Asia/Kolkata |
| T2 | 13:00 | Asia/Kolkata |
| T3 | 18:00 | Asia/Kolkata |
| T4 | 21:00 | Asia/Kolkata |

The owner says one paused ChatGPT task already contains these four triggers: `Automation_383b60619d848191b8396604d2464b10`. Do not create a duplicate, change it, or activate it. Current tools expose no automation lookup or binding API, so its existence, pause state, runtime connection, prompt, overlap/retry behavior, and permissions are not independently verified.

## Current Cloud evidence

The current selected environment is connected and running; its observed spec revision matches revision 7. Its source and latest-published version are the same version, ending `cecfgver_6b16a3fa6c288193af4394171febf626`. Restricted egress is enforced and includes Dinamani, Drive (including the observed `drive.usercontent.google.com` redirect), Sheets, Google API, and OAuth hosts, plus the package-manager preset. The status lists no runtime variables, secrets, or outbound identities. The process credential file is readable but has no recognized ADC type. Authenticated adapters fail with `DefaultCredentialsError`; unauthenticated Sheets/Drive metadata returns HTTP 403.

Published revision 7 is effective and contains the Drive redirect host. It still has no provider binding for the required Google identity, shared ledger, or schedule execution. No later config publication is needed solely for the current Drive redirect.

## Required shared ledger

Production requires an approved service with atomic transactions or a verified single-writer lease shared by every invocation and every PE ID writer. Persist `(IST date, canonical event fingerprint)`, run/slot identity, quota reservations, source digests, image hashes, Drive file IDs and media checks, sequential ID leases, dispatch journal, readback, uncertain outcomes, and reconciliation decisions. Cap unique stories at five per IST date, with up to two PNGs and four PE rows per story.

`scripts/ledger_contract.py` defines required methods/capabilities. The local SQLite fixture demonstrates concurrency, daily cap, sequential IDs, idempotency, restart persistence and uncertainty holds inside tests only. It explicitly advertises that it is not shared between Cloud invocations and does not coordinate with other PE writers. It cannot satisfy production P06.

## Schedule binding and activation gates

The existing automation must be read back and shown to be paused, with all four owner-specified times, and to invoke this exact skill in a Cloud environment that has the verified Google identity, approved ledger, isolated pilot provider, and correct code version. Demonstrate stable IDs, IST clock, nonoverlap/retry behavior, and no duplicate queueing. No schedule lookup/binding API is exposed. ChatGPT UI access from the Cloud browser returned `ERR_TUNNEL_CONNECTION_FAILED`, and follow-up inspection was denied by security policy. If direct skill invocation is unsupported, record the supported bridge for owner review rather than inventing a capability.

Keep the existing task paused and public publishing disabled until source rights, live provider checks, image and PE compatibility, isolated nonpublishing end-to-end pilot, shared-ledger recovery and schedule binding all pass. Separate owner go-live authorization is required after acceptance.

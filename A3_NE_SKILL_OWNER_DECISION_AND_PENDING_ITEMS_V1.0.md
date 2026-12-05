# A3 NE Skill Owner Decisions and Pending Items V1.0

The checkout was empty/unborn and `origin` initially had no `main` ref. The new skill and reports are now committed and pushed to `skacademymedia/MT-ENGINE` `main`. The prompt's referenced loaders, environment documents, News Engine/Broker code, and Posting Engine consumer sources are still not present in the workspace.

## Minimal owner inputs needed to proceed beyond the safe offline build

1. **Source rights + feed source of truth:** provide the approved Dinamani RSS inventory and the specific license/permission or legal basis for derivative public posts, including attribution requirements. Until then, no public outputs.
2. **Posting Engine contract:** provide current consumer documentation/read-only access evidence for this workbook: accepted account IDs/mapping, exact `POST_ID` format/uniqueness scope, allowed incoming `STATUS`, queue/publish behavior, and a truly isolated/nonpublishing pilot path. Do not send test rows to the live registry.
3. **State and scheduler:** identify the already approved atomic durable ledger/lease and a cloud scheduler that invokes the persistent skill with Google connectors. If none exists, choose an approved minimal platform/resource. No new backend or always-on service has been provisioned.
4. **Canonical source material:** attach or point to the approved News Engine loaders, environment documents, Broker rules, and Posting Engine source/consumer contracts so the remaining integrations can be grounded in the actual system.

### Copy/paste question for the News Engine engineering assistant

“Please return source paths and current authoritative read-only evidence for: (a) Dinamani RSS URLs and approved reuse/attribution rights; (b) MT_CONTENT_REGISTRY's four-account intake, POST_ID grammar, allowed STATUS, dispatch/scheduling behavior and safe isolated pilot; (c) approved durable quota/lock/journal implementation; and (d) a cloud executor/API that runs a persistent Codex skill at 09:00/13:00/18:00/21:00 Asia/Kolkata. Explicitly identify unknowns; do not infer contracts.”

No ChatGPT or engineering-assistant connector was available, so no separate conversation was initiated.

# Isolated Real Pilot Report — V1.1

**Disposition:** `BLOCKED_BEFORE_EXTERNAL_MUTATIONS`  
**Run ID:** `v11-pilot-final`  
**Public posts:** 0  
**Drive uploads / PE rows:** 0 / 0

## Preflight result

`NONPUBLISHING_PILOT` exited with code 5 and reported:

1. No live `PilotServices` provider is configured.
2. ADC identity is invalid; authenticated Drive/Sheets access is unavailable.
3. Original template bytes and measured safe areas are not verified.
4. No proven isolated nonpublishing Drive folder or PE test target is configured.
5. PE consumer media URL semantics and static-image handling of `STATUS=reel` are unverified.
6. No approved cross-task shared atomic ledger or global sequential allocator is connected.

The mode exited before any external side effect. No real Drive upload, registry append, paid API call, or social publish was attempted.

## What the software pilot proves

The dependency-injected orchestrator has an offline acceptance test using fake services: it validates a Tamil caption with one source acknowledgment and exactly three hashtags, renders headline-only brand assets through a fake renderer, computes their byte hashes, simulates two uploads, builds four exact rows, checks the isolated target contract, records ledger transitions and readback, and reports zero public posts. This is integration wiring evidence only. Fake URLs/assets/sheets are not live service evidence.

Actual source RSS read-only testing is separately reported in `LIVE_API_READBACK_REPORT.md`. It proves feed availability, not image rights or permission to publish.

## Next safe pilot sequence

After valid ADC and read-only metadata checks: verify exact source template hashes and safe areas; obtain a dedicated nonpublic Drive folder and isolated no-dispatch PE target; prove consumer image URL behavior and `reel` compatibility; connect the approved shared ledger and all-writer ID allocator; then run one story with exact upload and four-row byte/value readback. Keep rights and public publishing gates separate. Do not use the production registry as a test path.

## Current task recheck — 2026-12-07

Run `resumed-isolated-pilot` again exited 5 with the same six preflight blockers listed above and reported zero external side effects and zero public posts. The separate `AUTHORIZED_PRODUCTION` gate exited 3 with zero side effects because go-live authorization, rights, shared state, PE consumer behavior, and scheduled execution binding remain unverified. No real upload, registry write, schedule change, or public post occurred.

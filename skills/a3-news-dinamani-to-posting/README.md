# A3 Dinamani News Skill

The V1.3 News Skill path independently reads the official Dinamani `stories.rss` feed, filters and deduplicates source-supported Tamil Nadu public-interest stories, obtains original Tamil copy with claim verification, renders two headline-only branded PNGs, uploads them to private Drive pilot folders, and stages four account rows in a disconnected nonpublishing A:I test Sheet. It caps unique reservations at five stories per Asia/Kolkata date with an Apps Script `LockService` ledger. It does not publish, poll the Posting Engine, or claim PE media/status compatibility or production `POST_ID` uniqueness.

## Runtime

- Python 3.12 or newer
- Pillow 13.0.0, google-auth 2.63.3 and Requests 2.34.2 (see `requirements.lock`)
- Pillow built with FreeType and RAQM/HarfBuzz/FriBidi
- Noto Sans Tamil is used through `fc-match` or an explicit `A3_NE_TAMIL_FONT_PATH`
- The Apps Script project under `apps_script/` must be deployed as an owner-only API executable and bound to a dedicated private ledger spreadsheet
- Two separate refreshable Google authorized-user OAuth credentials must be entered through secure Cloud environment settings; client ID/secret JSON alone is rejected

## Run modes

```sh
python3 -m unittest discover -s tests -v
python3 scripts/run_once.py --mode DRY_RUN --fixture tests/fixtures/dinamani_sample.xml --slot T1 --run-id offline-T1
python3 scripts/run_once.py --mode LIVE_READ_ONLY --feed-manifest references/dinamani_feeds.json --slot T4 --run-id live-read-T4
python3 scripts/run_once.py --mode NONPUBLISHING_PILOT --feed-manifest references/dinamani_feeds.json --slot T1 --run-id isolated-T1 --services-factory live_provider_factory:create_news_skill_pilot_services
python3 scripts/run_once.py --mode AUTHORIZED_PRODUCTION --slot T1 --run-id production-T1
```

`DRY_RUN` parses the synthetic fixture. `LIVE_READ_ONLY` contacts only the exact approved Dinamani RSS URL and emits counts plus a fingerprint-set digest. `NONPUBLISHING_PILOT` requires OAuth bindings, verified template-library and PE-workbook read access, private test folders, a disconnected test Sheet, the deployed durable ledger, and a trusted original-copy provider that verifies every factual claim against RSS evidence. Its isolated IDs use a deterministic date-scoped `POST_9YYYYMMDD01` range; candidate Drive download links are not evidence of PE compatibility. Success is `NEWS_SKILL_PILOT_ACCEPTED__PE_CONSUMER_PENDING`. `AUTHORIZED_PRODUCTION` remains disabled by a code-controlled gate.

See [`references/V1.3_LIVE_SETUP_AND_LEDGER.md`](references/V1.3_LIVE_SETUP_AND_LEDGER.md) for the secure setup path and [`A3_NE_V1_3_OWNER_ONLY_ACTIONS.md`](../../A3_NE_V1_3_OWNER_ONLY_ACTIONS.md) for exact external actions still required.

## Current V1.3 verification

- 75 Python tests pass, including the prior 63-test V1.2 baseline and new V1.3 OAuth-binding, Apps Script contract, pending-recovery, nonpublishing handoff, provisional-ID, and exact-feed tests.
- A local Node mock simulation exercised the exact Apps Script source for ping, overlap lease, five-story cap, duplicate idempotency, state readback, and stale-fence rejection. It does not substitute for a deployed Google ledger readback.
- Live Dinamani RSS read on 2026-12-07 at 21:51 IST parsed 32 items; 31 had usable approved RSS bodies and one was rejected for missing `content:encoded` content. No article pages were fetched and there were no external side effects.
- A real factory-backed nonpublishing pilot attempt failed closed with `GoogleCredentialBindingError`; no Drive upload or Sheet write occurred.
- Real Google metadata/readback, Drive uploads, Apps Script deployment, durable persistence across cloud restarts, and actual ChatGPT scheduled execution remain unverified because the current runtime has no usable OAuth binding, isolated resource configuration, or schedule/skill-binding interface.

Historical V1.2 reports and consolidated archives remain available at the repository root; they record prior template-byte and Cloud configuration evidence. V1.3 supersedes earlier preferences where specified, especially the private test-sheet handoff and the separate PE consumer gate.

The complete historical archive plus current V1.3 acceptance and owner-action reports is [`A3_NE_CONSOLIDATED_REPORTS_V1.3.md`](../../A3_NE_CONSOLIDATED_REPORTS_V1.3.md).

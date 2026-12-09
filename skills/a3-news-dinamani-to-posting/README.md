# A3 Dinamani News Skill

The News Skill reads only the official Dinamani `stories.rss` feed and its `content:encoded` bodies. Codex performs editorial judgment and Tamil drafting in its own agent context; the Python path validates a source-bound Codex artifact and provides deterministic rendering, private Google integration, and shared-ledger coordination. A private, disconnected pilot can stage four provisional rows per story. Public posting, production registry writes, and unattended scheduling remain separately gated.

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
python3 scripts/run_once.py --mode NONPUBLISHING_PILOT --feed-manifest references/dinamani_feeds.json --slot T1 --run-id codex-native-T1 --services-factory live_provider_factory:create_news_skill_pilot_services --codex-editorial-artifact /path/to/codex-editorial.json --codex-image-review /path/to/codex-image-review.json
python3 scripts/run_once.py --mode AUTHORIZED_PRODUCTION --slot T1 --run-id production-T1
```

`DRY_RUN` parses the synthetic fixture. `LIVE_READ_ONLY` contacts only the exact approved Dinamani RSS URL and emits counts plus a fingerprint-set digest. `NONPUBLISHING_PILOT` requires OAuth bindings, verified template-library and PE-workbook read access, private test folders, a disconnected test Sheet, and the deployed durable ledger. Codex-native runs pass editorial JSON without requiring `A3_NE_COPY_PROVIDER` or another model service. The adapter binds the artifact to exact RSS source identity and cited excerpts. Live uploads require Codex to inspect private preview PNGs and submit hash-bound visual approvals before reservation. Isolated IDs use a deterministic date-scoped `POST_9YYYYMMDD01` range; candidate Drive download links are not evidence of PE compatibility. A full five-story daily quota returns `DAILY_QUOTA_EXHAUSTED` without reserving another story. `AUTHORIZED_PRODUCTION` remains disabled by a code-controlled gate.

See [`references/V1.3_LIVE_SETUP_AND_LEDGER.md`](references/V1.3_LIVE_SETUP_AND_LEDGER.md) for the secure setup path and [`A3_NE_V1_3_OWNER_ONLY_ACTIONS.md`](../../A3_NE_V1_3_OWNER_ONLY_ACTIONS.md) for exact external actions still required.

## Latest verified baseline

- The accepted V1.4 recovery commit and five-story private pilot are preserved in the recovery branch and archive. The live Asia/Kolkata ledger reports five accepted stories for 2026-12-09; this checkout's pipeline now returns `DAILY_QUOTA_EXHAUSTED` before any additional reservation.
- On 2026-12-09, the authenticated production registry was read without mutation. Its title, spreadsheet ID, `Sheet1`/gid `1370093261`, and exact A:I headers match the owner-supplied identity; it contains zero data rows. The actual consumer, accepted `STATUS=REEL` semantics, media download path, shared sequential allocator, and dispatch hold remain unverified.
- A Codex-native artifact schema and provider adapter are available in `scripts/codex_editorial.py`. No external model endpoint is required when the artifact is supplied; source mismatch or missing evidence rejects the item before reservation.
- No Codex task scheduling, run-binding, history, or activation API is exposed to the current task's tools. The owner-reported automation remains untouched and unverified.
- Source reuse rights remain unverified. No production registry write, scheduler activation, or public post is authorized or performed.

Historical V1.2/V1.3 reports and consolidated archives remain available at the repository root; they record earlier tests and configuration evidence. The V1.4 final acceptance package in the workspace records the latest private pilot and live ledger readbacks. See `references/CODEX_EDITORIAL_EXECUTION.md` for the complete stdin artifact format and direct-Codex execution instructions.

The complete historical archive plus current V1.3 acceptance and owner-action reports is [`A3_NE_CONSOLIDATED_REPORTS_V1.3.md`](../../A3_NE_CONSOLIDATED_REPORTS_V1.3.md).

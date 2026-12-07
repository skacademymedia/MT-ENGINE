# A3 Dinamani News Skill

This skill implements the guarded A3 News Engine pipeline in the existing `MT-ENGINE` repository. V1.1 adds a dependency-injected end-to-end pilot orchestrator, strict owner-format caption and row validation, a shared-ledger contract, and a test-only SQLite recovery fixture. The production services themselves are not available in this runtime, so live writes and public publishing remain blocked.

## Runtime

- Python 3.12 or newer
- Pillow 13.0.0, google-auth 2.63.3, Requests 2.34.2 (see `requirements.lock`)
- Pillow built with FreeType and RAQM/HarfBuzz/FriBidi
- Noto Sans Tamil currently available at `/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf`

## Safe run modes

```sh
python3 -m unittest discover -s tests -v
python3 scripts/run_once.py --mode DRY_RUN --fixture tests/fixtures/dinamani_sample.xml --slot T1 --run-id offline-T1
python3 scripts/run_once.py --mode LIVE_READ_ONLY --feed-manifest references/dinamani_feeds.json --slot T1 --run-id live-read-T1
python3 scripts/run_once.py --mode NONPUBLISHING_PILOT --feed-manifest references/dinamani_feeds.json --slot T1 --run-id isolated-T1
python3 scripts/run_once.py --mode AUTHORIZED_PRODUCTION --slot T1 --run-id production-T1
```

`DRY_RUN` parses the synthetic fixture. `LIVE_READ_ONLY` fetches the versioned Dinamani RSS allowlist and emits counts and a fingerprint-set digest, not source text. `NONPUBLISHING_PILOT` requires verified live providers, template bytes and safe areas, isolated Drive/PE destinations, the `reel` image contract, media URL behavior, and a shared atomic ledger; this runtime has none of those provider bindings and exits blocked. `AUTHORIZED_PRODUCTION` also requires separate go-live authorization and always remains disabled in this build.

## Current evidence and limits

The official Dinamani RSS alternate is `https://www.dinamani.com/stories.rss`; three bounded readbacks on 2026-12-07 returned 31, 30, and 29 valid items, with parser counts matching raw counts. The changing count is normal feed turnover. No article page was fetched. Public republication rights remain unverified after review of the official terms.

The selected Cloud task is current on published revision 3 with enforced restricted egress for Dinamani and Google API hosts. That proves network policy configuration, not Google identity readiness. ADC failed locally because the configured credential target was invalid; an unauthenticated Sheets request returned 403. Original template bytes and Drive folders were not read. The owner-provided template IDs, checksums, dimensions, folders, and PE registry details remain claims until live readback.

The orchestrator is wired through explicit service interfaces and tested using injected fakes. The SQLite fixture under `tests/support/` is intentionally marked nonproduction: it is neither shared across Cloud runs nor coordinated with other Posting Engine writers. No Google uploads, Sheet writes, paid calls, schedule activation, or public posts occurred. See `reports/v1.1/` for the evidence reports and blockers.

The complete V1.1 evidence set and historical V1.0 reports are combined in [`A3_NE_CONSOLIDATED_REPORTS_V1.1.md`](../../A3_NE_CONSOLIDATED_REPORTS_V1.1.md) at the repository root.

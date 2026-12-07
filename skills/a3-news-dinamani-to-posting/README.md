# A3 Dinamani News Skill

This skill implements the guarded A3 News Engine pipeline in the existing `MT-ENGINE` repository. V1.2 wires `run_once` to the dependency-injected pilot orchestrator, records redacted machine and human run reports, journals per-brand upload/readback stages, verifies exact PE rows inside the orchestrator, and restricts Google Drive redirect chains to bounded HTTPS Google hosts. It also records the measured safe regions for the two owner-provided templates and rejects supporting copy in headline artwork. Google identity, the Broker ledger, and PE consumer providers are still unavailable, so the real isolated pilot and all production writes remain blocked.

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

`DRY_RUN` parses the synthetic fixture. `LIVE_READ_ONLY` fetches the versioned Dinamani RSS allowlist and emits counts and a fingerprint-set digest, not source text; missing `content:encoded` bodies are counted and rejected. `NONPUBLISHING_PILOT` can invoke a trusted installed `module.path:factory` only when explicitly supplied; it still requires verified live providers, template bytes and safe areas, isolated Drive/PE destinations, the `reel` image contract, media URL behavior, and a shared atomic ledger. No provider factory is configured here, so pilot mode exits blocked before network or writes. `AUTHORIZED_PRODUCTION` is disabled by a code-controlled gate; an environment or fixture variable cannot enable it.

Any mode can write redacted machine-readable and human-readable run records with `--manifest-out PATH` and `--audit-out PATH`. Files are created with owner-only permissions where supported. Provider response bodies, credentials, signed URLs, and raw append payloads are excluded.

## Current evidence and limits

The official Dinamani RSS alternate is `https://www.dinamani.com/stories.rss`. The final clean-checkout revision 7 read-only run at 18:58 IST parsed 33 items; 32 had usable approved bodies and one empty body was excluded. No article page was fetched. The publisher's terms do not grant this user a republication license; public reuse rights remain unverified.

The latest selected Cloud runtime is current on published spec revision 7 (version ending `cecfgver_6b16a3fa6c288193af4394171febf626`) with enforced restricted egress including `drive.usercontent.google.com`. This proves policy publication, not Google identity readiness. The process credential file has no recognized ADC type; authenticated Drive/Sheets adapters fail with `DefaultCredentialsError`, and unauthenticated metadata reads return 403. The two owner-provided template file IDs were downloaded through bounded Google-owned redirects; their SHA-256 values and 1254×1254 PNG dimensions match `references/templates.json`. Synthetic Tamil headline renders were visually checked. The measured safe regions still need owner review, and authenticated file metadata, template-library membership, and ACLs remain unverified.

The orchestrator is wired through explicit service interfaces and tested using injected fakes, including partial upload recovery and exact readback mismatch holds. The SQLite fixture under `tests/support/` is intentionally marked nonproduction: it is neither shared across Cloud runs nor coordinated with other Posting Engine writers. No Google uploads, Sheet writes, paid calls, schedule changes, or public posts occurred. The 63-test suite passed. See the `A3_NE_V1_2_*` reports at the repository root for the acceptance matrix and owner actions.

The earlier V1.1 evidence and historical V1.0 reports remain combined in [`A3_NE_CONSOLIDATED_REPORTS_V1.1.md`](../../A3_NE_CONSOLIDATED_REPORTS_V1.1.md). The V1.2 acceptance and blocker reports supersede its older environment readbacks.

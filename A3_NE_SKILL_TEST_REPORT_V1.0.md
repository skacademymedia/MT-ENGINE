# A3 NE Skill Test Report V1.0

Run date: 2026-12-05. Scope: offline fixtures only; no paid API, external write, Drive upload, registry append, or social post.

## Environment

- Python 3.12.14
- Pillow 13.0.0
- Pillow RAQM, FreeType, HarfBuzz, FriBidi: available
- Noto Sans Tamil: `/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf`
- Tests: Python `unittest`, 18 executed, 18 passed.

## Commands and outcomes

`python3 -m unittest discover -s skills/a3-news-dinamani-to-posting/tests -v` — PASS, 18 tests.

`python3 skills/a3-news-dinamani-to-posting/scripts/run_once.py --mode DRY_RUN --fixture skills/a3-news-dinamani-to-posting/tests/fixtures/dinamani_sample.xml --slot T1 --run-id offline-T1` — PASS, one synthetic RSS item parsed, body present, disposition `OFFLINE_FIXTURE_PARSED`, `external_side_effects: 0`. Fixture SHA-256: `9c957f787c3e29740d9aef3680e1c04861c2d18fc05936054000b9433cca7afe`.

Production-mode gate test — PASS as a block: exit code 3 and disposition `BLOCKED` because integrations and contracts are not configured.

## Coverage

- RSS 2.0, namespaced `content:encoded` and Tamil text; rejects a non-Dinamani feed host and missing article body.
- Future-dated items and explicitly excluded editorial decisions rejected.
- Same event with tracking query does not consume another topic; five-story cap remains shared across slots/retries. A lock-protected in-memory fixture ledger was raced across four workers and capped at five; this demonstrates offline logic only, not cross-session cloud durability.
- Four staged account candidates reuse the correct brand fixture URLs; incomplete/uncertain readback is held.
- Tamil RAQM rendering fits inside a synthetic safe box; mismatched source hash and overlong text are rejected.
- Fixture runner performs zero external side effects; production mode fails closed.

## Visual artifact

[Synthetic Tamil render](skills/a3-news-dinamani-to-posting/artifacts/synthetic_tamil_render.png) visually shows legible Tamil shaping and safe-box placement on a synthetic navy/gold fixture. It is not the MT or NAE template and is not publication material.

## Not verified

Real Dinamani feeds, reuse rights, exact template bytes/safe zones, Google Drive/Sheets access, PE account/status/ID/queue contract, a durable shared ledger across cloud runs, cloud skill registration, cloud scheduler, integration pilot, and any live publication. The browser's attempt to read the exact supplied registry returned `ERR_TUNNEL_CONNECTION_FAILED`; no Google connector was available.

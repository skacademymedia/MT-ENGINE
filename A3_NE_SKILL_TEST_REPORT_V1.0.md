# A3 NE Skill Test Report V1.0

Run date: 2026-12-06 (Asia/Calcutta). Scope: offline fixtures and mocked Google REST responses only; no paid API call, real Google request, Drive upload, registry append, or social post.

## Environment

- Python 3.12.14
- Pillow 13.0.0
- google-auth 2.63.3; Requests 2.34.2
- Pillow RAQM, FreeType, HarfBuzz, FriBidi: available
- Noto Sans Tamil: `/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf`
- Tests: Python `unittest`, 41 executed, 41 passed.
- A clean virtual environment installed the exact `requirements.lock`; `pip check` passed. The runtime variable `GOOGLE_APPLICATION_CREDENTIALS` was set and its referenced file existed, but neither the file contents nor credentials were read. Cloud environment status reported no bound secret/runtime-variable metadata, and the identity was not exercised.

## Commands and outcomes

`/workspace/.venvs/a3-ne-lock-validation/bin/python -m unittest discover -s skills/a3-news-dinamani-to-posting/tests -v` — PASS, 41 tests.

`python3 -m venv /workspace/.venvs/a3-ne-lock-validation && /workspace/.venvs/a3-ne-lock-validation/bin/python -m pip install --requirement skills/a3-news-dinamani-to-posting/requirements.lock` — PASS with normal TLS verification. The full 41-test suite then passed under that clean environment. `pip check` — PASS, no broken requirements.

`/workspace/.venvs/a3-ne-lock-validation/bin/python skills/a3-news-dinamani-to-posting/scripts/run_once.py --mode DRY_RUN --fixture skills/a3-news-dinamani-to-posting/tests/fixtures/dinamani_sample.xml --slot T1 --run-id blocker-closure-T1` — PASS, one synthetic RSS item parsed, body present, disposition `OFFLINE_FIXTURE_PARSED`, `external_side_effects: 0`. Fixture SHA-256: `9c957f787c3e29740d9aef3680e1c04861c2d18fc05936054000b9433cca7afe`.

Production-mode gate test — PASS as a block: exit code 3 and disposition `BLOCKED` because integrations and contracts are not configured. Live feed mode with the deliberately empty source manifest returns `BLOCKED` before making a request. The exact authorized Google and Dinamani destinations were not contacted: current published Cloud revision 1 has an enforced restricted policy without those destinations. The saved configuration draft remains unpublished.

## Coverage

- RSS 2.0, namespaced `content:encoded` and Tamil text; rejects a non-Dinamani feed host and missing article body.
- Live RSS adapter rejects unlisted URLs, redirects, oversized responses and unexpected content types using injected fake transports.
- Future-dated items and explicitly excluded editorial decisions rejected.
- Same event with tracking query does not consume another topic; five-story cap remains shared across slots/retries. A lock-protected in-memory fixture ledger was raced across four workers and capped at five; this demonstrates offline logic only, not cross-session cloud durability.
- Four staged account candidates reuse the correct brand fixture URLs; incomplete/uncertain readback is held.
- Copy safety validator requires Tamil text and known internal fact IDs, rejects public URLs and long verbatim source spans, and always leaves editorial/rights review required. This is not an implemented or invoked generative copy model.
- Drive adapter tests template SHA/MIME/dimension checks, deterministic upload/readback reconciliation, duplicate reuse, and uncertain mutations with fake sessions. They do not test real Drive access.
- Sheets adapter tests header readback and isolated-pilot gating, rejects the production spreadsheet ID before network access, and holds uncertain append/readback results. They do not test real Posting Engine semantics.
- Template grid-preview helper validates an injected test hash and marks safe-area measurement as unconfirmed; no live branded safe areas are claimed.
- Tamil RAQM rendering fits inside a synthetic safe box; mismatched source hash and overlong text are rejected.
- Fixture runner performs zero external side effects; production mode fails closed.

## Visual artifact

[Synthetic Tamil render](skills/a3-news-dinamani-to-posting/artifacts/synthetic_tamil_render.png) visually shows legible Tamil shaping and safe-box placement on a synthetic navy/gold fixture. It is not the MT or NAE template and is not publication material.

## Not verified

Real Dinamani feeds, reuse rights, exact template bytes/safe zones, Google Drive/Sheets API access, PE account/status/ID/queue contract, a durable shared ledger across cloud runs, cloud skill registration, cloud scheduler, integration pilot, and any live publication. Cloud status shows published revision 1, whose enforced restricted policy lacks the Google and Dinamani destinations; network calls to those services were intentionally not attempted. No live credentials were printed or exercised.

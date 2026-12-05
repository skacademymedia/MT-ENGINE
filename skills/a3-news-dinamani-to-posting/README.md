# A3 Dinamani News Skill

This package implements the safe, offline-verifiable core of the A3 News Engine alternative. It deliberately refuses production handoff until live contracts, cloud state, source rights, and connectors are established.

## Runtime

- Python 3.12 or newer
- Pillow 13.0.0 for image composition
- google-auth 2.63.3 plus Requests 2.34.2 for authenticated Google REST adapters
- Pillow built with FreeType and RAQM/HarfBuzz/FriBidi
- A locally licensed Tamil-capable font; this environment has Noto Sans Tamil at `/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf`

Install with `python3 -m pip install -r requirements.txt`. The environment already has the pinned Pillow release; use a virtual environment for other installations.

## Offline validation

```sh
python3 -m unittest discover -s tests -v
python3 scripts/run_once.py --mode DRY_RUN --fixture tests/fixtures/dinamani_sample.xml --slot T1 --run-id offline-T1
```

The fixture and generated example assets are synthetic. They do not establish live feed provenance, rights, template identity, Drive access, Posting Engine semantics, durable cross-session state, or cloud scheduling. Google API adapters use Application Default Credentials without printing tokens. They have not been invoked because the running Cloud environment is still on the original published network revision.

The live feed reader requires an owner-approved exact URL list in `references/dinamani_feeds.json`. The template manifest records owner-supplied file IDs, checksums, dimensions, and destination folders; this executor has not read the actual template bytes. After a successful read, `scripts/inspect_template.py` creates a coordinate-grid preview for visual safe-area measurement. It does not guess a safe zone. The Tamil drafting prompt works only from internal fact records and keeps every result on editorial/rights hold.

## Production status

Production mode fails closed. The unresolved items and the precise owner inputs are recorded in `A3_NE_SKILL_OWNER_DECISION_AND_PENDING_ITEMS_V1.0.md`. Drive and Sheets REST adapters are implemented and tested with offline fakes; they have not been invoked against Google. No registry write, upload, paid model call, or social post was performed.

# A3 Dinamani News Skill

This package implements the safe, offline-verifiable core of the A3 News Engine alternative. It deliberately refuses production handoff until live contracts, cloud state, source rights, and connectors are established.

## Runtime

- Python 3.12 or newer
- Pillow 13.0.0 for image composition
- Pillow built with FreeType and RAQM/HarfBuzz/FriBidi
- A locally licensed Tamil-capable font; this environment has Noto Sans Tamil at `/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf`

Install with `python3 -m pip install -r requirements.txt`. The environment already has the pinned Pillow release; use a virtual environment for other installations.

## Offline validation

```sh
python3 -m unittest discover -s tests -v
python3 scripts/run_once.py --mode DRY_RUN --fixture tests/fixtures/dinamani_sample.xml --slot T1 --run-id offline-T1
```

The fixture and generated example assets are synthetic. They do not establish live feed provenance, rights, template identity, Drive access, Posting Engine semantics, durable cross-session state, or cloud scheduling.

## Production status

Production mode fails closed. The unresolved items and the precise owner inputs are recorded in `A3_NE_SKILL_OWNER_DECISION_AND_PENDING_ITEMS_V1.0.md`. No external write, upload, registry append, paid model call, or social post is implemented.

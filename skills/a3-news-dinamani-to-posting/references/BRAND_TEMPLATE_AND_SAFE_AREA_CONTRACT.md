# Brand Template and Safe-Area Contract

## Owner-provided identities (not live-read back by this executor)

- `MADURAI_TALK`: Drive file `1kiRFDK40PgAa8IaltSQfltL-Ve0LY3Ag`, original `MT.png`; the artwork says “Maduravoyal Talk”. Preserve the image and canonical account ID as supplied.
- `NEW_AREA_EXPRESS`: Drive file `1X9P_sh6JwnvYtSAlOiiB6xKxR2aBGfCh`, original `NAE.png`.
- The continuation prompt reports both are square 1254×1254 PNGs and provides SHA-256 checksums. These values are in `references/templates.json`. The environment has not downloaded or independently verified the bytes yet. Preserve the original logo, borders, bottom `NEWS UPDATE`, label, and canonical brand mapping.
- Intended generated-image folders: `1dLcWN7P1AcLkf1BgWFcv81XQj_N5Chni` and `1b1uWxbXYq2QhbXCX1OJH7N5OBygi6Hun` respectively. Folder access is unverified.

## Renderer and safe-area inspection

`scripts/drive_adapter.py` retrieves metadata and bytes through authenticated Drive REST, verifies exact ID/MIME/SHA-256/dimensions, and stores the immutable source locally. `scripts/inspect_template.py` verifies the source hash and creates a coordinate-grid preview so a reviewer can measure safe regions from the actual pixels. The code does not infer a safe box from a color heuristic. Record the measured safe and protected boxes only after reviewing the actual templates.

`scripts/compose_brand_image.py` requires the source PNG SHA-256, expected dimensions, measured safe box, protected boxes, and Tamil-capable local font. It uses Pillow RAQM shaping, centers text only inside the supplied safe box, refuses overlap with protected regions, and fails if text does not fit at the minimum readable size. It never edits or writes the original template.

## Production block

The live templates were not accessible from this executor because the published Cloud revision still denies Google hosts. The hash manifest is owner-provided but not independently verified here. Safe areas, protected regions, contrast constraints, and actual brand mapping remain unmeasured. Do not substitute guessed boxes or fixtures for original templates. The image tests use visibly synthetic assets only.

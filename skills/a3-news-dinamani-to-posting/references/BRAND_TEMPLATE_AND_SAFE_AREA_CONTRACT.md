# Brand Template and Safe-Area Contract

## Owner-provided identities (not live-read back)

- `MADURAI_TALK`: Drive file `1kiRFDK40PgAa8IaltSQfltL-Ve0LY3Ag`, original `MT.png`; the artwork says “Maduravoyal Talk”. Preserve the image and canonical account ID as supplied.
- `NEW_AREA_EXPRESS`: Drive file `1X9P_sh6JwnvYtSAlOiiB6xKxR2aBGfCh`, original `NAE.png`.
- Owner specification says both are square 1254×1254 PNGs and instructs preserving the original logo, borders, bottom `NEWS UPDATE`, and label. Actual bytes and dimensions have not been read in this run.
- Intended generated-image folders: `1dLcWN7P1AcLkf1BgWFcv81XQj_N5Chni` and `1b1uWxbXYq2QhbXCX1OJH7N5OBygi6Hun` respectively. Folder access is unverified.

## Renderer

`scripts/compose_brand_image.py` requires the source PNG SHA-256, expected dimensions, measured safe box, and Tamil-capable local font. It checks the source hash and square dimensions, uses Pillow RAQM shaping, centers text only inside the supplied safe box, and fails if the text does not fit at the minimum readable size. It never edits or writes the original template.

## Production block

The live templates were not accessible, so their safe areas, protected regions, hashes, color/contrast constraints, and account mapping cannot be measured. Do not substitute guessed boxes or fixtures for the original templates. The image tests use visibly synthetic plain-color assets only to test renderer behavior; they are not approved brand artwork and are not production examples.

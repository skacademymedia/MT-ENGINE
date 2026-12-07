# Brand Template and Safe-Area Contract — V1.1

## Owner-provided identities

- `MADURAI_TALK`: Drive file `1kiRFDK40PgAa8IaltSQfltL-Ve0LY3Ag`, owner-provided display name `MT.png`; visible brand artwork says “Maduravoyal Talk”. Keep internal brand/account identifier `MADURAI_TALK`.
- `NEW_AREA_EXPRESS`: Drive file `1X9P_sh6JwnvYtSAlOiiB6xKxR2aBGfCh`, owner-provided display name `NAE.png`.
- Owner-provided dimensions and SHA-256 values appear in `references/templates.json`. Drive file IDs, expected dimensions, hashes, brand mapping, and destination folder IDs are not independently confirmed because authorized Google API access failed.

## V1.1 image requirement

Produce two branded square PNGs per unique story, one from each exact original template. Overlay only a concise, source-grounded Tamil headline. The detailed Tamil account belongs in the caption; do not place the article or full caption on the image. Keep all source artwork, logos, labels, borders, and protected regions unchanged.

`scripts/drive_adapter.py` requires an explicit destination contract for an upload, including brand, folder, nonpublic isolation proof and evidence. `scripts/inspect_template.py` creates a coordinate grid from the verified original. `scripts/compose_brand_image.py` requires the exact hash, dimensions, measured safe box, protected boxes, and local Tamil-capable font. It uses Pillow RAQM and fails closed on mismatch, overlap, clipping, or text overflow. No safe-area dimensions are guessed.

## Live status

Owner Drive view URLs returned HTML, and the download endpoint redirected to `drive.usercontent.google.com`, which is outside the current enforced allowlist. ADC is invalid and no original template bytes were obtained. The SHA values and 1254×1254 dimensions remain owner claims; the safe areas and protected regions remain unmeasured. Synthetic render artifacts only validate the shaping path and are not production templates or brand QA.

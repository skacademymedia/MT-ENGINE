# A3 NE Template Composition and Image QA V1.0

The owner prompt identifies exact MT and NAE Drive files and says 1254×1254 PNG. It also requires preserving all artwork and placing text only in measured safe zones. The live bytes, SHA-256, dimensions, safe regions, and folder permissions were not read because the browser could not reach Google (`ERR_TUNNEL_CONNECTION_FAILED`) and no Drive connector is available.

The renderer requires a verified expected hash, dimensions, safe box, and Tamil font. It uses Pillow RAQM/HarfBuzz/FriBidi. Current local environment evidence: Pillow 13.0.0, RAQM/FreeType/HarfBuzz/FriBidi available, Noto Sans Tamil at `/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf`. The local font is not bundled.

Offline tests use synthetic 600×600 and 400×400 plain-color backgrounds, not approved templates. They check Tamil glyph rendering, safe-zone placement, hash failure, and overlong-copy refusal. No sample is a production brand asset. Real template review and measured safe-area contract remain blocked on Drive read access.

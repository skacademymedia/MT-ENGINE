# A3 News Engine V1.2 — PE Image Handoff and Pilot Report

**Status:** `PILOT_BLOCKED_BEFORE_MUTATION`<br>
**Public posts:** 0<br>
**Drive uploads / PE rows:** 0 / 0

## Implemented row and image contract

The skill validates the owner-specified nine columns in exact order: `POST_ID, PE_ACCOUNT_ID, MEDIA_LINK, CAPTION, HASHTAGS, MUSIC, STATUS, COMPLETED_AT, COMPLETION_EVIDENCE`. Candidate rows use the four owner-provided IDs in order (`ACC_01` through `ACC_04`), literal `STATUS=reel`, exactly three distinct hashtags, one terminal `Source: Dinamani`, and blank `MUSIC`, `COMPLETED_AT`, and `COMPLETION_EVIDENCE` fields. IDs are formatted `POST_001` onward; production uniqueness is delegated to the required shared allocator. These checks are implemented in `scripts/sheets_adapter.py` and `scripts/handoff_gate.py`.

The owner-provided mapping is represented in code but has not been verified against the actual Posting Engine registry/consumer. No Posting Engine source, account registry, dispatch reader, static-image `reel` behavior, or safe staging target is available in this repository or current tools. The actual PE spreadsheet remains hard-blocked as a pilot target.

## Actual template renders

Both owner-ID template byte sets were rendered locally with a real RSS-derived Tamil headline. Outputs are 1254×1254 PNGs and are stored only under `/tmp/a3-v12-real-story/` in this environment; they are not repository assets and were not uploaded.

| Brand | Output SHA-256 | Bytes | Dimensions |
|---|---|---:|---:|
| Maduravoyal Talk | `ea231c997f604f28ab129c758d240710aee77fe1b1c5e2a11949b515bcc5452d` | 1,328,837 | 1254×1254 |
| New Area Express | `26dede175678f8600cbb6ff47a6017f4cfaa98dacd26926e366c775723f4ca73` | 1,076,005 | 1254×1254 |

Visual review found intact brand marks/borders/footer, readable headline text, and no visible clipping or overlap. The renderer accepts headline-only text and rejects a nonempty supporting-text argument. The candidate safe boxes have not received owner approval.

## Pilot attempt

`NONPUBLISHING_PILOT` run `a3-v12-final-clean-pilot-blocked` on the clean pushed revision exited 5 before provider construction completed because no verified `PilotServices` provider factory is installed. The redacted run manifest reports `BLOCKED`, `public_posts=0`, and `external_side_effects=0`. No Drive API upload or PE write was attempted. This is a blocked pilot preflight, not an end-to-end live pilot. The separate production-gate run exited 3 with the code-controlled gate closed and also reported zero effects/posts.

The code path also fail-closes when the test target is not proven isolated/nonpublishing, `reel` static-image compatibility is not verified, account mapping or consumer media URL is missing, or the global allocator/shared ledger is not production-capable. Production mode is separately disabled by a code-controlled gate.

## Required evidence to run the pilot

1. Read-only PE consumer/account contract proving exact account IDs, A:I headers, static-image compatibility for literal `reel`, and a consumer-fetchable HTTPS media URL.
2. A dedicated no-dispatch test sheet and isolated nonpublic Drive folder, with access evidence and no route to production dispatch.
3. Valid secure Google identity and narrow pilot write scopes.
4. Approved shared atomic Broker ledger and a single ID allocator shared by every PE writer.
5. Exact append/readback for one story: two uploaded image bytes verified, four unique sequential IDs, exact A:I rows, blank F/H/I, and no dispatch/publication.

Until those prerequisites are verified, no rows are written.

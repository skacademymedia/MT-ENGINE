# Live API Readback Report — V1.1

**Date:** 2026-12-07 (Asia/Kolkata)  
**Status:** Dinamani feed read-only PASS; Google identity/API read-only acceptance FAIL; no mutations.

## Cloud environment

An earlier task readback showed revision 3; the latest continuation readback replaces that state. `cloud_environment.environment_status` returned connected/running with `observations_current=true`, matching observed spec revision 5. Both `source_config_version_id` and `latest_published_config_version_id` identify the published version ending `cecfgver_6b169722e05c8193ac21ea8327569243`. Restricted network policy is `enforced`. Its custom host allowlist includes `dinamani.com`, `www.dinamani.com`, `docs.google.com`, `drive.google.com`, `www.googleapis.com`, `sheets.googleapis.com`, and `oauth2.googleapis.com`. Status lists no runtime variables, secrets, or outbound identities. The Cloud version is current, but no Google identity is bound.

## Dinamani source/index/feed

- Publisher homepage `https://www.dinamani.com/` was inspected read-only. Its official `application/rss+xml` alternate is `https://www.dinamani.com/stories.rss`.
- The feed returned HTTP 200, `application/xml; charset=utf-8`, RSS 2.0. Three observations recorded 31, 30, and 29 items as the publisher feed changed. All items in each readback had title/link/time and `content:encoded`; parser counts matched raw counts.
- Final rerun: `LIVE_READ_ONLY`, run ID `v11-final-live-read`, observed `2026-12-07T16:06:39+05:30`, manifest `2026-12-07-v1`, 1 feed, 32 parsed items, 32 items with approved body, fingerprint-set SHA-256 `f9bc68416015ac117e9b42102a22559b74dee0b8c15502c96cbb2a42883dbae7`, 0 external side effects. An immediate follow-up transfer check returned HTTP 200, the same 32 parsed items, and 225,012 response bytes.
- No article-page URL was requested and no feed text or personal credential data was emitted by the runner.

## Google and credentials

- The configured `GOOGLE_APPLICATION_CREDENTIALS` target was present but the ADC loader rejected it before an authenticated Google API request: invalid credential type (`None`). Credential contents were not read or printed.
- An unauthenticated Sheets read request to the owner-supplied spreadsheet URL reached Google over HTTPS and returned HTTP 403 `PERMISSION_DENIED`; no workbook metadata, headers, rows, or permission identity were obtained.
- Owner-provided Drive file-view URLs returned HTTP 200 HTML. The Drive download route returned HTTP 303 to `drive.usercontent.google.com`, which is not in the enforced allowlist. No redirect was followed, no allowlist expansion was made, and no template bytes were downloaded.
- No authenticated Drive/Sheets read, Drive upload, Sheets write, or sharing change was performed.

## Rights review

`https://www.dinamani.com/terms-of-use` returned HTTP 200. The reviewed terms describe publisher rights to host publisher-generated content on Dinamani sites and a copyright-protection notice. The reviewed page did not grant this user republication, syndication, or derivative-copy rights. The feed is verified as a source endpoint; public reuse rights remain `UNVERIFIED`.

## Acceptance result

P01 is **partial / not accepted**: current published Cloud revision and Dinamani HTTPS/RSS access are verified, but authenticated read-only Google access is not. The shortest next step is to bind a valid authorized ADC identity in Cloud environment settings (do not send credentials in chat), then rerun Drive and Sheets read-only checks. If using Drive's shared-file download redirect, separately review narrowly scoped access to `drive.usercontent.google.com`; authenticated API access remains preferable.

## Revision 5 continuation check

On the newly published revision 5, read-only run `spec5-live-read` at `2026-12-07T17:08:10+05:30` parsed 32 feed items, all with approved body fields; fingerprint-set SHA-256 was `1f5a61b2a701c59877e2f5bae2f278d436f28f99547dffc175e132bf1f20a897`. It performed zero external side effects. The same revision's read-only Google check returned ADC `DefaultCredentialsError`, unauthenticated Sheets HTTP 403, and Drive download HTTP 303 to `drive.usercontent.google.com`; no redirect was followed and no metadata or file bytes were read. The 56-test suite passed on this checkout after the revision restart.

## Current task recheck — 2026-12-07 17:20 IST

The current Cloud status remained connected/running with current observations on spec revision 5. Its source and latest published version IDs still match (`cecfgver_6b169722e05c8193ac21ea8327569243`). The enforced custom allowlist still omits `drive.usercontent.google.com`. Draft revision 4 includes that hostname but is not effective in the running revision.

The read-only RSS run `resumed-spec5-live-read` at `2026-12-07T17:20:52.834921+05:30` parsed 33 items, all with approved body fields; fingerprint-set SHA-256 was `4b921af6a4a99b591c3f38e80aeac0791e8307eb22b8e140c30024788a5f79ef`; external side effects were zero. The feed count changed with publisher updates.

The shell exposed a `GOOGLE_APPLICATION_CREDENTIALS` binding whose target was readable, but both read-only Sheets and Drive adapter initialization failed with `DefaultCredentialsError`. No credential file contents were inspected. Cloud status lists no runtime variables, secrets, or outbound identities. A direct unauthenticated Sheets metadata GET returned HTTP 403. Both owner template download routes returned HTTP 303 to `drive.usercontent.google.com`; neither redirect was followed. No template metadata or bytes were obtained.

The full suite again passed: 56 tests. The isolated pilot preflight exited 5 before mutations (`public_posts=0`, `external_side_effects=0`); the production gate exited 3 (`public_posts=0`, `external_side_effects=0`).

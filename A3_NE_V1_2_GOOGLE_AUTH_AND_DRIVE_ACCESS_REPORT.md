# A3 News Engine V1.2 — Google Auth and Drive Access Report

**Date:** 2026-12-07 (Asia/Kolkata)<br>
**Status:** `AUTHENTICATED_GOOGLE_ACCESS_BLOCKED`<br>
**Credential values:** not inspected, printed, copied, or committed.

## Cloud identity and egress

The current Cloud status readback is connected/running with current observations on **spec revision 7**. The source configuration version matches the latest published version, ending `cecfgver_6b16a3fa6c288193af4394171febf626`. Restricted egress is enforced. Custom allowed hosts include Dinamani, Google Drive/API, Sheets API, OAuth, and `drive.usercontent.google.com`; that final host is present because observed Drive media downloads redirected there. No outbound identities, runtime variables, or secret bindings are configured.

This verifies the current environment configuration and egress policy. It does not establish Google identity or API permissions.

## Read-only API checks

- Google ADC initialization failed with `DefaultCredentialsError`; only the exception class was retained. An earlier sanitized metadata probe found an unrecognized top-level credential type. No secret value or credential path is included here.
- Unauthenticated Drive metadata for both supplied image IDs returned HTTP 403.
- Unauthenticated Sheets metadata for the template workbook and PE workbook returned HTTP 403.
- No authenticated metadata, spreadsheet values, template library membership, file ACL, upload, sharing change, or Sheet write was performed.
- Two owner-specific OAuth client secrets were previously present in conversation and are treated as exposed per the V1.2 instruction. They are not repeated here. Cloud status has no secret binding and no rotation evidence.

## Original template byte checks

The owner-supplied Drive IDs were downloaded through bounded HTTPS redirect handling. The downloaded PNG hashes/dimensions match the owner-provided manifest, but these direct bytes do **not** substitute for authenticated Drive metadata or the canonical `TEMPLATE_LIBRARY` identity check.

| Brand | Expected file ID (manifest) | SHA-256 | Dimensions | Bytes |
|---|---|---|---:|---:|
| Maduravoyal Talk | `1kiRFDK40PgAa8IaltSQfltL-Ve0LY3Ag` | `897c7c67d6b0e24c81ce14cae8dab7bb919d9adc1e02ff96de10041cf6372477` | 1254×1254 | 1,619,409 |
| New Area Express | `1X9P_sh6JwnvYtSAlOiiB6xKxR2aBGfCh` | `1b027159bf13c4615d0b3018240074433335dad20b645e2078e6e9f6c2adfb9a` | 1254×1254 | 1,369,826 |

No source template was overwritten. Actual-byte Tamil headline renders were generated into private `/tmp` review files. Both were visually inspected: Tamil shaping is readable and centered in the blank panel; logos, borders, and footer artwork remain visible; no clipping/overlap was observed. Candidate safe boxes are recorded in `skills/a3-news-dinamani-to-posting/references/templates.json`; owner approval is still pending.

## Exact owner actions

1. In Google Cloud Console, select the project containing the two job-specific OAuth clients. Open **APIs & Services → Credentials**, open each affected OAuth client, rotate/reset its client secret, and retire the old value after the approved runtime has moved to the replacement. Do not paste either value into chat or the repository.
2. In Codex Cloud environment settings, bind the replacement credentials through the secure secret facility or select a supported Cloud identity. Use renewable ADC-compatible authorization; a client secret alone is not ADC. Grant the identity only `drive.readonly` and `spreadsheets.readonly` for initial metadata checks.
3. Grant that principal access to the exact source files and template workbook. Have Codex verify authenticated metadata and `TEMPLATE_LIBRARY` membership before any write scope is considered.
4. After the read-only verification, create/identify a dedicated nonpublic Drive test folder and isolated spreadsheet, then bind write scopes only for the approved pilot. Keep media private unless the actual PE consumer’s authorized download path is verified.

No production write should occur before these steps and the remaining PE/Broker gates clear.

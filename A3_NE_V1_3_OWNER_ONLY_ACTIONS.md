# A3 News Engine V1.3 — Owner Actions

The engineering work is implemented and the offline suite passes, but the real Google pilot cannot start until the user-owned OAuth and isolated resource bindings are completed. Do not paste credentials into this chat.

## 1. Rotate and consent to Google OAuth

The CODEX SHEETS and CODEX DRIVE client secrets were exposed earlier in the conversation. In Google Cloud Console → **APIs & Services → Credentials**, rotate each secret and revoke its exposed predecessor. Verify the OAuth client application types and registered redirects before using either client.

Enable **Google Drive API**, **Google Sheets API**, and **Apps Script API** in the project used by the code. Confirm the resource-owning Google account can grant these scopes:

- CODEX SHEETS: `https://www.googleapis.com/auth/spreadsheets` and `https://www.googleapis.com/auth/script.projects`
- CODEX DRIVE: `https://www.googleapis.com/auth/drive.readonly` and `https://www.googleapis.com/auth/drive.file`

The secure runtime needs refreshable OAuth `authorized_user` credentials, not client ID/secret JSON alone. If the clients are Desktop OAuth clients, use the Google Cloud SDK interactive consent flow on your device and keep the resulting files private:

```sh
umask 077
gcloud auth application-default login --client-id-file="/secure/path/CODEX_SHEETS_client.json" --scopes="https://www.googleapis.com/auth/spreadsheets,https://www.googleapis.com/auth/script.projects"
cp ~/.config/gcloud/application_default_credentials.json /secure/path/CODEX_SHEETS.authorized_user.json
gcloud auth application-default login --client-id-file="/secure/path/CODEX_DRIVE_client.json" --scopes="https://www.googleapis.com/auth/drive.readonly,https://www.googleapis.com/auth/drive.file"
cp ~/.config/gcloud/application_default_credentials.json /secure/path/CODEX_DRIVE.authorized_user.json
```

If either client is a Web application client, stop before running those commands. Use its registered redirect URI and an approved OAuth web-server flow; the current environment has no verified redirect callback. Do not use an unregistered URI or paste token data into chat.

After reviewing and publishing the saved Cloud environment draft, open environment settings and enter each JSON file directly into the corresponding secure secret binding: `A3_NE_CODEX_SHEETS_OAUTH_JSON` and `A3_NE_CODEX_DRIVE_OAUTH_JSON`. Do not put these in ordinary environment variables.

## 2. Create isolated, private Google resources

Create two new private Drive test folders, one per brand. Do not reuse production upload folders. Create a disconnected Google spreadsheet with title prefix `A3 NEWS SKILL PILOT - NONPUBLISHING`, tab `Sheet1`, and row 1 set to `POST_ID | PE_ACCOUNT_ID | MEDIA_LINK | CAPTION | HASHTAGS | MUSIC | STATUS | COMPLETED_AT | COMPLETION_EVIDENCE`. Do not attach PE triggers, polling, or production linkage. Create a separate private ledger spreadsheet with title prefix `A3 NEWS SKILL LEDGER - PRIVATE`.

Enter these nonsecret runtime bindings in Cloud settings after the draft is published:

- `A3_NE_PILOT_DRIVE_FOLDER_MADURAI_TALK`
- `A3_NE_PILOT_DRIVE_FOLDER_NEW_AREA_EXPRESS`
- `A3_NE_PILOT_SHEET_ID`
- `A3_NE_PILOT_SHEET_TAB` = `Sheet1`
- `A3_NE_PILOT_SHEET_ISOLATION_EVIDENCE` = `OWNER_CONFIRMED_DISCONNECTED_NONPUBLISHING`
- `A3_NE_LEDGER_SCRIPT_ID` (after deployment below)

The isolation value is an owner attestation. Set it only after confirming the pilot sheet cannot reach a production dispatch path. The code also blocks the known production registry ID and requires the test title marker.

## 3. Deploy the Apps Script ledger

In `script.google.com`, create a private project, copy `skills/a3-news-dinamani-to-posting/apps_script/Code.gs` and `appsscript.json`, link the project to the Cloud project containing CODEX SHEETS, and enable Apps Script API. Create the script property `A3_NE_LEDGER_SPREADSHEET_ID` with the private ledger spreadsheet ID.

Deploy a new version as an **API executable**, accessible only to the owner, and authorize the spreadsheet scope. Do not deploy a public web app. Add the resulting Apps Script project ID as `A3_NE_LEDGER_SCRIPT_ID`. The first ledger ping creates/validates the `A3_NE_LEDGER` tab.

## 4. Supply a supported copy-provider binding

The live factory deliberately has no canned Tamil copy and no undocumented model endpoint. It requires a trusted installed provider with editorial classification, RSS fact extraction, Tamil drafting, and a `verify_copy_claims(item, draft)` method that returns true only when every factual statement is supported by the approved RSS body.

No supported ChatGPT Work-to-Python provider binding is exposed by the current tools, and the existing scheduled task has not been inspected through its owner account. Do not set `A3_NE_COPY_PROVIDER` to an improvised API or module. The supported ChatGPT execution bridge/provider must be established and verified before this factory can produce a live pilot.

## 5. Verify the existing ChatGPT task, without changing it

In the same ChatGPT account, open the existing scheduled task `Automation_383b60619d848191b8396604d2464b10`. Keep it paused. Confirm its four daily IST triggers (09:00, 13:00, 18:00, 21:00), task prompt, attached skill or code execution target, Google permissions, and run history. The current environment exposes no scheduled-task lookup/binding tool, and its browser request to Google sign-in failed with `ERR_TUNNEL_CONNECTION_FAILED`; the task identity, state and binding remain owner-reported.

If the task UI offers a documented Cloud Work skill execution binding, attach this skill only after all runtime resources are available and run one manual nonpublishing pilot through that exact binding. If it does not offer that binding, leave the task paused and provide the supported execution option shown by the account UI. Do not create a duplicate task or substitute a local timer, GitHub Actions, or another scheduler.

## Gates that remain separate

- A successful private News Skill pilot ends at `NEWS_SKILL_PILOT_ACCEPTED__PE_CONSUMER_PENDING`.
- The Posting Engine still must verify `STATUS=reel` static-PNG handling, its authenticated media URL access, dispatch hold, and the global sequential `POST_ID` allocator before production ingestion.
- Public posting requires a later, separate explicit owner go-live authorization.

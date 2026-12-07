# A3 News Engine V1.2 — Owner-Only Actions

This list contains external actions that require an owner or system operator. No action below authorizes public posting or schedule activation.

## Google credential rotation and secure identity

1. In Google Cloud Console, select the project that owns the two job OAuth clients. Go to **APIs & Services → Credentials**. Open each affected OAuth client, rotate/reset its client secret, and retire the exposed value after migration.
2. In Codex Cloud environment settings, bind the replacement through the secure Secrets facility or configure an approved renewable Cloud identity. Do not paste secrets, refresh tokens, or private keys into chat, reports, environment variables in repository files, or commits.
3. Start with read-only access: Drive metadata/media and Sheets metadata/values. Grant only the intended identity access to the named files/folders/workbooks. An OAuth client secret alone is not an authenticated ADC principal.
4. Ask Codex to read back Drive file metadata and `TEMPLATE_LIBRARY` membership, then verify the PE workbook metadata before enabling any write scope.

## Template approval and staging resources

1. Review the measured safe/protected coordinates in `skills/a3-news-dinamani-to-posting/references/templates.json` against the original MT and NAE templates; approve or provide corrected bounds. Current candidate boxes are MT safe `[100,445,1154,1015)`, protected `[0,0,1254,400)` and `[0,1050,1254,1254)`; NAE safe `[100,465,1154,1015)`, protected `[0,0,1254,440)` and `[0,1040,1254,1254)` (half-open pixel bounds).
2. Identify a dedicated nonpublic Drive test folder and an isolated Sheet with dispatch disabled. Confirm no production consumer can poll the test sheet.
3. Provide the actual PE consumer contract or repository access and prove `STATUS=reel` accepts a static PNG, the exact four account IDs map to the stated brand/platform pairs, and the consumer can download the selected private media URL.

## Broker and global ID service

Provide the Broker operator API, authentication/ACL, durability/HA/restore/failover evidence, owner-approved HTTPS endpoint, private TLS route, and a least-privileged News Skill profile. Confirm every writer of the target registry uses the same atomic POST_ID allocator. Do not expose Redis publicly or open a private port as a shortcut.

## Existing schedule

Use the supported schedule-management UI to read the existing automation `Automation_383b60619d848191b8396604d2464b10`. Confirm its state, four IST trigger times, exact prompt, code/runtime binding, identity, and run history. Keep it paused and do not create a duplicate. If it cannot call this skill, decide whether to approve a documented bridge as a separate change.

## Rights and eventual release

Obtain a documented rights basis for public reuse of the proposed fact-based reporting and image treatment, or direct the team to continue holding content. After all technical acceptance gates pass, issue a separate explicit go-live authorization. Neither the V1.2 implementation authorization nor attribution alone authorizes public publishing.

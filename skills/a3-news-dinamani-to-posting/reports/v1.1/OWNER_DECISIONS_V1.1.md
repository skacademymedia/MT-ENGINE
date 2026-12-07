# A3 News Engine — Owner Decisions V1.1

**Decision record date:** 2026-12-07 (Asia/Kolkata)  
**Authority:** `A3_NE_CODEX_OWNER_DECISIONS_AND_END_TO_END_IMPLEMENTATION_V1_1.md` supplied for this task  
**Implementation disposition:** `ENGINEERING_PARTIALLY_COMPLETE`

## Authorized business and technical choices

- Use Dinamani RSS 2.0 only and read the `content:encoded` body. Do not fetch article pages. Prioritize Tamil Nadu, Chennai, and Madurai; accept relevant factual government, civic, public-interest, and social-welfare reporting. Apply the exclusion list in `references/BUSINESS_RULES.md`.
- Produce two square brand images per accepted story, each with only a concise grounded Tamil headline. Put detail in one original Tamil caption. Append exactly one `Source: Dinamani` suffix and produce exactly three topical hashtags.
- Preserve original MT and NAE template art. Their supplied Drive IDs, names, dimensions, checksums, and folder IDs are owner-supplied claims until live bytes and metadata can be read.
- Use exactly the owner-provided A:I sheet schema. Account IDs are `ACC_01` (MT Instagram), `ACC_02` (MT Facebook), `ACC_03` (NAE Instagram), and `ACC_04` (NAE Facebook). Allocate globally sequential IDs as `POST_001`, `POST_002`, …, with no reuse. Keep `MUSIC`, `COMPLETED_AT`, and `COMPLETION_EVIDENCE` blank. Set `STATUS=reel` only after proving that the consumer accepts static-image assets with this token.
- Limit processing to five unique stories per Asia/Kolkata date across T1–T4. Each story reserves four PE IDs, two images, and one event identity.
- The owner-specified daily slots are 09:00, 13:00, 18:00, and 21:00 Asia/Kolkata. The owner reports an already-created paused ChatGPT automation `Automation_383b60619d848191b8396604d2464b10`. No duplicate will be created; its runtime binding and state must be independently read back before any activation.

## Rights and authorization boundary

The owner authorizes source implementation, tests, authorized read-only live checks, safe nonpublishing pilots after proving isolation, and commit/push with readback. The owner does not authorize production PE rows, public posting, or schedule activation. Public use remains held until a defensible rights basis is recorded and separate go-live authorization is provided. Attribution alone is not a rights grant.

## Engineering decisions applied

- Fail closed on invalid ADC, unknown original template bytes, absent isolated Drive/PE targets, unknown image/status semantics, missing shared durable state, or unverifiable schedule binding.
- Keep the local SQLite ledger strictly test-only. Add an explicit atomic writer-lease requirement and test that separate local fixture clients cannot concurrently enter one IST date.
- Implement the orchestrator as dependency-injected, so verified provider adapters can be attached without fabricating credentials, external services, or contracts.
- Continue independent technical work and document all unverified inputs instead of treating owner-reported spreadsheet/template facts as live evidence.

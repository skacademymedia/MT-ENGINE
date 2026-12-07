# Business Rules (owner specification, 2026-12-05)

- Dinamani RSS 2.0 only. Tamil Nadu, Chennai, Madurai first; national government material only for direct public usefulness to those audiences. No international coverage.
- Eligible scope: factual political information/direct public impact, government schemes and notifications, civic/public-service changes, social welfare, and useful non-sensational information.
- Exclude murder/crime, sexual assault, conspiracy, celebrities/entertainment, general sports, and unrelated business/technology.
- Up to five unique event topics per IST calendar day across all four run slots. The cap is on stories, not accounts. One story produces two distinct brand images and four account rows only after the required gates.
- Freshness is evaluated against the approved selection contract using `Asia/Kolkata`; the execution prompt calls for a 24-hour freshness check. Compare source publication timestamps, retain offsets, and reject future-dated items.
- Use RSS `content:encoded` when available; do not scrape article pages. Missing or insufficient body means skip.
- Preserve source evidence internally; source URLs and publisher attribution stay out of public copy unless rights/legal rules require attribution.
- No invented facts, figures, quotes, deadlines, schemes, or order status. Keep proposals distinct from effective orders.
- No sensationalized persuasion. Rank by public usefulness, recency, and geographic relevance.
- Source licensing/republishing permission is not established by this specification. Until a rights basis is documented, public use and PE handoff are blocked.
- Each story has two branded square PNGs with only a concise Tamil headline. Put supporting details in one original Tamil caption, followed by exactly one `Source: Dinamani` suffix, and exactly three relevant topical hashtags.
- Stage four account rows per story only after contract verification. Use the four owner-specified account IDs, `STATUS=reel` only after proving static-image compatibility, and leave `MUSIC`, `COMPLETED_AT`, and `COMPLETION_EVIDENCE` blank.
- Use globally sequential `POST_001`, `POST_002`, … IDs from an atomic allocator coordinated with every PE writer. The daily cap counts unique event stories across all four IST slots, not rows or IDs.

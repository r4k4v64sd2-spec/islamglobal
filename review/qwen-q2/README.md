# ISLAMGLOBAL Ümmet Merkezi — Q2 review quarantine

Original delivery was a single HTML console labelled Q3 in Drive but Q2 internally. Fourteen files extracted; original input preserved separately. **Not production-ready. Do not apply SQL to any existing or live Supabase database.**
 
- Actual approved target inventory: 181 unique ISO IDs. Vendor list 181 entries, 120 matches; 61 missing and 61 extra. Corrected catalogue has all 181 pinned IDs; not translated or approved. Unknown directions remain auto. Exact source tag mappings take precedence.
- Original Python runner discovered 0 tests and returned success. Independent review tests now assert 36 cases. Empty suite fails.
- Actual isolated PGlite exercise: original exposed synthetic co-member private data and held/deleted body. Quarantine SQL revokes all client access; 8/8 access attempts denied. This is not functional RLS acceptance: no public chat/access until a separately reviewed RPC/API, per-column privacy, verified roles, invite and age gates, immutable state transitions and real Postgres 17/auth tests exist.
- Reference logic rejects wrong membership actor, unauthorized private join, expired edit, unauthorized delete, missing/stale translation provenance; held/deleted content omitted; unsupported moderation language held for review.
- PGlite evidence provided separately. Use no live user messages, no real data, no external translation API. No verified human translations, native reviewer, physical browser/accessibility, load or live deployment. Existing production and previously accepted work unaffected.
 
Local Python: `python3 tests/run_all.py`. PGlite synthetic test requires installed `@electric-sql/pglite`, original and reviewed roots via `Q2_ORIGINAL_DIR` and `Q2_REVIEW_DIR`. Never use a production URL.

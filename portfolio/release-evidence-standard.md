# GW-004 — Evidence gate

This structural gate does not validate truth, source content, license ownership, human reviewer identity or security. It prevents a missing profile, missing module, duplicate curriculum topic, circular dependency, unsupported closure or unexplained blocker from being silently accepted.

For each closed task record completion.scope, source_url, change_url, test_url, test_summary, reviewer, review_date (ISO date), rollback_note, production_status. Production verified requires production_url; not_applicable requires production_explanation. For each closed crypto profile record module_evidence keyed by CM ID: verified with source_url and evidence, or not_applicable with reason. A parent cannot be closed before its children and dependency gates close. Use factual evidence, not placeholder URLs. Source and review must be independently inspected before approval.

Run python3 scripts/release_evidence.py and python3 -m unittest discover -s scripts -p test_release_evidence.py. Keep all sensitive content unreviewed until actual qualified review. Existing site, free quotas and rollback are preserved.

The gate also checks required workflow states, exact curriculum-area IDs, required child-task parents, combined child/dependency deadlocks, nonempty topic inventories, and syntactically valid HTTPS evidence links without credentials. URL syntax does not establish the truth, accessibility or authorization of evidence.

Baseline prerequisites for all 257 original task records are enforced; adding prerequisites is allowed, removing mandatory ones is rejected. Dependency lists must be unique arrays of nonblank IDs. Review dates must be canonical YYYY-MM-DD and cannot be in the future. These remain structural checks and cannot authenticate a review.

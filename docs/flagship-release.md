# Flagship design update

33 language entry points, native keyboard-accessible menu at upper left of Turkish and English homepage and other academy.js pages. Responsive homepage styling and honest curriculum coverage. No new third-party translation script, no claim of full translations, noindex preserved. Existing Arabic text and Quran sources preserved. Verify all routes, accessibility, right-to-left rendering, source review and content licensing before production. This repository is a recovered static snapshot, not a full export of the existing Pages Worker; do not overwrite production using it. No paid dependencies.


## 2026-12-15 security review candidate
Added a narrow, same-origin framing policy (CSP frame-ancestors and legacy X-Frame-Options), same-origin base URI, and legacy cross-domain policy denial on static Pages responses. Retains noindex and existing discovery exception. Intentionally does not impose a full script/media CSP until the live Worker and authorized Quran audio, fonts and other resources are inventoried; this is not a full XSS or security certification. Pages _headers may not cover Worker/Functions-generated responses. Test actual preview response headers and embedding, audio and all language routes, then independently review the exact revision and preserve the existing production deployment. No live change made.


## Library list consistency
The local saved-source list re-reads storage before each sequential toggle and on pageshow, preserving another tab's already committed update even if a storage event is delayed. Invalid storage is not silently overwritten by a toggle; explicit reset remains available. Three browser/viewport configurations exercise this behavior. This is not an atomic simultaneous-write or cross-device synchronization guarantee.


## Qwen v9 decision console intake (2026-12-15)
Adapted the submitted decision-ranking concept into the existing offline review panel rather than running the pasted HTML. Its hand-built CR list conflicts with canonical IDs (CR-001 USDT, CR-002 BNB); static EPICS evidence remains stale after refresh; URL escaping is not protocol validation; import and live response schemas are insufficiently constrained; completed work can be ranked and verified dependencies treated as closed. Existing canonical snapshot, exact revision, evidence links, local untrusted review inbox, noindex and no external network CSP are preserved. Added deterministic ranking scenarios, cycle/duplicate dependency rejection, transitive blockers, completed exclusion and remaining-count computation. Scores are heuristic, not approval/completion. Does not implement external live refresh, graph, decision lock or arbitrary imported settings. No public deployment or canonical task status mutation.

## v9 remaining decision functions
Added a revision-bound local ordered decision list with lock/unlock, import/export, accessible dependency edges and explicit read-only public main queue comparison. Network policy permits only raw.githubusercontent.com; no credentials, redirects or referrer; 2 MB streaming cap and 12-second timeout. Canonical identity mismatches fail closed. Main statuses and fetched byte SHA-256 are displayed separately; this is not an authenticated approval, Git blob identity or live production test. Offline snapshot and local reviews remain unchanged. Browser regression uses mocked network, not live endpoint. No public deployment. Retains existing simpler accessible UI rather than decorative graph animation.

# Flagship design update

33 language entry points, native keyboard-accessible menu at upper left of Turkish and English homepage and other academy.js pages. Responsive homepage styling and honest curriculum coverage. No new third-party translation script, no claim of full translations, noindex preserved. Existing Arabic text and Quran sources preserved. Verify all routes, accessibility, right-to-left rendering, source review and content licensing before production. This repository is a recovered static snapshot, not a full export of the existing Pages Worker; do not overwrite production using it. No paid dependencies.


## 2026-12-15 security review candidate
Added a narrow, same-origin framing policy (CSP frame-ancestors and legacy X-Frame-Options), same-origin base URI, and legacy cross-domain policy denial on static Pages responses. Retains noindex and existing discovery exception. Intentionally does not impose a full script/media CSP until the live Worker and authorized Quran audio, fonts and other resources are inventoried; this is not a full XSS or security certification. Pages _headers may not cover Worker/Functions-generated responses. Test actual preview response headers and embedding, audio and all language routes, then independently review the exact revision and preserve the existing production deployment. No live change made.


## Library list consistency
The local saved-source list re-reads storage before each sequential toggle and on pageshow, preserving another tab's already committed update even if a storage event is delayed. Invalid storage is not silently overwritten by a toggle; explicit reset remains available. Three browser/viewport configurations exercise this behavior. This is not an atomic simultaneous-write or cross-device synchronization guarantee.

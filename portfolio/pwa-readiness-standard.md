# GLOBALWEP PWA and data readiness — GW-004 preparation
2026-12-15. Review-only, no deployment authorization. Extends existing GW-004,
GW-040, GW-041 and GW-050; does not duplicate or close queue tasks.

## Inventory and isolation
Run python3 scripts/pwa_readiness.py to enumerate current registry projects and
shared profiles. The report is a scope proposal, not verified deployment metadata.
Each shared profile must use its own /s/<id>/ manifest id, start_url and scope,
with a service worker restricted to that path and unique cache namespace. Verify
actual URL encoding and host routing in browser tests before installing. Same
origin is NOT a security boundary: shared profiles must never store secrets,
personal or authenticated records in shared origin storage. Private systems use
separate authenticated origins. Do not extend a shared service worker to root.

## Fail closed
All eleven gates remain unknown until actual independent evidence. No index,
cache, API export or AI crawler access for unpublished content, sensitive personal
data, credentials, unreviewed religious or medical material, or data without
verified redistribution rights. Robots/noindex are not access control. A private
preview needs actual authentication. Cache only explicitly reviewed immutable
public static assets; never cache authenticated requests, arbitrary navigation,
API responses, market snapshots, private pages, cross-origin opaque responses or
errors. Respect no-store/private and updates; delete only owned caches. Use a
versioned rollback and test existing online behavior, offline failure, upgrade
and recovery. Do not enable background sync or push without a distinct review.

## Knowledge data
Use stable identifiers, language/script, source locator and edition, publication
and observation times, verification date, rights/access classification, review
evidence, uncertainty, version and correction/supersession history. Separate
source text, translation, interpretation and unknowns. A structural pass is not
source truth, licensing or expert approval. Map reviewed public metadata to
W3C DCAT 3; keep raw private records outside public exports. Preserve existing
33 locale routes; IslamGlobal target 181 languages/scripts is a target, not a
completed translation count. No changes to other locale targets here. IslamGlobal
has priority and remains free, ad-free and outside commercial lead collection.
Use WCAG 2.2 AA as a test target, not certification.

References (primary guidance):
- https://www.w3.org/TR/vocab-dcat-3/
- https://www.w3.org/TR/WCAG22/
- https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Caching
- https://developer.mozilla.org/en-US/docs/Web/Security/Threat_modeling/PWA_threat_model

## Validation
Run python3 -m unittest discover -s scripts -p test_pwa_readiness.py.
Inspect actual candidate manifest, service worker scope, cache contents, browser
and device results, source/license review, hosted authenticated preview, rollback
and production verification before a separately authorized rollout. Do not deploy
from this inventory. No new resources, billing, credentials or user tracking.

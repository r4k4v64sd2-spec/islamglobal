# Isolated mobile navigation evidence — 2026-12-03 (Asia/Manila)

Source revision: 114cf20933d3ab4f3400abefcf4f5f0d29f40ba0f00e1236e7293d2ce07e6b50. The actual homepage navigation markup and relevant common navigation CSS were extracted from the repository and tested in local Chromium using a minimal scrollable HTML fixture. This is component testing, not a full-page layout or physical-device certification.

| Viewport | Result | Minimum touch area |
|---|---|---|
| 320 × 740 | PASS | 62.4 × 50 px |
| 360 × 800 | PASS | 70.4 × 50 px |
| 390 × 844 | PASS | 76.4 × 50 px |
| 430 × 932 | PASS | 84.4 × 50 px |
| 760 × 900 | PASS | 150.4 × 50 px |
| 768 × 900 | PASS | Mobile navigation hidden |
| 1280 × 800 | PASS | Mobile navigation hidden |

All five mobile viewports: fixed bottom bar, five labeled links, no horizontal document overflow in fixture, keyboard focus verified. Desktop breakpoints hide the bar. Full-page Chromium/WebKit and axe regression remain pending. Actual streamed QuranEnc audio was not measured; full religious-content translation and Cloudflare release remain pending. No production deployment was made.

## Reproduced with accessibility-name corrections
Actual local Chromium 144.0.7559.96 execution on the extracted navigation markup/CSS fixture after correcting the two accessible names: all seven widths passed; measured minimum mobile link widths 62.390625, 70.390625, 76.390625, 84.390625 and 150.390625 CSS px; minimum height 50 CSS px. No horizontal overflow; fixed bottom alignment and keyboard focus passed. All visible link texts included in accessible names. No full-page or WCAG certification claimed.

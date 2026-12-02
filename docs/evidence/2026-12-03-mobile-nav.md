# Mobile navigation — corrected verification record (2026-12-03)
Source: e795b35096a1dc57e24746a046d7dbb78972981d4ad6131a8f11b77e8424aa9a; homepage mobile navigation markup and relevant CSS manually copied into a standalone HTML fixture. Earlier measurements in this file lacked a recorded execution and are superseded, not retroactively validated.
Actual local Chromium 144.0.7559.96 / Python Playwright execution:
| Viewport | Result | Minimum link area (CSS px) |
| --- | --- | --- |
| 320 × 740 | PASS | 62.390625 × 50 |
| 360 × 800 | PASS | 70.390625 × 50 |
| 390 × 844 | PASS | 76.390625 × 50 |
| 430 × 932 | PASS | 84.390625 × 50 |
| 760 × 900 | PASS | 150.390625 × 50 |
| 768 × 900 | PASS | hidden |
| 1280 × 800 | PASS | hidden |
Mobile: five links, fixed bottom aligned to viewport, no horizontal overflow in fixture, keyboard focus, visible text included in accessible names. Desktop: hidden bar, no overflow. This is not full-site, WebKit, physical-device, or WCAG certification. Real remote QuranEnc audio, full content translations and production deployment remain unverified.

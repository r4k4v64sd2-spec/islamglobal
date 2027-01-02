# Local Chromium media evidence — 2026-12-03

Source: ef9bb71751219ba85a1d7c9545747a9b1973f5e81ce216afbb9e13ed619c1e92, extracted audio controller and progress script from site/academy.js. Executed in local Chromium 144.0.7559.96 with a minimal player fixture. Requests to QuranEnc were intercepted with a generated 3-second silent WAV test file. No Quran recording was obtained or listened to.

- Play: PASS — visible progress 0.4 / 3.0 seconds.
- Next: PASS — requested URL ended in english_rwwad/001002.mp3, currentTime 0.263797 seconds.
- Pause: PASS — progress data paused flag true.
- Invalid ayah 999: PASS — validation message and source removal.

This verifies real browser media mechanics against a controlled input; not QuranEnc network delivery, actual recitation, audio content, or physical device compatibility. Full live playback gate stays open.

Static source inspection of seven pages: no duplicate IDs or missing image alt attributes detected; a main landmark and language declaration present. Locale page lacked a skip link; added one. Reading checkboxes were wrapped in native labels but identical accessible names; added unique day-specific accessible names for all 365. Static checks are not full WCAG compliance.

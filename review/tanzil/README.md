# Tanzil source acceptance (review-only)
Two private downloads of [Tanzil](https://tanzil.net/download/) matched on 2026-12-29. This repository contains no copy of the text. The private files are for inspection only. Independent scholarly review, rights review and approval to publish are still pending.

- The numbered Uthmani 1.1 export used marks, sajdah and tatweel. Rub el hizb and sequential tanweens were unchecked.
- Separate retrievals at 14:40:17 and 14:40:47 UTC used different sessions with fresh requests to the same publisher. These are not independent editions.
- Both unchanged downloads were 1,396,087 bytes. The observed SHA-256 was `6933e133dd56db778c801bf738848454e43648105a151e8d84d86a7cae39ec5f`. This is a local observation, not a signed publisher digest.
- The numbered files matched byte for byte and passed the 114 chapter and 6,236 verse structure check. Two # separators with 68 equals signs frame the publisher notice. They are accepted only around the final copyright block.
- Keep the full embedded copyright block including its own date range. The sample on the [license page](https://tanzil.net/docs/Text_License) is older. Do not replace or reformat either original. Retain the publisher link, credit and notice. Check the [release history](https://tanzil.net/docs/text_updates) before any subsequent review.

Use two independently acquired copies from the official publisher, document settings and SHA-256 results, compare bytes, then run the read-only command in verify.mjs with the separately recorded hash. The pin is not a publisher signature. Structural and hash checks cannot prove theological/textual accuracy or source provenance. Independent qualified Qur'an-text review, attribution/license, device offline download test, source version monitoring and release gate remain mandatory. Reject any discrepancy; never repair Qur'an text automatically. Keep review files outside site/. No output or download link until approved exact bytes exist.

## Byte comparison before review

Keep the original downloads in separate private paths outside the project tree. Obtain the expected SHA-256 from a separately recorded observation. For each file, retain the publisher URL, version, selected options (including signs), acquisition time, file length, and who or what acquired it. A matching pair alone does not demonstrate independent provenance.

```sh
node review/tanzil/verify.mjs --pair "$FIRST_FILE" "$SECOND_FILE" "$EXPECTED_SHA256"
```

The single-file command still accepts a path and an expected hash. Pair mode additionally rejects a shared file identity and any byte difference, including a BOM or line endings. Both modes inspect the numbered Uthmani 1.1 structure and selected notice fields only. Preserve the full publisher notice and check it separately against the publisher's terms. If the official file has an unfamiliar structure, keep the file unchanged and review the parser and source together. Never rewrite the input to pass these checks. No command grants publication or scholarly approval.

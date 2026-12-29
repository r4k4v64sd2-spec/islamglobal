# Tanzil source acceptance (review-only)
Status: **waiting for original publisher bytes**; no Qur'an text bundled. Official download: https://tanzil.net/download/ ; release record https://tanzil.net/docs/text_updates ; license https://tanzil.net/docs/Text_License ; metadata https://tanzil.net/docs/quran_metadata . Choose Uthmani v1.1 and text with verse numbers (sura|aya|text), record exact options, source and retrieval date, preserve complete file and publisher notice. Do not reconstruct from HTML, normalize Unicode, strip notice, alter spelling, or reuse another format as this format. The official download form was visible, but the source bytes were not obtained in this execution. 

Use two independently acquired copies from the official publisher, document settings and SHA-256 results, compare bytes, then run the read-only command in verify.mjs with the separately recorded hash. The pin is not a publisher signature. Structural and hash checks cannot prove theological/textual accuracy or source provenance. Independent qualified Qur'an-text review, attribution/license, device offline download test, source version monitoring and release gate remain mandatory. Reject any discrepancy; never repair Qur'an text automatically. Keep review files outside site/. No output or download link until approved exact bytes exist.

## Byte comparison before review

Keep the original downloads in separate private paths outside the project tree. Obtain the expected SHA-256 from a separately recorded observation. For each file, retain the publisher URL, version, selected options (including signs), acquisition time, file length, and who or what acquired it. A matching pair alone does not demonstrate independent provenance.

```sh
node review/tanzil/verify.mjs --pair "$FIRST_FILE" "$SECOND_FILE" "$EXPECTED_SHA256"
```

The single-file command still accepts a path and an expected hash. Pair mode additionally rejects a shared file identity and any byte difference, including a BOM or line endings. Both modes inspect the numbered Uthmani 1.1 structure and selected notice fields only. Preserve the full publisher notice and check it separately against the publisher's terms. If the official file has an unfamiliar structure, keep the file unchanged and review the parser and source together. Never rewrite the input to pass these checks. No command grants publication or scholarly approval.

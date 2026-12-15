# External code intake — review only

GW-004 / PR #27. Before executing or extracting any externally supplied ZIP, run from trusted repository code:

```sh
python3 scripts/audit_external_zip.py /path/to/candidate.zip --entry site-v30/index.html
```

Use the exact entrypoint path (default `index.html`). The archive must contain one root-level `SHA256SUMS` or `SHA256SUMS.txt` with standard SHA-256 lines (64 hexadecimal digits, a space and a space or *, then the exact relative filename); list every regular file other than the manifest itself. The verifier never generates or repairs the supplied manifest. Limits: 64 MiB archive, 256 MiB declared uncompressed data, 32 MiB per member, 4,096 members, 1 MiB manifest. Larger legitimate collections must be divided for review. The verifier reads only; it does not extract or execute code. A matching archive digest is an identity checkpoint, not proof of author or provenance.

After integrity succeeds, separately inspect code and dependencies in isolation without secrets or credentials, compare exact files and semantic changes against the current PR head, preserve 44 areas / 418 existing headings, 33 locale routes, 181 language target, 365 reading days, 30 Mârifetullah starters, 61 library records, 30 expansion paths and 11 faith foundations. Review all religious texts, licenses, and actual approval evidence. Never treat a matching hash as content authenticity or release approval. Validate real browser journeys and accessibility; keep noindex on review material, verify actual private access controls before any hosted private demo, retain rollback and require authorized production acceptance. Do not run supplied deploy workflows or overwrite live files from the archive. The review branch and live deployment remain separate.

## Independent package identity

When a trusted reference channel provides the archive digest separately, pass it to the verifier:

```sh
python3 scripts/audit_external_zip.py candidate.zip --expected-archive-sha256 "$EXPECTED_SHA256"
```

The digest must refer to the entire original ZIP, not a digest of concatenated files or one generated from the candidate after receipt. A repacked archive can have an internally correct manifest while differing from the intended archive. The optional reference digest fails closed on mismatch; without it, `expected_archive_sha256_matched` remains false. The manifest must cover documentation, instructions and any combined-source file too. Extracted JavaScript containing HTML entities or transport escapes must be reviewed and syntax-checked; valid hashes do not imply executable code. Do not silently repair source and report the repaired bytes as identical. Retain separate original and reviewed candidate hashes. A successful identity check does not establish author, religious accuracy, or approval.

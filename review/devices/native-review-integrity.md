# Native preparation artifact integrity (review only)

The native review CI jobs already generate one per-package `SHA256SUMS` manifest. Before handing the downloaded Actions ZIP to a reviewer, independently obtain its outer SHA-256 digest from the exact workflow run's artifact API, then run this standard-library Python verifier:

```sh
python3 review/devices/verify-native-review-artifact.py downloaded-artifact.zip --platform android --sha256 sha256:EXPECTED_OUTER_DIGEST
```

Supported values: android, ios (simulator only), macos, windows, linux. This authenticates matching package bytes against the provided trusted digest and checksum manifest; it does not prove signing identity, safety of executable behavior, physical installation, usability, content approval or store release. It does not unpack, execute, upload or install anything. Simulator screenshots/launch-evidence ZIPs are outside this verifier's scope. Treat artifact URLs as expiring references; archive the exact artifact privately where authorized. Never execute a failed verification or distribute the review package as production.

Test with synthetic fixtures: `python3 review/devices/test-verify-native-review-artifact.py`.

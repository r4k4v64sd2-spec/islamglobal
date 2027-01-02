# ISLAMGLOBAL public preparation provenance (2026-12-30)
Scope: public holding source snapshot at Git revision
7443d6537ef93471419a98ab88f464f5c15e19d2fb31f18333f82ac766b5d0a7,
not the full religious-content release. 22 source files, including provider
configuration. No scholarly approval, full content, licensing, or live edge
identity is certified by this hash.

Merkle commitment digest:
356e38db145f36eca8c9cd06d0e97be5cdbe9e4e5265a3e7191d80a708991b0a

The separate OpenTimestamps file was accepted by free public calendar services
Alice, Bob and Finney on 30 December 2026, Manila time. File SHA-256:
50265c4c7a0a892ba222b3776e1fa60f8a9d79814ecde1c0400f65f8a649cf90.
OTS proof SHA-256:
5473d9ebadd91b92a093c95abccc4974266d16d6d2097498c1a364f3c2186670.
Initial status **PENDING_CALENDAR_ATTESTATION** — not yet an independently
verified Bitcoin block anchor. The local commitment's NOT_ANCHORED field is
kept unchanged. The OTS file protects the exact commitment bytes, not the
later text of this README. Only a hash commitment was submitted; no wallet,
user transaction, account, personal information, or fee.

Check exact files with scripts/release_provenance.py, then use official
OpenTimestamps tools (https://opentimestamps.org/) to inspect and upgrade the
proof. Confirm the Bitcoin block with independent chain verification before
claiming a confirmed anchor. Never replace the original commitment JSON.

## 13:17 Manila upgrade (separate evidence, original preserved)
The upgraded receipt contains Bitcoin block header attestation 982258. The
official OpenTimestamps Python library verified its proof against the header,
with file digest bound to the original unchanged commitment JSON; the
Blockstream and mempool.space public endpoints independently returned the same
header and by-height block hash. Header proof of work was checked, and both
reported seven confirmations. No local full Bitcoin node was available;
canonical-chain status relies on the two public endpoints at the observed time.
See bitcoin-header-verification.json and the separate upgraded OTS file.
This is a timestamp for the previous public holding snapshot only, not the full
archive, a patent, or any content/rights approval. Keep the initial OTS file.

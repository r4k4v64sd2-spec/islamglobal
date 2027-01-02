# ISLAMGLOBAL archive evidence integrity
30 December 2026, Manila. Scope: source catalogues at exact immutable
4076e25d482df48bb3b6a6584fdd4cc9ae4b5917afa313bf5318f573ccc00fad and an
unchanged publisher PDF verified locally. This is five catalogue files and
one historical Arabic grammar scan (Princeton University Library via NYU
Arabic Collections Online, 28 pages, 1,903,573 bytes). It is not six complete
books, not all books, not verified translations, and not a licence or scholarly
release. Independent edition rights and academic review remain open.

- Merkle commitment: f7f1ad320033e3e0851e45189e3ad846bbb129db3f240183b8bc99f457d67915
- Receipt SHA-256: 7fff695287439e9a08525a16fc9dbd5e604050486e0071acf2e887db083a0094
- OTS receipt SHA-256: 37c93e2d5524e0ebb32175f65a7bd4385497e3334e61856012e4007c9dc63a3c
- Publisher PDF: https://mc.dlib.nyu.edu/files/books/princeton_aco002839/princeton_aco002839_lo.pdf
- PDF SHA-256: 4d50caa81d6a8dcb0f93359a32c81ff4b8625a67689a4dfa9981a89e3c24d181

The official OpenTimestamps client 0.7.2 submitted only the commitment (hashed
with protocol nonce) to four free public calendar servers: Alice, Bob, Finney,
and Catallaxy. All four initially returned pending attestations. At 18:24 Manila on 30 December, the original proof was upgraded on a copy, producing Bitcoin attestations at heights 982265, 982266 and 982268. Two independent public block APIs returned matching heights, hashes and headers. The OTS Merkle paths, header hashes and proof of work were verified; at least 25 confirmations were observed. This is not full-node validation. See `bitcoin-anchor-verification.json` and `ISLAMGLOBAL-work-archive-commitment.anchored.json.ots`. The original pending receipt remains unchanged. No payment, personal data,
wallet or blockchain write fee from the project. The previous holding proof
is separate. No national blockchain registry or copyright ownership is
claimed: the Bitcoin commitment is globally independently verifiable.

Use the original publisher copy (do not modify bytes). Copy the exact
catalogue files at the stated revision to catalogues/ and put the publisher
PDF under publisher-files/princeton-aco002839.pdf. Verify the manifest,
then verify the individual PDF proof via scripts/release_provenance.py.
The anchored proof is now available. Verify it against independent canonical header data, preferably a fully verified node. Preserve the original receipt and never repeat the same stamp. Future books will be independently versioned and
hashed, not silently substituted or described as content if only a record
exists.

# ISLAMGLOBAL Source Status 0.1.1 — review only

ISLAMGLOBAL's first executable read-only MCP plugin candidate. The snapshot is limited to the public preparation site's 181 ISO identity status rows and four project/status records (185 records total), an initial public evidence snapshot, not the final worldwide language ceiling. The ultimate objective is access across all world languages without a numerical cap. The plugin does not expose unapproved expanded catalogues or infer absence outside the current public ledger.  The public source SHA-256 is embedded in catalog.json and verified against the source site; the records are not Quran translations, religious rulings or independent approval. There is no API key, paid service, user account, private project data, third-party text mirror, analytics or outgoing URL retrieval.

## Local test (Python 3.12)

From this folder, install the pinned official MCP SDK into an isolated environment:

    python -m venv .venv
    # Windows: .venv\Scripts\python -m pip install -r requirements.txt
    # macOS/Linux: .venv/bin/python -m pip install -r requirements.txt

Run test_plugin.py with that Python. For stdio, run server.py; for Streamable HTTP, run server.py --http. The default HTTP listener is loopback only (127.0.0.1:3000/mcp). The package's mcp.json is a local stdio configuration and requires an environment in which the pinned Python SDK is available. It contains no public endpoint or invented domain verification token. The embedded catalog works independently of the source repo; build_catalog.py regenerates it only in the full repository.

The two tools follow OpenAI's search/fetch schemas:
- search(query): bounded lexical discovery of public-status records with stable IDs, titles and canonical URLs, with per-language anchors. Unrelated religious questions return no result.
- fetch(id): full contents of one public-status record, including source snapshot digest and approval-status fields. It never opens arbitrary URLs or files.

Primary reference: https://developers.openai.com/api/docs/mcp
OpenAI development: https://developers.openai.com/plugins/build/mcp-server
Public directory requirements: https://developers.openai.com/plugins/deploy/submission and https://developers.openai.com/plugins/deploy/app-review

## Public listing gates (all distinct from local success)

1. Confirm the owner's chosen publishing identity and organization verification, authorized submission permission, privacy/support pages and public listing media; do not use private personal data.
2. Deploy a separate stable HTTPS Streamable HTTP endpoint under a verified domain, with request limits, production security and no paid infrastructure without approval. The public site must not serve unknown/unreviewed sources as authoritative. This review server listens only on loopback.
3. Complete official OpenAI domain challenge, tool scan, developer-mode evaluation and submission review. No fabricated endpoint, verification token, directory listing or worldwide discovery claims.
4. Any expansion beyond public project-status metadata requires exact-source approval, written reuse permissions, review status, valid public canonical URLs, version/hash tracking and qualified scholarly/language review. Use only approved material. Do not globally index review candidates or conflate access with training permission.
5. Verify public directory publication and real tool results after approval. Other AI systems may use compatible MCP tools; universal adoption or citation cannot be guaranteed.

Full ISLAMGLOBAL release gates remain independent. The source registry does not authorize publication of unreviewed curriculum.

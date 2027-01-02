# ISLAMGLOBAL remote MCP 0.2.1 review candidate (not deployed)
Uses the official MCP SDK Web Standards transport, with no private data, sessions,
arbitrary URL retrieval, DB, external calls, or subscriber identity. Each record is
derived from the existing validated public snapshot. No Quran text, fatwa or approval
is served. Missing source options do not prove global absence. The 181 public ISO identity records are an initial snapshot; all worldwide languages are the objective without a fixed ceiling.

## Reproduce
Install ../requirements.txt into a Python virtual environment, then:
```sh
python build_records.py
npm ci --ignore-scripts --no-audit --no-fund
npm run build
npm test
```
The generated bundle is suitable for a web-standard Worker. It is not a guarantee
of provider-runtime compatibility or of a publicly reviewed plugin. Deploy only
after confirming an authorized, zero-cost account and exact canonical HTTPS host.
Set MCP_CANONICAL_HOST to that host (no URL scheme). All other hosts and foreign
browser Origins are rejected. Configure OPENAI_APPS_CHALLENGE only with the actual
portal-provided verification token; absent token returns 404. Do not use the test
fixture for real domain verification. No deployment script or account credentials
are included.

After candidate deployment: verify /health and SDK initialize/list/search/fetch via
HTTPS; compare all 185 records with the source ledger; confirm no tracking/logging
configuration, review host and request-limit behavior, supply the real challenge,
run the current OpenAI tool scan, and complete identity/review prior to listing.
Production release of religious texts is a separate process.

Official documentation:
- https://developers.openai.com/plugins/deploy/submission
- https://developers.openai.com/plugins/deploy/app-review
- https://developers.cloudflare.com/workers/platform/pricing/

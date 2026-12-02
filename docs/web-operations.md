# Web operations and production safety

Production: https://islamglobal.pages.dev/

- The Web operations workflow runs source verification for relevant changes and read-only production checks daily. It cannot deploy or alter third-party data.
- Use pull requests with successful source checks, human review, least-privilege permissions, and no secret values in commits. Require status checks and prohibit forced pushes in repository branch protection where the account plan and admin UI permit it.
- Cloudflare Web Analytics is the existing aggregate measurement source. Visits are not unique humans; country is approximate. Missing records are not evidence of no traffic.
- Keep raw visitor data, IP addresses, personal religious reading history, session recordings and any account secrets out of the repo. Only publish non-identifying aggregates after privacy review.
- Never fabricate usage, source coverage, ranking, scholarly approval or AI citation statistics.
- Cloudflare Pages direct uploads are not equivalent to GitHub-linked deployments. Before any production release verify complete build assets, worker code, bindings and previous deployment; test preview and preserve rollback. This repository is a partial recovered source snapshot. Do not automatically deploy it over the canonical production project. Keep unreviewed religious content noindex; publish individually verified pages only.
- Submit eligible sitemaps to verified Search Console and Bing Webmaster Tools properties; use stable canonicals, meaningful unique content and accessible navigation. No fake visits, reviews, backlinks or guaranteed search/AI ranking.

# Release dependency gate

The recovered site is not an authoritative Worker export. Run `python3 scripts/release_dependencies.py` to report unresolved links. CI rejects missing local references; absolute legacy links are reported, not treated as recovered files. Before a standalone deployment, use `--strict`, review every remaining legacy dependency, verify interactive features and original content parity, and require qualified editorial and translation review. A successful link check is not production approval. No existing live deployment is changed.

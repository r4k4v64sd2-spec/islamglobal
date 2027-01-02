.RECIPEPREFIX = >
PYTHON ?= python3
WORK ?= ./_work
.PHONY: all fixtures ingest coverage matrix quarantine test schema verify publish clean
all: fixtures ingest test
fixtures:
> $(PYTHON) -m igbook.cli fixtures --root $(WORK)
ingest: fixtures
> $(PYTHON) -m igbook.cli ingest --root $(WORK) --bundle $(WORK)/data/synthetic_bundle.json --registry $(WORK)/data/language_registry.fixture.json --expected-languages 3 --now 2027-01-01 --out $(WORK)/out/report.json
coverage: ingest
> $(PYTHON) -m igbook.cli coverage --report $(WORK)/out/report.json
matrix: ingest
> $(PYTHON) -m igbook.cli matrix --matrix ./matrix.json --report $(WORK)/out/report.json --out $(WORK)/out/matrix_merged.json
quarantine: ingest
> $(PYTHON) -m igbook.cli quarantine --root $(WORK)
test:
> $(PYTHON) run_tests.py
schema:
> $(PYTHON) -m igbook.cli schema --out ./schema
verify:
> $(PYTHON) tools/verify_files.py --write
> $(PYTHON) tools/verify_files.py --check
publish:
> $(PYTHON) -m igbook.cli publish
clean:
> $(PYTHON) -c "import shutil;[shutil.rmtree(p,ignore_errors=True) for p in ['_work','__pycache__']]"

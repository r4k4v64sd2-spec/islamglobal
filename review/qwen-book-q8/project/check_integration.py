"""Validate the real repository registry and catalogue without changing either."""
import copy, json, sys
from pathlib import Path
from igbook import project_intake as p
root=Path(sys.argv[1])
docs=p.load_pinned(root)
r=p.audit(docs)
assert r["project_language_identities"]==181 and r["project_tags"]==195
assert r["planning_cells"]==47784 and r["approved_cells"]==0 and not r["matrix_modified"]
assert r["witnesses"]["columbia_aco001417"]["volumes"]=="17-18"
assert r["series"]["muslim_commentary"]["numbered_volumes"]==18
assert r["series"]["bukhari_commentary"]["numbered_volumes"]==10
expected=json.loads(Path("project/project-audit.json").read_text())
assert r==expected # exact deterministic generated output
tests=6
for name,edit in (
 ("MATRIX_LANGUAGE_DRIFT",lambda d:d["book-181-language-format-matrix.json"]["target_languages"][0]["tags"].append("fake")),
 ("MATRIX_DRIFT_OR_EXISTING_DECISIONS_REQUIRE_RECONCILIATION",lambda d:d["book-181-language-format-matrix.json"]["overrides"].append({"approved":True})),
 ("ARCHIVE_WITNESS_DRIFT",lambda d:d["hadith-archive-aco-remaining-20270101.json"]["records"].pop()),
 ("VOLUME_SEQUENCE_GAP",lambda d:d["hadith-archive-aco-remaining-20270101.json"]["records"][0].update(volumes="4-5")),
 ("EXTENSION_DUPLICATE_ID",lambda d:d["language-goal-extension.json"]["rows"][0].update(iso6393="ara")),
):
    mutated=copy.deepcopy(docs);edit(mutated)
    try:p.audit(mutated)
    except ValueError as e:assert str(e)==name,(name,str(e))
    else:raise AssertionError("Expected failure: "+name)
    tests+=1
print(f"PROJECT INTEGRATION: {tests}/11 PASS; 181 ISO IDs, 195 tags, 47,784 open cells, 0 approvals")

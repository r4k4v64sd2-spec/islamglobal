import copy
import unittest
from release_evidence import validate,read,https
class GateTests(unittest.TestCase):
    def setUp(self):
        self.q=read("portfolio/work-queue.json")
        self.c=read("portfolio/research-catalog-v2.json")
        self.i=read("site/curriculum.json")
    def run_gate(self):
        return validate(self.q,self.c,self.i)
    def test_current_inventory(self):
        v=self.run_gate()
        self.assertEqual(v["task_count"],257)
        self.assertEqual(v["crypto_profiles"],len(self.c["assets"]))
    def test_missing_profile(self):
        self.q["crypto_profiles"].pop()
        with self.assertRaises(ValueError): self.run_gate()
    def test_dependency_cycle(self):
        self.q["epics"][0]["depends_on"]=[self.q["epics"][1]["id"]]
        self.q["epics"][1]["depends_on"]=[self.q["epics"][0]["id"]]
        with self.assertRaisesRegex(ValueError,"Circular"): self.run_gate()
    def test_unproven_done(self):
        self.q["crypto_profiles"][0]["status"]="done"
        with self.assertRaisesRegex(ValueError,"completion record"): self.run_gate()
    def test_required_epic_dependency_cannot_be_removed(self):
        task=next(t for t in self.q["epics"] if t["id"]=="GW-050")
        task["depends_on"].remove("GW-040")
        with self.assertRaisesRegex(ValueError,"GW-050: required dependency missing"): self.run_gate()
    def test_required_child_dependencies_cannot_be_removed(self):
        for group in ("islam_areas","vaulta_modules","crypto_profiles"):
            with self.subTest(group=group):
                original=self.q[group][0]["depends_on"]
                self.q[group][0]["depends_on"]=[]
                try:
                    with self.assertRaisesRegex(ValueError,"required dependency missing"): self.run_gate()
                finally:
                    self.q[group][0]["depends_on"]=original
    def test_duplicate_dependency(self):
        task=self.q["islam_areas"][0]
        task["depends_on"].append("GW-004")
        with self.assertRaisesRegex(ValueError,"duplicate dependency"): self.run_gate()
    def test_invalid_dependency_list(self):
        self.q["islam_areas"][0]["depends_on"]="GW-004"
        with self.assertRaisesRegex(ValueError,"invalid dependency list"): self.run_gate()
    def test_future_review_date_rejected(self):
        from datetime import date, timedelta
        task=next(t for t in self.q["epics"] if t["id"]=="GW-004")
        task["status"]="done"
        task["completion"]={
            "scope":"test fixture", "reviewer":"test fixture",
            "review_date":(date.today()+timedelta(days=1)).isoformat(),
            "test_summary":"fixture", "rollback_note":"fixture",
            "source_url":"https://example.org/source", "change_url":"https://example.org/change",
            "test_url":"https://example.org/test", "production_status":"not_applicable",
            "production_explanation":"fixture"
        }
        with self.assertRaisesRegex(ValueError,"invalid review date"): self.run_gate()
    def test_missing_module(self):
        self.q["crypto_profiles"][0]["required_module_ids"].pop()
        with self.assertRaisesRegex(ValueError,"module coverage"): self.run_gate()
    def test_duplicate_topic(self):
        a=self.i["areas"][0]
        a["topics"].append(a["topics"][0])
        with self.assertRaisesRegex(ValueError,"duplicate topic"): self.run_gate()
    def test_no_blocker_reason(self):
        t=self.q["epics"][0]
        t["status"]="blocked"
        t.pop("blocker",None)
        with self.assertRaisesRegex(ValueError,"blocked without reason"): self.run_gate()
    def test_malformed_evidence_url(self):
        for url in ("https://", "https://?x=1", "https://user:pass@example.org", "https://example.org:99999", "https://example.org/\n", "https://example.org\\path"):
            with self.subTest(url=url): self.assertFalse(https(url))
        self.assertTrue(https("https://example.org/path#source"))
    def test_missing_required_state(self):
        self.q["workflow"]["states"].remove("done")
        with self.assertRaisesRegex(ValueError,"workflow states"): self.run_gate()
    def test_unknown_workflow_state_rejected(self):
        self.q["workflow"]["states"].append("unrecognized")
        self.q["crypto_profiles"][0]["status"]="unrecognized"
        with self.assertRaisesRegex(ValueError,"workflow states"): self.run_gate()
    def test_duplicate_workflow_state_rejected(self):
        self.q["workflow"]["states"].append("open")
        with self.assertRaisesRegex(ValueError,"workflow states"): self.run_gate()
    def test_invalid_workflow_state_type(self):
        self.q["workflow"]["states"].append({})
        with self.assertRaisesRegex(ValueError,"workflow states"): self.run_gate()
    def test_wrong_profile_parent(self):
        self.q["crypto_profiles"][0]["parent"]="GW-010"
        with self.assertRaisesRegex(ValueError,"incorrect parent"): self.run_gate()
    def test_parent_dependency_deadlock(self):
        self.q["islam_areas"][0]["depends_on"].append("GW-010")
        with self.assertRaisesRegex(ValueError,"Circular"): self.run_gate()
    def test_empty_topic_inventory(self):
        self.i["areas"][0]["topics"]=[]
        with self.assertRaisesRegex(ValueError,"empty or duplicate topic"): self.run_gate()
    def test_area_id_mapping(self):
        self.q["islam_areas"][0]["id"]="IG-999"
        with self.assertRaisesRegex(ValueError,"original task IDs missing: IG-01"): self.run_gate()
    def test_original_epic_cannot_be_replaced(self):
        next(t for t in self.q["epics"] if t["id"]=="GW-050")["id"]="GW-999"
        with self.assertRaisesRegex(ValueError,"original task IDs missing: GW-050"): self.run_gate()
    def test_original_vaulta_module_cannot_be_replaced(self):
        self.q["vaulta_modules"][0]["id"]="VA-999"
        with self.assertRaisesRegex(ValueError,"original task IDs missing: VA-01"): self.run_gate()
    def test_original_crypto_profile_cannot_be_replaced(self):
        self.q["crypto_profiles"][0]["id"]="CR-999"
        with self.assertRaisesRegex(ValueError,"original task IDs missing: CR-001"): self.run_gate()
    def test_original_islam_area_cannot_be_replaced_in_both_inventories(self):
        next(t for t in self.q["islam_areas"] if t["id"]=="IG-01")["id"]="IG-999"
        next(a for a in self.i["areas"] if a["id"]==1)["id"]=999
        with self.assertRaisesRegex(ValueError,"original task IDs missing: IG-01"): self.run_gate()
    def test_original_common_module_cannot_be_replaced(self):
        old=self.q["common_modules"][0]["id"]
        self.q["common_modules"][0]["id"]="CM-999"
        for p in self.q["crypto_profiles"]:
            p["required_module_ids"]=["CM-999" if x==old else x for x in p["required_module_ids"]]
        with self.assertRaisesRegex(ValueError,"Original common module IDs missing"): self.run_gate()
    def test_profile_url_invalid_in_both_inventories(self):
        p=self.q["crypto_profiles"][0]
        p["url"]="https://"
        next(a for a in self.c["assets"] if a["id"]==p["profile"])["primary"]="https://"
        with self.assertRaisesRegex(ValueError,"invalid profile HTTPS URL"): self.run_gate()
    def test_missing_or_blank_profile_topics(self):
        for topics in ([],[" "],None,"not a list"):
            with self.subTest(topics=topics):
                self.q["crypto_profiles"][0]["existing_topics"]=topics
                with self.assertRaisesRegex(ValueError,"missing or blank profile topics"): self.run_gate()
    def test_duplicate_profile_topics(self):
        p=self.q["crypto_profiles"][0]
        p["existing_topics"].append(p["existing_topics"][0])
        with self.assertRaisesRegex(ValueError,"duplicate profile topic"): self.run_gate()
    def test_common_module_task_id_overlap(self):
        self.q["common_modules"].append({"id":"GW-001","title":"collision"})
        with self.assertRaisesRegex(ValueError,"IDs overlap"): self.run_gate()
    def test_baseline_checkpoints_cannot_disappear(self):
        for task_id in ("GW-001","GW-002","GW-003","GW-004"):
            with self.subTest(task_id=task_id):
                self.q=read("portfolio/work-queue.json")
                t=next(t for t in self.q["epics"] if t["id"]==task_id)
                t.pop("checkpoints")
                with self.assertRaisesRegex(ValueError,"required checkpoint missing"):
                    self.run_gate()
    def test_individual_checkpoint_cannot_be_removed(self):
        self.q["epics"][0]["checkpoints"].pop()
        with self.assertRaisesRegex(ValueError,"required checkpoint missing"):
            self.run_gate()
    def test_checkpoint_invalid_container(self):
        self.q["epics"][0]["checkpoints"]={}
        with self.assertRaisesRegex(ValueError,"invalid checkpoint list"):
            self.run_gate()
    def test_checkpoint_invalid_record(self):
        self.q["epics"][0]["checkpoints"][0]="not a record"
        with self.assertRaisesRegex(ValueError,"invalid checkpoint record"):
            self.run_gate()
    def test_checkpoint_blank_name(self):
        self.q["epics"][0]["checkpoints"][0]["name"]=" "
        with self.assertRaisesRegex(ValueError,"invalid checkpoint record"):
            self.run_gate()
    def test_checkpoint_invalid_state(self):
        self.q["epics"][0]["checkpoints"][0]["status"]="done"
        with self.assertRaisesRegex(ValueError,"invalid checkpoint record"):
            self.run_gate()
    def test_checkpoint_duplicate(self):
        t=self.q["epics"][0]
        t["checkpoints"].append(copy.deepcopy(t["checkpoints"][0]))
        with self.assertRaisesRegex(ValueError,"duplicate checkpoint"):
            self.run_gate()
    def test_checkpoint_normalized_duplicate(self):
        t=self.q["epics"][0]
        t["checkpoints"].append({"name":" "+t["checkpoints"][0]["name"]+" ","status":"pending"})
        with self.assertRaisesRegex(ValueError,"duplicate checkpoint"):
            self.run_gate()
    def test_checkpoint_rename_cannot_hide_required_check(self):
        self.q["epics"][0]["checkpoints"][0]["name"]="replacement"
        with self.assertRaisesRegex(ValueError,"required checkpoint missing"):
            self.run_gate()
    def test_additional_checkpoint_allowed(self):
        self.q["epics"][0]["checkpoints"].append({"name":"Additional regression check","status":"pending"})
        self.run_gate()
    def test_pending_checkpoint_prevents_closure(self):
        from datetime import date
        t=next(t for t in self.q["epics"] if t["id"]=="GW-004")
        t["status"]="done"
        t["completion"]={"scope":"fixture","reviewer":"fixture","review_date":date.today().isoformat(),"test_summary":"fixture","rollback_note":"fixture","source_url":"https://example.org/source","change_url":"https://example.org/change","test_url":"https://example.org/test","production_status":"not_applicable","production_explanation":"fixture"}
        with self.assertRaisesRegex(ValueError,"checkpoint incomplete"):
            self.run_gate()
    def test_unauthorized_task_cannot_inflate_denominator(self):
        for group in ("epics","islam_areas","vaulta_modules","crypto_profiles"):
            with self.subTest(group=group):
                row=copy.deepcopy(self.q[group][0])
                row["id"]="EXTRA-001"
                self.q[group].append(row)
                try:
                    with self.assertRaisesRegex(ValueError,"unauthorized task IDs"): self.run_gate()
                finally: self.q[group].pop()
    def test_active_without_evidence_rejected(self):
        row=self.q["islam_areas"][0]
        row["evidence"]=[]
        for status in ("in_progress","review","verified"):
            row["status"]=status
            with self.subTest(status=status):
                with self.assertRaisesRegex(ValueError,"active status without evidence"): self.run_gate()
    def test_invalid_evidence_record_rejected(self):
        self.q["islam_areas"][0]["evidence"]=[{"detail":" "}]
        with self.assertRaisesRegex(ValueError,"invalid evidence records"): self.run_gate()
    def test_evidence_date_missing_or_invalid(self):
        from datetime import date, timedelta
        row=self.q["islam_areas"][0]["evidence"][0]
        for stamp in (None,"2026-02-30","20261202",(date.today()+timedelta(days=1)).isoformat()):
            with self.subTest(stamp=stamp):
                row["date"]=stamp
                with self.assertRaisesRegex(ValueError,"invalid evidence date"): self.run_gate()
    def test_evidence_source_missing_or_unsafe(self):
        row=self.q["islam_areas"][0]["evidence"][0]
        row.pop("source",None)
        for link in (None,"javascript:alert(1)","https://user:pass@example.org"):
            with self.subTest(link=link):
                row["url"]=link
                with self.assertRaisesRegex(ValueError,"invalid evidence source URL"): self.run_gate()
        row.pop("url")
        with self.assertRaisesRegex(ValueError,"invalid evidence source URL"): self.run_gate()
    def test_evidence_type_missing(self):
        self.q["islam_areas"][0]["evidence"][0].pop("type")
        with self.assertRaisesRegex(ValueError,"evidence type missing"): self.run_gate()
    def test_unauthorized_common_module_rejected(self):
        self.q["common_modules"].append({"id":"CM-51"})
        with self.assertRaisesRegex(ValueError,"Unauthorized common module IDs"): self.run_gate()
    def completed_release_fixture(self, task_id="GW-004"):
        from datetime import date
        row=next(t for t in self.q["epics"] if t["id"]==task_id)
        row["status"]="done"
        row["completion"]={"scope":"synthetic fixture","reviewer":"synthetic fixture","review_date":date.today().isoformat(),"test_summary":"fixture","rollback_note":"fixture","source_url":"https://example.org/source","change_url":"https://example.org/change","test_url":"https://example.org/test","production_status":"verified","production_url":"https://example.org/production"}
        for checkpoint in row.get("checkpoints",[]):
            checkpoint["status"]="verified"
        return row
    def test_completion_without_task_evidence_rejected(self):
        row=self.completed_release_fixture()
        row["evidence"]=[]
        with self.assertRaisesRegex(ValueError,"GW-004: closure without task evidence"):
            self.run_gate()
    def test_production_acceptance_cannot_be_waived(self):
        row=self.completed_release_fixture()
        row["completion"]["production_status"]="not_applicable"
        row["completion"]["production_explanation"]="synthetic fixture"
        with self.assertRaisesRegex(ValueError,"GW-004: production acceptance required"):
            self.run_gate()
    def test_structurally_complete_fixture_allowed(self):
        self.completed_release_fixture()
        self.assertEqual(self.run_gate()["status_counts"]["done"],1)
class SnapshotTests(unittest.TestCase):
    def test_isolated_backup_restore_and_byte_integrity(self):
        import shutil
        import tempfile
        from pathlib import Path
        from release_evidence import snapshot_manifest, verify_snapshot
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            source=root/"source"
            source.mkdir()
            (source/"nested").mkdir()
            (source/"queue.json").write_bytes(b'{"fixture":true}')
            (source/"nested"/"content.txt").write_bytes(b"original")
            expected=snapshot_manifest(source)
            backup=root/"backup"
            shutil.copytree(source,backup)
            verify_snapshot(backup,expected)
            restore=root/"restore"
            shutil.copytree(backup,restore)
            verify_snapshot(restore,expected)
            (restore/"nested"/"content.txt").write_bytes(b"modified")
            with self.assertRaisesRegex(ValueError,"integrity"):
                verify_snapshot(restore,expected)
            verify_snapshot(source,expected)
            verify_snapshot(backup,expected)
            (restore/"nested"/"content.txt").write_bytes(b"original")
            (restore/"extra").write_bytes(b"unexpected")
            with self.assertRaisesRegex(ValueError,"inventory"):
                verify_snapshot(restore,expected)
            (restore/"extra").unlink()
            (restore/"queue.json").unlink()
            with self.assertRaisesRegex(ValueError,"inventory"):
                verify_snapshot(restore,expected)

    def test_snapshot_rejects_symlink_and_empty_tree(self):
        import tempfile
        from pathlib import Path
        from release_evidence import snapshot_manifest
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            with self.assertRaisesRegex(ValueError,"Empty snapshot"):
                snapshot_manifest(root)
            (root/"real").write_bytes(b"test")
            (root/"link").symlink_to(root/"real")
            with self.assertRaisesRegex(ValueError,"Unsafe snapshot file"):
                snapshot_manifest(root)

if __name__=="__main__": unittest.main()

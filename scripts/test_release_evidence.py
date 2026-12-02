import copy
import unittest
from release_evidence import validate,read
class GateTests(unittest.TestCase):
    def setUp(self):
        self.q=read("portfolio/work-queue.json")
        self.c=read("portfolio/research-catalog-v2.json")
        self.i=read("site/curriculum.json")
    def run_gate(self):
        return validate(self.q,self.c,self.i)
    def test_current_inventory(self):
        v=self.run_gate()
        self.assertGreaterEqual(v["task_count"],257)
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
if __name__=="__main__": unittest.main()

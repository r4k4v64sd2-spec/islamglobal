import copy
import unittest
import json
from pwa_readiness import inventory, ROOT, GATES

class ReadinessTests(unittest.TestCase):
    def setUp(self):
        self.reg = json.loads((ROOT / "portfolio/registry.json").read_text(encoding="utf-8"))

    def test_inventory_coverage(self):
        result = inventory(self.reg)
        self.assertEqual(result["registered"], len(self.reg["projects"]) + len(self.reg["shared_profiles"]))
        self.assertEqual(result["independent"], len(self.reg["projects"]))
        self.assertEqual(result["shared"], len(self.reg["shared_profiles"]))
        self.assertEqual(result["projects"][0]["id"], "islamglobal")

    def test_never_grants_approval(self):
        result = inventory(self.reg)
        self.assertIsNone(result["verified_pwa_count"])
        self.assertIsNone(result["production_ready_count"])
        for p in result["projects"]:
            self.assertFalse(p["deployment_authorized"])
            self.assertEqual(p["gates"], dict.fromkeys(GATES))

    def test_duplicate_id(self):
        self.reg["shared_profiles"].append(copy.deepcopy(self.reg["projects"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            inventory(self.reg)

    def test_duplicate_scope(self):
        p = copy.deepcopy(self.reg["projects"][0])
        p.update(id="other", deployment_slug="islamglobal")
        self.reg["projects"].append(p)
        with self.assertRaisesRegex(ValueError, "overlapping"):
            inventory(self.reg)

    def test_wrong_shared_path(self):
        self.reg["shared_profiles"][0]["url"] = "https://global-research.kmh-intelligence.workers.dev/"
        with self.assertRaisesRegex(ValueError, "shared scope"):
            inventory(self.reg)

    def test_shared_traversal(self):
        p = self.reg["shared_profiles"][0]
        p.update(id="../other", url="https://global-research.kmh-intelligence.workers.dev/s/../other/")
        with self.assertRaisesRegex(ValueError, "shared id"):
            inventory(self.reg)

    def test_unsafe_url_variants(self):
        for url in ("http://islamglobal.pages.dev/", "https://a@islamglobal.pages.dev/",
                    "https://islamglobal.pages.dev:443/", "https://islamglobal.pages.dev/?",
                    "https://islamglobal.pages.dev/#", "https://islamglobal.pages.dev/%2f",
                    "https://islamglobal.pages.dev/\n", "https://islamglobal.pages.dev/other/"):
            with self.subTest(url=url):
                reg = copy.deepcopy(self.reg)
                reg["projects"][0]["url"] = url
                with self.assertRaises(ValueError):
                    inventory(reg)

    def test_control_characters_and_noncanonical_urls(self):
        for prefix in ("\x00", "\x1f", "\x7f"):
            with self.subTest(prefix=prefix):
                reg = copy.deepcopy(self.reg)
                reg["projects"][0]["url"] = prefix + reg["projects"][0]["url"]
                with self.assertRaisesRegex(ValueError, "unsafe URL"):
                    inventory(reg)
        reg = copy.deepcopy(self.reg)
        reg["projects"][0]["url"] = "HTTPS://islamglobal.pages.dev/"
        with self.assertRaisesRegex(ValueError, "noncanonical HTTPS URL"):
            inventory(reg)

    def test_embedded_control_in_shared_id(self):
        p = self.reg["shared_profiles"][0]
        p.update(id="bad\x00id", url="https://global-research.kmh-intelligence.workers.dev/s/bad\x00id/")
        with self.assertRaisesRegex(ValueError, "invalid project id"):
            inventory(self.reg)

    def test_unknown_platform(self):
        self.reg["projects"][0]["platform"] = "unknown"
        with self.assertRaisesRegex(ValueError, "unknown platform"):
            inventory(self.reg)

    def test_wrong_priority(self):
        self.reg["priority"] = "other"
        with self.assertRaisesRegex(ValueError, "priority"):
            inventory(self.reg)

    def test_shared_scope_is_not_root(self):
        for p in inventory(self.reg)["projects"]:
            if p["hosting"] == "shared":
                self.assertEqual(p["scope"], "/s/" + p["id"] + "/")

    def test_untrusted_status_does_not_promote(self):
        self.reg["projects"][0]["deployment_authorized"] = True
        self.reg["projects"][0]["gates"] = dict.fromkeys(GATES, True)
        self.assertFalse(inventory(self.reg)["projects"][0]["deployment_authorized"])

if __name__ == "__main__":
    unittest.main()

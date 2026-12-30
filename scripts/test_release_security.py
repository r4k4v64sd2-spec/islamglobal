import tempfile
import unittest
from pathlib import Path
from release_security import audit_tree, audit_markup, digest, approved_hashes

def policy(script=""):
    h = "/*\n  Content-Security-Policy: default-src 'none'; frame-ancestors 'self'; base-uri 'self'; object-src 'none'; form-action 'self'; script-src 'self'"
    return h + (" '" + digest(script) + "'" if script else "") + "; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self' https://raw.githubusercontent.com https://eth.drpc.org https://ethereum-rpc.publicnode.com; media-src 'self' https://d.quranenc.com; worker-src 'self'; manifest-src 'self'; frame-src 'none'\n"

class ReleaseSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)/"site"
        self.root.mkdir()
        self.index=self.root/"index.html"
        self.index.write_text("<h1>Fixture</h1>",encoding="utf-8")
    def tearDown(self):
        self.tmp.cleanup()
    def audit(self, script=""):
        return audit_markup(self.root,audit_tree(self.root),policy(script))
    def test_regular_and_pinned_executable_script(self):
        self.index.write_text('<script type="application/json">{"note":true}</script><script>window.ok=true;</script><script src="/site.js"></script><form action="/search"></form>',encoding="utf-8")
        (self.root/"site.js").write_text("void 0;",encoding="utf-8")
        self.assertEqual(self.audit("window.ok=true;"),(1,1))
    def test_missing_changed_and_unused_hash_rejected(self):
        self.index.write_text("<script>window.ok=true;</script>",encoding="utf-8")
        for script in ("","window.changed=true;"):
            with self.assertRaisesRegex(ValueError,"Unapproved inline"):
                self.audit(script)
        self.index.write_text("<h1>Fixture</h1>",encoding="utf-8")
        with self.assertRaisesRegex(ValueError,"hash set"):
            self.audit("window.ok=true;")
    def test_symlink_file_and_directory_rejected_without_reading(self):
        outside=Path(self.tmp.name)/"private"
        outside.mkdir()
        (outside/"sensitive.txt").write_text("synthetic",encoding="utf-8")
        for p,target in [(self.root/"linked.txt",outside/"sensitive.txt"),(self.root/"linked-folder",outside)]:
            p.symlink_to(target)
            with self.assertRaisesRegex(ValueError,"Non-regular"):
                audit_tree(self.root)
            p.unlink()
    def test_forbidden_paths(self):
        for name in (".env.production","backup.bak","key.pem","credentials.json","private","review","data.sqlite"):
            p=self.root/name
            p.write_text("synthetic",encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"Forbidden publication path"):
                audit_tree(self.root)
            p.unlink()
    def test_secret_is_redacted_even_across_chunks(self):
        key="ghp_"+"A"*36
        p=self.root/"leak.js"
        p.write_text("x"*65520+" "+key,encoding="utf-8")
        with self.assertRaisesRegex(ValueError,"Potential secret pattern: leak.js") as got:
            audit_tree(self.root)
        self.assertNotIn(key,str(got.exception))
    def test_secret_in_csv_and_yaml_redacted(self):
        for name, key in [("data.csv","sk_live_"+"X"*24),("settings.yaml","xoxb-"+"X"*30),("links.md","sk-proj-"+"X"*50)]:
            p=self.root/name
            p.write_text(key,encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"Potential secret pattern") as got:
                audit_tree(self.root)
            self.assertNotIn(key,str(got.exception))
            p.unlink()
    def test_resource_policy_fails_closed(self):
        for old,new in [("default-src 'none'","default-src *"),("connect-src 'self'","connect-src *"),("media-src 'self'","media-src 'self' https://unknown.invalid"),("frame-src 'none'","frame-src *"),("worker-src 'self'","worker-src blob:")]:
            with self.assertRaisesRegex(ValueError,"resource allowlist"):
                approved_hashes(policy().replace(old,new))
    def test_unsafe_markup(self):
        for bad in ('<script src="https://example.invalid/app.js"></script>',
                    '<script src="//example.invalid/app.js"></script>',
                    '<button onclick="alert(1)">x</button>',
                    '<a href="java&#x09;script:alert(1)">x</a>',
                    '<form action="//example.invalid"></form>',
                    '<button formaction="https://example.invalid">x</button>',
                    '<iframe srcdoc="content"></iframe>',
                    '<object data="/thing"></object>',
                    '<a href="/" href="/other">x</a>'):
            self.index.write_text(bad,encoding="utf-8")
            with self.assertRaises(ValueError):
                self.audit()
    def test_csp_cannot_weaken_script_or_object_guard(self):
        for bad in (policy().replace("script-src 'self'","script-src 'self' 'unsafe-inline'"),
                    policy().replace("object-src 'none'","object-src 'self'"),
                    policy().replace("form-action 'self'","form-action *"),
                    policy().replace("script-src 'self'","script-src 'self'; script-src-elem *")):
            with self.assertRaises(ValueError):
                approved_hashes(bad)

if __name__=="__main__":
    unittest.main()

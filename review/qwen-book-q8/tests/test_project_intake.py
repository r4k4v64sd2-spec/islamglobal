"""Review-only evidence scope and language tests. Pinned test records are synthetic."""
import copy,json,unittest
from unittest.mock import patch
from igbook import project_intake as p
NOW="2027-01-02"
TAGS={"ar":"ara","tr":"tur","zh-hans":"zho","zh-hant":"zho"}
RECORDS={"catalogue-052"}
def asset(**kw):
    scope={"record_id":"catalogue-052","edition_id":"E1","volume_id":"V1","asset_sha256":"a"*64,
           "iso6393":"ara","tag":"ar","script":"Arab","mode":"read","content_kind":"commentary"}
    scope.update(kw)
    return {"scope":scope,"technical_status":"PASS","synthetic":False}
def decision_blob(*assets,override=None):
    rs=[]
    for a in assets:
        for claim in sorted(p.required_claims(a["scope"]["mode"],a["scope"]["content_kind"])):
            r={"claim":claim,"role":p.ROLE[claim],"decision":"granted","revoked":False,"decided_at":"2027-01-01",
               "expires_at":"2027-12-31","issuer_id":"synthetic-test","source_evidence_sha256":"c"*64,"scope":a["scope"]}
            if override: override(r)
            rs.append(r)
    return json.dumps({"schema":1,"synthetic":False,"decisions":rs},sort_keys=True).encode()
class ProjectIntake(unittest.TestCase):
    def assess(self,a,blob=None,pin=False):
        if blob and pin:
            with patch.object(p,"TRUSTED_DECISION_PINS",frozenset({p.sha(blob)})):
                return p.assess(a,TAGS,RECORDS,[blob],NOW)
        return p.assess(a,TAGS,RECORDS,[blob] if blob else [],NOW)
    def test_no_decisions_all_modes(self):
        for mode in p.MODES:
            r=self.assess(asset(mode=mode));self.assertEqual(r["status"],"BLOCKED");self.assertFalse(r["public_release"])
    def test_unpinned_self_assertion_refused(self):
        a=asset(); self.assertEqual(self.assess(a,decision_blob(a))["matched_claims"],[])
    def test_pinned_exact_test_only(self):
        a=asset(); r=self.assess(a,decision_blob(a),True)
        self.assertEqual(r["status"],"REVIEW_ELIGIBLE");self.assertFalse(r["production_eligible"])
    def test_synthetic_input_never_eligible(self):
        a=asset(); a["synthetic"]=True; self.assertEqual(self.assess(a,decision_blob(a),True)["status"],"BLOCKED")
    def test_mode_scope_not_transferable(self):
        a=asset(); b=asset(mode="download"); self.assertEqual(self.assess(b,decision_blob(a),True)["matched_claims"],[])
    def test_edition_scope_not_transferable(self):
        a=asset(); self.assertEqual(self.assess(asset(edition_id="E2"),decision_blob(a),True)["status"],"BLOCKED")
    def test_volume_scope_not_transferable(self):
        a=asset(); self.assertEqual(self.assess(asset(volume_id="V2"),decision_blob(a),True)["status"],"BLOCKED")
    def test_asset_hash_scope_not_transferable(self):
        a=asset(); self.assertEqual(self.assess(asset(asset_sha256="b"*64),decision_blob(a),True)["status"],"BLOCKED")
    def test_language_scope_not_transferable(self):
        a=asset(); self.assertEqual(self.assess(asset(iso6393="tur",tag="tr",script="Latn"),decision_blob(a),True)["status"],"BLOCKED")
    def test_language_alias_route_identity(self):
        self.assertTrue(p.language_matches(TAGS,"zho","zh-Hant","Hant"))
        self.assertFalse(p.language_matches(TAGS,"zho","zh-Hant","Hans"))
        self.assertFalse(p.language_matches(TAGS,"tur","ar","Arab"))
    def test_all_four_modes_and_translation_audio(self):
        self.assertEqual(set(p.MODE_ADAPTER.values()),set(p.MODES))
        self.assertTrue({"translation","audio"}<=p.required_claims("audio","translation"))
        self.assertNotIn("audio",p.required_claims("print","commentary"))
    def test_expired_or_revoked_refused(self):
        a=asset()
        for override in [lambda r:r.update(expires_at="2027-01-01"),lambda r:r.update(revoked=True),lambda r:r.update(decided_at="2027-01-03")]:
            self.assertEqual(self.assess(a,decision_blob(a,override=override),True)["matched_claims"],[])
    def test_wrong_role_refused(self):
        a=asset(); r=self.assess(a,decision_blob(a,override=lambda r:r.update(role="unknown")),True)
        self.assertEqual(r["matched_claims"],[])
    def test_permitted_metadata_not_technical_pass(self):
        a=asset(mode="print"); a["technical_status"]="FAIL"
        self.assertEqual(self.assess(a,decision_blob(a),True)["status"],"FAIL")
    def test_incomplete_edition(self):
        a=asset(); b=asset(volume_id="V2")
        blob=decision_blob(a,b)
        with patch.object(p,"TRUSTED_DECISION_PINS",frozenset({p.sha(blob)})):
            self.assertFalse(p.complete_edition(["V1","V2"],{"V1":[a]},TAGS,RECORDS,[blob],NOW))
            self.assertTrue(p.complete_edition(["V1","V2"],{"V1":[a],"V2":[b]},TAGS,RECORDS,[blob],NOW))
    def test_mixed_editions_not_complete(self):
        a=asset(); b=asset(volume_id="V2",edition_id="E2");blob=decision_blob(a,b)
        with patch.object(p,"TRUSTED_DECISION_PINS",frozenset({p.sha(blob)})):
            self.assertFalse(p.complete_edition(["V1","V2"],{"V1":[a],"V2":[b]},TAGS,RECORDS,[blob],NOW))
    def test_duplicate_json_keys_blocked(self):
        with self.assertRaisesRegex(ValueError,"DUPLICATE_JSON_FIELD"):p.strict_json(b'{"a":1,"a":2}')
    def test_nonfinite_json_blocked(self):
        with self.assertRaisesRegex(ValueError,"NONFINITE_JSON_NUMBER"):p.strict_json(b'{"a":NaN}')
    def test_volume_range(self):
        self.assertEqual(p.parse_range("17-18"),[17,18])
        with self.assertRaises(ValueError):p.parse_range("18-17")
    def test_trust_store_stays_empty(self):
        self.assertEqual(len(p.TRUSTED_DECISION_PINS),0)

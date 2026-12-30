import json, unittest
from copy import deepcopy
from pathlib import Path
from urllib.parse import urlsplit
POLICY=Path(__file__).with_name('target-policy.json')
GATES={'operator_solicitation_permit','cross_border_legal_review','recipient_identity_and_humanitarian_eligibility','sanctions_and_compliance_review','licensed_payment_provider','restricted_fund_accounting','independent_dual_human_approval','bank_reconciliation','privacy_review','owner_release_approval','documented_urgent_needs_and_delivery_plan'}
def verify(p):
    assert p['schema']==1 and p['destination']=='PS' and p['status']=='planning_only'
    assert all(p[k] is False for k in ('accept_donations','execute_payments','allow_personal_accounts','allow_political_or_armed_group_funding'))
    assert p['needs_without_discrimination'] is True
    assert p['recipient_model']=='verified_humanitarian_charities_with_documented_urgent_needs'
    assert set(p['required_gates'])==GATES and len(p['required_gates'])==len(GATES)
    assert set(p['priorities'])=={'food','water_sanitation','health','shelter','clothing','child_protection','education'}
    assert p['prior_mindanao_outreach']=='historical_only_no_new_local_funding'
    assert p['prior_ledger']=='synthetic_PHP_demo_not_live'
    assert all(type(p[k]) is int and p[k]==0 for k in ('partnerships_confirmed','actual_donations','actual_payments'))
    for x in p['institutional_research']:
        u=urlsplit(x['url'])
        assert u.scheme=='https' and u.hostname in ('www.ochaopt.org','www.unicef.org') and not u.username and not u.password
class TestTargetPolicy(unittest.TestCase):
    def test_target(self):
        p=json.loads(POLICY.read_text());verify(p)
        for k,value in [('destination','PH'),('accept_donations',True),('execute_payments',True),('allow_personal_accounts',True),('allow_political_or_armed_group_funding',True),('needs_without_discrimination',False),('recipient_model','unverified_individual'),('required_gates',[]),('actual_payments',1),('partnerships_confirmed',1),('actual_donations',1)]:
            bad=deepcopy(p);bad[k]=value
            with self.subTest(k=k),self.assertRaises(AssertionError):verify(bad)

    def test_research_is_not_payment_authority(self):
        q=json.loads(POLICY.with_name('palestine-organization-research.json').read_text())
        self.assertIs(q['actual_payment'],False)
        self.assertEqual(len(q['candidates']),2)
        for c in q['candidates']:
            self.assertIsNone(c['current_unfunded_urgent_need'])
            for field in ('delivery_access_verified','institutional_recipient_verified_for_project','payment_eligible'):
                self.assertIs(c[field],False)
            self.assertEqual(c['contact_status'],'not_contacted')

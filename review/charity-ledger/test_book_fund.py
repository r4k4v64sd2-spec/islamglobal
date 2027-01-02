"""No network, personal data, actual donation or actual shipment."""
import unittest,json
from copy import deepcopy
from restricted_funds import RestrictedLedger,replay,BOOK_FUND,BOOK_PURPOSE,LEGACY_FUNDS
from test_restricted_funds import event,settlement,proposal,confirm

def request(id='1',country='TR',language='tur'):
 return event('BR'+id,'book_request_review',request='DEMO-REQUEST'+id,country=country,region_ref='DEMO-REGION'+id,language=language,items=[
  {'edition':'DEMO-EDITION-A','language':language,'copies':2,'rights_review':'DEMO-PRINT-RIGHTS-A','scholarly_review':'DEMO-SCHOLAR-A','native_language_review':'DEMO-LANGUAGE-A','print_ready_review':'DEMO-PRINT-QA-A'},
  {'edition':'DEMO-EDITION-B','language':language,'copies':1,'rights_review':'DEMO-PRINT-RIGHTS-B','scholarly_review':'DEMO-SCHOLAR-B','native_language_review':'DEMO-LANGUAGE-B','print_ready_review':'DEMO-PRINT-QA-B'}],need_review='DEMO-NEED',organization='DEMO-CHARITY',organization_review='DEMO-CHARITY-REVIEW',local_distribution_review='DEMO-LOCAL-LEGAL')
def reserve(id='1',request_id='1'):
 return event('BP'+id,'reserve_books',fund=BOOK_FUND,purpose=BOOK_PURPOSE,request='DEMO-REQUEST'+request_id,proposal='DEMO-BOOK-P'+id,amount=750,printing_cost=600,delivery_cost=150,invoice_id='DEMO-INVOICE'+id,permit='DEMO-PERMIT',fiqh_review='DEMO-FIQH',budget_review='DEMO-BUDGET',customs_and_safeguarding_review='DEMO-SAFE-DELIVERY',approvers=['DEMO-APPROVER-A','DEMO-APPROVER-B'])
def fulfilled(p,r,id='1'):
 d=p['data'];q=r['data']
 return event('BC'+id,'simulate_confirm_books',proposal=d['proposal'],bank_evidence='DEMO-BANK-BOOKS'+id,delivery_evidence='DEMO-DELIVERED'+id,redaction_approval='DEMO-REDACT',public_document={'id':d['invoice_id'],'fund':BOOK_FUND,'purpose':BOOK_PURPOSE,'total':d['amount'],'currency':'PHP','mode':'SYNTHETIC_DEMO'},fulfillment={**{k:q[k] for k in ('request','country','region_ref','language','organization')},'items':[{k:i[k] for k in ('edition','copies')} for i in q['items']],'recipient_charge':0,'free_delivery_review':'DEMO-FREE-DELIVERY'})
class BookFundTests(unittest.TestCase):
 def reject(self,l,e):
  before=deepcopy(l.__dict__)
  with self.assertRaises(ValueError):l.submit(e)
  self.assertEqual(before,l.__dict__)
 def funded(self):
  l=RestrictedLedger();l.submit(settlement(BOOK_FUND));return l
 def reserved(self):
  l=self.funded();r=request();p=reserve();l.submit(r);l.submit(p);return l,r,p
 def test_four_funds_exact_separation_and_hash_replay(self):
  l=self.funded();r=request();p=reserve();l.submit(r);l.submit(p);l.submit(fulfilled(p,r))
  self.assertEqual(set(l.funds),set(LEGACY_FUNDS)|{BOOK_FUND});self.assertEqual(l.funds[BOOK_FUND]['paid'],750)
  self.assertTrue(all(l.funds[f]['paid']==0 for f in LEGACY_FUNDS))
  report=l.public_demo_report();self.assertEqual(report,replay(l.events).public_demo_report());self.assertEqual(report['synthetic_delivered_book_copies'],3)
  for k in ('actual_donations','actual_payments','actual_book_requests','actual_books_delivered'):self.assertEqual(report[k],0)
  self.assertIs(report['book_requests_open'],False);self.assertIs(report['accept_donations'],False);self.assertIs(report['execute_payments'],False)
  for secret in ('DEMO-CHARITY','DEMO-REQUEST','DEMO-EDITION','DEMO-REGION','DEMO-APPROVER','DEMO-NEED','"country"','"language"'):
   self.assertNotIn(secret,json.dumps(report))
 def test_fund_not_zakat_or_other(self):
  l=RestrictedLedger();bad=settlement(BOOK_FUND);bad['data']['intention']='zakat';self.reject(l,bad)
  l.submit(settlement('zakat_relief'));l.submit(request());self.reject(l,reserve())
  for k in LEGACY_FUNDS:
   x=reserve();x['data']['fund']=k;self.reject(l,x)
  self.reject(l,event('T','transfer',source='zakat_relief',target=BOOK_FUND,amount=1))
 def test_generic_reserve_cannot_bypass_book_review(self):
  l=self.funded();self.reject(l,proposal(BOOK_FUND))
  self.reject(l,reserve())
 def test_country_language_match_no_inference(self):
  for key,value in [('country','ZZ'),('language','zzzzz'),('language','und'),('language','tr'),('region_ref','Address of real person')]:
   r=request();r['data'][key]=value
   with self.subTest(key=key,value=value):self.reject(RestrictedLedger(),r)
  for country,language in [('BR','por'),('TR','tur'),('PS','ara'),('IN','hin'),('CA','csw')]:
   l=RestrictedLedger()
   with self.subTest(country=country,language=language):self.assertTrue(l.submit(request(country=country,language=language)))
 def test_all_edition_checks_needed(self):
  for k,val in [('language','eng'),('rights_review',''),('scholarly_review',None),('native_language_review','real'),('print_ready_review',''),('copies',True),('copies',0),('copies',1001),('edition','unknown')]:
   r=request();r['data']['items'][0][k]=val
   with self.subTest(k=k):self.reject(RestrictedLedger(),r)
  for bad in ([],[request()['data']['items'][0]]*2):
   r=request();r['data']['items']=bad;self.reject(RestrictedLedger(),r)
 def test_no_private_personal_fields(self):
  for field in ['name','address','phone','religion','age','income','child_name','email','health']:
   r=request();r['data'][field]='private';self.reject(RestrictedLedger(),r)
  r=request();r['data']['items'][0]['free_text']='no';self.reject(RestrictedLedger(),r)
 def test_org_need_and_distribution_evidence(self):
  for field in ('need_review','organization','organization_review','local_distribution_review'):
   r=request();r['data'][field]='';self.reject(RestrictedLedger(),r)
 def test_book_cost_and_approval_gates(self):
  l=self.funded();l.submit(request())
  for k,val in [('printing_cost',601),('delivery_cost',-1),('amount',1001),('budget_review',''),('permit',''),('fiqh_review',''),('customs_and_safeguarding_review',''),('approvers',['DEMO-A','DEMO-A']),('approvers',['DEMO-A']),('purpose','general_overhead')]:
   p=reserve();p['data'][k]=val
   with self.subTest(k=k):self.reject(l,p)
  self.assertTrue(l.submit(reserve()))
  self.reject(l,reserve(id='2'))
 def test_duplicate_invoice_and_public_document_amount(self):
  l,r,p=self.reserved();r2=request(id='2');l.submit(r2);p2=reserve(id='2',request_id='2');p2['data']['invoice_id']=p['data']['invoice_id'];self.reject(l,p2)
  c=fulfilled(p,r);c['data']['public_document']['total']=True;self.reject(l,c)
 def test_generic_confirmation_blocked(self):
  l,r,p=self.reserved()
  c=fulfilled(p,r);c['kind']='simulate_confirm';del c['data']['fulfillment'];self.reject(l,c)
 def test_fulfillment_exact_requested_language_edition_copy_and_free(self):
  l,r,p=self.reserved()
  for k,val in [('country','US'),('language','eng'),('region_ref','DEMO-OTHER'),('organization','DEMO-OTHER'),('request','DEMO-OTHER'),('recipient_charge',1),('recipient_charge',False),('free_delivery_review',''),('items',[{'edition':'DEMO-EDITION-A','copies':1}]),('items',[{'edition':'DEMO-OTHER','copies':3}])]:
   c=fulfilled(p,r);c['data']['fulfillment'][k]=val
   with self.subTest(k=k):self.reject(l,c)
  self.assertTrue(l.submit(fulfilled(p,r)))
  self.reject(l,fulfilled(p,r,id='2'))
 def test_cancel_freeze_refund_and_replay(self):
  l,r,p=self.reserved();l.submit(event('CANCEL','cancel',proposal=p['data']['proposal']))
  self.assertEqual(l.book_requests[r['data']['request']]['state'],'reviewed')
  p=reserve(id='2');l.submit(p);l.submit(event('F','freeze',reason='permit_expired'))
  self.reject(l,fulfilled(p,r));self.reject(l,request(id='2'))
  l.submit(event('CANCEL2','cancel',proposal=p['data']['proposal']))
  l.submit(event('REFUND','refund',receipt='DEMO-R1',amount=1000,bank_evidence='DEMO-REFUNDED'))
  self.assertEqual(l.funds[BOOK_FUND]['available'],0)
  self.assertEqual(replay(l.events).public_demo_report(),l.public_demo_report())
 def test_tamper_and_idempotency(self):
  l=self.funded();r=request();self.assertTrue(l.submit(r));self.assertFalse(l.submit(r))
  corrupted=deepcopy(r);corrupted['data']['region_ref']='DEMO-REGIONX';self.reject(l,corrupted)
  rows=deepcopy(l.events);rows[-1]['event']['data']['country']='US'
  with self.assertRaises(ValueError):replay(rows)

class BookPolicyTests(unittest.TestCase):
 def test_policy_keeps_book_fund_pending(self):
  from pathlib import Path
  p=json.loads(Path(__file__).with_name('target-policy.json').read_text());b=p['book_fund_v3']
  self.assertEqual(b['scope'],'worldwide_country_region_requested_language_match')
  self.assertEqual(b['fund'],BOOK_FUND);self.assertEqual(b['intention'],'voluntary_sadaqa');self.assertEqual(b['purposes'],[BOOK_PURPOSE]);self.assertTrue(b['preserve_legacy_restrictions'])
  for field in ('accept_donations','accept_book_requests','execute_payments','automatic_payout','interfund_transfer'):self.assertIs(b[field],False)
  for field in ('recipient_charge','actual_book_requests','actual_books_printed_or_delivered','confirmed_partners'):self.assertEqual(b[field],0)
  self.assertTrue(b['requires_verified_local_charity_and_documented_need']);self.assertIn('written_print_and_distribution_rights',b['required_gates']);self.assertIn('two_independent_human_approvals',b['required_gates']);self.assertIn('privacy_and_redaction_review',b['required_gates']);self.assertIn('owner_release_approval',b['required_gates'])

class FundPriorityPolicyTests(unittest.TestCase):
 def test_priority_only_within_four_restricted_funds(self):
  from pathlib import Path
  p=json.loads(Path(__file__).with_name('target-policy.json').read_text());v=p['need_priority_v4']
  self.assertTrue(v['four_restricted_funds_preserved']);self.assertTrue(v['donor_intention_preserved']);self.assertTrue(v['rank_within_chosen_fund_only']);self.assertEqual(v['actual_decisions'],0)
  for k in ('interfund_transfer','allow_general_overhead','automatic_recipient_selection','automatic_payout'):self.assertIs(v[k],False)
  self.assertEqual(set(v['priority_criteria']),{'documented_urgent_need','eligible_purpose_and_recipient','verified_organization_and_local_access','available_restricted_budget','safe_and_lawful_delivery','independent_two_human_review'})

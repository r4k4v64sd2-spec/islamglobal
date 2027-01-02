import unittest,json
from copy import deepcopy
from restricted_funds import RestrictedLedger,replay,FUNDS,LEGACY_FUNDS,BOOK_FUND,BOOK_PURPOSE
from ledger import digest

def event(id,kind,**d):return {'id':'DEMO-'+id,'kind':kind,'data':d}

def settlement(k,id='1',n=1000):return event('S'+id,'settlement',fund=k,intention=FUNDS[k][0],amount=n,receipt='DEMO-R'+id,bank_evidence='DEMO-B'+id,currency='PHP',fee=0)

def proposal(k,id='1',purpose=None,n=500):return event('P'+id,'reserve',fund=k,purpose=purpose or sorted(FUNDS[k][1])[0],amount=n,proposal='DEMO-P'+id,recipient='DEMO-ORG',recipient_review='DEMO-ELIGIBLE',fiqh_review='DEMO-FIQH',temlik_evidence='DEMO-TEMLIK' if FUNDS[k][0]=='zakat' else None,approvers=['DEMO-A','DEMO-B'],permit='DEMO-PERMIT',invoice_id='DEMO-I'+id)

def confirm(p,id='1'):
 d=p['data'];return event('C'+id,'simulate_confirm',proposal=d['proposal'],bank_evidence='DEMO-PAID'+id,delivery_evidence='DEMO-DELIVERY'+id,redaction_approval='DEMO-REDACT',public_document={'id':d['invoice_id'],'fund':d['fund'],'purpose':d['purpose'],'total':d['amount'],'currency':'PHP','mode':'SYNTHETIC_DEMO'})

class FundTests(unittest.TestCase):
 def reject(self,l,e):
  before=deepcopy(l.public_demo_report());events=deepcopy(l.events)
  with self.assertRaises(ValueError):l.submit(e)
  self.assertEqual(before,l.public_demo_report());self.assertEqual(events,l.events)
 def test_three_funds(self):
  l=RestrictedLedger()
  for i,k in enumerate(LEGACY_FUNDS):
   id=str(i);p=proposal(k,id);l.submit(settlement(k,id));l.submit(p);l.submit(confirm(p,id));self.assertEqual(l.funds[k]['paid'],500)
  self.assertEqual(replay(l.events).public_demo_report(),l.public_demo_report());r=l.public_demo_report();self.assertEqual(r['actual_payments'],0);self.assertFalse(r['accept_donations']);self.assertEqual(len(r['public_documents']),3)
  for x in r['public_documents']:self.assertEqual(x['sha256'],digest(x['document']))
  self.assertNotIn('DEMO-ORG',json.dumps(r));self.assertNotIn('DEMO-A',json.dumps(r))
 def test_no_interfund_spending(self):
  l=RestrictedLedger();l.submit(settlement('zakat_relief'));self.reject(l,proposal('sadaqa_jariya_mosque'));self.reject(l,proposal('zakat_students'));self.reject(l,event('X','transfer',source='zakat_relief',target='zakat_students',amount=5))
 def test_wrong_intention_fees_and_currency(self):
  for key,val in [('intention','sadaqa_jariya'),('fee',1),('currency','USD'),('amount',1.5),('receipt','REAL-123')]:
   e=settlement('zakat_relief');e['data'][key]=val
   with self.subTest(key=key):self.reject(RestrictedLedger(),e)
 def test_restricted_zakat(self):
  l=RestrictedLedger();l.submit(settlement('zakat_relief'))
  for key,val in [('purpose','mosque_construction'),('purpose','general_overhead'),('temlik_evidence',None),('fiqh_review',''),('recipient_review',''),('approvers',['DEMO-A','DEMO-A'])]:
   p=proposal('zakat_relief');p['data'][key]=val
   with self.subTest(key=key,val=val):self.reject(l,p)
 def test_wrong_document_and_privacy(self):
  l=RestrictedLedger();l.submit(settlement('zakat_students'));p=proposal('zakat_students');l.submit(p)
  for key,val in [('total',499),('fund','zakat_relief'),('mode','REAL'),('name','PRIVATE'),('currency','USD')]:
   c=confirm(p);c['data']['public_document'][key]=val
   with self.subTest(key=key):self.reject(l,c)
  c=confirm(p);c['data']['redaction_approval']='';self.reject(l,c);self.assertTrue(l.submit(confirm(p)))
 def test_retry_and_tamper(self):
  l=RestrictedLedger();s=settlement('zakat_relief');self.assertTrue(l.submit(s));self.assertFalse(l.submit(s));bad=deepcopy(s);bad['data']['amount']=100;self.reject(l,bad);rows=deepcopy(l.events);rows[0]['hash']='0'*64
  with self.assertRaises(ValueError):replay(rows)
 def test_refund_cancel_freeze(self):
  l=RestrictedLedger();l.submit(settlement('zakat_relief'));p=proposal('zakat_relief');l.submit(p);l.submit(event('F','freeze',reason='reconciliation_mismatch'));self.reject(l,confirm(p));self.reject(l,settlement('zakat_students','2'));l.submit(event('Z','cancel',proposal='DEMO-P1'));l.submit(event('RF','refund',receipt='DEMO-R1',amount=1000,bank_evidence='DEMO-REFUND'));self.assertEqual(l.funds['zakat_relief']['available'],0)

class PublicExportTests(unittest.TestCase):
 def test_export_and_fail_closed(self):
  from tempfile import TemporaryDirectory
  from pathlib import Path
  from export_public_demo import export
  with TemporaryDirectory() as d:
   source=Path(d)/'journal.json';public=Path(d)/'public.json';l=RestrictedLedger();l.submit(settlement('zakat_students'));p=proposal('zakat_students');l.submit(p);l.submit(confirm(p));source.write_text(json.dumps(l.events));r=export(source,public);self.assertEqual(json.loads(public.read_text()),r);self.assertNotIn('recipient',public.read_text());self.assertNotIn('approvers',public.read_text());old=public.read_bytes();tampered=deepcopy(l.events);tampered[-1]['hash']='0'*64;source.write_text(json.dumps(tampered));
   with self.assertRaises(ValueError):export(source,public)
   self.assertEqual(public.read_bytes(),old)
   with self.assertRaises(ValueError):export(source,source)
 def test_policy_alignment(self):
  from pathlib import Path
  p=json.loads(Path(__file__).with_name('target-policy.json').read_text());cfg=p['restricted_funds_v2'];self.assertFalse(p['accept_donations']);self.assertFalse(p['execute_payments']);self.assertFalse(cfg['automatic_payout']);self.assertFalse(cfg['interfund_transfer']);self.assertEqual(set(cfg['funds']),set(LEGACY_FUNDS));
  for k,v in LEGACY_FUNDS.items():self.assertEqual((cfg['funds'][k]['intention'],set(cfg['funds'][k]['purposes'])),v)
  books=p['book_fund_v3'];self.assertEqual(books['fund'],BOOK_FUND);self.assertEqual((books['intention'],set(books['purposes'])),FUNDS[BOOK_FUND]);self.assertFalse(books['accept_book_requests']);self.assertFalse(books['automatic_payout']);self.assertFalse(books['interfund_transfer'])

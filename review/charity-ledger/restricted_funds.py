"""Review-only extension. Synthetic events, no network, no money movement.
Public disclosure is an allowlisted projection, not publication of original invoices.
"""
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import json
from dataclasses import dataclass, field
from ledger import require, demo_id, amount, digest, ZERO

LEGACY_FUNDS={
 'zakat_relief':('zakat',{'food','shelter','medical'}),
 'zakat_students':('zakat',{'education','shelter','subsistence'}),
 'sadaqa_jariya_mosque':('sadaqa_jariya',{'mosque_construction','permanent_structure'}),
}
BOOK_FUND='sadaqa_books_worldwide'
BOOK_PURPOSE='book_printing_distribution'
FUNDS={**LEGACY_FUNDS,BOOK_FUND:('voluntary_sadaqa',{BOOK_PURPOSE})}
# ISO currency/exponent must be separately approved before production. Synthetic PHP centavos only.
CURRENCY='PHP'
FIELDS=('received','refunded','reserved','paid','available')

def fund(k):
 require(isinstance(k,str) and k in FUNDS,'unknown restricted fund');return k

def check_fields(d,keys):require(isinstance(d,dict) and set(d)==set(keys),'unexpected or missing event field')

@lru_cache(maxsize=1)
def geography_and_languages():
 # Existing source-backed project catalogues; never silently substitute a language.
 root=Path(__file__).resolve().parents[2]
 countries=json.loads((root/'portfolio/islamglobal-country-area-labels.json').read_text(encoding='utf-8'))['labels']
 languages=json.loads((root/'site/locales/world-catalog.json').read_text(encoding='utf-8'))['rows']
 return frozenset(countries),frozenset(r[0] for r in languages if r[3] in ('individual','macrolanguage'))

def validate_book_items(items,language):
 require(isinstance(items,list) and 1<=len(items)<=100,'book set must contain 1 to 100 editions')
 seen=set();copies=0
 for item in items:
  check_fields(item,['edition','language','copies','rights_review','scholarly_review','native_language_review','print_ready_review'])
  edition=demo_id(item['edition']); require(edition not in seen,'duplicate edition in book set'); seen.add(edition)
  require(item['language']==language,'edition/request language mismatch')
  require(type(item['copies']) is int and 1<=item['copies']<=1000,'invalid copy count'); copies+=item['copies']
  for k in ('rights_review','scholarly_review','native_language_review','print_ready_review'):demo_id(item[k])
 require(copies<=1000,'synthetic request copy limit exceeded')
 return copies

@dataclass
class RestrictedLedger:
 events:list=field(default_factory=list)
 seen:dict=field(default_factory=dict)
 funds:dict=field(default_factory=lambda:{k:{f:0 for f in FIELDS} for k in FUNDS})
 receipts:dict=field(default_factory=dict)
 proposals:dict=field(default_factory=dict)
 evidence:set=field(default_factory=set)
 documents:dict=field(default_factory=dict)
 book_requests:dict=field(default_factory=dict)
 frozen:bool=False
 def fresh(self,value):
  v=demo_id(value);require(v not in self.evidence,'duplicate evidence'); self.evidence.add(v);return v
 def submit(self,event):
  event=deepcopy(event);check_fields(event,['id','kind','data']); eid=demo_id(event['id']); fp=digest(event)
  if eid in self.seen:
   require(self.seen[eid]==fp,'conflicting event retry');return False
  trial=deepcopy(self);trial.apply(event['kind'],event['data'])
  for b in trial.funds.values():
   require(all(type(v) is int and v>=0 for v in b.values()),'negative balance')
   require(b['received']-b['refunded']==b['reserved']+b['paid']+b['available'],'restricted balance mismatch')
  row={'sequence':len(trial.events)+1,'previous':trial.events[-1]['hash'] if trial.events else ZERO,'event':event};row['hash']=digest(row)
  trial.events.append(row);trial.seen[eid]=fp;self.__dict__.update(trial.__dict__);return True
 def apply(self,kind,d):
  if kind=='freeze':
   check_fields(d,['reason']);require(d['reason'] in {'permit_expired','reconciliation_mismatch','compliance_alert'},'invalid freeze reason');self.frozen=True;return
  if kind=='settlement':
   check_fields(d,['fund','intention','amount','receipt','bank_evidence','currency','fee']);k=fund(d['fund']);n=amount(d['amount']);r=demo_id(d['receipt'])
   require(not self.frozen and d['currency']==CURRENCY and d['intention']==FUNDS[k][0] and r not in self.receipts,'invalid settlement')
   require(type(d['fee']) is int and d['fee']==0,'fees must be separately financed; never debit this restricted fund')
   self.fresh(d['bank_evidence']);self.receipts[r]={'fund':k,'amount':n,'refunded':0};b=self.funds[k];b['received']+=n;b['available']+=n;return
  if kind=='book_request_review':
   # A private, reviewed synthetic request. No identity, address, phone, or free text.
   check_fields(d,['request','country','region_ref','language','items','need_review','organization','organization_review','local_distribution_review'])
   req=demo_id(d['request']); countries,languages=geography_and_languages()
   require(not self.frozen and req not in self.book_requests,'request review blocked')
   require(isinstance(d['country'],str) and d['country'] in countries,'unknown country/area')
   require(isinstance(d['language'],str) and d['language'] in languages,'unknown language identity')
   for k in ('region_ref','need_review','organization','organization_review','local_distribution_review'):demo_id(d[k])
   copies=validate_book_items(d['items'],d['language'])
   self.book_requests[req]={**d,'copies':copies,'state':'reviewed'};return
  if kind=='reserve_books':
   check_fields(d,['fund','purpose','request','proposal','amount','printing_cost','delivery_cost','invoice_id','permit','fiqh_review','budget_review','customs_and_safeguarding_review','approvers'])
   k=fund(d['fund']); n=amount(d['amount']); p=demo_id(d['proposal']); req=demo_id(d['request'])
   require(k==BOOK_FUND and d['purpose']==BOOK_PURPOSE,'books need separate voluntary fund')
   require(not self.frozen and p not in self.proposals and req in self.book_requests and self.book_requests[req]['state']=='reviewed','book reservation blocked')
   b=self.funds[k];require(n<=b['available'],'book fund insufficient')
   require(amount(d['printing_cost'],zero=True)+amount(d['delivery_cost'],zero=True)==n,'book cost breakdown mismatch')
   for f in ('invoice_id','permit','fiqh_review','budget_review','customs_and_safeguarding_review'):demo_id(d[f])
   require(d['invoice_id'] not in self.documents and all(x['invoice_id']!=d['invoice_id'] or x['state']=='cancelled' for x in self.proposals.values()),'duplicate active book invoice')
   a=d['approvers'];require(isinstance(a,list) and len(a)==2 and len({demo_id(x) for x in a})==2,'two distinct human reviewers required')
   b['available']-=n;b['reserved']+=n;self.proposals[p]={**d,'state':'reserved'};self.book_requests[req]['state']='reserved';return
  if kind=='reserve':
   check_fields(d,['fund','purpose','amount','proposal','recipient','recipient_review','fiqh_review','temlik_evidence','approvers','permit','invoice_id'])
   k=fund(d['fund']);n=amount(d['amount']);p=demo_id(d['proposal']);b=self.funds[k];require(k!=BOOK_FUND,'books require edition and request review');require(not self.frozen and p not in self.proposals and d['purpose'] in FUNDS[k][1] and n<=b['available'],'restricted disbursement blocked')
   for f in ['recipient','recipient_review','fiqh_review','permit','invoice_id']:demo_id(d[f])
   # Both zakat funds require proof of recipient eligibility and the proposed temlik pathway.
   if FUNDS[k][0]=='zakat':demo_id(d['temlik_evidence'])
   else:require(d['temlik_evidence'] is None,'temlik field not relevant to this sadaqa fund')
   a=d['approvers'];require(isinstance(a,list) and len(a)==2 and len({demo_id(x) for x in a})==2,'two distinct human reviewers required')
   b['available']-=n;b['reserved']+=n;self.proposals[p]={**d,'state':'reserved'};return
  if kind in ('simulate_confirm','simulate_confirm_books'):
   keys=['proposal','bank_evidence','delivery_evidence','public_document','redaction_approval']
   if kind=='simulate_confirm_books':keys+=['fulfillment']
   check_fields(d,keys);p=demo_id(d['proposal']);require(not self.frozen and p in self.proposals and self.proposals[p]['state']=='reserved','payment confirmation blocked');pr=self.proposals[p];k=pr['fund'];n=pr['amount']
   require((k==BOOK_FUND)==(kind=='simulate_confirm_books'),'book fulfillment evidence required')
   if k==BOOK_FUND:
    req=self.book_requests[pr['request']]; f=d['fulfillment']
    check_fields(f,['request','country','region_ref','language','organization','items','recipient_charge','free_delivery_review'])
    for key in ('request','country','region_ref','language','organization'):require(f[key]==req[key],'book fulfillment/request mismatch')
    require(type(f['recipient_charge']) is int and f['recipient_charge']==0,'recipient cannot be charged')
    demo_id(f['free_delivery_review'])
    require(isinstance(f['items'],list),'missing fulfillment editions')
    actual={}
    for item in f['items']:
     check_fields(item,['edition','copies']);e=demo_id(item['edition']);require(e not in actual and type(item['copies']) is int and item['copies']>0,'invalid fulfilled edition');actual[e]=item['copies']
    require(actual=={i['edition']:i['copies'] for i in req['items']},'wrong or incomplete book set')
   self.fresh(d['bank_evidence']);self.fresh(d['delivery_evidence']);demo_id(d['redaction_approval'])
   # Only this exact, nonsensitive synthetic document shape may leave the private journal.
   doc=d['public_document'];check_fields(doc,['id','fund','purpose','total','currency','mode']);docid=demo_id(doc['id'])
   require(docid==pr['invoice_id'] and docid not in self.documents and doc['fund']==k and doc['purpose']==pr['purpose'] and type(doc['total']) is int and doc['total']==n and doc['currency']==CURRENCY and doc['mode']=='SYNTHETIC_DEMO','redacted document mismatch')
   self.documents[docid]={'document':deepcopy(doc),'sha256':digest(doc)};b=self.funds[k];b['reserved']-=n;b['paid']+=n;pr['state']='simulated_confirmed'
   if k==BOOK_FUND:self.book_requests[pr['request']]['state']='simulated_delivered'
   return
  if kind=='cancel':
   check_fields(d,['proposal']);p=demo_id(d['proposal']);require(p in self.proposals and self.proposals[p]['state']=='reserved','cancel blocked');pr=self.proposals[p];b=self.funds[pr['fund']];b['reserved']-=pr['amount'];b['available']+=pr['amount'];pr['state']='cancelled'
   if pr['fund']==BOOK_FUND:self.book_requests[pr['request']]['state']='reviewed'
   return
  if kind=='refund':
   check_fields(d,['receipt','amount','bank_evidence']);r=demo_id(d['receipt']);n=amount(d['amount']);require(r in self.receipts,'unknown receipt');rr=self.receipts[r];b=self.funds[rr['fund']];require(n<=rr['amount']-rr['refunded'] and n<=b['available'],'refund blocked');self.fresh(d['bank_evidence']);rr['refunded']+=n;b['refunded']+=n;b['available']-=n;return
  raise ValueError('no real payment API or interfund transfer')
 def public_demo_report(self):
  return {'mode':'SYNTHETIC_DEMO','accept_donations':False,'execute_payments':False,'actual_donations':0,'actual_payments':0,'actual_book_requests':0,'actual_books_delivered':0,'book_requests_open':False,'synthetic_delivered_book_copies':sum(r['copies'] for r in self.book_requests.values() if r['state']=='simulated_delivered'),'currency':CURRENCY,'units':'centavos','funds':deepcopy(self.funds),'public_documents':deepcopy(list(self.documents.values())),'synthetic_event_count':len(self.events),'synthetic_head_hash':self.events[-1]['hash'] if self.events else ZERO}

def replay(rows):
 l=RestrictedLedger()
 for row in rows:
  check_fields(row,['sequence','previous','event','hash']);require(l.submit(row['event']),'duplicate event');require(l.events[-1]==row,'hash chain mismatch')
 return l

"""Review-only extension. Synthetic events, no network, no money movement.
Public disclosure is an allowlisted projection, not publication of original invoices.
"""
from copy import deepcopy
from dataclasses import dataclass, field
from ledger import require, demo_id, amount, digest, ZERO

FUNDS={
 'zakat_relief':('zakat',{'food','shelter','medical'}),
 'zakat_students':('zakat',{'education','shelter','subsistence'}),
 'sadaqa_jariya_mosque':('sadaqa_jariya',{'mosque_construction','permanent_structure'}),
}
# ISO currency/exponent must be separately approved before production. Synthetic PHP centavos only.
CURRENCY='PHP'
FIELDS=('received','refunded','reserved','paid','available')

def fund(k):
 require(isinstance(k,str) and k in FUNDS,'unknown restricted fund');return k

def check_fields(d,keys):require(isinstance(d,dict) and set(d)==set(keys),'unexpected or missing event field')

@dataclass
class RestrictedLedger:
 events:list=field(default_factory=list)
 seen:dict=field(default_factory=dict)
 funds:dict=field(default_factory=lambda:{k:{f:0 for f in FIELDS} for k in FUNDS})
 receipts:dict=field(default_factory=dict)
 proposals:dict=field(default_factory=dict)
 evidence:set=field(default_factory=set)
 documents:dict=field(default_factory=dict)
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
  if kind=='reserve':
   check_fields(d,['fund','purpose','amount','proposal','recipient','recipient_review','fiqh_review','temlik_evidence','approvers','permit','invoice_id'])
   k=fund(d['fund']);n=amount(d['amount']);p=demo_id(d['proposal']);b=self.funds[k];require(not self.frozen and p not in self.proposals and d['purpose'] in FUNDS[k][1] and n<=b['available'],'restricted disbursement blocked')
   for f in ['recipient','recipient_review','fiqh_review','permit','invoice_id']:demo_id(d[f])
   # Both zakat funds require proof of recipient eligibility and the proposed temlik pathway.
   if FUNDS[k][0]=='zakat':demo_id(d['temlik_evidence'])
   else:require(d['temlik_evidence'] is None,'temlik field not relevant to this sadaqa fund')
   a=d['approvers'];require(isinstance(a,list) and len(a)==2 and len({demo_id(x) for x in a})==2,'two distinct human reviewers required')
   b['available']-=n;b['reserved']+=n;self.proposals[p]={**d,'state':'reserved'};return
  if kind=='simulate_confirm':
   check_fields(d,['proposal','bank_evidence','delivery_evidence','public_document','redaction_approval']);p=demo_id(d['proposal']);require(not self.frozen and p in self.proposals and self.proposals[p]['state']=='reserved','payment confirmation blocked');pr=self.proposals[p];k=pr['fund'];n=pr['amount']
   self.fresh(d['bank_evidence']);self.fresh(d['delivery_evidence']);demo_id(d['redaction_approval'])
   # Only this exact, nonsensitive synthetic document shape may leave the private journal.
   doc=d['public_document'];check_fields(doc,['id','fund','purpose','total','currency','mode']);docid=demo_id(doc['id'])
   require(docid==pr['invoice_id'] and docid not in self.documents and doc['fund']==k and doc['purpose']==pr['purpose'] and doc['total']==n and doc['currency']==CURRENCY and doc['mode']=='SYNTHETIC_DEMO','redacted document mismatch')
   self.documents[docid]={'document':deepcopy(doc),'sha256':digest(doc)};b=self.funds[k];b['reserved']-=n;b['paid']+=n;pr['state']='simulated_confirmed';return
  if kind=='cancel':
   check_fields(d,['proposal']);p=demo_id(d['proposal']);require(p in self.proposals and self.proposals[p]['state']=='reserved','cancel blocked');pr=self.proposals[p];b=self.funds[pr['fund']];b['reserved']-=pr['amount'];b['available']+=pr['amount'];pr['state']='cancelled';return
  if kind=='refund':
   check_fields(d,['receipt','amount','bank_evidence']);r=demo_id(d['receipt']);n=amount(d['amount']);require(r in self.receipts,'unknown receipt');rr=self.receipts[r];b=self.funds[rr['fund']];require(n<=rr['amount']-rr['refunded'] and n<=b['available'],'refund blocked');self.fresh(d['bank_evidence']);rr['refunded']+=n;b['refunded']+=n;b['available']-=n;return
  raise ValueError('no real payment API or interfund transfer')
 def public_demo_report(self):
  return {'mode':'SYNTHETIC_DEMO','accept_donations':False,'execute_payments':False,'actual_donations':0,'actual_payments':0,'currency':CURRENCY,'units':'centavos','funds':deepcopy(self.funds),'public_documents':deepcopy(list(self.documents.values())),'synthetic_event_count':len(self.events),'synthetic_head_hash':self.events[-1]['hash'] if self.events else ZERO}

def replay(rows):
 l=RestrictedLedger()
 for row in rows:
  check_fields(row,['sequence','previous','event','hash']);require(l.submit(row['event']),'duplicate event');require(l.events[-1]==row,'hash chain mismatch')
 return l

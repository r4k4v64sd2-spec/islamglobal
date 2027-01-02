"""DEMO ONLY: restricted-fund accounting and simulated payment confirmation.
No API, credentials, payment instructions, bank routing or funds custody.
Amounts are integer PHP centavos. All identifiers must be synthetic.
"""
from copy import deepcopy
import hashlib,json,re
from dataclasses import dataclass,field
CATEGORIES=("mosque","food","clothing","education","other_verified_need")
MAX=10**12
ZERO="0"*64
def require(ok,msg):
    if not ok:raise ValueError(msg)
def demo_id(value):
    require(isinstance(value,str) and re.fullmatch(r"DEMO-[A-Z0-9-]{1,50}",value),"synthetic DEMO ID required")
    return value
def amount(n,zero=False):
    require(type(n) is int and (0 if zero else 1)<=n<=MAX,"integer PHP centavos required")
    return n
def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
def check_cat(category):
    require(category in CATEGORIES,"unapproved or restricted category")
    return category
@dataclass
class Ledger:
    events:list=field(default_factory=list)
    seen:dict=field(default_factory=dict)
    receipts:dict=field(default_factory=dict)
    proposals:dict=field(default_factory=dict)
    budgets:dict=field(default_factory=dict)
    recipients:dict=field(default_factory=dict)
    provider_evidence:set=field(default_factory=set)
    balances:dict=field(default_factory=lambda:{c:dict(gross=0,fees=0,net=0,refunds=0,reserved=0,disbursed=0,available=0) for c in CATEGORIES})
    frozen:bool=False
    def submit(self,event):
        ev=deepcopy(event)
        require(isinstance(ev,dict) and set(ev)=={"id","kind","data"},"invalid event envelope")
        eid=demo_id(ev["id"]);fingerprint=digest(ev)
        if eid in self.seen:
            require(self.seen[eid]==fingerprint,"conflicting duplicate event")
            return False
        require(isinstance(ev["data"],dict),"invalid event data")
        trial=deepcopy(self);trial._apply(ev["kind"],ev["data"])
        trial._assert_conservation()
        previous=trial.events[-1]["hash"] if trial.events else ZERO
        row={"sequence":len(trial.events)+1,"previous":previous,"event":ev}
        row["hash"]=digest(row);trial.events.append(row);trial.seen[eid]=fingerprint
        self.__dict__.update(trial.__dict__)
        return True
    def _schema(self,d,keys):require(set(d)==set(keys),"unexpected or missing event fields")
    def _unique_evidence(self,value):
        value=demo_id(value)
        require(value not in self.provider_evidence,"duplicate provider confirmation")
        self.provider_evidence.add(value)
    def _apply(self,kind,d):
        if kind=="freeze":
            self._schema(d,["reason"]);require(d["reason"] in ("reconciliation_mismatch","permit_expired","compliance_alert"),"invalid freeze reason")
            self.frozen=True;return
        if kind=="verify_recipient":
            self._schema(d,["recipient","category","evidence","status"])
            r=demo_id(d["recipient"]);c=check_cat(d["category"]);e=demo_id(d["evidence"])
            require(d["status"] in ("verified_demo","revoked"),"recipient status")
            self.recipients[(r,c)]=(d["status"],e);return
        if kind=="settlement":
            self._schema(d,["receipt","category","gross","fee","net","currency","evidence","fee_disclosed"])
            receipt=demo_id(d["receipt"]);c=check_cat(d["category"])
            require(receipt not in self.receipts,"duplicate provider receipt")
            g=amount(d["gross"]);f=amount(d["fee"],True);n=amount(d["net"])
            require(d["currency"]=="PHP" and g-f==n and (not f or d["fee_disclosed"] is True),"settlement mismatch or undisclosed fee")
            self._unique_evidence(d["evidence"])
            self.receipts[receipt]={"category":c,"net":n,"refunded":0}
            b=self.balances[c];b["gross"]+=g;b["fees"]+=f;b["net"]+=n;b["available"]+=n;return
        if kind=="budget":
            self._schema(d,["budget","category","recipient","limit","approvers","permit","invoice"])
            k=demo_id(d["budget"]);c=check_cat(d["category"]);r=demo_id(d["recipient"]);a=d["approvers"]
            require(k not in self.budgets,"budget immutable")
            require(not self.frozen and self.recipients.get((r,c),(None,None))[0]=="verified_demo","budget blocked")
            require(isinstance(a,list) and len(a)==2 and len({demo_id(x) for x in a})==2,"two distinct approvals required")
            demo_id(d["permit"]);demo_id(d["invoice"]);lim=amount(d["limit"])
            self.budgets[k]={"category":c,"recipient":r,"limit":lim,"used":0,"recipient_evidence":self.recipients[(r,c)][1]};return
        if kind=="reserve":
            self._schema(d,["proposal","budget","amount"])
            p=demo_id(d["proposal"]);k=demo_id(d["budget"]);n=amount(d["amount"])
            require(not self.frozen and p not in self.proposals and k in self.budgets,"reservation blocked")
            bu=self.budgets[k];c=bu["category"];r=bu["recipient"];b=self.balances[c]
            require(self.recipients.get((r,c))==("verified_demo",bu["recipient_evidence"]),"recipient review changed")
            require(n<=b["available"] and n<=bu["limit"]-bu["used"],"insufficient restricted funds or budget cap")
            b["available"]-=n;b["reserved"]+=n;bu["used"]+=n
            self.proposals[p]={"budget":k,"amount":n,"status":"reserved"};return
        if kind in ("simulate_confirm","cancel"):
            self._schema(d,["proposal","evidence"] if kind=="simulate_confirm" else ["proposal"])
            p=demo_id(d["proposal"]);require(p in self.proposals,"unknown proposal")
            pr=self.proposals[p];require(pr["status"]=="reserved","proposal not pending")
            bu=self.budgets[pr["budget"]];c=bu["category"];n=pr["amount"];b=self.balances[c]
            if kind=="simulate_confirm":
                self._unique_evidence(d["evidence"])
                require(not self.frozen and self.recipients.get((bu["recipient"],c))==("verified_demo",bu["recipient_evidence"]),"confirmation blocked")
                b["reserved"]-=n;b["disbursed"]+=n;pr["status"]="simulated_confirmed"
            else:
                b["reserved"]-=n;b["available"]+=n;bu["used"]-=n;pr["status"]="cancelled"
            return
        if kind=="refund":
            self._schema(d,["receipt","amount","evidence"])
            k=demo_id(d["receipt"]);n=amount(d["amount"]);self._unique_evidence(d["evidence"])
            require(k in self.receipts,"unknown receipt")
            rr=self.receipts[k];b=self.balances[rr["category"]]
            require(n<=rr["net"]-rr["refunded"] and n<=b["available"],"refund exceeds available funds; manual reconciliation needed")
            rr["refunded"]+=n;b["refunds"]+=n;b["available"]-=n;return
        raise ValueError("unknown event kind; no transfer API")
    def _assert_conservation(self):
        for b in self.balances.values():
            require(all(type(n) is int and n>=0 for n in b.values()),"negative balance")
            require(b["gross"]-b["fees"]==b["net"],"gross/net failed")
            require(b["net"]-b["refunds"]==b["available"]+b["reserved"]+b["disbursed"],"restricted ledger conservation failed")
    def report(self):
        return {"mode":"DEMO_ONLY","real_payments":0,"currency":"PHP","units":"centavos","frozen":self.frozen,"categories":deepcopy(self.balances),"event_count":len(self.events),"head_hash":self.events[-1]["hash"] if self.events else ZERO}
def verify(rows):
    l=Ledger()
    for row in rows:
        require(set(row)=={"sequence","previous","event","hash"},"row schema")
        require(l.submit(row["event"]),"duplicate stored event")
        require(l.events[-1]==row,"ledger hash chain or sequence mismatch")
    return l.report()

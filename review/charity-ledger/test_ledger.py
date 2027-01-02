import unittest
from copy import deepcopy
from ledger import Ledger,verify
def e(id,kind,**data):return {"id":"DEMO-"+id,"kind":kind,"data":data}
def recipient(status="verified_demo",evidence="DEMO-KYB"):return e("R"+status.replace("_","-").upper()+evidence,"verify_recipient",recipient="DEMO-ORG",category="food",evidence=evidence,status=status)
def settle(id="S",receipt="DEMO-TX",category="food",gross=10000,fee=200,net=9800,currency="PHP",fee_disclosed=True):return e(id,"settlement",receipt=receipt,category=category,gross=gross,fee=fee,net=net,currency=currency,evidence="DEMO-BANK-"+id,fee_disclosed=fee_disclosed)
def budget(approvers=None,limit=5000):return e("B","budget",budget="DEMO-BUDGET",category="food",recipient="DEMO-ORG",limit=limit,approvers=approvers or ["DEMO-A","DEMO-B"],permit="DEMO-PERMIT",invoice="DEMO-INVOICE")
def reserve(n=5000,id="P",proposal="DEMO-PROP"):return e(id,"reserve",proposal=proposal,budget="DEMO-BUDGET",amount=n)
def confirm():return e("C","simulate_confirm",proposal="DEMO-PROP",evidence="DEMO-CONFIRMED")
class Tests(unittest.TestCase):
    def setup_ledger(self):
        l=Ledger()
        for x in [recipient(),settle(),budget()]:l.submit(x)
        return l
    def reject(self,l,x):
        old=deepcopy(l.report())
        with self.assertRaises(ValueError):l.submit(x)
        self.assertEqual(old,l.report())
    def test_conservation_and_replay(self):
        l=self.setup_ledger();l.submit(reserve());l.submit(confirm())
        b=l.report()["categories"]["food"]
        self.assertEqual((b["gross"],b["fees"],b["net"],b["reserved"],b["disbursed"],b["available"]),(10000,200,9800,0,5000,4800))
        self.assertEqual(verify(l.events),l.report());self.assertEqual(l.report()["real_payments"],0)
    def test_exact_retry(self):
        l=Ledger();self.assertTrue(l.submit(settle()));self.assertFalse(l.submit(settle()))
        self.reject(l,settle(gross=20000,net=19800))
    def test_duplicate_receipt(self):
        l=Ledger();l.submit(settle());self.reject(l,settle(id="S2"))
    def test_currency(self):self.reject(Ledger(),settle(currency="USD"))
    def test_rounding(self):self.reject(Ledger(),settle(gross=10000.0))
    def test_fee_disclosed(self):self.reject(Ledger(),settle(fee_disclosed=False))
    def test_net_mismatch(self):self.reject(Ledger(),settle(net=9900))
    def test_zakat_not_authorized(self):self.reject(Ledger(),settle(category="zakat"))
    def test_real_id_blocked(self):self.reject(Ledger(),settle(receipt="real-acct-123"))
    def test_unverified_recipient(self):
        l=Ledger();l.submit(settle());self.reject(l,budget())
    def test_same_approver(self):
        l=Ledger();l.submit(recipient());self.reject(l,budget(["DEMO-A","DEMO-A"]))
    def test_budget_cap(self):self.reject(self.setup_ledger(),reserve(5001))
    def test_restricted_fund(self):
        l=Ledger();l.submit(recipient());l.submit(settle(category="mosque"));l.submit(budget());self.reject(l,reserve(1))
    def test_freeze(self):
        l=self.setup_ledger();l.submit(reserve());l.submit(e("F","freeze",reason="permit_expired"));self.reject(l,confirm())
    def test_bank_evidence_change(self):
        l=self.setup_ledger();l.submit(reserve());l.submit(recipient(evidence="DEMO-KYB2"));self.reject(l,confirm())
    def test_cancel(self):
        l=self.setup_ledger();l.submit(reserve());l.submit(e("X","cancel",proposal="DEMO-PROP"));self.assertEqual(l.report()["categories"]["food"]["available"],9800);self.reject(l,confirm())
    def test_refund(self):
        l=self.setup_ledger();l.submit(e("REF","refund",receipt="DEMO-TX",amount=8000,evidence="DEMO-BANK"));self.reject(l,reserve(5000))
    def test_refund_over_receipt(self):
        l=self.setup_ledger();self.reject(l,e("REF","refund",receipt="DEMO-TX",amount=9801,evidence="DEMO-BANK"))
    def test_reused_provider_confirmation(self):
        l=self.setup_ledger();l.submit(reserve(2000));l.submit(confirm());l.submit(reserve(2000,id="P2",proposal="DEMO-PROP2"))
        self.reject(l,e("C2","simulate_confirm",proposal="DEMO-PROP2",evidence="DEMO-CONFIRMED"))
    def test_zero_net(self):self.reject(Ledger(),settle(gross=100,fee=100,net=0))
    def test_no_payout_tool(self):self.reject(Ledger(),e("SEND","transfer",amount=100))
    def test_tampered_hash(self):
        l=self.setup_ledger();rows=deepcopy(l.events);rows[1]["event"]["data"]["gross"]+=1
        with self.assertRaises(ValueError):verify(rows)
    def test_tampered_order(self):
        l=self.setup_ledger();rows=deepcopy(l.events);rows[0]["hash"]="0"*64
        with self.assertRaises(ValueError):verify(rows)
if __name__=="__main__":unittest.main()

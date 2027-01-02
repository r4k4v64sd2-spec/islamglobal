"""Verify pending multi-chain receipts without claiming confirmed blocks."""
import hashlib,json,pathlib,copy,re
ROOT=pathlib.Path(__file__).resolve().parent
def check(m,p):
    def req(c,msg):
        if not c: raise ValueError(msg)
    h=m["commitment_sha256"]
    req(h==p["commitment_sha256"] and re.fullmatch("[0-9a-f]{64}",h),"commitment scope")
    req(m["project_spend_usd"]==0 and m["personal_data_submitted"] is False and m["final_release_anchor"] is False and m["scholarly_or_rights_approval"] is False,"safety gate")
    e=m["ethereum"];g=m["gridcoin"];a=g["receipt"]["data"];s=g["latest"]["data"];c=g["chain"]
    req(e["submitted_hash"]==h and e["selected_network"]=="Ethereum" and e["state"]=="provider_accepted_pending" and e["transaction_hash"] is None and e["block_height"] is None and e["mainnet_verified"] is False,"eth pending")
    req(a["id"]==s["id"]=="4317" and a["attributes"]["hash"]==s["attributes"]["hash"]==h and a["attributes"]["tx"] is None and s["attributes"]["tx"]==c["tx_id"],"receipt")
    raw=bytes.fromhex(c["raw_hex"]);tx=hashlib.sha256(hashlib.sha256(raw).digest()).digest()[::-1].hex()
    req(tx==c["tx_id"] and c["op_return_hex"]=="6a265ea1ed000001"+h and bytes.fromhex(c["op_return_hex"]) in raw,"mainnet OP_RETURN")
    req(c["network"]=="mainnet" and c["pending"]=="mempool" and c["confirmations"]==c["block_height"]==0 and g["block_verified"] is False,"gridcoin pending")
    req(len(m["countries"])==8 and len({x["code"] for x in m["countries"]})==8 and all(x["official_integration"] is False and x["source"].startswith("https://") for x in m["countries"]),"country gate")
    req(len(m["additional_candidates"])==7 and all(x["submitted"] is False and x["anchored"] is False for x in m["additional_candidates"]),"candidate gate")
def test(m,p):
    check(m,p);n=1
    changes=[lambda x:x["ethereum"].update(mainnet_verified=True),lambda x:x["gridcoin"].update(block_verified=True),lambda x:x["gridcoin"]["chain"].update(op_return_hex="6a"),lambda x:x["gridcoin"]["chain"].update(tx_id="0"*64),lambda x:x["gridcoin"]["chain"].update(network="testnet"),lambda x:x["countries"][0].update(official_integration=True),lambda x:x["additional_candidates"][0].update(anchored=True),lambda x:x.update(final_release_anchor=True),lambda x:x.update(project_spend_usd=1),lambda x:x.update(personal_data_submitted=True),lambda x:x.update(scholarly_or_rights_approval=True)]
    for mutate in changes:
        x=copy.deepcopy(m);mutate(x)
        try:check(x,p)
        except ValueError:n+=1
        else:raise AssertionError("false claim accepted")
    return n
if __name__=="__main__":
    m=json.loads((ROOT/"multi-chain-intake.json").read_text())
    p=json.loads((ROOT/"work-archive-4076e25/bitcoin-anchor-verification.json").read_text())
    print(f"{test(m,p)} multi-chain pending proof checks passed")

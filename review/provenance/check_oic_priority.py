"""Check OIC priority and confirmed Gridcoin evidence; never infer government authorization."""
import hashlib,json,pathlib,copy
ROOT=pathlib.Path(__file__).resolve().parent
EXPECTED=set("AE AF AL AZ BD BF BH BJ BN CI CM DJ DZ EG GA GM GN GW GY ID IQ IR JO KG KM KW KZ LB LY MA ML MR MV MY MZ NE NG OM PK PS QA SA SD SL SN SO SR SY TD TG TJ TM TN TR UG UZ YE".split())
def check(m,g,old):
    def req(a,msg):
        if not a:raise ValueError(msg)
    rows=m["entries"];req(len(rows)==57 and {x["code"] for x in rows}==EXPECTED,"57 official OIC members")
    req(m["confirmed_national_anchors"]==0 and m["expenditure_usd"]==0,"national gate")
    for x in rows:
        req(x["source"].startswith("https://") and x["external_sha_permission"]=="not_verified" and x["free_access"]=="not_verified" and x["national_anchor"] is False and x["transaction_id"] is None and x["priority"]=="oic_member","country evidence")
    req(m["coordinator"]["status"]=="outreach_proposed_not_sent","no unsent claim")
    chain=old["gridcoin"]["chain"];h=old["commitment_sha256"]
    def d(b):return hashlib.sha256(hashlib.sha256(b).digest()).digest()
    raw=bytes.fromhex(chain["raw_hex"]);req(d(raw)[::-1].hex()==g["tx_id"]==chain["tx_id"] and bytes.fromhex("6a265ea1ed000001"+h) in raw,"exact mainnet stamp")
    req(g["height"]>0 and g["confirmations_min"]>=1 and g["tx_id"] in g["tx_ids"],"block inclusion")
    req(g["primary_network"]==g["secondary_network"]=="mainnet" and g["secondary_best_chain"] is True and g["primary_hash"]==g["secondary_hash"]==g["hash"],"two-provider chain")
    nodes=[bytes.fromhex(x)[::-1] for x in g["tx_ids"]]
    while len(nodes)>1:
        if len(nodes)%2:nodes.append(nodes[-1])
        nodes=[d(nodes[i]+nodes[i+1]) for i in range(0,len(nodes),2)]
    req(nodes[0][::-1].hex()==g["merkle_root"]==g["primary_merkle_root"]==g["secondary_merkle_root"] and g["merkle_recomputed"] is True and g["full_node_verified"] is False,"Merkle only")
def selftest(m,g,old):
    check(m,g,old);n=1
    for mutate in [lambda x,y:x["entries"].pop(),lambda x,y:x["entries"][0].update(national_anchor=True),lambda x,y:x["entries"][0].update(external_sha_permission="approved"),lambda x,y:x.update(confirmed_national_anchors=1),lambda x,y:x["coordinator"].update(status="sent"),lambda x,y:y.update(confirmations_min=0),lambda x,y:y.update(secondary_hash="0"*64),lambda x,y:y.update(secondary_network="testnet"),lambda x,y:y.update(merkle_root="0"*64),lambda x,y:y.update(full_node_verified=True),lambda x,y:y["tx_ids"].remove(y["tx_id"])]:
        a,b=copy.deepcopy(m),copy.deepcopy(g);mutate(a,b)
        try:check(a,b,old)
        except ValueError:n+=1
        else:raise AssertionError("false evidence accepted")
    return n
if __name__=="__main__":
    load=lambda n:json.loads((ROOT/n).read_text())
    print(f"{selftest(load('oic-priority.json'),load('gridcoin-confirmed.json'),load('multi-chain-intake.json'))} OIC and Gridcoin evidence checks passed")

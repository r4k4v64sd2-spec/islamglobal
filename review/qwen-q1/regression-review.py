"""Independent negative regressions (synthetic, offline)."""
import q1_check as q
checks=[]
q.parity(checks,{"languages":[{"iso6393":"eng","content_ids":None,"evidence_status":"not_recorded"},{"iso6393":"tur","content_ids":["x"]}]},"content","content_ids","eng",{"eng":{},"tur":{}},"MISSING")
assert checks[1]["status"]=="BLOCKED"
assert q.classify_ui({"iso6393":"tur"},{"k":"fake"},[],None,False,None)[0]=="BLOCKED"
assert q.classify_ui({"iso6393":"tur"},{"k":"English"},["k"],{"k":"English"},False,"en")[0]=="FAIL"
checks=[]
q.downloads(checks,{"downloads":[]})
assert all(c["status"]=="BLOCKED" for c in checks)
assert q.placeholders("%s")!=q.placeholders("%d")
print("5/5 negative regressions passed; empty scan separately checked against actual inventory")

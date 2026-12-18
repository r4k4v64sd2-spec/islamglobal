"""Fail closed on lost historical acceptance requirements. No publication approval."""
import json
from pathlib import Path
from copy import deepcopy
ROOT=Path(__file__).resolve().parents[1]
def load(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))
def require(ok, message):
    if not ok:
        raise ValueError(message)
def validate(m,q,f,e,c):
    groups={"YAY":12,"TAS":10,"ILM":12,"MAR":10,"KUR":10,"HAZ":10,"DIL":10,"VER":8,"APP":8,"DEN":10}
    expected={f"{k}-{i:02d}" for k,n in groups.items() for i in range(1,n+1)}
    canonical=[x["id"] for k in ("epics","islam_areas","vaulta_modules","crypto_profiles") for x in q[k]]
    require(len(canonical)==len(set(canonical))==257,"canonical queue changed")
    ops=m["operational"]; ids=[x["id"] for x in ops]
    require(len(ids)==len(set(ids))==100 and set(ids)==expected,"operational identity missing or duplicated")
    base=m["baseline"]
    require(base["targets"]=={"locales":181,"marifetullah_lessons":365,"topics":2000},"targets changed")
    require(base["operational_count"]==100,"operational count")
    for k,actual,n in (("area_ids",[x["id"] for x in q["islam_areas"]],44),("expansion_ids",[x["id"] for x in e["areas"]],30),("feature_ids",[x["id"] for x in f["features"]],105)):
        require(len(base[k])==len(set(base[k]))==n and set(base[k])==set(actual),k+" coverage mismatch")
    require(len(c["areas"])==44 and sum(len(x["topics"]) for x in c["areas"])>=base["curriculum_topic_baseline"]>=418,"curriculum baseline lost")
    for x in ops:
        require(x["parents"] and set(x["parents"])<=set(canonical),"unknown parent")
        require(x["requirement"].strip() and x["acceptance"].strip(),"missing acceptance")
        require(x["acceptance_state"]=="unverified","unsupported acceptance promotion")
    detail=m["refinements"]
    require(len(detail)==len({x["id"] for x in detail})==11 and {x["id"] for x in detail}=={f"DET-{i:02d}" for i in range(1,12)},"refinement coverage")
    for x in detail:
        require(x["operational"] and set(x["operational"])<=expected and x["features"] and set(x["features"])<=set(base["feature_ids"]),"orphan refinement")
        require(x["requirement"].strip() and x["acceptance"].strip() and x["acceptance_state"]=="unverified","unsupported refinement status")
def main():
    inputs=[load(p) for p in ("portfolio/islamglobal-requirement-crosswalk.json","portfolio/work-queue.json","portfolio/islamglobal-2027-features.json","portfolio/islamglobal-expansion-30.json","site/curriculum.json")]
    validate(*inputs)
    for mutate in (lambda x:x["operational"].pop(),lambda x:x["operational"].append(x["operational"][0]),lambda x:x["operational"][0].update(parents=["INVALID"]),lambda x:x["operational"][0].update(acceptance_state="done"),lambda x:x["refinements"].pop(),lambda x:x["refinements"][0].update(features=["INVALID"]),lambda x:x["baseline"]["targets"].update(locales=33),lambda x:x["baseline"]["feature_ids"].pop()):
        bad=deepcopy(inputs[0]); mutate(bad)
        try: validate(bad,*inputs[1:])
        except ValueError: continue
        raise AssertionError("invalid fixture accepted")
    print("100 operational IDs, 11 refinements, 44 areas, 30 expansions, 105 features: crosswalk and 8 negative regressions passed. No acceptance or publication implied.")
if __name__=="__main__":
    main()

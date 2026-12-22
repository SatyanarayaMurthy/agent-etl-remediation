from agent_core import Tool, execute, tokens, require_rows, number
from pathlib import Path
import argparse, json


def profile(s):
    rows=require_rows(s["input"],"rows",["id","amount","region"]);return {"rows":len(rows),"distinct_keys":len({r["id"] for r in rows})}
def inspect(s):
    out=[];seen={}
    for i,r in enumerate(s["input"]["rows"]):
        flags=[]
        if r["id"] in seen:flags.append("exact_duplicate" if seen[r["id"]]==r else "conflicting_key")
        else:seen[r["id"]]=r
        try:number(r["amount"])
        except ValueError:flags.append("invalid_amount")
        if not isinstance(r["region"],str) or not r["region"].strip():flags.append("missing_region")
        out.append({"row":i,"flags":flags})
    return out
def repair(s):
    cleaned=[];quarantine=[]
    conflicting={s["input"]["rows"][x["row"]]["id"] for x in s["inspect"] if "conflicting_key" in x["flags"]}
    for x in s["inspect"]:
        r=s["input"]["rows"][x["row"]]
        if x["flags"] or r["id"] in conflicting:quarantine.append(dict(x,flags=x["flags"]+ (["conflicting_key_group"] if r["id"] in conflicting else [])));continue
        cleaned.append(dict(r,region=str(r["region"]).strip().title()))
    return {"clean":cleaned,"quarantine":quarantine}
def reconcile(s):
    p=s["profile"];r=s["repair"];return {"balanced":p["rows"]==len(r["clean"])+len(r["quarantine"]),"clean_rows":len(r["clean"]),"quarantined":len(r["quarantine"])}
def publish(s):
    return {"dry_run":True,"approval_required":True,"reconciled":s["reconcile"]["balanced"],"candidate":s["repair"]}
TOOLS=[Tool("profile","Count rows and keys",("input",),profile),Tool("inspect","Identify quality failures",("profile",),inspect),Tool("repair","Propose normalized clean rows",("inspect",),repair),Tool("reconcile","Reconcile input and output counts",("profile","repair"),reconcile),Tool("publish","Create dry-run candidate",("reconcile","repair"),publish)]

GOAL='Profile a batch, detect invalid values and duplicate keys, propose conservative repairs and reconcile output.'

ROOT=Path(__file__).resolve().parent
DEMO=json.loads((ROOT/"demo.json").read_text())
def run(case=DEMO,model=None,budget=12,planner=None):
    return execute(case,TOOLS,GOAL,model,budget,planner)
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=GOAL)
    parser.add_argument("--input",type=Path)
    parser.add_argument("--model",help="Optional installed local Ollama model; no cloud calls")
    parser.add_argument("--budget",type=int,default=12)
    parser.add_argument("--out",type=Path,default=Path("output/result.json"))
    args=parser.parse_args()
    result=run(json.loads(args.input.read_text()) if args.input else DEMO,args.model,args.budget)
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
    print(result["status"],"—",len(result["trace"]),"tool calls")
    raise SystemExit(0 if result["status"]=="complete" else 1)

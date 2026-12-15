"""Retrospective validation: HAEF (pre/post) versus the baseline approach."""
import json, glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from haef.engine import evaluate, baseline, load
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cases", "incidents")
meta = load(os.path.join(d, "_meta.json"))
rows = []
for m in meta:
    r = {"id": m["id"], "name": m["name"], "root": m["root_cause_condition"]}
    for view in ("pre", "post"):
        case = load(os.path.join(d, f"{m['id']}_{view}.json"))
        res = evaluate(case)
        r[view] = res.status
        r[view + "_conds"] = res.conditions
        r[view + "_root_val"] = res.conditions.get(m["root_cause_condition"])
        r[view + "_root_reasons"] = [f.reason for f in res.findings if f.cond == m["root_cause_condition"] and f.value != "T"]
        r[view + "_rules"] = res.activated_rules
    r["baseline"] = baseline(load(os.path.join(d, f"{m['id']}_pre.json")))["accept"]
    rows.append(r)
json.dump(rows, open(os.path.join(os.path.dirname(d), "..", "results_incidents.json"), "w"), indent=1, ensure_ascii=False)
for r in rows:
    print(f"{r['name']:24s} base={'accepts' if r['baseline'] else 'rejects':8s} pre={r['pre']:13s} root {r['root']}={r['pre_root_val']}  post={r['post']:13s} root={r['post_root_val']}")
    print("   pre:", r['pre_conds'], "\n   ", r['pre_root_reasons'])

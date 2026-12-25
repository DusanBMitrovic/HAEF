"""Section 7.3-7.4: hold-out incidents, control group, threshold sensitivity, rule ablation, Monte Carlo of Proposition 3."""
import copy, json, os, random, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); sys.path[:0] = [R, os.path.join(R, "cases"), H]
from haef import engine as E
from make_incidents import INCIDENTS, build
from make_extended import HOLDOUT, CONTROL, case
out = {}
def row(x, c): 
    r = E.evaluate(c); return r, {"F": r.status, "conds": r.conditions, "open": sum(v == "?" for v in r.conditions.values()), "met": sum(v == "T" for v in r.conditions.values()), "why": [f"{f.rule}: {f.reason}" for f in r.findings if f.value != "T"]}
print("== hold-out")
out["holdout"] = {}
for x in HOLDOUT:
    a, pre = row(x, case(x, "pre")); b, post = row(x, case(x, "post"))
    out["holdout"][x["id"]] = dict(name=x["name"], date=x["date"], loss=x["loss"], root=x["root"], baseline=E.baseline(case(x, "pre"))["accept"], pre=pre, post=post, pre_root=pre["conds"][x["root"]], post_root=post["conds"][x["root"]])
    print(f"{x['name']:24s} base={E.baseline(case(x,'pre'))['accept']!s:5} pre={pre['F']:13s} {x['root']}={pre['conds'][x['root']]} post={post['F']:13s} {post['conds'][x['root']]}")
print("== control")
out["control"] = {}
for x in CONTROL:
    _, pre = row(x, case(x, "current")); out["control"][x["id"]] = dict(name=x["name"], baseline=E.baseline(case(x, "current"))["accept"], cur=pre)
    print(f"{x['name']:32s} base={out['control'][x['id']]['baseline']} {pre['F']} {pre['conds']}"); print("    ", pre["why"])
print("== original pre: open/met")
for i in INCIDENTS:
    _, p = row(i, build(i, "pre")); print(i["id"], p["F"], "open", p["open"], "met", p["met"])
print("== sensitivity to c_min (before view)")
out["cmin"] = {}
for cm in range(1, 8):
    res = {}
    for g, items in (("dev", [(i["id"], build(i, "pre")) for i in INCIDENTS]), ("holdout", [(x["id"], case(x, "pre")) for x in HOLDOUT]), ("control", [(x["id"], case(x, "current")) for x in CONTROL])):
        bad = []
        for n, c in items:
            c["S"]["min_independent_orgs"] = cm
            if E.evaluate(c).status == "infeasible": bad.append(n)
        res[g] = bad
    out["cmin"][cm] = res; print(cm, res)
h = copy.deepcopy([i for i in INCIDENTS if i["id"] == "harmony_2022"][0]); c = build(h, "pre"); c["M"]["verification"]["operators"] = [{"org": None, "keys": 1}] * 5
r = copy.deepcopy([i for i in INCIDENTS if i["id"] == "ronin_2022"][0]); c2 = build(r, "pre"); c2["M"]["verification"]["operators"] = [{"org": None, "keys": 1}] * 9
out["unknown_orgs"] = {"harmony": E.evaluate(c).status, "ronin": E.evaluate(c2).status}; print(out["unknown_orgs"])
print("== ablation: remove one rule, after view")
out["ablation"] = {}
full = dict(E.RULES)
sets = {"dev": [(i["id"], build(i, "post"), i["root_cause_condition"]) for i in INCIDENTS], "holdout": [(x["id"], case(x, "post"), x["root"]) for x in HOLDOUT]}
for rid in ["-", "R2b", "R2c", "R4", "R4b", "R6", "R10"]:
    E.RULES.clear(); E.RULES.update({k: v for k, v in full.items() if k != rid})
    out["ablation"][rid] = {g: [n for n, c, root in L if E.evaluate(c).conditions[root] == "F"] for g, L in sets.items()}
    print(rid, {g: (len(v), sorted(set(n for n, _, _ in sets[g]) - set(v))) for g, v in out["ablation"][rid].items()})
E.RULES.clear(); E.RULES.update(full)
print("== Monte Carlo of Proposition 3")
rng = random.Random(20261224); out["mc"] = {}
N = 20000
for u in (0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1.0):
    weak = det = false = und = 0
    for _ in range(N):
        n = rng.randint(5, 21); k = n * 2 // 3 + 1; m = rng.randint(1, n)
        true = [{"org": f"o{rng.randrange(m)}", "keys": 1} for _ in range(n)]
        seen = [{"org": None if rng.random() < u else o["org"], "keys": 1} for o in true]
        ct, _ = E.min_compromise_orgs(true, k); cs, ex = E.min_compromise_orgs(seen, k)
        f = cs < 3
        if ct < 3: weak += 1; det += f
        elif f: false += 1
    out["mc"][u] = dict(n=N, weak=weak, detected=det, power=det / weak, false_F=false); print(u, out["mc"][u])
json.dump(out, open(os.path.join(H, "results_extended.json"), "w"), indent=1)

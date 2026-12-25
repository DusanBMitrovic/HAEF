"""Figures 1-8 of the revised paper: vector PDF and 900 dpi PNG."""
import json, os, sys
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "figures"); os.makedirs(O, exist_ok=True)
J = lambda p: json.load(open(os.path.join(H, p)))
plt.rcParams.update({"font.family": ["Arial", "Liberation Sans", "DejaVu Sans"], "mathtext.fontset": "dejavusans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#888", "pdf.fonttype": 42})
C = ["#257de0", "#f47230", "#00b894", "#f2a600"]
def save(f, n):
    f.savefig(os.path.join(O, n + ".pdf"), bbox_inches="tight", pad_inches=.04); f.savefig(os.path.join(O, n + ".png"), dpi=900, bbox_inches="tight", pad_inches=.04); plt.close(f)
ST = {"b": ("#e8eef8", "#5b7bb0"), "o": ("#fdf0da", "#c98f2e"), "g": ("#e2f3e4", "#4f9a5a")}
def canvas(w, h):
    f = plt.figure(figsize=(w, h)); a = f.add_axes([0, 0, 1, 1]); a.set_xlim(0, w); a.set_ylim(0, h); a.axis("off"); return f, a
def box(a, x, y, w, h, t, s="b"):
    fc, ec = ST[s]; a.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.06", fc=fc, ec=ec, lw=1)); a.text(x, y, t, ha="center", va="center", fontsize=9, linespacing=1.15)
def arr(a, p, q): a.annotate("", q, p, arrowprops=dict(arrowstyle="-|>", color="#4d638c", lw=1, shrinkA=0, shrinkB=0, mutation_scale=9))
f, a = canvas(6.4, 3.3)
box(a, 1.05, 2.85, 1.9, .62, "Source blockchain A\n(access, consensus, finality, ...)"); box(a, 1.05, 1.95, 1.9, .62, "Destination blockchain B\n(access, consensus, finality, ...)")
box(a, 3.25, 2.4, 1.6, .5, "Pair heterogeneity\nH(A,B)"); box(a, 3.25, 1.7, 1.6, .5, "Interoperability\nconfiguration M"); box(a, 3.25, 1.0, 1.6, .5, "IoT scenario requirements S\n(security, timing, privacy)"); box(a, 3.25, .33, 1.6, .4, "Evidence registry E")
a.patches[4].set_x(2.3); a.patches[4].set_width(1.9)
box(a, 5.5, 1.5, 1.6, .85, "HAEF result\n" + r"$\Phi$: outcome, Q: criteria," + "\n" + r"U: unknowns, $\Lambda$: trace", "g")
arr(a, (2.0, 2.85), (2.45, 2.52)); arr(a, (2.0, 1.95), (2.45, 2.28))
arr(a, (4.05, 2.4), (4.7, 1.82)); arr(a, (4.05, 1.7), (4.7, 1.58)); arr(a, (4.2, 1.0), (4.7, 1.35)); arr(a, (4.05, .33), (4.7, 1.12)); save(f, "fig1_io")
f, a = canvas(5.4, 5.6); ys = [5.3, 4.62, 3.94, 3.26, 2.58]
for y, t in zip(ys, ["Scientific sources and\nprotocol specifications", "Versioned network and\ninteroperability profiles", "Typed heterogeneity\nH(A,B)", "Dependency rules and\nevidence requirements", "Mandatory feasibility\nchecks (G0-G6)"]): box(a, 2.3, y, 2.1, .46, t)
for y, z in zip(ys, ys[1:]): arr(a, (2.3, y - .23), (2.3, z + .23))
box(a, 1.6, 1.72, 2.0, .46, "Feasible:\ncomparison by criteria", "g"); box(a, 4.05, 1.72, 2.4, .46, "Infeasible / undetermined:\nrecord the reason or missing evidence", "o"); box(a, 1.6, 1.0, 2.0, .46, "Sensitivity and\nuncertainty analysis"); box(a, 1.6, .33, 2.0, .4, "Conditional suitability report")
arr(a, (2.05, 2.35), (1.7, 1.95)); arr(a, (2.7, 2.35), (3.8, 1.95)); arr(a, (1.6, 1.49), (1.6, 1.23)); arr(a, (1.6, .77), (1.6, .53)); save(f, "fig2_flow")
f, a = canvas(6.0, 3.3)
box(a, 1.45, 3.05, 2.1, .4, "Heterogeneity profile H1-H6"); box(a, 4.45, 3.05, 2.8, .4, "IoT scenario requirements and constraints"); box(a, 3, 2.38, 3.4, .48, "Dependency rules: verification, finality,\naccess, architecture and semantics"); box(a, 3, 1.68, 2.3, .4, "Mandatory feasibility check", "o"); box(a, 3, 1.02, 3.2, .4, "Relevant indicators and required evidence"); box(a, 3, .36, 3.2, .4, "Scenario-based evaluation and uncertainty", "g")
arr(a, (1.6, 2.85), (2.2, 2.62)); arr(a, (4.3, 2.85), (3.8, 2.62)); arr(a, (3, 2.14), (3, 1.88)); arr(a, (3, 1.48), (3, 1.22)); arr(a, (3, .82), (3, .56)); save(f, "fig3_rules")
f, a = canvas(6.0, 3.9)
L = ["Profiles of source, destination, route and application", "G0: provenance of the IoT data (if required)", "G1-G2: route support and proof of source authenticity", "G3-G4: privacy, access and acceptable finality", "G5-G6: destination semantics and governance"]
for i, t in enumerate(L): box(a, 3, 3.68 - .54 * i, 3.7, .34, t)
for i in range(5): arr(a, (3, 3.51 - .54 * i), (3, 3.31 - .54 * i))
box(a, 3, .98 - .0, 4.4, .34, "Have all active conditions been checked and met?", "o"); box(a, 1.6, .28, 2.3, .46, "No or unknown:\nreject or list the missing evidence", "o"); box(a, 4.4, .28, 2.3, .46, "Yes: evaluate C1-C10,\nuncertainty and trade-offs", "g"); arr(a, (2.4, .81), (1.8, .51)); arr(a, (3.6, .81), (4.2, .51)); save(f, "fig4_gate")
def style(ax): ax.yaxis.grid(True, color="#e5e5e5"); ax.set_axisbelow(True)
mc = J("results_extended.json")["mc"]; u = [float(k) for k in mc]; f, ax = plt.subplots(figsize=(4.8, 2.7)); ax.plot(u, [mc[k]["power"] * 100 for k in mc], color=C[0], lw=2, marker="o", ms=5, label="weak configurations detected"); ax.plot(u, [mc[k]["false_F"] for k in mc], color=C[1], lw=2, marker="s", ms=4, label="sound configurations rejected"); ax.set_xlabel("share u of operators with unknown organisation"); ax.set_ylabel("share of configurations (%)"); ax.legend(frameon=False, fontsize=8.5); style(ax); ax.set_ylim(-3, 105); save(f, "fig5_power")
R = json.load(open(os.path.join(os.path.dirname(H), "testbed", "results_testbed.json"))); e1 = R["E1_latency_vs_confirmations"]["by_d"]; ds = list(e1); f, ax = plt.subplots(figsize=(6, 3.3)); bot = [0] * 4
for (k, l), c in zip([("src_inclusion_t1_t0", "Inclusion on A (t1−t0)"), ("finality_wait_t2_t1", "Waiting for d confirmations (t2−t1)"), ("attest_t3_t2", "Attestation (t3−t2)"), ("dst_t5_t3", "Submission and acceptance on B (t5−t3)")], C):
    v = [e1[d][k]["p50"] for d in ds]; ax.bar([f"d = {d}" for d in ds], v, bottom=bot, color=c, label=l, width=.55, edgecolor="white", linewidth=1.2); bot = [x + y for x, y in zip(bot, v)]
for i, d in enumerate(ds): ax.text(i, bot[i] + .12, f"p50 {e1[d]['L_safe']['p50']:.2f} s\np95 {e1[d]['L_safe']['p95']:.2f} s", ha="center", va="bottom", fontsize=8.5)
ax.set_ylabel("component medians (s)"); ax.set_ylim(0, max(bot) * 1.3); style(ax); ax.legend(frameon=False, fontsize=8.5, loc="upper left"); save(f, "fig6_latency")
e2 = R["E2_gas_vs_threshold"]; ks = [int(k) for k in e2]; g = [e2[str(k)]["gas_mean"] / 1000 for k in ks]; f, ax = plt.subplots(figsize=(4.6, 2.8)); ax.plot(ks, g, color=C[0], lw=2, marker="o", ms=6)
for k, v in zip(ks, g):
    if k in (1, 5, 10): ax.annotate(f"{v:.1f}", (k, v), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5)
ax.set_xlabel("threshold k (number of attestor signatures)"); ax.set_ylabel("gas of accept() (thousands)"); ax.set_ylim(0, max(g) * 1.2); style(ax); save(f, "fig7_gas")
if os.path.exists(os.path.join(H, "results_reorg.json")):
    r = J("results_reorg.json"); f, ax = plt.subplots(figsize=(5.4, 2.9))
    for law, lab, c, m in (("same", "depth law as in calibration", C[0], "o"), ("shifted", "deeper reorgs than in calibration", C[1], "s")):
        rows = [x for x in r["runs"].values() if x["law"] == law]; y = [100 * x["orphan_accepts"] / x["trials"] for x in rows]
        ax.errorbar([x["d"] for x in rows], y, yerr=[[a_ - 100 * x["ci95"][0] for a_, x in zip(y, rows)], [100 * x["ci95"][1] - a_ for a_, x in zip(y, rows)]], color=c, marker=m, ms=5, lw=2, capsize=3, label=lab)
    ax.axvline(r["b_hat"], color="#777", ls="--", lw=1); ax.text(r["b_hat"] + .12, ax.get_ylim()[1] * .55, f"estimated bound = {r['b_hat']}\nrule R3 requires d > {r['b_hat']}", fontsize=8.5, color="#333"); ax.set_xlabel("confirmation depth d"); ax.set_ylabel("orphan events accepted (%)"); ax.legend(frameon=False, fontsize=8.5); style(ax); save(f, "fig8_reorg")

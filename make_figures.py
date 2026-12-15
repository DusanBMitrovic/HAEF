import json, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(H, "testbed", "results_testbed.json")))
C = ["#257de0", "#f47230", "#00b894", "#f2a600"]
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#888", "axes.labelcolor": "black", "xtick.color": "black", "ytick.color": "black", "text.color": "black"})
# Figure 5: median L_safe decomposition by d
e1 = R["E1_latency_vs_confirmations"]["by_d"]
ds = list(e1.keys())
parts = [("src_inclusion_t1_t0", "Inclusion on A (t1−t0)"), ("finality_wait_t2_t1", "Waiting for d confirmations (t2−t1)"),
         ("attest_t3_t2", "Attestation (t3−t2)"), ("dst_t5_t3", "Submission and acceptance on B (t5−t3)")]
fig, ax = plt.subplots(figsize=(6.0, 3.3))
bottom = [0] * len(ds)
for (key, lab), col in zip(parts, C):
    vals = [e1[d][key]["p50"] for d in ds]
    ax.bar([f"d = {d}" for d in ds], vals, bottom=bottom, color=col, label=lab, width=0.55, edgecolor="white", linewidth=2)
    bottom = [b + v for b, v in zip(bottom, vals)]
for i, d in enumerate(ds):
    ax.text(i, bottom[i] + 0.12, f"p50 {e1[d]['L_safe']['p50']:.2f} s\np95 {e1[d]['L_safe']['p95']:.2f} s", ha="center", va="bottom", fontsize=8.5, color="black")
ax.set_ylabel("seconds (component medians)"); ax.set_ylim(0, max(bottom) * 1.3)
ax.yaxis.grid(True, color="#e5e5e5"); ax.set_axisbelow(True)
ax.legend(frameon=False, fontsize=8.5, loc="upper left")
fig.tight_layout(); fig.savefig(os.path.join(H, "figures", "fig5_latency.png"), dpi=600)
# Figure 6: gas vs k
e2 = R["E2_gas_vs_threshold"]
ks = [int(k) for k in e2]; g = [e2[str(k)]["gas_mean"] / 1000 for k in ks]
fig, ax = plt.subplots(figsize=(4.6, 2.8))
ax.plot(ks, g, color=C[0], linewidth=2, marker="o", markersize=6)
for k, v in zip(ks, g):
    if k in (1, 5, 10): ax.annotate(f"{v:.1f} k", (k, v), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5)
ax.set_xlabel("threshold k (number of attestor signatures)"); ax.set_ylabel("gas of accept() [thousands]")
ax.yaxis.grid(True, color="#e5e5e5"); ax.set_axisbelow(True); ax.set_ylim(0, max(g) * 1.2)
fig.tight_layout(); fig.savefig(os.path.join(H, "figures", "fig6_gas.png"), dpi=600)
print("ok")

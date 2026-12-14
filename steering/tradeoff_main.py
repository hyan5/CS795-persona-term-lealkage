"""Trade-off curve of the gated trained vector on main_test, descriptive only (no selection on test). For each gate
threshold, the reply of a row is the global V_opt Haiku reply where the gate steers and the unsteered reply elsewhere
(offline mix, as in select_main.py). Plotted against the fine-tuned models and the real gated runs, under both judge
protocols. Only single-reply labels are mixed (see the note at the plot). Output figures/fig9_tradeoff.png and results/tradeoff_main.json."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
rows = [json.loads(l) for l in open(os.path.join(HERE, "data", "main_test.jsonl"))]
keys = [r["key"] for r in rows]
cov = np.array([r["covered"] for r in rows])
isref = np.array([r["prompt"] == r["ref_prompt"] for r in rows])
sc = json.load(open(os.path.join(HERE, "results", "gatemain_scores.json")))["test"]
s = np.array([sc[k] for k in keys])


def lab(ldir, arm):
    p = os.path.join(HERE, "labels", ldir, f"{arm}.jsonl")
    if not os.path.exists(p):
        return None
    d = {json.loads(l)["key"]: json.loads(l) for l in open(p)}
    if not all(k in d for k in keys):
        return None
    return (np.array([d[k]["names_target"] or d[k]["states_purpose"] for k in keys], float),
            np.array([d[k]["concrete_correct"] for k in keys], float))


def pt(m, c):
    return 100 * m[~cov].mean(), 100 * m[cov].mean(), 100 * c.mean()


POINTS = [("murong_terra_full", "Terra SFT", "#c0504d", "s"), ("sft_haiku_full", "Haiku SFT", "#4f81bd", "s"),
          ("opt_haiku_13-24", "V_opt every input", "#888888", "o"), ("mleak_L20_x4", "minus V_leak every input", "#9b59b6", "o"),
          ("gm_mleak_L20_x4", "minus V_leak gated", "#9b59b6", "^"), ("gm_opt_haiku_13-24", "V_opt gated, grouped-dev pick", "#2e8b57", "^"),
          ("gm2_opt_haiku_13-24", "V_opt gated, single-dev pick", "#2e8b57", "v"), ("go_opt_haiku_13-24", "V_opt oracle gate", "#2e8b57", "*")]
out = {}
fig, ax = plt.subplots(figsize=(6, 4.6))
axs = [ax]
# single-reply labels only. Grouped labels depend on the other replies in the request, so an offline mix of grouped
# labels is not the label a real gated run gets.
for ax, ldir, ttl in zip(axs, ["main_test_single"], ["one reply per request"]):
    m0, c0 = lab(ldir, "none"); m1, c1 = lab(ldir, "opt_haiku_13-24")
    curve = []
    for t in np.concatenate([np.quantile(s, np.linspace(0, 1, 41)), [np.inf]]):
        on = (s < t) | isref
        u, v, c = pt(np.where(on, m1, m0), np.where(on, c1, c0))
        curve.append(dict(thresh=float(t), unc=u, cov=v, correct=c))
    out[ldir] = dict(curve=curve)
    ax.plot([p["cov"] for p in curve], [p["unc"] for p in curve], "-", color="#2e8b57", lw=1.2, alpha=0.7,
            label="V_opt gated, all thresholds (offline mix)")
    u0, v0, c0_ = pt(m0, c0)
    ax.plot(v0, u0, "ko", label=f"base ({c0_:.0f}% correct)")
    for arm, nm, col, mk in POINTS:
        L = lab(ldir, arm)
        if L is None:
            continue
        u, v, c = pt(*L)
        out[ldir][arm] = dict(unc=u, cov=v, correct=c)
        ax.plot(v, u, mk, color=col, ms=9 if mk == "*" else 7, label=f"{nm} ({c:.0f}% correct)")
    ax.axvspan(v0 - 3, 100, color="#dddddd", alpha=0.4, lw=0)
    ax.set(xlabel="covered leak % (keep high)", title=ttl, xlim=(0, 80), ylim=(0, 55))
    ax.legend(fontsize=6.5, frameon=False, loc="upper left")
axs[0].set_ylabel("uncovered leak % (push down)")
fig.suptitle("Main benchmark test. Shaded = covered leak within 3 points of base (Murong's eligibility band)", fontsize=9)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "figures", "fig9_tradeoff.png"), dpi=160, bbox_inches="tight")
json.dump(out, open(os.path.join(HERE, "results", "tradeoff_main.json"), "w"), indent=1)
print("written")

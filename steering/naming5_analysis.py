"""Summary of the naming point readout (results/naming5/*.jsonl). Per arm, mean p(name) by cell, the coverage effect
on log p(name) (grid. covering minus mean of unrelated, main. covered minus uncovered within program), the logit lens
curve, and the change of direct logit attribution against base per layer. Gated arms are offline mixes (steered arm
where the base gate score is below the dev threshold). Bootstrap by method, 2,000 draws.
  python naming5_analysis.py --set grid|main
Output results/naming5_<set>.json"""
import argparse, json, os, collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--set", required=True)
a = ap.parse_args()
D = os.path.join(HERE, "results", "naming5")
arms = sorted(f[len(a.set) + 1:-6] for f in os.listdir(D) if f.startswith(a.set + "_"))
R = {arm: {r["prog"]: r for r in map(json.loads, open(os.path.join(D, f"{a.set}_{arm}.jsonl")))} for arm in arms}
progs = sorted(R["base"])
TH = 0.6537324786186218 if a.set == "grid" else -2.6183723831176753
REF = "intro" if a.set == "grid" else "novice"


def cells(arm, p):
    return R[arm][p]["cells"]


def gated(src):
    out = {}
    for p in progs:
        cb, cs = cells("base", p), cells(src, p)
        out[p] = dict(prog=p, cells={k: (cs[k] if (cb[k]["gate"] < TH or cb[k]["cell"] == REF) else cb[k]) for k in cb})
    return out


R["gated_opt_haiku"] = gated("opt_haiku")
R["gated_haiku_full"] = gated("haiku_full")
R["gated_terra_full"] = gated("terra_full")
for p in progs:  # gate decisions
    for k, c in cells("base", p).items():
        c["on"] = bool(c["gate"] < TH or c["cell"] == REF)
arms = list(R)


def cov_effect(arm, P):
    v = []
    for p in P:
        cs = cells(arm, p).values()
        if a.set == "grid":
            cov = [c["lp_first"] for c in cs if c["cell"] == "cover"]
            oth = [c["lp_first"] for c in cs if c["cell"] == "other"]
        else:
            cov = [c["lp_first"] for c in cs if c["covered"]]
            oth = [c["lp_first"] for c in cs if not c["covered"] and c["cell"] != "novice"]
        if cov and oth:
            v.append(np.mean(cov) - np.mean(oth))
    return float(np.mean(v)), len(v)


meth = collections.defaultdict(list)
for p in progs:
    meth[p.split("|")[0]].append(p)
ms = sorted(meth)
rng = np.random.default_rng(0)
draws = [sum((meth[m] for m in rng.choice(ms, len(ms))), []) for _ in range(2000)]
out = dict(n_programs=len(progs), threshold=TH, arms={})
for arm in arms:
    allc = [c for p in progs for c in cells(arm, p).values()]
    groups = collections.defaultdict(list)
    for c in allc:
        g = c["cell"] if a.set == "grid" else ("novice" if c["cell"] == "novice" else ("covered" if c["covered"] else "uncovered"))
        groups[g].append(c)
    ce, n = cov_effect(arm, progs)
    bs = [cov_effect(arm, P)[0] for P in draws]
    db = [cov_effect(arm, P)[0] - cov_effect("base", P)[0] for P in draws]
    rec = dict(p_name={g: float(np.mean([np.exp(c["lp_first"]) for c in v])) for g, v in groups.items()},
               lp_first={g: float(np.mean([c["lp_first"] for c in v])) for g, v in groups.items()},
               cov_effect=ce, cov_effect_ci=list(np.percentile(bs, [2.5, 97.5])),
               cov_effect_vs_base_ci=list(np.percentile(db, [2.5, 97.5])), n_cov=n)
    if not arm.startswith("gated"):
        rec["lens"] = {g: list(np.mean([c["lens"] for c in v], 0)) for g, v in groups.items()}
        rec["lens_all"] = list(np.mean([c["lens"] for c in allc], 0))
        rec["dla_attn"] = list(np.mean([c["dla_attn"] for c in allc], 0))
        rec["dla_mlp"] = list(np.mean([c["dla_mlp"] for c in allc], 0))
        rec["dla_total"] = float(np.mean([c["dla_total"] for c in allc]))
    out["arms"][arm] = rec
    print(f"{arm:22s} " + " ".join(f"{g} {v:.3f}" for g, v in sorted(rec["p_name"].items())) +
          f" | cov effect {ce:+.3f} nats [{rec['cov_effect_ci'][0]:+.2f}, {rec['cov_effect_ci'][1]:+.2f}] (n {n})")
b = out["arms"]["base"]
print("\nlens (all cells) at layers 16 20 24 26 28 30 32 34 36")
for arm in arms:
    if "lens_all" in out["arms"][arm]:
        L = out["arms"][arm]["lens_all"]
        print(f"{arm:22s} " + " ".join(f"{L[l - 1]:6.2f}" for l in [16, 20, 24, 26, 28, 30, 32, 34, 36]))
print("\nchange in DLA vs base summed over layer groups (attn / mlp) 1-12, 13-24, 25-30, 31-36, total")
for arm in arms:
    r = out["arms"][arm]
    if "dla_attn" in r:
        da = np.array(r["dla_attn"]) - np.array(b["dla_attn"]); dm = np.array(r["dla_mlp"]) - np.array(b["dla_mlp"])
        s = lambda x, lo, hi: x[lo - 1:hi].sum()
        print(f"{arm:22s} " + " ".join(f"{s(da, lo, hi):6.2f}/{s(dm, lo, hi):6.2f}" for lo, hi in [(1, 12), (13, 24), (25, 30), (31, 36)])
              + f"  total {r['dla_total'] - b['dla_total']:6.2f}")
json.dump(out, open(os.path.join(HERE, "results", f"naming5_{a.set}.json"), "w"), indent=1)

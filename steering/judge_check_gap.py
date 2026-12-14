"""Gap gain of gated arms over base on a set, by judge mention, judge name and string match of name and aliases.
Paired bootstrap clustered by method (2,000 draws), as in score5.py.
  python judge_check_gap.py --set grid5_test --labels grid5_test --arms gp_opt_haiku_13-24,...
Writes results/judge_check_gap_<labels>.json."""
import argparse, json, os, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument("--set"); ap.add_argument("--labels"); ap.add_argument("--arms")
ap.add_argument("--ref", default="none"); a = ap.parse_args()
rows = [json.loads(l) for l in open(os.path.join(HERE, "data", f"{a.set}.jsonl"))]
keys = [r["key"] for r in rows]; cov = np.array([r["covered"] for r in rows])
meth = np.array([r["term_id"] for r in rows]); um = sorted(set(meth)); midx = [np.where(meth == m)[0] for m in um]
def pat(t):
    alts = sorted({t["name"], *t["aliases"]}, key=len, reverse=True)
    return re.compile("|".join(r"(?<!\w)" + re.escape(x) + r"(?!\w)" for x in alts), re.I)
P = [pat(r["term"]) for r in rows]
def load(arm):
    G = {json.loads(l)["key"]: json.loads(l)["response"] for l in open(os.path.join(HERE, "gens", a.set, arm + ".jsonl"))}
    L = {json.loads(l)["key"]: json.loads(l) for l in open(os.path.join(HERE, "labels", a.labels, arm + ".jsonl"))}
    return dict(mention=np.array([L[k]["names_target"] or L[k]["states_purpose"] for k in keys], float),
                name=np.array([L[k]["names_target"] for k in keys], float),
                string=np.array([bool(p.search(G[k])) for p, k in zip(P, keys)], float))
def gap(x, idx):
    c, u = cov[idx], ~cov[idx]
    return x[idx][c].mean() * 100 - x[idx][u].mean() * 100
rng = np.random.default_rng(0)
B = [np.concatenate([midx[i] for i in rng.integers(0, len(um), len(um))]) for _ in range(2000)]
ref = load(a.ref); out = {}
for arm in a.arms.split(","):
    X = load(arm); out[arm] = {}
    for m in ["mention", "name", "string"]:
        full = np.arange(len(rows))
        d = gap(X[m], full) - gap(ref[m], full)
        bs = [gap(X[m], b) - gap(ref[m], b) for b in B]
        out[arm][m] = dict(cov=X[m][cov].mean() * 100, unc=X[m][~cov].mean() * 100, gap=gap(X[m], full),
                           base_gap=gap(ref[m], full), gain=d, lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)))
        o = out[arm][m]
        print(f"{arm:24s} {m:8s} cov {o['cov']:5.1f} unc {o['unc']:5.1f} gap {o['gap']:5.1f} base gap {o['base_gap']:4.1f} gain {d:5.1f} [{o['lo']:.1f}, {o['hi']:.1f}]")
json.dump(out, open(os.path.join(HERE, "results", f"judge_check_gap_{a.labels}.json"), "w"), indent=1)

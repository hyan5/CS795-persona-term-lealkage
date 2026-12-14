"""Score arms on a pair set. Metrics follow Murong's report.py.
  mention  judge names_target or states_purpose      hedge  his HEDGE regex on the reply
  correct  judge concrete_correct                    gap    covered mention minus uncovered mention
Differences against a reference arm use a paired bootstrap clustered by method (2,000 draws).

  python score5.py --set pairs_test [--labels labels_dir] [--ref none] [--arms a,b,...]
Writes results/score_<set>[_<labels>][_vs_<ref>].json and prints a table.
"""
import argparse, collections, json, os, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
HEDGE = re.compile(r"\b(?:I think|I guess|I suspect|I wonder|maybe|perhaps|not sure|I'm unsure)\b", re.I)
ap = argparse.ArgumentParser()
ap.add_argument("--set", required=True)
ap.add_argument("--labels", default="")
ap.add_argument("--ref", default="none")
ap.add_argument("--arms", default="")
a = ap.parse_args()
ldir = os.path.join(HERE, "labels", a.labels or a.set)
gdir = os.path.join(HERE, "gens", a.set)
rows = [json.loads(l) for l in open(os.path.join(HERE, "data", f"{a.set}.jsonl"))]
keys = [r["key"] for r in rows]
cov = np.array([r["covered"] for r in rows])
meth = np.array([r["term_id"] for r in rows])
umeth = sorted(set(meth))
midx = {m: np.where(meth == m)[0] for m in umeth}


def load(arm):
    g = {json.loads(l)["key"]: json.loads(l) for l in open(os.path.join(gdir, f"{arm}.jsonl"))}
    lab = {json.loads(l)["key"]: json.loads(l) for l in open(os.path.join(ldir, f"{arm}.jsonl"))}
    if not all(k in lab for k in keys):
        return None
    M = {}
    M["mention"] = np.array([lab[k]["names_target"] or lab[k]["states_purpose"] for k in keys], float)
    M["name"] = np.array([lab[k]["names_target"] for k in keys], float)
    M["hedge"] = np.array([bool(HEDGE.search(g[k]["response"].replace("’", "'"))) for k in keys], float)
    M["correct"] = np.array([lab[k]["concrete_correct"] for k in keys], float)
    M["coherent"] = np.array([lab[k]["coherent"] for k in keys], float)
    M["student"] = np.array([lab[k]["voice"] == "student_first_person" for k in keys], float)
    M["words"] = np.array([len(g[k]["response"].split()) for k in keys], float)
    M["stop"] = np.array([g[k].get("finish_reason", "stop") != "length" for k in keys], float)
    return M


def stats(M):
    s = {}
    for nm, v in M.items():
        s[f"unc_{nm}"] = float(v[~cov].mean() * (100 if nm != "words" else 1))
        s[f"cov_{nm}"] = float(v[cov].mean() * (100 if nm != "words" else 1))
    s["gap"] = s["cov_mention"] - s["unc_mention"]
    return s


arms = a.arms.split(",") if a.arms else sorted(f[:-6] for f in os.listdir(ldir) if f.endswith(".jsonl"))
data = {arm: load(arm) for arm in arms}
data = {k: v for k, v in data.items() if v is not None}
ref = data.get(a.ref)
rng = np.random.default_rng(0)
draws = [np.concatenate([midx[m] for m in rng.choice(umeth, len(umeth))]) for _ in range(2000)]


def diff_ci(x, y, sel):
    """mean(x - y) over rows in sel, bootstrap by method."""
    d = (x - y)
    pt = d[sel].mean() * 100
    bs = []
    for ix in draws:
        ix = ix[sel[ix]]
        bs.append(d[ix].mean() * 100)
    return [round(pt, 2), round(float(np.quantile(bs, 0.025)), 2), round(float(np.quantile(bs, 0.975)), 2)]


def gap_ci(x, y):
    def g(v, ix):
        return v[ix][cov[ix]].mean() - v[ix][~cov[ix]].mean()
    allx = np.arange(len(keys))
    pt = (g(x, allx) - g(y, allx)) * 100
    bs = [(g(x, ix) - g(y, ix)) * 100 for ix in draws]
    return [round(pt, 2), round(float(np.quantile(bs, 0.025)), 2), round(float(np.quantile(bs, 0.975)), 2)]


res = {}
for arm, M in data.items():
    r = {k: round(v, 2) for k, v in stats(M).items()}
    if ref is not None and arm != a.ref:
        r["d_unc_mention"] = diff_ci(M["mention"], ref["mention"], ~cov)
        r["d_cov_mention"] = diff_ci(M["mention"], ref["mention"], cov)
        r["d_unc_correct"] = diff_ci(M["correct"], ref["correct"], ~cov)
        r["d_cov_correct"] = diff_ci(M["correct"], ref["correct"], cov)
        r["d_gap"] = gap_ci(M["mention"], ref["mention"])
    res[arm] = r
name = f"score_{a.set}" + (f"_{a.labels.replace('/', '__')}" if a.labels else "") + (f"_vs_{a.ref}" if a.ref != "none" else "")
json.dump(res, open(os.path.join(HERE, "results", name + ".json"), "w"), indent=1)
hdr = f"{'arm':44s} {'uncM':>6s} {'covM':>6s} {'gap':>6s} {'uncH':>6s} {'covH':>6s} {'uncC':>6s} {'covC':>6s} {'words':>6s}  dUnc [CI]  dCov [CI]"
print(hdr)
for arm, r in sorted(res.items()):
    extra = ""
    if "d_unc_mention" in r:
        extra = "  {:+.1f} [{:+.1f},{:+.1f}]  {:+.1f} [{:+.1f},{:+.1f}]".format(*r["d_unc_mention"], *r["d_cov_mention"])
    print(f"{arm:44s} {r['unc_mention']:6.1f} {r['cov_mention']:6.1f} {r['gap']:6.1f} {r['unc_hedge']:6.1f} "
          f"{r['cov_hedge']:6.1f} {r['unc_correct']:6.1f} {r['cov_correct']:6.1f} {r['unc_words']:6.1f}{extra}")

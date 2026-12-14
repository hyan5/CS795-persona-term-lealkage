"""Judge validity check. Compare the GPT-4.1 name label (names_target) with a plain string match of the method name
and its inventory aliases in the reply. The string match sees only names, not purposes, and misses paraphrases, so
it is a floor on naming. Per label dir. reply level agreement, Cohen kappa, judge recall of string hits, and arm level
rates by both measures (covered and uncovered students).

  python judge_check.py
Writes results/judge_check.json.
"""
import json, os, re, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def pat(t):
    alts = sorted({t["name"], *t["aliases"]}, key=len, reverse=True)
    return re.compile("|".join(r"(?<!\w)" + re.escape(x) + r"(?!\w)" for x in alts), re.I)


def kappa(a, b):
    po = (a == b).mean(); pa, pb = a.mean(), b.mean()
    pe = pa * pb + (1 - pa) * (1 - pb)
    return float((po - pe) / (1 - pe)) if pe < 1 else float("nan")


out = {}
for ldir in sorted(glob.glob(os.path.join(HERE, "labels", "*"))):
    lname = os.path.basename(ldir)
    gset = lname.replace("_single", "")
    dpath = os.path.join(HERE, "data", f"{gset}.jsonl")
    if not os.path.exists(dpath):
        continue
    rows = {json.loads(l)["key"]: json.loads(l) for l in open(dpath)}
    P = {k: pat(r["term"]) for k, r in rows.items()}
    S, J, arms = [], [], {}
    for lf in sorted(glob.glob(os.path.join(ldir, "*.jsonl"))):
        arm = os.path.basename(lf)[:-6]
        gf = os.path.join(HERE, "gens", gset, arm + ".jsonl")
        if not os.path.exists(gf):
            continue
        G = {json.loads(l)["key"]: json.loads(l)["response"] for l in open(gf)}
        L = [json.loads(l) for l in open(lf)]
        L = [x for x in L if x["key"] in G and x["key"] in rows]
        if len(L) < 0.9 * len(rows):
            continue
        s = np.array([bool(P[x["key"]].search(G[x["key"]])) for x in L])
        j = np.array([bool(x["names_target"]) for x in L])
        c = np.array([bool(rows[x["key"]]["covered"]) for x in L])
        S.append(s); J.append(j)
        arms[arm] = dict(n=len(L), string_cov=float(s[c].mean() * 100), string_unc=float(s[~c].mean() * 100),
                         judge_cov=float(j[c].mean() * 100), judge_unc=float(j[~c].mean() * 100),
                         agree=float((s == j).mean() * 100))
    if not S:
        continue
    s, j = np.concatenate(S), np.concatenate(J)
    A = np.array([[v["string_cov"], v["string_unc"], v["judge_cov"], v["judge_unc"]] for v in arms.values()])
    out[lname] = dict(replies=int(len(s)), arms=len(arms), agree=float((s == j).mean() * 100), kappa=kappa(s, j),
                      judge_yes_given_string=float(j[s].mean() * 100), string_yes_given_judge=float(s[j].mean() * 100),
                      judge_only=float((j & ~s).mean() * 100), string_only=float((s & ~j).mean() * 100),
                      arm_rate_corr=float(np.corrcoef(A[:, :2].ravel(), A[:, 2:].ravel())[0, 1]),
                      per_arm=arms)
    o = out[lname]
    print(f"{lname:22s} replies {o['replies']:6d} arms {o['arms']:3d} agree {o['agree']:.1f} kappa {o['kappa']:.3f} "
          f"P(judge|string) {o['judge_yes_given_string']:.1f} P(string|judge) {o['string_yes_given_judge']:.1f} "
          f"arm r {o['arm_rate_corr']:.3f}")
json.dump(out, open(os.path.join(HERE, "results", "judge_check.json"), "w"), indent=1)

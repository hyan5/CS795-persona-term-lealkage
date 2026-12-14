"""Differential coverage gate. Score = w . (h(prompt) - h(reference)) at the code end, where the reference is the same
code under the Intro-only persona (one extra prefill at inference). The bias and the program offset cancel. Probe
weights as in gate5.py (fit on train covered vs unrelated). Layer chosen on dev AUROC of the differential score.
Output results/gate5diff.json and results/gate5diff.npz (layer, w)."""
import json, os
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__))


def rows_acts(s, pos="P2"):
    rows = [json.loads(l) for l in open(os.path.join(HERE, "data", f"{s}.jsonl"))]
    d = os.path.join(HERE, "acts", "base", s)
    assert np.load(os.path.join(d, "done.npy")).all(), s
    return rows, np.load(os.path.join(d, f"{pos}.npy"), mmap_mode="r")


tr, Htr = rows_acts("grid5_train")
sets = {}
for split in ["dev", "test"]:
    g, Hg = rows_acts(f"grid5_{split}")
    p, Hp = rows_acts(f"pairs_{split}")
    ref = {(r["term_id"], r["version"]): i for i, r in enumerate(p) if not r["covered"]}
    ix = np.array([ref[(r["term_id"], r["version"])] for r in g])
    sets[split] = (g, Hg, Hp, ix, np.array([r["covered"] for r in g]))
ytr = np.array([r["covered"] for r in tr])
res, best = {}, None
for l in range(10, 30):
    X = np.asarray(Htr[:, l], np.float32); mu, sd = X.mean(0), X.std(0) + 1e-4
    clf = LogisticRegression(C=0.05, max_iter=3000, class_weight="balanced").fit((X - mu) / sd, ytr)
    w = clf.coef_[0] / sd
    r = {}
    for split, (g, Hg, Hp, ix, y) in sets.items():
        hx = np.asarray(Hg[:, l], np.float32); hr = np.asarray(Hp[:, l], np.float32)[ix]
        plain = hx @ w; diff = (hx - hr) @ w
        r[f"{split}_plain_auc"] = round(roc_auc_score(y, plain), 3)
        r[f"{split}_diff_auc"] = round(roc_auc_score(y, diff), 3)
    res[f"L{l + 1}"] = r
    print(l + 1, r, flush=True)
    if best is None or r["dev_diff_auc"] > best[0]:
        best = (r["dev_diff_auc"], l + 1, w.astype(np.float32))
# threshold candidates from dev: diff score quantiles
g, Hg, Hp, ix, y = sets["dev"]
l = best[1] - 1
dd = (np.asarray(Hg[:, l], np.float32) - np.asarray(Hp[:, l], np.float32)[ix]) @ best[2]
qs = {f"q{int(q * 100)}": float(np.quantile(dd, q)) for q in (0.5, 0.6, 0.67, 0.75)}
json.dump(dict(layers=res, chosen=dict(layer=best[1], dev_diff_auc=best[0]), dev_quantiles=qs,
               dev_mean_cov=float(dd[y].mean()), dev_mean_unc=float(dd[~y].mean())),
          open(os.path.join(HERE, "results", "gate5diff.json"), "w"), indent=1)
np.savez(os.path.join(HERE, "results", "gate5diff.npz"), layer=best[1], w=best[2])
print("chosen", best[1], best[0], qs, "dev mean cov %.2f unc %.2f" % (dd[y].mean(), dd[~y].mean()))

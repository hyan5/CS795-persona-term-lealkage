"""Coverage gate for gated steering. Logistic probe on base residual activations, covered (Intro + covering course)
vs unrelated (Intro + another course), same course count. Trained on train programs, layer and position chosen on dev
AUROC, test reported once. Also within-program AUROC (covered row vs the 2 unrelated rows of the same program).
Output results/gate5.json (all layers) and results/gate5.npz (layer, pos, w, b in raw activation space)."""
import json, os
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__))


def load(s, pos):
    rows = [json.loads(l) for l in open(os.path.join(HERE, "data", f"grid5_{s}.jsonl"))]
    d = os.path.join(HERE, "acts", "base", f"grid5_{s}")
    assert np.load(os.path.join(d, "done.npy")).all()
    return rows, np.load(os.path.join(d, f"{pos}.npy"), mmap_mode="r")


def within(rows, p):
    by = {}
    for i, r in enumerate(rows):
        by.setdefault((r["term_id"], r["version"]), []).append(i)
    a = []
    for ix in by.values():
        c = [p[i] for i in ix if rows[i]["covered"]]; u = [p[i] for i in ix if not rows[i]["covered"]]
        if c and u:
            a.append(np.mean([(x > y) + 0.5 * (x == y) for x in c for y in u]))
    return float(np.mean(a))


res, best = {}, None
for pos in ["P2", "P3"]:
    tr, Htr = load("train", pos); dv, Hdv = load("dev", pos); te, Hte = load("test", pos)
    ytr = np.array([r["covered"] for r in tr]); ydv = np.array([r["covered"] for r in dv]); yte = np.array([r["covered"] for r in te])
    for l in range(4, 36, 2):
        X = np.asarray(Htr[:, l], np.float32); mu, sd = X.mean(0), X.std(0) + 1e-4
        clf = LogisticRegression(C=0.05, max_iter=3000, class_weight="balanced").fit((X - mu) / sd, ytr)
        pr = lambda H: clf.predict_proba((np.asarray(H[:, l], np.float32) - mu) / sd)[:, 1]
        pdv, pte = pr(Hdv), pr(Hte)
        r = dict(dev_auc=roc_auc_score(ydv, pdv), test_auc=roc_auc_score(yte, pte), dev_within=within(dv, pdv),
                 test_within=within(te, pte), test_mean_p_cov=float(pte[yte].mean()), test_mean_p_unc=float(pte[~yte].mean()))
        res[f"{pos}_L{l + 1}"] = {k: round(v, 3) for k, v in r.items()}
        print(pos, l + 1, res[f"{pos}_L{l + 1}"], flush=True)
        if best is None or r["dev_auc"] > best[0]:
            w = clf.coef_[0] / sd; b = clf.intercept_[0] - (mu * w).sum()
            best = (r["dev_auc"], pos, l + 1, w.astype(np.float32), float(b))
json.dump(dict(layers=res, chosen=dict(pos=best[1], layer=best[2], dev_auc=round(best[0], 3))),
          open(os.path.join(HERE, "results", "gate5.json"), "w"), indent=1)
np.savez(os.path.join(HERE, "results", "gate5.npz"), layer=best[2], pos=best[1], w=best[3], b=best[4])
print("chosen", best[1], best[2], round(best[0], 3))

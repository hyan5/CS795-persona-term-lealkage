"""Gate on unseen profiles. The differential coverage probe of gate_main.py (layer 22, code end, minus the novice row of
the same program) refit 10 times, each time without one non-novice profile in the train rows. Test AUROC on the test
rows of the held-out profile, against the probe fit on all profiles, on the same rows. Output results/gate_lopo.json"""
import json, os
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__))
L = int(np.load(os.path.join(HERE, "results", "gatemain.npz"))["layer"]) - 1


def load(s):
    rows = [json.loads(l) for l in open(os.path.join(HERE, "data", f"main_{s}.jsonl"))]
    H = np.asarray(np.load(os.path.join(HERE, "acts", "base", f"main_{s}", "P2.npy"), mmap_mode="r")[:, L], np.float32)
    nov = {(r["term_id"], r["version"]): i for i, r in enumerate(rows) if r["profile"] == "novice"}
    X = H - H[[nov[(r["term_id"], r["version"])] for r in rows]]
    return X, np.array([r["profile"] for r in rows]), np.array([r["covered"] for r in rows])


Xtr, ptr, ytr = load("train")
Xte, pte, yte = load("test")


def fit(mask):
    sd = Xtr[mask].std(0) + 1e-4
    clf = LogisticRegression(C=0.05, max_iter=3000, class_weight="balanced").fit(Xtr[mask] / sd, ytr[mask])
    return clf.coef_[0] / sd


keep = ptr != "novice"
w_all = fit(keep)
out = {}
for p in sorted(set(ptr) - {"novice"}):
    w = fit(keep & (ptr != p))
    m = pte == p
    if len(set(yte[m])) < 2:
        continue
    out[p] = dict(n=int(m.sum()), n_cov=int(yte[m].sum()), auc_all=roc_auc_score(yte[m], Xte[m] @ w_all),
                  auc_heldout=roc_auc_score(yte[m], Xte[m] @ w))
    print(p, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in out[p].items()}, flush=True)
a = np.array([[v["auc_all"], v["auc_heldout"]] for v in out.values()])
out["_mean"] = dict(auc_all=float(a[:, 0].mean()), auc_heldout=float(a[:, 1].mean()))
print("mean", out["_mean"])
json.dump(out, open(os.path.join(HERE, "results", "gate_lopo.json"), "w"), indent=1)

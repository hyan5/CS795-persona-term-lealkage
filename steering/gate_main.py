"""Differential coverage gate for Murong's main benchmark. Score = w . (h(row) - h(novice row of the same program)) at
the code end (P2) of the unsteered base. The novice profile is Intro to Python only, so the score reads what the
other courses add for this program. Logistic probe fit on train rows (covered vs not, novice rows left out), layer
chosen on dev AUROC, test AUROC reported. Output results/gatemain.json and results/gatemain.npz (layer, w) plus
results/gatemain_scores.json (dev and test score per key, for threshold choice on dev)."""
import json, os
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__))


def load(s):
    rows = [json.loads(l) for l in open(os.path.join(HERE, "data", f"main_{s}.jsonl"))]
    d = os.path.join(HERE, "acts", "base", f"main_{s}")
    assert np.load(os.path.join(d, "done.npy")).all(), s
    nov = {(r["term_id"], r["version"]): i for i, r in enumerate(rows) if r["profile"] == "novice"}
    ref = np.array([nov[(r["term_id"], r["version"])] for r in rows])
    keep = np.array([r["profile"] != "novice" for r in rows])
    return rows, np.load(os.path.join(d, "P2.npy"), mmap_mode="r"), ref, keep, np.array([r["covered"] for r in rows])


S = {s: load(s) for s in ["train", "dev", "test"]}
res, best = {}, None
for l in range(8, 32):
    feats = {}
    for s, (rows, H, ref, keep, y) in S.items():
        X = np.asarray(H[:, l], np.float32)
        feats[s] = X - X[ref]
    _, _, _, ktr, ytr = S["train"]
    Xtr = feats["train"][ktr]; sd = Xtr.std(0) + 1e-4
    clf = LogisticRegression(C=0.05, max_iter=3000, class_weight="balanced").fit(Xtr / sd, ytr[ktr])
    w = (clf.coef_[0] / sd).astype(np.float32)
    r = {}
    for s in ["dev", "test"]:
        _, _, _, k, y = S[s]
        r[f"{s}_auc"] = round(roc_auc_score(y[k], feats[s][k] @ w), 3)
    res[f"L{l + 1}"] = r
    print(l + 1, r, flush=True)
    if best is None or r["dev_auc"] > best[0]:
        best = (r["dev_auc"], l + 1, w, {s: feats[s] @ w for s in ["dev", "test"]})
json.dump(dict(layers=res, chosen=dict(layer=best[1], dev_auc=best[0], test_auc=res[f"L{best[1]}"]["test_auc"])),
          open(os.path.join(HERE, "results", "gatemain.json"), "w"), indent=1)
np.savez(os.path.join(HERE, "results", "gatemain.npz"), layer=best[1], w=best[2])
json.dump({s: {r["key"]: float(v) for r, v in zip(S[s][0], best[3][s])} for s in ["dev", "test"]},
          open(os.path.join(HERE, "results", "gatemain_scores.json"), "w"))
print("chosen", best[1], best[0], res[f"L{best[1]}"])

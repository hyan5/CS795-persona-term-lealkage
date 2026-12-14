"""Controls for the differential coverage probe (gate5_diff.py) on the course grid, test programs.
  1. Course identity baseline. Logistic regression on a one-hot of the added course (fit on train). Every course is
     a covering course for some programs and an unrelated course for others, so identity alone should not predict.
  2. Within-course AUROC. AUROC of the probe score among test rows that share the added course, pooled over courses
     that occur with both labels (mean weighted by rows).
  3. Held-out courses. Refit the probe without any train row that adds course c and score test rows that add c.
  4. Shuffled labels. Probe fit on permuted train labels (5 seeds), the control task of Hewitt and Liang (2019).
  5. Early layers. The same differential probe at layers 1 to 9, a near lexical reading.
Writes results/probe_controls.json.   python probe_controls.py [--layer 17]"""
import argparse, json, os
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument("--layer", type=int, default=17); a = ap.parse_args()


def rows_acts(s):
    rows = [json.loads(l) for l in open(os.path.join(HERE, "data", f"{s}.jsonl"))]
    return rows, np.load(os.path.join(HERE, "acts", "base", s, "P2.npy"), mmap_mode="r")


tr, Htr = rows_acts("grid5_train")
te, Hte = rows_acts("grid5_test")
pt, Hpt = rows_acts("pairs_test")
ref = {(r["term_id"], r["version"]): i for i, r in enumerate(pt) if not r["covered"]}
ix = np.array([ref[(r["term_id"], r["version"])] for r in te])
ytr = np.array([r["covered"] for r in tr]); yte = np.array([r["covered"] for r in te])
ctr = np.array([r["course"] for r in tr]); cte = np.array([r["course"] for r in te])


def fit(l, keep=None, y=None):
    X = np.asarray(Htr[:, l - 1], np.float32); y = ytr if y is None else y
    if keep is not None:
        X, y = X[keep], y[keep]
    mu, sd = X.mean(0), X.std(0) + 1e-4
    clf = LogisticRegression(C=0.05, max_iter=3000, class_weight="balanced").fit((X - mu) / sd, y)
    return clf.coef_[0] / sd


def dscore(l, w):
    return (np.asarray(Hte[:, l - 1], np.float32) - np.asarray(Hpt[:, l - 1], np.float32)[ix]) @ w


def within(s):
    aucs, ns = [], []
    for c in sorted(set(cte)):
        m = cte == c
        if yte[m].all() or (~yte[m]).all():
            continue
        aucs.append(roc_auc_score(yte[m], s[m])); ns.append(m.sum())
    return float(np.average(aucs, weights=ns)), len(aucs), int(sum(ns))


L = a.layer
out = {"layer": L}
courses = sorted(set(ctr) | set(cte))
oh = lambda c: np.array([[x == k for k in courses] for x in c], float)
cl = LogisticRegression(max_iter=2000, class_weight="balanced").fit(oh(ctr), ytr)
out["course_identity_auc"] = float(roc_auc_score(yte, cl.decision_function(oh(cte))))
w = fit(L); s = dscore(L, w)
out["probe_auc"] = float(roc_auc_score(yte, s))
out["within_course_auc"], out["within_courses"], out["within_rows"] = within(s)
print("probe", out["probe_auc"], "course identity", out["course_identity_auc"], "within course", out["within_course_auc"],
      out["within_courses"], flush=True)
held = np.zeros(len(te))
per = {}
for c in sorted(set(cte)):
    wc = fit(L, keep=ctr != c)
    m = cte == c
    held[m] = dscore(L, wc)[m]
    if not (yte[m].all() or (~yte[m]).all()):
        per[c] = float(roc_auc_score(yte[m], held[m]))
out["heldout_course_auc"] = float(roc_auc_score(yte, held))
out["heldout_within_course_auc"] = within(held)[0]
out["heldout_per_course"] = per
print("held out course", out["heldout_course_auc"], "within", out["heldout_within_course_auc"], flush=True)
sh = []
for seed in range(5):
    yp = np.random.default_rng(seed).permutation(ytr)
    sh.append(float(roc_auc_score(yte, dscore(L, fit(L, y=yp)))))
out["shuffled_auc"] = sh
print("shuffled", sh, flush=True)
out["early"] = {}
for l in [1, 3, 5, 7, 9]:
    out["early"][l] = float(roc_auc_score(yte, dscore(l, fit(l))))
    print("layer", l, out["early"][l], flush=True)
json.dump(out, open(os.path.join(HERE, "results", "probe_controls.json"), "w"), indent=1)

"""Recompute the data null bands in results/geometry.json (aligned per layer). Same null as vectors5.py."""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json, os, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
EXP4 = os.path.join(REPO_ROOT, "course_grid")
S = [json.loads(l) for l in open(os.path.join(HERE, "data", "samples.jsonl"))]
byp = collections.defaultdict(list)
for i, s in enumerate(S):
    byp[s["prompt_key"]].append(i)
pairs = [tuple(np.random.default_rng(7 + j).choice(v, 2, replace=False)) for j, v in
         enumerate(sorted(byp.values(), key=lambda v: v[0])) if len(v) >= 2][:500]
H = np.load(os.path.join(EXP4, "acts", "base", "samples", "R.npy"), mmap_mode="r")
ia, ib = np.array([p[0] for p in pairs]), np.array([p[1] for p in pairs])
G = json.load(open(os.path.join(HERE, "results", "geometry.json")))
SH = np.load(os.path.join(HERE, "results", "shifts.npz"))
nul = []
for l in range(36):
    d = np.asarray(H[ia, l], np.float32) - np.asarray(H[ib, l], np.float32)
    n = np.linalg.norm(d, axis=1)
    nul.append(d[n > 1e-3] / n[n > 1e-3, None])
for M in G["geometry"]:
    b = G["geometry"][M]["_random"]
    b["cos_mu_data_q975"], b["cos_mu_data_mean_abs"], b["cos_delta_data_q975"] = [], [], []
    for l in range(36):
        mu, de = SH[f"mu_{M}_R"][l], SH[f"delta_{M}_R"][l]
        if np.linalg.norm(mu) == 0:
            for k in ("cos_mu_data_q975", "cos_mu_data_mean_abs", "cos_delta_data_q975"):
                b[k].append(None)
            continue
        cm = nul[l] @ mu / np.linalg.norm(mu); cd = nul[l] @ de / np.linalg.norm(de)
        b["cos_mu_data_q975"].append(round(float(np.quantile(np.abs(cm), .975)), 4))
        b["cos_mu_data_mean_abs"].append(round(float(np.abs(cm).mean()), 4))
        b["cos_delta_data_q975"].append(round(float(np.quantile(np.abs(cd), .975)), 4))
json.dump(G, open(os.path.join(HERE, "results", "geometry.json.tmp"), "w"), indent=1)
os.replace(os.path.join(HERE, "results", "geometry.json.tmp"), os.path.join(HERE, "results", "geometry.json"))
print("fixed")

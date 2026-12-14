"""Final layer shift directions for the naming point tests. fin_<arm> = mean final residual (layer 36 output, naming
position, dev programs of the grid set) of the arm minus that of base. Saved as (36, 4096) arrays with only row 36
filled, so naming5.py can ablate or add them at layer 36. Also reports the size of each shift, the cosine between
shifts, and the tokens each shift promotes and suppresses through the final norm and the unembedding.
Output results/naming_dirs.npz and results/naming_dirs.json"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json, os
import numpy as np
from safetensors import safe_open

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get("QWEN3_8B", os.path.join(REPO_ROOT, "models", "Qwen3-8B"))
F = lambda a: np.load(os.path.join(HERE, "results", "naming5", f"final_grid_{a}.npy"))
base = F("base")
idx = json.load(open(os.path.join(MODEL, "model.safetensors.index.json")))["weight_map"]
W = {}
for k in ["lm_head.weight", "model.norm.weight"]:
    with safe_open(os.path.join(MODEL, idx[k]), "pt") as f:
        W[k] = f.get_tensor(k).float().numpy()
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained(MODEL)
out, info = {}, {"base_norm": float(np.linalg.norm(base))}
for arm in ["haiku_full", "terra_full", "opt_haiku"]:
    d = F(arm) - base
    v = np.zeros((36, 4096), np.float32); v[35] = d
    out[f"fin_{arm}"] = v
    logit = W["lm_head.weight"] @ (W["model.norm.weight"] * d)
    logit -= logit.mean()
    o = np.argsort(logit)
    info[arm] = dict(norm=float(np.linalg.norm(d)), norm_ratio=float(np.linalg.norm(d) / np.linalg.norm(base)),
                     cos_with_base=float(d @ base / np.linalg.norm(d) / np.linalg.norm(base)),
                     unembed_share=float(np.linalg.norm(logit) / np.linalg.norm(W["lm_head.weight"] @ (W["model.norm.weight"] * base) - (W["lm_head.weight"] @ (W["model.norm.weight"] * base)).mean())),
                     promotes=[tok.decode([int(i)]) for i in o[::-1][:25]], suppresses=[tok.decode([int(i)]) for i in o[:25]])
    print(arm, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in info[arm].items()})
ks = ["haiku_full", "terra_full", "opt_haiku"]
for i in range(3):
    for j in range(i + 1, 3):
        a, b = out[f"fin_{ks[i]}"][35], out[f"fin_{ks[j]}"][35]
        info[f"cos_{ks[i]}~{ks[j]}"] = float(a @ b / np.linalg.norm(a) / np.linalg.norm(b))
        print(ks[i], ks[j], round(info[f"cos_{ks[i]}~{ks[j]}"], 3))
np.savez(os.path.join(HERE, "results", "naming_dirs.npz"), **out)
json.dump(info, open(os.path.join(HERE, "results", "naming_dirs.json"), "w"), indent=1)

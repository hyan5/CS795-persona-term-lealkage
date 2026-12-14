"""Logit lens of steering vectors and SFT offsets. Each vector v is read as unembed(norm_weight * v), which ranks the
tokens a residual move along v promotes and suppresses (layer 36 reading is exact up to the RMS scale, earlier layers
are only indicative). Output results/lens.json."""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json, os
import numpy as np
from safetensors import safe_open
from transformers import AutoTokenizer

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get("QWEN3_8B", os.path.join(REPO_ROOT, "models", "Qwen3-8B"))
tok = AutoTokenizer.from_pretrained(MODEL)
idx = json.load(open(os.path.join(MODEL, "model.safetensors.index.json")))["weight_map"]
W = {}
for k in ["lm_head.weight", "model.norm.weight"]:
    with safe_open(os.path.join(MODEL, idx[k]), "pt") as f:
        W[k] = f.get_tensor(k).float().numpy()
U, g = W["lm_head.weight"], W["model.norm.weight"]
SV = np.load(os.path.join(HERE, "results", "steer_vecs.npz"))
SH = np.load(os.path.join(HERE, "results", "shifts.npz"))
items = {}
for l in (20, 36):
    for k in ["leak_R", "hedge_R", "teach_terra_R", "teach_haiku_R"]:
        items[f"{k}@{l}"] = SV[k][l - 1]
    for M in ["terra_L20", "haiku_L20", "terra_full", "haiku_full"]:
        items[f"mu_{M}@{l}"] = SH[f"mu_{M}_RA"][l - 1]
for k in ["opt_terra_20", "opt_haiku_20"]:
    items[f"{k}@20"] = SV[k][19]
items["offorthleak_haiku_L20@20"] = SV["offorthleak_haiku_L20_RA"][19]
out = {}
for name, v in items.items():
    z = U @ (g * v / np.linalg.norm(v))
    z = z - z.mean()
    top, bot = np.argsort(-z)[:30], np.argsort(z)[:30]
    out[name] = dict(promote=[tok.decode([int(i)]) for i in top], suppress=[tok.decode([int(i)]) for i in bot])
    print(name, "\n  +", out[name]["promote"][:20], "\n  -", out[name]["suppress"][:20], flush=True)
json.dump(out, open(os.path.join(HERE, "results", "lens.json"), "w"), indent=1, ensure_ascii=False)

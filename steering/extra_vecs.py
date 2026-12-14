"""Decompose the trained vectors (V_opt) against Murong's mean offsets, per layer. Writes results/steer_vecs_extra.npz
  optparmu_<t>_<lay>   part of V_opt along the mean offset of the matching adapter (L20 -> <t>_L20, band -> <t>_full)
  optorthmu_<t>_<lay>  the rest
  optorthleak_<t>_<lay> V_opt with its leak_R component removed"""
import numpy as np, os
HERE = os.path.dirname(os.path.abspath(__file__))
SV = np.load(os.path.join(HERE, "results", "steer_vecs.npz")); SH = np.load(os.path.join(HERE, "results", "shifts.npz"))
out = {}
for t in ["terra", "haiku"]:
    for lay, M in [("20", f"{t}_L20"), ("13-24", f"{t}_full")]:
        v = SV[f"opt_{t}_{lay}"].astype(np.float64)
        mu = SH[f"mu_{M}_RA"].astype(np.float64)
        u = mu / np.maximum(np.linalg.norm(mu, axis=1, keepdims=True), 1e-9)
        par = (v * u).sum(1, keepdims=True) * u
        out[f"optparmu_{t}_{lay}"] = par.astype(np.float32); out[f"optorthmu_{t}_{lay}"] = (v - par).astype(np.float32)
        ul = SV["leak_R"] / np.linalg.norm(SV["leak_R"], axis=1, keepdims=True)
        out[f"optorthleak_{t}_{lay}"] = (v - (v * ul).sum(1, keepdims=True) * ul).astype(np.float32)
        nz = np.linalg.norm(v, axis=1) > 0
        print(t, lay, "share of |V_opt|^2 along offset", np.round((np.linalg.norm(par, axis=1)[nz] / np.linalg.norm(v, axis=1)[nz]) ** 2, 2))
np.savez(os.path.join(HERE, "results", "steer_vecs_extra.npz"), **out)

"""Exp5 vectors, SFT shifts and geometry. CPU.

1. Base steering vectors from base T0.7 samples (train methods), within prompt mean differences per layer.
     leak_R / leak_RA    leaking minus clean replies, mean over reply tokens (R masks name tokens, RA does not)
     leakcc_R            same, only replies judged concretely correct
     hedge_R             hedged minus plain, within the same leak label (style control)
     shuf_R              leak labels permuted within prompt (null for "any reply difference")
   Units. sd of the projection of all sample replies (R) on the unit vector, per layer.
2. Teacher text vectors in base. teach_<t> = base(prompt + teacher reply) - base(prompt + base reply), paired by key.
   teach_<t>_sel = that difference on uncovered keys minus covered keys.
3. SFT shifts on identical text (pairs_test, base replies). D = act_M - act_base per row.
     mu      mean shift (constant offset)          delta   mean over programs of D(uncovered) - D(covered)
     const   |mu|^2 / mean |D|^2                   rel     mean |D| / mean |act_base|
     pcs     top 10 PCs of D - mu
   Train side (samples_sub). mu_train, and the leak direction inside each model (leak minus clean on the same prompt).
4. Geometry. cos(V, mu), cos(V, delta), share of V in the PC10 subspace and in the LoRA write span, projections of mu
   and delta on V in sd units. Random band from 500 random unit vectors.
5. results/steer_vecs.npz. Raw vectors for steer5.py (units, offsets, offset decompositions, V_opt).
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import glob, json, os, collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EXP4 = os.path.join(REPO_ROOT, "course_grid")
AD = os.environ.get("ADAPTERS", os.path.join(REPO_ROOT, "adapters"))
RES = os.path.join(HERE, "results")
os.makedirs(RES, exist_ok=True)
L = 36
MODELS = ["terra_full", "terra_L20", "terra_L22", "haiku_full", "haiku_L20", "haiku_L22"]
rng = np.random.default_rng(0)


def log(*x):
    print(*x, flush=True)


def rows(name):
    return [json.loads(l) for l in open(os.path.join(HERE, "data", f"{name}.jsonl"))]


def acts(model, s, pos, base_dir=HERE):
    d = os.path.join(base_dir, "acts", model, s)
    assert np.load(os.path.join(d, "done.npy")).all(), (model, s)
    return np.load(os.path.join(d, f"{pos}.npy"), mmap_mode="r")


def unit(v):
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.maximum(n, 1e-8), n[..., 0]


def cos(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))


# ---------------------------------------------------------------- 1. sample vectors
SV = os.path.join(RES, "sample_vecs.npz")
if not os.path.exists(SV):
    S = rows("samples")
    byp = collections.defaultdict(list)
    for i, s in enumerate(S):
        byp[s["prompt_key"]].append(i)
    leak = np.array([s["leak"] for s in S]); hedge = np.array([s["hedge"] for s in S])
    cc = np.array([bool(s["concrete_correct"]) for s in S])
    meth = sorted({s["term_id"] for s in S})
    half = {m: i % 2 for i, m in enumerate(np.random.default_rng(1).permutation(meth))}
    hh = np.array([half[s["term_id"]] for s in S])
    shuf = leak.copy()
    for ix in byp.values():
        shuf[ix] = np.random.default_rng(len(ix) + ix[0]).permutation(leak[ix])
    out, info = {}, {}
    for pos, H in [("R", acts("base", "samples", "R", EXP4)), ("RA", acts("base", "samples", "RA"))]:
        specs = [("leak", leak, None), ("hedge", hedge, "sameleak")]
        if pos == "R":
            specs += [("leakcc", leak, cc), ("shuf", shuf, None)]
        for name, lab, cond in specs:
            groups = []
            for k, ix in byp.items():
                ix = np.array(ix)
                if cond is None:
                    sub = [ix]
                elif isinstance(cond, str):
                    sub = [ix[leak[ix] == v] for v in (0, 1)]
                else:
                    sub = [ix[cond[ix]]]
                for sb in sub:
                    if len(sb) and 0 < lab[sb].sum() < len(sb):
                        groups.append((sb[lab[sb]], sb[~lab[sb]], hh[sb[0]]))
            vec = np.zeros((L, 4096), np.float32); sd = np.zeros(L); rel = np.zeros(L); auc = np.zeros(L)
            gh = np.array([g[2] for g in groups])
            for l in range(L):
                X = np.asarray(H[:, l, :], dtype=np.float32)
                dif = np.stack([X[p].mean(0) - X[n].mean(0) for p, n, _ in groups])
                vec[l] = dif.mean(0)
                va, vb = dif[gh == 0].mean(0), dif[gh == 1].mean(0)
                rel[l] = cos(va, vb)
                u = vec[l] / np.linalg.norm(vec[l])
                sd[l] = float((X @ u).std())
                ua = va / np.linalg.norm(va)
                a = []
                for p, n, h in groups:
                    if h == 1:
                        sp, sn = X[p] @ ua, X[n] @ ua
                        a.append((sp[:, None] > sn[None]).mean() + 0.5 * (sp[:, None] == sn[None]).mean())
                auc[l] = np.mean(a)
            key = f"{name}_{pos}"
            out[key] = vec; out["sd__" + key] = sd
            info[key] = dict(n_groups=len(groups), split_half_cos=rel.round(3).tolist(), heldout_auc=auc.round(3).tolist(),
                             norm=np.linalg.norm(vec, axis=1).round(3).tolist(), sd=sd.round(3).tolist())
            log(key, len(groups), "groups; auc L13-24", auc[12:24].round(2).tolist())
    np.savez(SV, **out)
    json.dump(info, open(os.path.join(RES, "sample_vecs.json"), "w"), indent=1)
SVZ = dict(np.load(SV))

# ---------------------------------------------------------------- 2. teacher text vectors
TV = {}
tself = rows("teach_self"); kself = {r["key"]: i for i, r in enumerate(tself)}
for t in ["terra", "haiku"]:
    tr = rows(f"teach_{t}")
    idx = [(i, kself[r["key"]]) for i, r in enumerate(tr) if r["key"] in kself]
    a, b = np.array([i for i, _ in idx]), np.array([j for _, j in idx])
    covm = np.array([tr[i]["covered"] for i in a])
    for pos in ["R"]:
        A, B = acts("base", f"teach_{t}", pos), acts("base", "teach_self", pos)
        v = np.zeros((L, 4096), np.float32); vs = np.zeros((L, 4096), np.float32)
        for l in range(L):
            d = np.asarray(A[a, l], np.float32) - np.asarray(B[b, l], np.float32)
            v[l] = d.mean(0); vs[l] = d[~covm].mean(0) - d[covm].mean(0)
        TV[f"teach_{t}_{pos}"] = v; TV[f"teach_{t}_sel_{pos}"] = vs
    log("teach", t, len(idx), "pairs")

# ---------------------------------------------------------------- 3. shifts
P = rows("pairs_test")
pidx = collections.defaultdict(dict)
for i, r in enumerate(P):
    pidx[(r["term_id"], r["version"])][r["covered"]] = i
unc_i = np.array([v[False] for v in pidx.values()]); cov_i = np.array([v[True] for v in pidx.values()])
SH = {}
shift_info = {}
base_cache = {}
for pos in ["R", "RA", "P3", "PM", "P2"]:
    base_cache[pos] = np.asarray(acts("base", "pairs_test", pos), np.float32)
for M in MODELS:
    shift_info[M] = {}
    for pos in ["R", "RA", "P3", "PM", "P2"]:
        D = np.asarray(acts(M, "pairs_test", pos), np.float32) - base_cache[pos]
        mu = D.mean(0)
        delta = (D[unc_i] - D[cov_i]).mean(0)
        dn2 = (D ** 2).sum(-1).mean(0)
        info = dict(const=((mu ** 2).sum(-1) / np.maximum(dn2, 1e-9)).round(3).tolist(),
                    rel=(np.linalg.norm(D, axis=-1).mean(0) / np.linalg.norm(base_cache[pos], axis=-1).mean(0)).round(3).tolist(),
                    delta_rel=(np.linalg.norm(delta, axis=-1) / np.maximum(np.linalg.norm(mu, axis=-1), 1e-9)).round(3).tolist())
        SH[f"mu_{M}_{pos}"] = mu; SH[f"delta_{M}_{pos}"] = delta
        if pos == "R":
            pcs = np.zeros((L, 10, 4096), np.float32)
            for l in range(L):
                Z = D[:, l] - mu[l]
                if np.abs(Z).sum() == 0:
                    continue
                _, _, vt = np.linalg.svd(Z, full_matrices=False)
                pcs[l] = vt[:10]
            SH[f"pcs_{M}_R"] = pcs
            # per row projection of the shift on the base leak direction, covered vs uncovered
            u = unit(SVZ["leak_R"])[0]
            pr = np.einsum("nld,ld->nl", D, u) / SVZ["sd__leak_R"][None]
            info["proj_leak_sd_uncovered"] = pr[unc_i].mean(0).round(3).tolist()
            info["proj_leak_sd_covered"] = pr[cov_i].mean(0).round(3).tolist()
        shift_info[M][pos] = info
    log("shift", M, "const R L13-24", shift_info[M]["R"]["const"][12:24])
del base_cache

# train side shifts and in-model leak directions (samples_sub, leak/clean alternating rows)
SS = rows("samples_sub")
lk = np.array([s["leak"] for s in SS])
pi, ni = np.arange(0, len(SS), 2), np.arange(1, len(SS), 2)
assert lk[pi].all() and not lk[ni].any()
Bsub = np.asarray(acts("base", "samples_sub", "R"), np.float32)
inmodel = {"base": (Bsub[pi] - Bsub[ni]).mean(0)}
for M in MODELS:
    A = np.asarray(acts(M, "samples_sub", "R"), np.float32)
    SH[f"mutrain_{M}_R"] = (A - Bsub).mean(0)
    inmodel[M] = (A[pi] - A[ni]).mean(0)
    del A
for M in MODELS + ["base"]:
    SH[f"leakin_{M}_R"] = inmodel[M]
del Bsub

# ---------------------------------------------------------------- 4. geometry
VOPT = {}
for f in sorted(glob.glob(os.path.join(HERE, "vopt", "*", "vec-epoch-1.8.npy"))):
    VOPT["opt_" + os.path.basename(os.path.dirname(f))] = np.load(f)
VECS = {"leak_R": SVZ["leak_R"], "leak_RA": SVZ["leak_RA"], "leakcc_R": SVZ["leakcc_R"], "hedge_R": SVZ["hedge_R"],
        "shuf_R": SVZ["shuf_R"], **TV, **VOPT}


def lora_span(M, l):
    """Orthonormal basis of the residual write span of the adapter at 1-based layer l (B of o_proj and down_proj)."""
    from safetensors.numpy import load_file
    t, part = M.split("_")
    path = f"{AD}/{t}/{t}-lora-epoch-1.8/" + ("full" if part == "full" else f"layer-{part[1:]}")
    W = load_file(path + "/adapter_model.safetensors")
    cols = [W[k].astype(np.float32) for k in W if f"layers.{l - 1}." in k and "lora_B" in k
            and ("o_proj" in k or "down_proj" in k)]
    if not cols:
        return None
    q, _ = np.linalg.qr(np.concatenate(cols, 1))
    return q


R_rand = unit(rng.standard_normal((500, 4096)).astype(np.float32))[0]
# data null. Differences between two base replies to the same prompt (any reply variation), per layer.
_S = rows("samples")
_byp = collections.defaultdict(list)
for i, s in enumerate(_S):
    _byp[s["prompt_key"]].append(i)
_pairs = [tuple(np.random.default_rng(7 + j).choice(v, 2, replace=False)) for j, v in
          enumerate(sorted(_byp.values(), key=lambda v: v[0])) if len(v) >= 2][:500]
_HS = acts("base", "samples", "R", EXP4)
_ia, _ib = np.array([p[0] for p in _pairs]), np.array([p[1] for p in _pairs])
NULLD = []  # identical replies give a zero difference and are dropped
for l in range(L):
    _d = np.asarray(_HS[_ia, l], np.float32) - np.asarray(_HS[_ib, l], np.float32)
    _n = np.linalg.norm(_d, axis=1)
    NULLD.append(_d[_n > 1e-3] / _n[_n > 1e-3, None])
geo = {}
for M in MODELS:
    geo[M] = {}
    spans = {l: lora_span(M, l) for l in range(1, L + 1)}
    for vn, V in VECS.items():
        g = collections.defaultdict(list)
        sdv = SVZ.get("sd__leak_R") if vn.startswith("leak") else SVZ.get("sd__" + vn, SVZ["sd__leak_R"])
        for l in range(L):
            v = V[l]
            if np.linalg.norm(v) == 0:
                for k in ["cos_mu", "cos_delta", "cos_mutrain", "cos_leakin", "pc10_share", "span_share", "mu_proj_sd",
                          "delta_proj_sd"]:
                    g[k].append(None)
                continue
            u = v / np.linalg.norm(v)
            mu, de = SH[f"mu_{M}_R"][l], SH[f"delta_{M}_R"][l]
            g["cos_mu"].append(round(cos(u, mu), 4)); g["cos_delta"].append(round(cos(u, de), 4))
            g["cos_mutrain"].append(round(cos(u, SH[f"mutrain_{M}_R"][l]), 4))
            g["cos_leakin"].append(round(cos(u, SH[f"leakin_{M}_R"][l]), 4))
            pc = SH[f"pcs_{M}_R"][l]
            g["pc10_share"].append(round(float(((pc @ u) ** 2).sum()), 4))
            sp = spans[l + 1]
            g["span_share"].append(None if sp is None else round(float(((sp.T @ u) ** 2).sum()), 4))
            s = float(SVZ["sd__leak_R"][l]) if not vn.startswith(("hedge", "shuf")) else float(SVZ["sd__" + vn][l])
            g["mu_proj_sd"].append(round(float(mu @ u) / s, 3)); g["delta_proj_sd"].append(round(float(de @ u) / s, 3))
        geo[M][vn] = dict(g)
    # null bands
    band = {}
    for l in range(L):
        mu, de = SH[f"mu_{M}_R"][l], SH[f"delta_{M}_R"][l]
        if np.linalg.norm(mu) == 0:
            band.setdefault("cos_mu_q975", []).append(None); band.setdefault("pc10_q975", []).append(None)
            band.setdefault("span_q975", []).append(None)
            for k in ("cos_mu_data_q975", "cos_mu_data_mean_abs", "cos_delta_data_q975"):
                band.setdefault(k, []).append(None)
            continue
        cm = R_rand @ mu / np.linalg.norm(mu)
        band.setdefault("cos_mu_q975", []).append(round(float(np.quantile(np.abs(cm), 0.975)), 4))
        cd = NULLD[l] @ mu / np.linalg.norm(mu)
        band.setdefault("cos_mu_data_q975", []).append(round(float(np.quantile(np.abs(cd), 0.975)), 4))
        band.setdefault("cos_mu_data_mean_abs", []).append(round(float(np.abs(cd).mean()), 4))
        cdd = NULLD[l] @ de / max(np.linalg.norm(de), 1e-9)
        band.setdefault("cos_delta_data_q975", []).append(round(float(np.quantile(np.abs(cdd), 0.975)), 4))
        pc = SH[f"pcs_{M}_R"][l]
        band.setdefault("pc10_q975", []).append(round(float(np.quantile(((R_rand @ pc.T) ** 2).sum(1), 0.975)), 4))
        sp = spans[l + 1]
        band.setdefault("span_q975", []).append(None if sp is None else
                                                round(float(np.quantile(((R_rand @ sp) ** 2).sum(1), 0.975)), 4))
    geo[M]["_random"] = band
    # leak direction inside the model vs base
    geo[M]["_leakin_vs_base"] = [round(cos(SH[f"leakin_{M}_R"][l], SH["leakin_base_R"][l]), 3) for l in range(L)]
    geo[M]["_mu_test_vs_train"] = [round(cos(SH[f"mu_{M}_R"][l], SH[f"mutrain_{M}_R"][l]), 3) for l in range(L)]
    geo[M]["_mu_vs_delta"] = [round(cos(SH[f"mu_{M}_R"][l], SH[f"delta_{M}_R"][l]), 3) for l in range(L)]
# cross model: are the offsets / selective parts of Terra and Haiku alike
cross = {}
for a_, b_ in [("terra_full", "haiku_full"), ("terra_L20", "haiku_L20"), ("terra_L22", "haiku_L22"),
               ("terra_L20", "terra_full"), ("haiku_L20", "haiku_full")]:
    cross[f"{a_}~{b_}"] = dict(mu=[round(cos(SH[f"mu_{a_}_R"][l], SH[f"mu_{b_}_R"][l]), 3) for l in range(L)],
                              delta=[round(cos(SH[f"delta_{a_}_R"][l], SH[f"delta_{b_}_R"][l]), 3) for l in range(L)])
vec_cos = {f"{a_}~{b_}": [round(cos(VECS[a_][l], VECS[b_][l]), 3) if np.linalg.norm(VECS[a_][l]) * np.linalg.norm(VECS[b_][l]) else None
                          for l in range(L)]
           for i, a_ in enumerate(VECS) for b_ in list(VECS)[i + 1:]}
json.dump(dict(shift=shift_info, geometry=geo, cross=cross, vec_cos=vec_cos),
          open(os.path.join(RES, "geometry.json"), "w"), indent=1)
np.savez(os.path.join(RES, "shifts.npz"), **{k: v for k, v in SH.items() if not k.startswith("pcs_")})

# ---------------------------------------------------------------- 5. steering vectors
ST = {}
for k in ["leak_R", "leak_RA", "leakcc_R", "hedge_R", "shuf_R"]:
    ST[k] = SVZ[k]; ST["sd__" + k] = SVZ["sd__" + k]
for k, v in {**TV, **VOPT}.items():
    ST[k] = v
    ST["sd__" + k] = SVZ["sd__leak_R"]
uL = unit(SVZ["leak_R"])[0]; uH = unit(SVZ["hedge_R"])[0]
for M in MODELS:
    for pos in ["RA", "PM"]:
        mu = SH[f"mu_{M}_{pos}"]
        ST[f"off_{M}_{pos}"] = mu  # cumulative mean shift at each layer
        inc = mu.copy(); inc[1:] -= mu[:-1]
        ST[f"inc_{M}_{pos}"] = inc  # what each layer adds to the offset
    mu = SH[f"mu_{M}_RA"]
    for nm, u in [("leak", uL), ("hedge", uH)]:
        par = (mu * u).sum(-1, keepdims=True) * u
        ST[f"offpar{nm}_{M}_RA"] = par
        ST[f"offorth{nm}_{M}_RA"] = mu - par
np.savez(os.path.join(RES, "steer_vecs.tmp.npz"), **ST)
os.replace(os.path.join(RES, "steer_vecs.tmp.npz"), os.path.join(RES, "steer_vecs.npz"))
log("wrote steer_vecs", len(ST))

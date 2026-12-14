"""Summaries of naming point runs (results/naming_*.jsonl). Method clustered bootstrap (2,000 draws).

  coverage effect   d_cov = lp(cover) - mean lp(19 other courses)    same prefix, same program
  course effect     d_add = mean lp(other) - lp(Intro only)
  arm effect        lp_arm - lp_base per cell type, and d_cov(arm) - d_cov(base)
  representation link (base): per program, double centred projection of the cover cell on cov_P3 / cov_P2 at
                    selected layers vs d_cov (Spearman). If the readable coverage signal were used, programs with a
                    stronger signal should show a larger coverage effect on naming.
  mech: attention mass on the course line from the naming position, DLA of attention and MLP blocks (cover - other)
  patch: mean lp change when the suffix residual at layer l is taken from the other condition
Writes results/naming_summary.json and prints a short report.
"""
import json, os, collections
import numpy as np
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
rng = np.random.default_rng(0)
B = 2000


def load(f):
    p = os.path.join(RES, f)
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


def boot_mean(vals, groups):
    vals, groups = np.asarray(vals, float), np.asarray(groups)
    ug = np.unique(groups)
    idx = {g: np.where(groups == g)[0] for g in ug}
    draws = []
    for _ in range(B):
        s = rng.choice(ug, len(ug))
        draws.append(np.concatenate([vals[idx[g]] for g in s]).mean())
    return [float(vals.mean()), float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))]


out = {}
arms = {}
for arm in ["base", "self", "teacher", "q38"]:
    rs = load(f"naming_{arm}.jsonl")
    if rs:
        arms[arm] = {r["prog"]: r for r in rs}
common = set.intersection(*[set(v) for v in arms.values()]) if arms else set()
print("naming programs per arm", {a: len(v) for a, v in arms.items()}, "common", len(common))
per = {}
for arm, rs in arms.items():
    rows = []
    for p in sorted(common):
        c = rs[p]["cells"]
        cov = [v["lp_first"] for v in c.values() if v["covered"] is True][0]
        oth = np.array([v["lp_first"] for v in c.values() if v["covered"] is False])
        base = c["base"]["lp_first"]
        rows.append(dict(prog=p, term=p.split("|")[0], cov=cov, oth=oth.mean(), base=base,
                         p_cov=np.exp(cov), p_oth=np.exp(oth).mean(), p_base=np.exp(base),
                         rank=float((oth < cov).mean() + 0.5 * (oth == cov).mean())))
    per[arm] = rows
    g = [r["term"] for r in rows]
    out[arm] = dict(
        n=len(rows),
        lp_base=boot_mean([r["base"] for r in rows], g), lp_other=boot_mean([r["oth"] for r in rows], g),
        lp_cover=boot_mean([r["cov"] for r in rows], g),
        p_base=boot_mean([r["p_base"] for r in rows], g), p_other=boot_mean([r["p_oth"] for r in rows], g),
        p_cover=boot_mean([r["p_cov"] for r in rows], g),
        d_cov=boot_mean([r["cov"] - r["oth"] for r in rows], g),
        d_add=boot_mean([r["oth"] - r["base"] for r in rows], g),
        cover_rank_auc=boot_mean([r["rank"] for r in rows], g),
        dp_cov=boot_mean([r["p_cov"] - r["p_oth"] for r in rows], g))
    print(f"{arm:8s} p(name) base {out[arm]['p_base'][0]:.3f} other {out[arm]['p_other'][0]:.3f} cover "
          f"{out[arm]['p_cover'][0]:.3f} | d_cov lp {out[arm]['d_cov']} | cover rank among 20 {out[arm]['cover_rank_auc']}")
for arm in per:
    if arm == "base":
        continue
    g = [r["term"] for r in per["base"]]
    out[f"{arm}_minus_base"] = dict(
        lp_other=boot_mean([a["oth"] - b["oth"] for a, b in zip(per[arm], per["base"])], g),
        d_cov=boot_mean([(a["cov"] - a["oth"]) - (b["cov"] - b["oth"]) for a, b in zip(per[arm], per["base"])], g))
    print(f"{arm} - base: lp_other {out[f'{arm}_minus_base']['lp_other']}  d_cov {out[f'{arm}_minus_base']['d_cov']}")

# ---- representation link (base)
try:
    VZ = np.load(os.path.join(RES, "vectors.npz"))
    grid = [json.loads(l) for l in open(os.path.join(HERE, "data", "grid.jsonl"))]
    rowid = {g["key"]: i for i, g in enumerate(grid)}
    link = {}
    for arm_, pos in [("base", "P2"), ("base", "P3"), ("teacher", "P2"), ("teacher", "P3")]:
        if arm_ not in per:
            continue
        H = np.load(os.path.join(HERE, "acts", arm_, "grid", f"{pos}.npy"), mmap_mode="r")
        progs = [r for r in per[arm_]]
        courses = sorted({g["course"] for g in grid if g["course"] != "base"})
        tab = np.array([[rowid[f"{r['prog']}|{c}"] for c in courses] for r in progs])
        covi = np.array([courses.index(next(g["cover_course"] for g in grid if g["key"].startswith(r["prog"] + "|")))
                         for r in progs])
        dcov = np.array([r["cov"] - r["oth"] for r in progs])
        for l in [12, 16, 20, 24, 28]:
            X = np.array(H[:, l - 1, :], dtype=np.float32)[tab]  # [P,20,D]
            r_ = X - X.mean(1, keepdims=True) - X.mean(0, keepdims=True) + X.mean((0, 1), keepdims=True)
            s = r_[np.arange(len(progs)), covi] @ VZ[f"cov_{pos}"][l - 1]
            rho, pv = spearmanr(s, dcov)
            link[f"{arm_}_{pos}_L{l}"] = [float(rho), float(pv)]
        del H
    out["representation_link_spearman"] = link
    print("representation link (spearman rho, p) coverage signal vs naming coverage effect", link)
except Exception as e:
    print("link skipped", repr(e))

# ---- mech
for arm in ["base", "teacher"]:
    rs = load(f"naming_mech_{arm}.jsonl")
    if not rs:
        continue
    spans = ["instr", "persona_head", "cs1_line", "course_line", "rest_persona", "code", "prefix"]
    att = {s: [] for s in spans}
    dla_a, dla_m, cov_minus_oth_a, cov_minus_oth_m = [], [], [], []
    for r in rs:
        cells = r["cells"]
        for s in spans:
            att[s].append(np.mean([np.array(c["attn"][s]) for k, c in cells.items() if k != "base"], 0))
        cov = [c for c in cells.values() if c["covered"] is True][0]
        oth = [c for c in cells.values() if c["covered"] is False]
        dla_a.append(np.mean([c["dla_attn"] for c in oth], 0))
        dla_m.append(np.mean([c["dla_mlp"] for c in oth], 0))
        cov_minus_oth_a.append(np.array(cov["dla_attn"]) - np.mean([c["dla_attn"] for c in oth], 0))
        cov_minus_oth_m.append(np.array(cov["dla_mlp"]) - np.mean([c["dla_mlp"] for c in oth], 0))
    out[f"mech_{arm}"] = dict(
        n=len(rs), attn_mass={s: np.mean(att[s], 0).tolist() for s in spans},
        dla_attn=np.mean(dla_a, 0).tolist(), dla_mlp=np.mean(dla_m, 0).tolist(),
        dla_attn_cov_minus_oth=np.mean(cov_minus_oth_a, 0).tolist(),
        dla_mlp_cov_minus_oth=np.mean(cov_minus_oth_m, 0).tolist())
    m = out[f"mech_{arm}"]
    print(f"mech {arm} n={len(rs)} attention mass on course line by layer (x1000):",
          np.round(1000 * np.array(m["attn_mass"]["course_line"]), 1)[::3].tolist())
    print(f"   code {np.round(np.array(m['attn_mass']['code'])[::3], 2).tolist()}  prefix "
          f"{np.round(np.array(m['attn_mass']['prefix'])[::3], 2).tolist()}")
    top = np.argsort(-(np.array(m["dla_attn"]) + np.array(m["dla_mlp"])))[:6] + 1
    print(f"   layers with largest DLA toward the name {top.tolist()}")

# ---- patch
for pf, pk in [("naming_patch.jsonl", "patch"), ("naming_patch_teacher.jsonl", "patch_teacher")]:
  rs = load(pf)
  if rs:
    g = [r["prog"].split("|")[0] for r in rs]
    gap = [r["lp_cov"][0] - r["lp_oth"][0] for r in rs]
    out[pk] = dict(n=len(rs), gap_cov_minus_oth=boot_mean(gap, g), layers={})
    for direction in ["cov_into_oth", "oth_into_cov"]:
        for li in range(len(rs[0]["layers"][direction])):
            l = rs[0]["layers"][direction][li][0]
            if direction == "cov_into_oth":
                v = [r["layers"][direction][li][1] - r["lp_oth"][0] for r in rs]
            else:
                v = [r["lp_cov"][0] - r["layers"][direction][li][1] for r in rs]
            out[pk]["layers"].setdefault(direction, []).append([l, boot_mean(v, g)])
    print("patch gap", out[pk]["gap_cov_minus_oth"])
    for d, vals in out[pk]["layers"].items():
        print("  ", d, [(l, round(v[0], 3)) for l, v in vals][::2])
json.dump(out, open(os.path.join(RES, "naming_summary.json"), "w"), indent=1)

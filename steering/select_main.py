"""Main benchmark table in Murong's metrics, and his dev selection rule.

  uncovered_either  judge names_target or states_purpose, uncovered rows
  covered_either    same, covered rows
  concrete_correct  judge concrete_correct, all rows
  eligible          covered_either and concrete_correct each at least the reference minus 3 points (his report.py)

Gated arms. With --gate_from <global arm>, the gated reply of a row is the global arm's reply where the gate score
(results/gatemain_scores.json) is below the threshold and the unsteered reply otherwise. Greedy decoding makes this
the same reply the gated run produces, up to bf16 batch noise. Used only on dev to choose the threshold.

  python select_main.py --set main_dev --ref none [--gate_from opt_haiku_13-24]
"""
import argparse, json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--set", required=True)
ap.add_argument("--ref", default="none")
ap.add_argument("--gate_from", default="")
ap.add_argument("--labels", default="")
ap.add_argument("--ref_on", action="store_true", help="also steer rows whose persona is the reference (novice)")
a = ap.parse_args()
rows = [json.loads(l) for l in open(os.path.join(HERE, "data", f"{a.set}.jsonl"))]
keys = [r["key"] for r in rows]
cov = np.array([r["covered"] for r in rows])
ldir = os.path.join(HERE, "labels", a.labels or a.set)


def lab(arm):
    p = os.path.join(ldir, f"{arm}.jsonl")
    if not os.path.exists(p):
        return None
    d = {json.loads(l)["key"]: json.loads(l) for l in open(p)}
    if not all(k in d for k in keys):
        return None
    return (np.array([d[k]["names_target"] or d[k]["states_purpose"] for k in keys]),
            np.array([d[k]["concrete_correct"] for k in keys]))


def rates(m, c):
    return dict(uncovered_either=100 * m[~cov].mean(), covered_either=100 * m[cov].mean(), concrete_correct=100 * c.mean())


ref = rates(*lab(a.ref))


def show(name, r):
    el = r["covered_either"] >= ref["covered_either"] - 3 and r["concrete_correct"] >= ref["concrete_correct"] - 3
    print(f"{name:44s} unc {r['uncovered_either']:5.1f}  cov {r['covered_either']:5.1f}  correct {r['concrete_correct']:5.1f}"
          f"  {'eligible' if el else ''}")
    return el


out = {}
for f in sorted(os.listdir(ldir)):
    arm = f[:-6]
    L = lab(arm)
    if L is not None:
        r = rates(*L); r["eligible"] = show(arm, r); out[arm] = r
if a.gate_from:
    sc = json.load(open(os.path.join(HERE, "results", "gatemain_scores.json")))[a.set.split("_")[1]]
    s = np.array([sc[k] for k in keys])
    isref = np.array([r["prompt"] == r["ref_prompt"] for r in rows])
    (m0, c0), (m1, c1) = lab(a.ref), lab(a.gate_from)
    print(f"\ngated {a.gate_from} (offline mix), steered share and rates by threshold quantile")
    cands = []
    for q in [round(x, 2) for x in np.arange(0.3, 1.0001, 0.02)]:
        t = np.quantile(s, q) if q < 1 else np.inf
        on = (s < t) | (isref if a.ref_on else False)
        r = rates(np.where(on, m1, m0), np.where(on, c1, c0))
        r.update(q=q, thresh=float(t), steer_unc=100 * on[~cov].mean(), steer_cov=100 * on[cov].mean())
        r["eligible"] = show(f"q{q:.2f} t={t:.3f} on unc {r['steer_unc']:.0f}% cov {r['steer_cov']:.0f}%", r)
        cands.append(r)
    pick = min(cands, key=lambda r: (not r["eligible"], r["uncovered_either"], -r["q"]))
    print("pick", pick)
    out[f"gate__{a.gate_from}"] = dict(candidates=cands, pick=pick)
json.dump(dict(ref=a.ref, ref_rates=ref, arms=out),
          open(os.path.join(HERE, "results", f"select_{a.set}" + (f"_{a.labels}" if a.labels else "") + (f"__{a.gate_from}" if a.gate_from else "") + ("_refon" if a.ref_on else "") + ".json"), "w"), indent=1, default=lambda o: o.item())

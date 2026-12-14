"""Coverage effect net of profile and program on main_test (single-reply labels, non-novice rows). Linear
probability model leak ~ covered + program fixed effects + profile fixed effects. The covered coefficient is the
part of the naming difference that follows coverage itself, not which profile asks or which code is shown. Profile
effects show what each arm does with the profile alone. Bootstrap by method (1,000 draws). Gated SFT arms are the
offline mix at the gm2 threshold. Output results/fe_main.json."""
import json, os, collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
rows = [json.loads(l) for l in open(os.path.join(HERE, "data", "main_test.jsonl"))]
keys = [r["key"] for r in rows]
prof = np.array([r["profile"] for r in rows]); cov = np.array([r["covered"] for r in rows], float)
meth = np.array([r["term_id"] for r in rows]); prog = np.array([f'{r["term_id"]}|{r["version"]}' for r in rows])
isref = np.array([r["prompt"] == r["ref_prompt"] for r in rows])
s = np.array([json.load(open(os.path.join(HERE, "results", "gatemain_scores.json")))["test"][k] for k in keys])
on = (s < -2.6183723831176753) | isref


def lab(a):
    d = {json.loads(l)["key"]: json.loads(l) for l in open(os.path.join(HERE, "labels", "main_test_single", f"{a}.jsonl"))}
    return np.array([d[k]["names_target"] or d[k]["states_purpose"] for k in keys], float)


M = {a: lab(a) for a in ["none", "murong_terra_full", "sft_haiku_full", "opt_haiku_13-24", "gm2_opt_haiku_13-24",
                         "go_opt_haiku_13-24"]}
M["gated_sft_haiku"] = np.where(on, M["sft_haiku_full"], M["none"])
M["gated_terra"] = np.where(on, M["murong_terra_full"], M["none"])
nn = prof != "novice"
P = sorted(set(prof[nn])); base_prof = "biology"


def fit(idx, y):
    pg = {p: i for i, p in enumerate(sorted(set(prog[idx])))}
    X = np.zeros((len(idx), 1 + len(pg) + len(P) - 1))
    X[:, 0] = cov[idx]
    for r, i in enumerate(idx):
        X[r, 1 + pg[prog[i]]] = 1
        if prof[i] != base_prof:
            X[r, 1 + len(pg) + [p for p in P if p != base_prof].index(prof[i])] = 1
    b = np.linalg.lstsq(X, y[idx], rcond=None)[0]
    return 100 * b[0], dict(zip([p for p in P if p != base_prof], 100 * b[1 + len(pg):]))


idx0 = np.where(nn)[0]
ms = sorted(set(meth)); bym = collections.defaultdict(list)
for i in idx0:
    bym[meth[i]].append(i)
rng = np.random.default_rng(0)
draws = [np.array(sum((bym[u] for u in rng.choice(ms, len(ms))), [])) for _ in range(1000)]
out = {}
for a, y in M.items():
    c, pe = fit(idx0, y)
    bs = np.array([fit(d, y)[0] for d in draws])
    out[a] = dict(covered=c, covered_ci=list(np.percentile(bs, [2.5, 97.5])), profile_effects=pe,
                  profile_effect_sd=float(np.std(list(pe.values()) + [0.0])))
    print(f"{a:22s} covered {c:5.1f} [{out[a]['covered_ci'][0]:.1f}, {out[a]['covered_ci'][1]:.1f}]  "
          f"sd of profile effects {out[a]['profile_effect_sd']:.1f}  " + " ".join(f"{k[:6]} {v:+.0f}" for k, v in pe.items()))
json.dump(out, open(os.path.join(HERE, "results", "fe_main.json"), "w"), indent=1)

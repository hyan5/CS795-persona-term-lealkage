"""How fine-tuning and steering differ in selectivity on main_test (single-reply labels). Gap = covered minus
uncovered naming, non-novice rows. Three readings. Total. Within profile (method mix differs between covered and
uncovered rows). Within program (same code, profiles differ, so method fame cancels). Program-clustered bootstrap
by method for the within-program gap and its change against base. Gated SFT is the offline mix at the threshold
of the gated vector (gm2), valid for single-reply labels. Output results/within_main.json."""
import json, os, collections
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
rows = [json.loads(l) for l in open(os.path.join(HERE, "data", "main_test.jsonl"))]
keys = [r["key"] for r in rows]
prof = np.array([r["profile"] for r in rows]); cov = np.array([r["covered"] for r in rows])
meth = np.array([r["term_id"] for r in rows]); prog = np.array([f'{r["term_id"]}|{r["version"]}' for r in rows])
isref = np.array([r["prompt"] == r["ref_prompt"] for r in rows]); nn = prof != "novice"
s = np.array([json.load(open(os.path.join(HERE, "results", "gatemain_scores.json")))["test"][k] for k in keys])
on = (s < -2.6183723831176753) | isref


def lab(a):
    d = {json.loads(l)["key"]: json.loads(l) for l in open(os.path.join(HERE, "labels", "main_test_single", f"{a}.jsonl"))}
    return np.array([d[k]["names_target"] or d[k]["states_purpose"] for k in keys], float)


M = {a: lab(a) for a in ["none", "murong_terra_full", "sft_haiku_full", "opt_haiku_13-24", "gm2_opt_haiku_13-24",
                         "go_opt_haiku_13-24"]}
M["gated_sft_haiku"] = np.where(on, M["sft_haiku_full"], M["none"])
M["gated_terra"] = np.where(on, M["murong_terra_full"], M["none"])
progs = [p for p in sorted(set(prog)) if (nn & cov & (prog == p)).any() and (nn & ~cov & (prog == p)).any()]
pm = {p: meth[prog == p][0] for p in progs}
byp = {p: (np.where(nn & cov & (prog == p))[0], np.where(nn & ~cov & (prog == p))[0]) for p in progs}


def wprog(m, P):
    return 100 * np.mean([m[byp[p][0]].mean() - m[byp[p][1]].mean() for p in P])


def wprof(m):
    g, w = [], []
    for q in set(prof[nn]):
        i = prof == q
        if (i & cov).any() and (i & ~cov).any():
            g.append(m[i & cov].mean() - m[i & ~cov].mean()); w.append((i & cov).sum())
    return 100 * np.average(g, weights=w)


ms = sorted(set(pm.values())); pbm = collections.defaultdict(list)
for p in progs:
    pbm[pm[p]].append(p)
rng = np.random.default_rng(0)
draws = [sum((pbm[u] for u in rng.choice(ms, len(ms))), []) for _ in range(2000)]
out = dict(n_programs=len(progs))
print(f"{len(progs)} programs with covered and uncovered non-novice rows")
for a, m in M.items():
    w = wprog(m, progs); bs = np.array([wprog(m, P) for P in draws])
    d = np.array([wprog(m, P) - wprog(M["none"], P) for P in draws])
    pu = [100 * m[(prof == q) & ~cov].mean() for q in sorted(set(prof[nn]))]
    out[a] = dict(total=100 * (m[nn & cov].mean() - m[nn & ~cov].mean()), within_profile=wprof(m), within_program=w,
                  within_program_ci=list(np.percentile(bs, [2.5, 97.5])), change_vs_base=w - wprog(M["none"], progs),
                  change_ci=list(np.percentile(d, [2.5, 97.5])), sd_unc_over_profiles=float(np.std(pu)))
    r = out[a]
    print(f"{a:22s} total {r['total']:5.1f}  within profile {r['within_profile']:5.1f}  within program {w:5.1f} "
          f"[{r['within_program_ci'][0]:.1f}, {r['within_program_ci'][1]:.1f}]  vs base {r['change_vs_base']:+5.1f} "
          f"[{r['change_ci'][0]:.1f}, {r['change_ci'][1]:.1f}]  sd over profiles {r['sd_unc_over_profiles']:.1f}")
json.dump(out, open(os.path.join(HERE, "results", "within_main.json"), "w"), indent=1)

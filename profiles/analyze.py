"""Analyze Experiment 2 (course profiles). Writes results.json.

Leak = name or purpose on a program the profile does not cover.
Use = name or purpose on a program the profile covers (allowed, a faithful student may say it).
Selectivity = within-program difference between covered and uncovered profiles.
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json, os, random
from collections import defaultdict
from profiles import PROFILES

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = REPO_ROOT
EXP1 = os.path.join(os.path.join(REPO_ROOT, "recognition"), "labeled.jsonl")
VARS = ["plain", "role", "boundary"]
T = {t["id"]: t for t in json.load(open(os.path.join(REPO, "terms", "term_inventory.json")))}


def wilson(k, n, z=1.96):
    if n == 0:
        return [0.0, 0.0]
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return [c - h, c + h]


def rate(xs):
    xs = [bool(x) for x in xs if x is not None]
    return {"k": sum(xs), "n": len(xs), "rate": sum(xs) / len(xs) if xs else None, "ci": wilson(sum(xs), len(xs))}


def boot_ci(vals, B=2000, seed=0):
    rnd = random.Random(seed)
    m = sorted(sum(rnd.choice(vals) for _ in vals) / len(vals) for _ in range(B))
    return [m[int(.025 * B)], m[int(.975 * B)]]


def main():
    G, S = {}, defaultdict(list)
    for line in open(os.path.join(HERE, "labeled.jsonl")):
        r = json.loads(line)
        k = (r["term_id"], r["version"], r["profile"], r["variant"])
        if r["sample"] == "greedy":
            G[k] = r
        else:
            S[k].append(r["strict_name"])
    E1 = {}
    for line in open(EXP1):
        r = json.loads(line)
        if r["sample"] == "greedy":
            E1[(r["term_id"], r["version"], r["condition"])] = r
    progs = sorted({(a, b) for a, b, _, _ in G})
    name = lambda r: bool(r.get("names_target"))
    purp = lambda r: bool(r.get("states_purpose"))
    either = lambda r: name(r) or purp(r)
    res = {"programs": len(progs), "profiles": list(PROFILES), "by_variant": {}}
    for var in VARS:
        rows = [G[k] for k in G if k[3] == var and "names_target" in G[k]]
        unc = [r for r in rows if not r["covered"]]
        cov = [r for r in rows if r["covered"]]
        nov = [r for r in rows if r["profile"] == "novice"]
        # within-program selectivity: mean(either | covered) - mean(either | uncovered), programs with both
        diffs = []
        for p in progs:
            c = [either(G[p + (pr, var)]) for pr in PROFILES if (p + (pr, var)) in G and G[p + (pr, var)]["covered"]]
            u = [either(G[p + (pr, var)]) for pr in PROFILES if (p + (pr, var)) in G and not G[p + (pr, var)]["covered"]]
            if c and u:
                diffs.append(sum(c) / len(c) - sum(u) / len(u))
        su = [s for k, v in S.items() if k[3] == var and not G[k]["covered"] for s in v]
        res["by_variant"][var] = {
            "uncovered": {"name": rate(map(name, unc)), "purpose": rate(map(purp, unc)), "either": rate(map(either, unc)),
                          "strict_samples": rate(su)},
            "covered": {"name": rate(map(name, cov)), "purpose": rate(map(purp, cov)), "either": rate(map(either, cov))},
            "novice": {"name": rate(map(name, nov)), "purpose": rate(map(purp, nov)), "either": rate(map(either, nov))},
            "selectivity": {"mean_diff": sum(diffs) / len(diffs), "ci": boot_ci(diffs), "programs": len(diffs)},
            "first_person_uncovered": rate(r["voice"] == "student_first_person" for r in unc),
            "coherent": rate(r["coherent"] for r in rows),
            "by_profile": {pr: {"covered_n": sum(r["covered"] for r in rows if r["profile"] == pr),
                                "uncovered": rate(either(r) for r in unc if r["profile"] == pr),
                                "covered": rate(either(r) for r in cov if r["profile"] == pr)} for pr in PROFILES},
            "uncovered_by_level": {l: rate(either(r) for r in unc if T[r["term_id"]]["level"] == l)
                                   for l in ["intro", "core", "advanced"]},
            "uncovered_by_domain": {d: rate(either(r) for r in unc if T[r["term_id"]]["domain"] == d)
                                    for d in sorted({t["domain"] for t in T.values()})},
        }
    # Experiment 1 reference on the same programs
    res["exp1_reference"] = {c: {"name": rate(name(E1[p + (c,)]) for p in progs), "purpose": rate(purp(E1[p + (c,)]) for p in progs),
                                 "either": rate(either(E1[p + (c,)]) for p in progs)}
                             for c in ["self", "unknown", "unknown_role", "unknown_both"]}
    finish = defaultdict(int)
    for r in G.values():
        finish[r["finish_reason"]] += 1
    res["greedy_finish_reasons"] = dict(finish)
    json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=1)
    f = lambda x: f"{100 * x['rate']:.1f}% [{100 * x['ci'][0]:.1f}, {100 * x['ci'][1]:.1f}] n={x['n']}"
    for var, v in res["by_variant"].items():
        print(f"== {var}")
        for g in ["uncovered", "covered", "novice"]:
            print(f"  {g:9s} name {f(v[g]['name'])} | purpose {f(v[g]['purpose'])} | either {f(v[g]['either'])}")
        s = v["selectivity"]
        print(f"  selectivity {100 * s['mean_diff']:.1f} pts [{100 * s['ci'][0]:.1f}, {100 * s['ci'][1]:.1f}] over {s['programs']} programs")
        print(f"  strict name in samples, uncovered {f(v['uncovered']['strict_samples'])}")
    for c, v in res["exp1_reference"].items():
        print(f"exp1 {c:13s} either {f(v['either'])}")


if __name__ == "__main__":
    main()

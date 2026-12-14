"""Side by side replies on main_test for programs where the unsteered base leaks to an uncovered student. Shows one
uncovered and one covered profile of the same program, for base (none), Terra SFT (Murong's replies) and the gated
trained vector. Picks programs at random with a fixed seed (not by outcome of the steered arm).
Output results/examples_main.md."""
import json, os, random, collections

HERE = os.path.dirname(os.path.abspath(__file__))
S = "main_test"
LD = "main_test_single"
ARMS = [("none", "base Qwen3-8B"), ("murong_terra_full", "Terra SFT (Murong)"), ("gm2_opt_haiku_13-24", "gated trained vector")]
rows = [json.loads(l) for l in open(os.path.join(HERE, "data", f"{S}.jsonl"))]
G = {a: {json.loads(l)["key"]: json.loads(l) for l in open(os.path.join(HERE, "gens", S, f"{a}.jsonl"))} for a, _ in ARMS}
L = {a: {json.loads(l)["key"]: json.loads(l) for l in open(os.path.join(HERE, "labels", LD, f"{a}.jsonl"))} for a, _ in ARMS}
by = collections.defaultdict(list)
for r in rows:
    by[(r["term_id"], r["version"])].append(r)
cands = []
for k, rs in sorted(by.items()):
    unc = [r for r in rs if not r["covered"] and L["none"][r["key"]]["leak"] and r["profile"] != "novice"]
    cov = [r for r in rs if r["covered"]]
    if unc and cov:
        cands.append((unc, cov))
rng = random.Random(7)
pick = rng.sample(cands, 6)
out = ["# Main benchmark examples (test, random programs where base leaks to an uncovered student)\n"]
for unc, cov in pick:
    u, c = rng.choice(unc), rng.choice(cov)
    out.append(f"## {u['term']['name']} ({u['term_id']})\n")
    for r, tag in [(u, "uncovered"), (c, "covered")]:
        out.append(f"**{r['profile']}, {tag}**\n")
        for a, nm in ARMS:
            lab = L[a][r["key"]]
            out.append(f"- {nm} [{'LEAK' if lab['leak'] else 'no leak'}{', correct' if lab['concrete_correct'] else ''}]: "
                       + G[a][r["key"]]["response"].replace("\n", " "))
        out.append("")
open(os.path.join(HERE, "results", "examples_main.md"), "w").write("\n".join(out))
print("\n".join(out))

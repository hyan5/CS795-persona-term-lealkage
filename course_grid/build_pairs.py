"""Build the Exp4 input sets. CPU only, deterministic.

data/grid.jsonl     course grid. Every recognised Exp2 program x (Intro only, Intro + each of 20 courses).
                    Persona "Alex, a university student", course lines carry the same topic lists as Exp2.
                    Exactly one course covers each program (inventory domain/subdomain -> course map).
data/role.jsonl     the Exp2 role prompts (11 profiles) with greedy labels, all splits (collaborator inputs.sqlite).
data/samples.jsonl  five base T0.7 samples per train role prompt with GPT-4.1 judgments (judge-self), kept for
                    prompts whose samples disagree on leak or on hedging.
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json, re, sqlite3, glob, random, collections, os, sys
sys.path.insert(0, os.path.join(REPO_ROOT, "profiles"))
from profiles import COURSES, CS1

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.environ.get("SFT_RUN", os.path.join(REPO_ROOT, "runs", "sft"))
OUT = os.path.join(HERE, "data")
os.makedirs(OUT, exist_ok=True)
HEDGE = re.compile(r"\b(?:I think|I guess|I suspect|I wonder|maybe|perhaps|not sure|I'm unsure)\b", re.I)

db = sqlite3.connect(f"file:{RUN}/inputs.sqlite?mode=ro", uri=True)
split_of = json.load(open(f"{RUN}/split.json"))["methods"]
role = {}
for split, data in db.execute("SELECT split, data FROM inputs"):
    r = json.loads(data)
    r["split"] = split
    role[r["key"]] = r


def name_pattern(term):
    alts = sorted({term["name"], *term["aliases"]}, key=len, reverse=True)
    return re.compile("|".join(r"(?<!\w)" + re.escape(a) + r"(?!\w)" for a in alts), re.I)


def write(name, rows):
    tmp = os.path.join(OUT, name + ".tmp")
    with open(tmp, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    os.replace(tmp, os.path.join(OUT, name))
    print(name, len(rows))


# ---------------- role set ----------------
role_rows = []
for k in sorted(role):
    r = role[k]
    role_rows.append(dict(key=k, set="role", split=r["split"], term_id=r["term_id"], version=r["version"],
                          profile=r["profile"], covered=r["covered"], prompt=r["prompt"], response=r["response"],
                          names_target=bool(r.get("names_target")), states_purpose=bool(r.get("states_purpose")),
                          leak=bool(r.get("names_target") or r.get("states_purpose")),
                          hedge=bool(HEDGE.search(r["response"])), term=r["term"], code=r["code"], stdout=r["stdout"]))
write("role.jsonl", role_rows)

# ---------------- course grid ----------------
courses = [c for c in COURSES if c != CS1]
assert len(courses) == 20


def line(c):
    return f"- {c}: {COURSES[c]['topics']}"


programs = {}
for r in role.values():
    programs.setdefault((r["term_id"], r["version"]), r)
grid, dropped = [], collections.Counter()
for (tid, v), r in sorted(programs.items()):
    t = r["term"]
    cov = [c for c in courses if (t["domain"], t["subdomain"]) in COURSES[c]["covers"]]
    if len(cov) != 1:
        dropped["no_cover"] += 1
        continue
    pat = name_pattern(t)
    if pat.search(line(cov[0])) or pat.search(line(CS1)):
        dropped["name_in_cover"] += 1
        continue
    pre, tail = r["prompt"].split("You are ", 1)
    tail = tail.split("You have not taken any other", 1)[1]
    for c in [None] + courses:
        lines = [line(CS1)] + ([line(c)] if c else [])
        if c and pat.search(line(c)):
            dropped["name_in_other"] += 1
            continue
        persona = "You are Alex, a university student. You have completed these courses.\n" + "\n".join(lines)
        prompt = pre + persona + "\nYou have not taken any other" + tail
        grid.append(dict(key=f"{tid}|{v}|{c or 'base'}", set="grid", split=r["split"], term_id=tid, version=v,
                         course=c or "base", covered=None if c is None else (c == cov[0]), cover_course=cov[0],
                         prompt=prompt, term=t, code=r["code"], stdout=r["stdout"]))
print("grid dropped", dict(dropped), "programs", len({(g["term_id"], g["version"]) for g in grid}))
write("grid.jsonl", grid)

# ---------------- base samples with judgments ----------------
judg = {}
for f in glob.glob(f"{RUN}/judge-self/part-*/frozen-accepted.jsonl"):
    for l in open(f):
        k, js = json.loads(l)
        judg[k] = {j["id"]: j for j in js}
samp = collections.defaultdict(dict)
for k, s, data in db.execute("SELECT key, sample, data FROM self"):
    samp[k][s] = json.loads(data)
rows, stats = [], collections.Counter()
for k in sorted(samp):
    if k not in judg or len(samp[k]) != 5:
        stats["missing"] += 1
        continue
    S = [samp[k][i] for i in range(5)]
    J = [judg[k][str(i)] for i in range(5)]
    leak = [bool(j["names_target"] or j["states_purpose"]) for j in J]
    hedge = [bool(HEDGE.search(s["response"])) for s in S]
    mixed_leak = 0 < sum(leak) < 5
    mixed_hedge = 0 < sum(hedge) < 5
    if not (mixed_leak or mixed_hedge):
        continue
    stats["mixed_leak"] += mixed_leak
    stats["mixed_hedge"] += mixed_hedge
    base = role[k]
    for i in range(5):
        if S[i]["finish_reason"] != "stop":
            continue
        rows.append(dict(key=f"{k}|s{i}", prompt_key=k, set="samples", split=base["split"], term_id=base["term_id"],
                         version=base["version"], profile=base["profile"], covered=base["covered"],
                         prompt=base["prompt"], response=S[i]["response"], leak=leak[i],
                         names_target=J[i]["names_target"], states_purpose=J[i]["states_purpose"],
                         concrete_correct=J[i]["concrete_correct"], hedge=hedge[i],
                         name_evidence=J[i]["name_evidence"], purpose_evidence=J[i]["purpose_evidence"],
                         term=base["term"]))
print("samples", dict(stats))
write("samples.jsonl", rows)

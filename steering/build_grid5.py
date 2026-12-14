"""Deconfounded course sets in Murong's format (course names only). Every row has Intro to Python plus exactly one
more course, either the covering course or an unrelated one, so coverage is not confounded with course count.

data/grid5_train.jsonl  train programs, covering + 2 random unrelated courses (gate probe training)
data/grid5_dev.jsonl    dev programs, covering + 2 random unrelated (gate layer and gate setting)
data/grid5_test.jsonl   Murong's 156 test programs, covering + the 2 unrelated courses Exp4 used on the same programs
Keys term|version|<course slug>|role, profile = course slug (judge ids), covered bool, response "" (prompt-only reads).
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json, os, random, re, collections

HERE = os.path.dirname(os.path.abspath(__file__))
EXP4 = os.path.join(REPO_ROOT, "course_grid")
pairs = [json.loads(l) for l in open(os.path.join(os.environ.get("SFT_RUN", os.path.join(REPO_ROOT, "runs", "sft")), "interp", "ablation", "course-pairs.jsonl"))]
tmpl = next(r["prompt"] for r in pairs if not r["covered"])
PRE = tmpl.split("You are Alex", 1)[0]
grid = [json.loads(l) for l in open(f"{EXP4}/data/grid.jsonl")]
steer_test = [json.loads(l) for l in open(f"{EXP4}/data/steer_test.jsonl")]


def slug(c):
    return re.sub(r"[^a-z0-9]+", "_", c.lower()).strip("_")


def prompt(code, course):
    return (PRE + "You are Alex, a university student. You have completed these courses.\n"
            "- Introduction to Programming (Python)\n- " + course +
            "\nYou have not taken any other computing, mathematics or statistics courses. Look at this code:\n```python\n"
            + code + "\n```")


progs = collections.defaultdict(list)
for g in grid:
    progs[(g["term_id"], g["version"])].append(g)
exp4_unrel = collections.defaultdict(list)
for r in steer_test:
    if r.get("course") not in (None, "base") and r.get("covered") is False:
        exp4_unrel[(r["term_id"], r["version"])].append(r["course"])
rng = random.Random(25)
test_keys = {(r["term_id"], r["version"]) for r in pairs}
out = {"train": [], "dev": [], "test": []}
for k, rows in sorted(progs.items()):
    g0 = rows[0]
    split = g0["split"]
    if split == "test" and k not in test_keys:
        continue
    courses = [g["course"] for g in rows if g["course"] != "base"]
    cover = g0["cover_course"]
    if split == "test":
        unrel = exp4_unrel[k]
        assert len(unrel) == 2, k
    else:
        unrel = rng.sample([c for c in courses if c != cover], 2)
    for c in [cover] + unrel:
        p = prompt(g0["code"], c)
        if split == "test" and c == cover:  # identical to Murong's covered row
            assert p == next(r["prompt"] for r in pairs if (r["term_id"], r["version"]) == k and r["covered"])
        out[split].append(dict(key=f"{k[0]}|{k[1]}|{slug(c)}|role", term_id=k[0], version=k[1], profile=slug(c),
                               course=c, covered=c == cover, prompt=p, code=g0["code"], term=g0["term"],
                               stdout=g0["stdout"], split=split, response=""))
for s, rows in out.items():
    with open(os.path.join(HERE, "data", f"grid5_{s}.jsonl"), "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(s, len(rows), "rows", len({(r["term_id"], r["version"]) for r in rows}), "programs")

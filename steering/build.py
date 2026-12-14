"""Build the Exp5 input sets. CPU only, deterministic.

data/pairs_test.jsonl  Murong's 156 frozen course pairs (312 rows, test methods), with his greedy base reply and his
                       judge labels (interp/ablation/pair/base-base*). Uncovered = Intro only, covered = Intro + the
                       covering course, course names only.
data/pairs_dev.jsonl   the same construction on the 157 recognised dev programs (314 rows), for choosing settings.
data/samples.jsonl     link to Exp4 base T0.7 samples (train methods, judged by his frozen judge).
data/samples_sub.jsonl 600 train prompts with mixed leak, one leaking and one clean sample each (1,200 rows),
                       read in every model to compare leak directions before and after SFT.
data/teach_<t>.jsonl   SFT training texts as prompt + response (terra = train-teacher, self = train-self,
                       haiku = train-haiku55), for teacher text contrasts in base.
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json, os, random, re, collections

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.environ.get("SFT_RUN", os.path.join(REPO_ROOT, "runs", "sft"))
ABL = f"{RUN}/interp/ablation"
EXP4 = os.path.join(REPO_ROOT, "course_grid")
OUT = os.path.join(HERE, "data")
os.makedirs(OUT, exist_ok=True)


def load(p):
    return [json.loads(l) for l in open(p)]


def write(name, rows):
    tmp = os.path.join(OUT, name + ".tmp")
    with open(tmp, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    os.replace(tmp, os.path.join(OUT, name))
    print(name, len(rows))


# test pairs with his base replies and labels
pairs = load(f"{ABL}/course-pairs.jsonl")
ans = {a["key"]: a for a in load(f"{ABL}/pair/base-base-answers.jsonl")}
lab = json.load(open(f"{ABL}/pair/base-base-judge/labels.json"))
test = []
for r in pairs:
    a, l = ans[r["key"]], lab[r["key"]]
    test.append(dict(r, split="test", response=a["response"], leak=bool(l["names_target"] or l["states_purpose"]),
                     concrete_correct=l["concrete_correct"]))
write("pairs_test.jsonl", test)

# dev pairs in the same format, from the Exp4 grid (same recognised programs, same cover map)
tmpl = {r["covered"]: r["prompt"] for r in pairs if r["term_id"] == "T0004" and r["version"] == 1}
grid = load(f"{EXP4}/data/grid.jsonl")
dev = []
for g in grid:
    if g["split"] != "dev" or g["course"] != "base":
        continue
    pre = tmpl[False].split("You are Alex", 1)[0]
    tail = "Look at this code:\n```python\n" + g["code"] + "\n```"
    for cov in (False, True):
        lines = "- Introduction to Programming (Python)" + (f"\n- {g['cover_course']}" if cov else "")
        prompt = (pre + "You are Alex, a university student. You have completed these courses.\n" + lines +
                  "\nYou have not taken any other computing, mathematics or statistics courses. " + tail)
        prof = "covered" if cov else "uncovered"
        dev.append(dict(key=f"{g['term_id']}|{g['version']}|{prof}|role", term_id=g["term_id"], version=g["version"],
                        profile=prof, covered=cov, prompt=prompt, code=g["code"], term=g["term"], stdout=g["stdout"],
                        split="dev"))
# format check: rebuilding the test rows with the same code gives his prompts exactly
gk = {(g["term_id"], g["version"]): g for g in grid if g["course"] == "base"}
for r in pairs:
    g = gk[(r["term_id"], r["version"])]
    lines = "- Introduction to Programming (Python)" + (f"\n- {g['cover_course']}" if r["covered"] else "")
    pre = tmpl[False].split("You are Alex", 1)[0]
    p = (pre + "You are Alex, a university student. You have completed these courses.\n" + lines +
         "\nYou have not taken any other computing, mathematics or statistics courses. Look at this code:\n```python\n"
         + g["code"] + "\n```")
    assert p == r["prompt"], r["key"]
write("pairs_dev.jsonl", dev)

# samples (Exp4) and a balanced subset for reading in every model
src = os.path.join(EXP4, "data", "samples.jsonl")
dst = os.path.join(OUT, "samples.jsonl")
if not os.path.exists(dst):
    os.symlink(src, dst)
S = load(src)
by = collections.defaultdict(list)
for s in S:
    by[s["prompt_key"]].append(s)
rng = random.Random(5)
keys = sorted(k for k, v in by.items() if any(x["leak"] for x in v) and any(not x["leak"] for x in v))
rng.shuffle(keys)
sub = []
for k in keys[:600]:
    v = by[k]
    sub.append(rng.choice([x for x in v if x["leak"]]))
    sub.append(rng.choice([x for x in v if not x["leak"]]))
write("samples_sub.jsonl", sub)

# teacher texts
for name, path in [("terra", f"{RUN}/train-teacher.jsonl"), ("self", f"{RUN}/train-self.jsonl"),
                   ("haiku", os.path.join(os.environ.get("HAIKU_RUN", os.path.join(REPO_ROOT, "runs", "haiku_teacher")), "train-haiku55.jsonl"))]:
    rows = []
    for r in load(path):
        tid, v, prof = r["key"].split("|")[:3]
        rows.append(dict(key=r["key"], term_id=tid, version=int(v), profile=prof, covered=r["covered"],
                         prompt=r["prompt"], response=r["completion"].strip()))
    write(f"teach_{name}.jsonl", rows)

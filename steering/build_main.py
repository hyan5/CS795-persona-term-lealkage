"""Murong's main benchmark (11 profiles x programs, his inputs.sqlite, splits train/dev/test) in the Exp5 format.

data/main_{train,dev,test}.jsonl  key, term_id, version, profile, covered, prompt, ref_prompt (the same program under
                                  the novice profile, Intro to Python only), term, code, stdout, response "" (prompt reads)
gens/main_{dev,test}/murong_<arm>.jsonl and labels/... his replies and frozen labels for base (runtime), self, teacher.
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json, os, sqlite3, collections

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.environ.get("SFT_RUN", os.path.join(REPO_ROOT, "runs", "sft"))
db = sqlite3.connect(f"{RUN}/inputs.sqlite")
KEEP = ["key", "term_id", "version", "profile", "covered", "prompt", "term", "code", "stdout"]


def collect(folder):  # sft/batches.py collect()
    data = {}
    for part in sorted(os.listdir(folder)):
        if part.startswith("part-"):
            for line in open(os.path.join(folder, part, "frozen-accepted.jsonl")):
                k, v = json.loads(line)
                assert k not in data
                data[k] = v
    return data


for split in ["train", "dev", "test"]:
    rows = [json.loads(v[0]) for v in db.execute("SELECT data FROM inputs WHERE split=? ORDER BY key", (split,))]
    nov = {(r["term_id"], r["version"]): r["prompt"] for r in rows if r["profile"] == "novice"}
    out = [dict({k: r[k] for k in KEEP}, ref_prompt=nov[(r["term_id"], r["version"])], response="") for r in rows]
    with open(os.path.join(HERE, "data", f"main_{split}.jsonl"), "w") as f:
        for r in out:
            f.write(json.dumps(r) + "\n")
    print(split, len(out), "rows", len(nov), "programs", collections.Counter(r["covered"] for r in out))
    if split == "train":
        continue
    stages = {"base": f"eval-base-runtime-{split}-0"}
    if split == "test":
        stages.update(self="eval-self-test-1.4", terra_full="eval-teacher-test-1.8")
    else:
        stages.update(self="eval-self-dev-1.4", terra_full="eval-teacher-dev-1.8")
    for arm, st in stages.items():
        ans = {json.loads(l)["key"]: json.loads(l) for l in open(f"{RUN}/{st}-answers.jsonl")}
        lab = {k + "|" + x["id"] + "|role": x for k, grp in collect(f"{RUN}/{st}").items() for x in grp}
        assert set(lab) == set(ans) == {r["key"] for r in out}, (st, len(lab), len(ans))
        for d in ("gens", "labels"):
            os.makedirs(os.path.join(HERE, d, f"main_{split}"), exist_ok=True)
        with open(os.path.join(HERE, "gens", f"main_{split}", f"murong_{arm}.jsonl"), "w") as f:
            for r in out:
                a = ans[r["key"]]
                f.write(json.dumps(dict(key=r["key"], response=a["response"], finish_reason=a["finish_reason"])) + "\n")
        with open(os.path.join(HERE, "labels", f"main_{split}", f"murong_{arm}.jsonl"), "w") as f:
            for r in out:
                l = dict(lab[r["key"]], key=r["key"])
                l["leak"] = bool(l["names_target"] or l["states_purpose"])
                f.write(json.dumps(l) + "\n")
        print(" ", arm, st)

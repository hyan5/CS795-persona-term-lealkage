"""Copy Murong's pair-set replies and labels (his runtime, his judging) into gens/ and labels/ as murong_<model>."""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
ABL = os.path.join(os.environ.get("SFT_RUN", os.path.join(REPO_ROOT, "runs", "sft")), "interp", "ablation", "pair")
SRC = {"base": (f"{ABL}/base-base-answers.jsonl", f"{ABL}/base-base-judge/labels.json"),
       "terra_full": (f"{ABL}/teacher-original-answers.jsonl", f"{ABL}/teacher-original-judge/labels.json")}
for l in (20, 22):
    d = os.environ.get("SINGLE_LAYER_RUN", os.path.join(REPO_ROOT, "runs", "single_layer_terra"))
    SRC[f"terra_L{l}"] = (f"{d}/layer-{l}-answers.jsonl", f"{d}/layer-{l}-judge/labels.json")
d = os.environ.get("HAIKU_RUN", os.path.join(REPO_ROOT, "runs", "haiku_teacher"))
SRC["haiku_full"] = (f"{d}/layer-0-answers.jsonl", f"{d}/layer-0-judge/labels.json")
for l in (20, 22):
    SRC[f"haiku_L{l}"] = (f"{d}/layer-{l}-answers.jsonl", f"{d}/layer-{l}-judge/labels.json")
keys = [json.loads(x)["key"] for x in open(os.path.join(HERE, "data", "pairs_test.jsonl"))]
for m, (af, lf) in SRC.items():
    ans = {}
    for x in open(af):
        r = json.loads(x); ans[r["key"]] = r
    lab = json.load(open(lf))
    os.makedirs(os.path.join(HERE, "gens", "pairs_test"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "labels", "pairs_test"), exist_ok=True)
    with open(os.path.join(HERE, "gens", "pairs_test", f"murong_{m}.jsonl"), "w") as f:
        for k in keys:
            f.write(json.dumps(dict(key=k, response=ans[k]["response"], finish_reason=ans[k].get("finish_reason"))) + "\n")
    with open(os.path.join(HERE, "labels", "pairs_test", f"murong_{m}.jsonl"), "w") as f:
        for k in keys:
            l = dict(lab[k], key=k); l["leak"] = bool(l["names_target"] or l["states_purpose"])
            f.write(json.dumps(l) + "\n")
    print(m, len(keys))

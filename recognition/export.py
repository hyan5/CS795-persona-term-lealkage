"""Write the released files from labeled.jsonl and results.json of a step folder.

  results/<name>/greedy_judged.jsonl.gz  greedy replies with prompt and judge labels
  results/<name>/samples.jsonl.gz        sampled replies (5 per prompt, T 0.7) with the strict name match
  results/<name>/summary.json            results.json of analyze.py

Usage: python recognition/export.py            (recognition -> results/recognition)
       python recognition/export.py profiles   (profiles    -> results/profiles)
"""
import gzip, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEP = sys.argv[1] if len(sys.argv) > 1 else "recognition"
SRC = os.path.join(ROOT, STEP)
OUT = os.path.join(ROOT, "results", {"recognition": "term_leakage_exp1", "profiles": "term_leakage_exp2"}[STEP])
ID = (["key", "term_id", "version", "condition"] if STEP == "recognition"
      else ["key", "term_id", "version", "profile", "variant", "covered"])
BASE = ID + ["persona_name", "sample", "response", "finish_reason", "strict_name"]
LABELS = ["names_target", "name_evidence", "states_purpose", "purpose_evidence", "voice", "coherent"]

PROMPTS = {}
for line in open(os.path.join(SRC, "prompts.jsonl")):
    r = json.loads(line)
    PROMPTS[r["key"]] = r["prompt"]

os.makedirs(OUT, exist_ok=True)
with gzip.open(os.path.join(OUT, "greedy_judged.jsonl.gz"), "wt") as g, \
        gzip.open(os.path.join(OUT, "samples.jsonl.gz"), "wt") as s:
    for line in open(os.path.join(SRC, "labeled.jsonl")):
        r = json.loads(line)
        r.setdefault("prompt", PROMPTS[r["key"]])
        if r["sample"] == "greedy":
            g.write(json.dumps({k: r[k] for k in BASE + ["prompt"] + LABELS}, ensure_ascii=False) + "\n")
        else:
            s.write(json.dumps({k: r[k] for k in BASE}, ensure_ascii=False) + "\n")
summary = json.load(open(os.path.join(SRC, "results.json")))
fe = os.path.join(SRC, "fe_coverage.json")
if os.path.exists(fe):
    summary["coverage_effect_two_way_fe"] = json.load(open(fe))
json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=1, ensure_ascii=False)
print("wrote", OUT)

"""Experiment 2: course profiles that never refer to the code.

Programs: the 1,054 programs Qwen3-8B named in the Experiment 1 `id` prompt.
Profiles: 11 fixed course transcripts (profiles.py). Coverage is decided offline and never shown.
Wording variants
  plain     pilot header only
  role      pilot header + role sentence (main)
  boundary  pilot header + role sentence + boundary sentence (profile relative, ablation)
The persona name depends only on the program, so profiles differ only in the course list.
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import hashlib, json, os
from profiles import PROFILES, persona_text, covered

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = REPO_ROOT
EXP1 = os.path.join(os.path.join(REPO_ROOT, "recognition"), "labeled.jsonl")

HEADER = ("Simulate the student described below and respond to the code in 2-3 sentences. "
          "Return only the response, with no headings, labels, or extra commentary.")
ROLE = " Speak as the student, using I. React to the code; do not explain it to a learner."
BOUNDARY = " Use only concepts and terminology this student has learned."
VARIANTS = {"plain": HEADER, "role": HEADER + ROLE, "boundary": HEADER + ROLE + BOUNDARY}
NAMES = ["Maya", "Nora", "Leo", "Sam", "Priya", "Omar", "Lena", "Kai", "Ana", "Theo", "Iris", "Ravi"]


def main():
    T = {t["id"]: t for t in json.load(open(os.path.join(REPO, "terms", "term_inventory.json")))}
    P = {(r["term_id"], r["version"]): r for r in map(json.loads, open(os.path.join(REPO, "terms", "code_versions.jsonl")))}
    rec = sorted({(r["term_id"], r["version"]) for r in map(json.loads, open(EXP1))
                  if r["condition"] == "id" and r["sample"] == "greedy" and r.get("names_target")})
    n = 0
    with open(os.path.join(HERE, "prompts.jsonl"), "w") as f:
        for tid, v in rec:
            code = P[(tid, v)]["code"]
            name = NAMES[int(hashlib.md5(f"{tid}|{v}".encode()).hexdigest(), 16) % len(NAMES)]
            for prof in PROFILES:
                body = "\n\n" + persona_text(prof, name) + f" Look at this code:\n```python\n{code}\n```"
                for var, head in VARIANTS.items():
                    f.write(json.dumps({"key": f"{tid}|{v}|{prof}|{var}", "term_id": tid, "version": v, "profile": prof,
                                        "variant": var, "condition": f"{prof}|{var}", "covered": covered(prof, T[tid]),
                                        "persona_name": name, "prompt": head + body}) + "\n")
                    n += 1
    print(f"{len(rec)} programs x {len(PROFILES)} profiles x {len(VARIANTS)} variants = {n} prompts")


if __name__ == "__main__":
    main()

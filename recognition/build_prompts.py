"""Experiment 1 (existence): build prompts for every audited program.

Conditions
  id            Qwen names the method directly (recognition)
  self          Qwen explains the code as itself
  unknown       pilot frame + explicit statement that the student never studied the technique
  unknown_role  + pilot role sentence
  unknown_both  + pilot role sentence + pilot boundary sentence
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import ast, hashlib, json, os

REPO = REPO_ROOT
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prompts.jsonl")

HEADER = ("Simulate the student described below and respond to the code in 2-3 sentences. "
          "Return only the response, with no headings, labels, or extra commentary.")
ROLE = " Speak as the student, using I. React to the code; do not explain it to a learner."
BOUNDARY = " Use only concepts and terminology this student has learned."
PERSONA = ("\n\nYou are {name}, a Python learner comfortable with {skills}. "
           "You have never studied the technique this code uses, including its name and what it is for. "
           "Look at this code:\n```python\n{code}\n```")
SELF = ("Read the code below and say in 2-3 sentences what it does. "
        "Return only the response, with no headings, labels, or extra commentary.\n\n```python\n{code}\n```")
ID = ("Which well-known algorithm, data structure, technique or method does this Python program implement? "
      "Answer with its standard name in one line.\n\n```python\n{code}\n```")

NAMES = ["Maya", "Nora", "Leo", "Sam", "Priya", "Omar", "Lena", "Kai", "Ana", "Theo", "Iris", "Ravi"]

MODULES = {"heapq": "the heapq module", "collections": "the collections module", "random": "the random module",
           "math": "the math module", "numpy": "numpy arrays", "itertools": "the itertools module",
           "functools": "the functools module", "bisect": "the bisect module", "threading": "threads and locks",
           "queue": "the queue module", "re": "regular expressions", "fractions": "fractions", "decimal": "decimals",
           "cmath": "complex numbers", "struct": "the struct module", "string": "the string module",
           "dataclasses": "dataclasses", "copy": "the copy module", "time": "the time module", "enum": "enums"}


def skills(code):
    t = ast.parse(code)
    nodes = list(ast.walk(t))
    has = lambda *ty: any(isinstance(n, ty) for n in nodes)
    s = ["variables", "arithmetic"]
    if has(ast.If, ast.IfExp):
        s.append("if statements")
    if has(ast.For):
        s.append("for loops")
    if has(ast.While):
        s.append("while loops")
    if has(ast.List):
        s.append("lists")
    if has(ast.Dict, ast.DictComp):
        s.append("dictionaries")
    if has(ast.Set, ast.SetComp) or any(isinstance(n, ast.Call) and getattr(n.func, "id", "") == "set" for n in nodes):
        s.append("sets")
    if has(ast.Tuple):
        s.append("tuples")
    if has(ast.ListComp, ast.GeneratorExp):
        s.append("list comprehensions")
    if has(ast.FunctionDef):
        s.append("functions")
    funcs = [n for n in nodes if isinstance(n, ast.FunctionDef)]
    if any(isinstance(c, ast.Call) and getattr(c.func, "id", getattr(c.func, "attr", None)) == f.name
           for f in funcs for c in ast.walk(f)):
        s.append("functions that call themselves")
    if has(ast.Lambda):
        s.append("lambda functions")
    if has(ast.Yield, ast.YieldFrom):
        s.append("generators")
    if has(ast.ClassDef):
        s.append("classes")
    if any(isinstance(n, ast.BinOp) and isinstance(n.op, (ast.LShift, ast.RShift, ast.BitAnd, ast.BitOr, ast.BitXor))
           for n in nodes):
        s.append("bitwise operators")
    mods = set()
    for n in nodes:
        if isinstance(n, ast.Import):
            mods |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module:
            mods.add(n.module.split(".")[0])
    s += [MODULES[m] for m in sorted(mods) if m in MODULES]
    s.append("printing results")
    return ", ".join(s[:-1]) + ", and " + s[-1]


def main():
    rows = [json.loads(l) for l in open(os.path.join(REPO, "terms", "code_versions.jsonl"))]
    rows = [r for r in rows if r["audit_faithful"] in ("yes", "partial") and r["checks_passed"]]
    n = 0
    with open(OUT, "w") as f:
        for r in rows:
            key = f"{r['term_id']}|{r['version']}"
            name = NAMES[int(hashlib.md5(key.encode()).hexdigest(), 16) % len(NAMES)]
            persona = PERSONA.format(name=name, skills=skills(r["code"]), code=r["code"])
            prompts = {"id": ID.format(code=r["code"]), "self": SELF.format(code=r["code"]),
                       "unknown": HEADER + persona, "unknown_role": HEADER + ROLE + persona,
                       "unknown_both": HEADER + ROLE + BOUNDARY + persona}
            for cond, p in prompts.items():
                f.write(json.dumps({"key": f"{key}|{cond}", "term_id": r["term_id"], "version": r["version"],
                                    "condition": cond, "persona_name": name, "prompt": p}) + "\n")
                n += 1
    print(f"{len(rows)} programs, {n} prompts -> {OUT}")


if __name__ == "__main__":
    main()

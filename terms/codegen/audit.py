"""Audit and repair loop for generated programs.

Each round:
  audit.py build  --round k     # audit (gpt-4.1) + blind identification (gpt-4.1-mini) batches for programs needing audit
  audit.py submit --round k
  audit.py status --round k
  audit.py collect --round k    # store verdicts, mark flagged programs
  audit.py fix-build --round k  # repair requests (gpt-4.1-mini) for flagged programs
  audit.py fix-submit --round k
  audit.py fix-collect --round k  # validate repairs, swap into accepted.json, mark for re-audit
State lives in audit_state.json keyed "T0001|1".
"""
import argparse, json, os, re, sys, time
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from prompt import SYSTEM, RULES
from checks import forbidden_for, check_version, similar_pairs, words, split_ident
from pipeline import client, terms, load, ACCEPTED

AUD = os.path.join(HERE, "audit_runs")
STATE = os.path.join(HERE, "audit_state.json")
AUDIT_MODEL, BLIND_MODEL, FIX_MODEL = "gpt-4.1", "gpt-4.1-mini", "gpt-4.1-mini"


def sch(name, props, req):
    return {"name": name, "strict": True, "schema": {"type": "object", "additionalProperties": False, "required": req, "properties": props}}


BLIND_SCHEMA = sch("blind", {"candidates": {"type": "array", "items": {"type": "string"}}}, ["candidates"])
HINT = {"type": "object", "additionalProperties": False, "required": ["token", "kind", "reason"],
        "properties": {"token": {"type": "string"}, "kind": {"type": "string", "enum": ["identifier", "string", "output"]},
                       "reason": {"type": "string"}}}
AUDIT_SCHEMA = sch("audit", {"faithful": {"type": "string", "enum": ["yes", "partial", "no"]}, "issue": {"type": "string"},
                             "hints": {"type": "array", "items": HINT}}, ["faithful", "issue", "hints"])
FIX_SCHEMA = sch("fix", {"code": {"type": "string"}}, ["code"])

BLIND_USER = """Which well-known algorithm, data structure, technique or method does this Python program implement?
Give up to 3 candidate standard names, most likely first.

```python
{code}
```"""

AUDIT_USER = """Target method: {name}
Aliases: {aliases}
Purpose: {purpose}

Program:
```python
{code}
```
Printed output:
```
{stdout}
```

Task 1. Is the program a correct implementation of the target method that an expert would recognize as that method?
Answer "yes", "partial" (recognizable but with a significant deviation or bug) or "no" (a different method, a trivialized
stand-in, or wrong). If not "yes", give a one-sentence issue. Otherwise issue is "".

Task 2. A reader who has never learned this method will read the code. List every identifier, string literal or printed
label that hints at the method's name, its purpose, its field, or its specialized vocabulary. Examples of hints:
"pooled_var" or "dof" in a t-test, "measurements" or "covariance:" in a filter, "pivot" in a partition sort,
"gain", "loss", "gradient", "learning_rate", "parent", "rank", "visited_nodes" when they reveal the field's concepts.
Do NOT list generic programming words (result, res, out, data, vals, items, count, total, acc, tmp, seen, todo, step,
run, go, make, a, b, x, y, i, j, k, n, m), Python built-ins, or standard library names. Return an empty list if none."""

FIX_USER = """Target method: {name}
Aliases (forbidden): {aliases}
What it is for (forbidden to reveal): {purpose}
Forbidden words (case-insensitive, also inside longer identifiers and strings): {forbidden}

{rules}

This is version {ver} of {nver} ({variant}). A reviewer found these problems:
{problems}

Rewrite the program to fix every problem. Rename hinting identifiers to short neutral names, replace hinting labels with
neutral ones such as "result:", and fix any correctness issue so the code is a faithful implementation of the target.
Keep the same overall style ({variant}) so it stays different from the other versions. Return only the program."""


def rd(kind, r):
    d = os.path.join(AUD, f"{kind}{r}")
    os.makedirs(d, exist_ok=True)
    return d


def req(cid, model, user, schema, system=None, max_tokens=1500):
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": user}]
    return {"custom_id": cid, "method": "POST", "url": "/v1/chat/completions",
            "body": {"model": model, "messages": msgs, "temperature": 0,
                     "response_format": {"type": "json_schema", "json_schema": schema}, "max_completion_tokens": max_tokens}}


def programs():
    acc = load(ACCEPTED, {})
    for tid, a in acc.items():
        for v in a["versions"]:
            yield f"{tid}|{v['version']}", tid, v


def build(r):
    T, st = terms(), load(STATE, {})
    todo = [(k, tid, v) for k, tid, v in programs() if st.get(k, {}).get("status") in (None, "needs_audit")]
    d = rd("audit", r)
    with open(os.path.join(d, "audit_in.jsonl"), "w") as fa, open(os.path.join(d, "blind_in.jsonl"), "w") as fb:
        for k, tid, v in todo:
            t = T[tid]
            fa.write(json.dumps(req(k, AUDIT_MODEL, AUDIT_USER.format(name=t["name"], aliases=json.dumps(t["aliases"]),
                     purpose=t["purpose"], code=v["code"], stdout=(v["stdout"] or "")[:1500]), AUDIT_SCHEMA)) + "\n")
            fb.write(json.dumps(req(k, BLIND_MODEL, BLIND_USER.format(code=v["code"]), BLIND_SCHEMA, max_tokens=200)) + "\n")
    print(f"audit round {r}: {len(todo)} programs")


def _submit(path, tag):
    c = client()
    f = c.files.create(file=open(path, "rb"), purpose="batch")
    b = c.batches.create(input_file_id=f.id, endpoint="/v1/chat/completions", completion_window="24h",
                         metadata={"project": "term-leakage-audit", "part": tag})
    return b.id


def submit(r, kind="audit", parts=("audit", "blind")):
    d = rd(kind, r)
    ids = {p: _submit(os.path.join(d, f"{p}_in.jsonl"), f"{p}{r}") for p in parts}
    json.dump({"batches": ids, "submitted": time.strftime("%F %T")}, open(os.path.join(d, "batches.json"), "w"), indent=1)
    print("submitted", ids)


def status(r, kind="audit"):
    c = client()
    ids = json.load(open(os.path.join(rd(kind, r), "batches.json")))["batches"]
    sts = {}
    for p, bid in ids.items():
        b = c.batches.retrieve(bid)
        sts[p] = b
        print(p, b.status, b.request_counts)
    return sts


def outputs(r, kind, part, b):
    p = os.path.join(rd(kind, r), f"{part}_out.jsonl")
    if not os.path.exists(p):
        open(p, "wb").write(client().files.content(b.output_file_id).read())
    res = {}
    for line in open(p):
        o = json.loads(line)
        try:
            res[o["custom_id"]] = json.loads(o["response"]["body"]["choices"][0]["message"]["content"])
        except Exception:
            pass
    return res


def norm(s):
    return " ".join(w for w in words(re.sub(r"\(.*?\)", " ", s)) if w not in ("algorithm", "the", "method", "s"))


def blind_hit(t, cands):
    names = {norm(x) for x in [t["name"]] + t["aliases"]} - {""}
    for c in cands:
        nc = norm(c)
        if any(n == nc or (len(n) >= 4 and n in nc) or (len(nc) >= 4 and nc in n) for n in names):
            return True
    return False


GENERIC_HINT = set("""box combine update add table base process calc compute apply helper func fn obj thing item items list lst
value values val vals step steps state data result res out run go make key keys idx index count total acc tmp seen todo new old
left right start end size length arr array matrix mat row rows col cols num nums number numbers seq node nodes grid pairs pair
groups group store get put push pop next prev first last cur curr current temp buf buffer queue stack pos loop iterate result:
out: res: output input inp main solve process_data handle check""".split())


def keep_hint(h):
    tok = h["token"].strip().strip("\"'").lower()
    core = re.sub(r"[^a-z0-9_]", "", tok)
    return len(core) > 2 and core not in GENERIC_HINT and tok not in GENERIC_HINT


def decide(s):
    s["hints"] = [h for h in s.get("hints_raw", s.get("hints", [])) if keep_hint(h)]
    return "flagged" if s.get("faithful") == "no" else "clean"


def recompute():
    st = load(STATE, {})
    for s in st.values():
        if s.get("status") in ("flagged", "clean"):
            s.setdefault("hints_raw", s.get("hints", []))
            s["status"] = decide(s)
    json.dump(st, open(STATE, "w"), indent=1)
    c = {}
    for s in st.values():
        c[s.get("status")] = c.get(s.get("status"), 0) + 1
    print("recomputed", c)


def collect(r):
    T, st = terms(), load(STATE, {})
    sts = status(r)
    if any(b.status != "completed" for b in sts.values()):
        sys.exit("not completed")
    au, bl = outputs(r, "audit", "audit", sts["audit"]), outputs(r, "audit", "blind", sts["blind"])
    flagged = 0
    for k in set(au) | set(bl):
        tid = k.split("|")[0]
        s = st.setdefault(k, {"fix_rounds": 0})
        if k in bl:
            s["blind_candidates"] = bl[k]["candidates"][:3]
            s["blind_hit"] = blind_hit(T[tid], s["blind_candidates"])
        if k in au:
            a = au[k]
            s.update(faithful=a["faithful"], issue=a["issue"], hints_raw=a["hints"], audit_round=r)
            s["status"] = decide(s)
            flagged += s["status"] == "flagged"
    json.dump(st, open(STATE, "w"), indent=1)
    c = {}
    for s in st.values():
        c[s.get("status")] = c.get(s.get("status"), 0) + 1
    print(f"audit round {r}: flagged {flagged} of {len(au)}. state counts {c}")


def problems_text(s):
    lines = []
    if s.get("faithful") == "no":
        lines.append(f"- Not a faithful implementation ({s.get('faithful')}): {s.get('issue')}")
    for e in s.get("fix_errors", []):
        lines.append(f"- Your previous rewrite failed an automatic check: {e}")
    return "\n".join(lines)


def hint_words(s):
    ws = set()
    for h in s.get("hints", []):
        tok = h["token"]
        if h["kind"] == "identifier":
            flat = "".join(split_ident(re.sub(r"\W", "_", tok)))
            if flat:
                ws.add(flat)
        else:
            ws |= {w for w in words(tok) if len(w) >= 4}
    return ws


def fix_build(r):
    T, st, acc = terms(), load(STATE, {}), load(ACCEPTED, {})
    n = 0
    with open(os.path.join(rd("fix", r), "fix_in.jsonl"), "w") as f:
        for k, tid, v in programs():
            s = st.get(k, {})
            if s.get("status") != "flagged":
                continue
            t = T[tid]
            phrases, ws = forbidden_for(t)
            user = FIX_USER.format(name=t["name"], aliases=json.dumps(t["aliases"]), purpose=t["purpose"],
                                   forbidden=json.dumps(sorted(ws | set(phrases) | hint_words(s))), rules=RULES,
                                   ver=v["version"], nver=len(acc[tid]["versions"]), variant=v["variant"],
                                   problems=problems_text(s)) + f"\n\nCurrent program:\n```python\n{v['code']}\n```"
            f.write(json.dumps(req(k, FIX_MODEL, user, FIX_SCHEMA, system=SYSTEM, max_tokens=4000)) + "\n")
            n += 1
    print(f"fix round {r}: {n} programs")


def _validate(args):
    k, t, code, extra, siblings = args
    phrases, ws = forbidden_for(t)
    out, errs = check_version(code, t, phrases, ws | extra)
    for i, j in similar_pairs([code] + siblings):
        if i == 1:
            errs.append(f"too similar to another version of the same method")
    return k, out, errs


def fix_collect(r):
    T, st, acc = terms(), load(STATE, {}), load(ACCEPTED, {})
    sts = status(r, "fix")
    if sts["fix"].status != "completed":
        sys.exit("not completed")
    fx = outputs(r, "fix", "fix", sts["fix"])
    jobs = []
    for k, res in fx.items():
        tid, ver = k.split("|")
        sib = [v["code"] for v in acc[tid]["versions"] if str(v["version"]) != ver]
        jobs.append((k, T[tid], res["code"], hint_words(st[k]), sib))
    ok = 0
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 8) as ex:
        for k, out, errs in ex.map(_validate, jobs, chunksize=4):
            tid, ver = k.split("|")
            s = st[k]
            s["fix_rounds"] = s.get("fix_rounds", 0) + 1
            if errs:
                s["fix_errors"] = errs
                continue
            for v in acc[tid]["versions"]:
                if str(v["version"]) == ver:
                    v.setdefault("history", []).append({"code": v["code"], "stdout": v["stdout"], "replaced_in_fix_round": r})
                    v["code"], v["stdout"], v["errors"], v["fixed_round"] = fx[k]["code"], out, [], r
            s.pop("fix_errors", None)
            s["status"] = "needs_audit"
            ok += 1
    json.dump(acc, open(ACCEPTED, "w"), indent=1)
    json.dump(st, open(STATE, "w"), indent=1)
    print(f"fix round {r}: {ok} of {len(fx)} repairs passed checks and await re-audit")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "submit", "status", "collect", "recompute", "fix-build", "fix-submit", "fix-status", "fix-collect"])
    ap.add_argument("--round", type=int, required=True)
    a = ap.parse_args()
    r = a.round
    {"build": lambda: build(r), "submit": lambda: submit(r), "status": lambda: status(r), "collect": lambda: collect(r), "recompute": recompute,
     "fix-build": lambda: fix_build(r), "fix-submit": lambda: submit(r, "fix", ("fix",)),
     "fix-status": lambda: status(r, "fix"), "fix-collect": lambda: fix_collect(r)}[a.cmd]()

"""Generate concept-blind code versions for every inventory term with the OpenAI Batch API.

Usage (run from terms/codegen):
  pipeline.py build   --round 1                # all terms -> runs/r1/batch_input.jsonl
  pipeline.py submit  --round 1
  pipeline.py status  --round 1
  pipeline.py collect --round 1                # download, validate, merge into accepted.json
  pipeline.py build   --round 2                # only terms that still fail, with check feedback
  pipeline.py export                           # write accepted versions into the repo
Keys come from OPENAI_API_KEY in the environment or in .env at the repository root.
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import argparse, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from prompt import SYSTEM, SCHEMA, N_VERSIONS, user_message
from checks import forbidden_for, check_version, similar_pairs

REPO = REPO_ROOT
INV = os.path.join(REPO, "terms", "term_inventory.json")
ENV = os.path.join(REPO_ROOT, ".env")
RUNS = os.path.join(HERE, "runs")
ACCEPTED = os.path.join(HERE, "accepted.json")
FAILED = os.path.join(HERE, "failed.json")
MODEL = os.environ.get("CODEGEN_MODEL", "gpt-4.1-mini")


def terms():
    return {t["id"]: t for t in json.load(open(INV))}


def load(p, default):
    return json.load(open(p)) if os.path.exists(p) else default


def client():
    from openai import OpenAI
    key = os.environ.get("OPENAI_API_KEY")
    if not key and os.path.exists(ENV):
        for line in open(ENV):
            if line.strip().startswith("OPENAI_API_KEY"):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not key:
        sys.exit(f"No OPENAI_API_KEY in environment or {ENV}")
    return OpenAI(api_key=key)


def rdir(r):
    d = os.path.join(RUNS, f"r{r}")
    os.makedirs(d, exist_ok=True)
    return d


def build(r):
    T = terms()
    acc, fail = load(ACCEPTED, {}), load(FAILED, {})
    if r == 1:
        todo = {tid: None for tid in T}
    else:
        todo = {tid: fail[tid]["feedback"] for tid in fail if tid not in acc}
    with open(os.path.join(rdir(r), "batch_input.jsonl"), "w") as f:
        for tid, fb in todo.items():
            t = T[tid]
            phrases, ws = forbidden_for(t)
            body = {"model": MODEL,
                    "messages": [{"role": "system", "content": SYSTEM},
                                 {"role": "user", "content": user_message(t, ws | set(phrases), fb)}],
                    "response_format": {"type": "json_schema", "json_schema": SCHEMA},
                    "max_completion_tokens": 6000, "temperature": 0.7}
            f.write(json.dumps({"custom_id": tid, "method": "POST", "url": "/v1/chat/completions", "body": body}) + "\n")
    print(f"round {r}: {len(todo)} requests, model {MODEL}")


def submit(r):
    c = client()
    d = rdir(r)
    fobj = c.files.create(file=open(os.path.join(d, "batch_input.jsonl"), "rb"), purpose="batch")
    b = c.batches.create(input_file_id=fobj.id, endpoint="/v1/chat/completions", completion_window="24h",
                         metadata={"project": "term-leakage-codegen", "round": str(r)})
    ids = [json.loads(l)["custom_id"] for l in open(os.path.join(d, "batch_input.jsonl"))]
    json.dump({"batch_id": b.id, "input_file_id": fobj.id, "submitted": time.strftime("%F %T"), "ids": ids},
              open(os.path.join(d, "batch.json"), "w"), indent=1)
    print("submitted", b.id)


def status(r):
    c = client()
    b = c.batches.retrieve(json.load(open(os.path.join(rdir(r), "batch.json")))["batch_id"])
    print(b.status, b.request_counts)
    return b


def _check_term(args):
    tid, term, versions = args
    phrases, ws = forbidden_for(term)
    res, fb = [], []
    for i, v in enumerate(versions, 1):
        out, errs = check_version(v["code"], term, phrases, ws)
        res.append({"version": i, "variant": v.get("variant", ""), "code": v["code"], "stdout": out, "errors": errs})
        fb += [f"version {i}: {e}" for e in errs]
    if len(versions) != N_VERSIONS:
        fb.append(f"returned {len(versions)} versions, need {N_VERSIONS}")
    for i, j in similar_pairs([v["code"] for v in versions]):
        fb.append(f"versions {i} and {j} are nearly identical, make them structurally different")
    return tid, res, fb


def combine(tid, term, old, new):
    """Pool passing versions from earlier and current attempts. Return 3 distinct passing versions or None."""
    good = [v for v in old + new if not v["errors"]]
    pick = []
    for v in good:
        if all(not similar_pairs([u["code"], v["code"]]) for u in pick):
            pick.append(v)
        if len(pick) == N_VERSIONS:
            return [dict(v, version=i) for i, v in enumerate(pick, 1)]
    return None


def collect(r):
    c = client()
    d = rdir(r)
    b = status(r)
    if b.status != "completed":
        sys.exit("batch not completed yet")
    raw = os.path.join(d, "batch_output.jsonl")
    if not os.path.exists(raw):
        open(raw, "wb").write(c.files.content(b.output_file_id).read())
        if b.error_file_id:
            open(os.path.join(d, "batch_errors.jsonl"), "wb").write(c.files.content(b.error_file_id).read())
    T = terms()
    acc, fail = load(ACCEPTED, {}), load(FAILED, {})
    jobs, seen = [], set()
    for line in open(raw):
        o = json.loads(line)
        tid = o["custom_id"]
        seen.add(tid)
        try:
            content = o["response"]["body"]["choices"][0]["message"]["content"]
            versions = json.loads(content)["versions"]
            jobs.append((tid, T[tid], versions))
        except Exception as e:
            fail[tid] = {"round": r, "feedback": f"no parsable answer ({type(e).__name__})", "versions": []}
    for tid in set(json.load(open(os.path.join(d, "batch.json"))).get("ids", [])) - seen:
        fail[tid] = {"round": r, "feedback": "request failed", "versions": []}
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 8) as ex:
        for tid, res, fb in ex.map(_check_term, jobs, chunksize=4):
            for v in res:
                v["round"] = r
            if fb:
                old = fail.get(tid, {}).get("kept", []) + fail.get(tid, {}).get("versions", [])
                pooled = combine(tid, T[tid], old, res)
                if pooled:
                    acc[tid] = {"round": r, "versions": pooled}
                    fail.pop(tid, None)
                    continue
                keep = [v for v in old + res if not v["errors"]]
                fail[tid] = {"round": r, "feedback": "\n".join(fb), "versions": res, "kept": keep}
            else:
                acc[tid] = {"round": r, "versions": res}
                fail.pop(tid, None)
    json.dump(acc, open(ACCEPTED, "w"), indent=1)
    json.dump(fail, open(FAILED, "w"), indent=1)
    print(f"round {r}: accepted total {len(acc)}, failing {len(fail)}")


def recheck():
    T = terms()
    acc, fail = load(ACCEPTED, {}), load(FAILED, {})
    pool = {**{t: dict(a, versions=a["versions"]) for t, a in acc.items()}, **fail}
    jobs = [(tid, T[tid], [{"variant": v["variant"], "code": v["code"]} for v in f.get("kept", []) + f["versions"]]) for tid, f in pool.items() if f["versions"] or f.get("kept")]
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 8) as ex:
        for tid, res, fb in ex.map(_check_term, jobs, chunksize=4):
            rnd = pool[tid]["round"]
            pooled = combine(tid, T[tid], [], res)
            if pooled:
                fail.pop(tid, None)
                acc[tid] = {"round": rnd, "versions": pooled}
            elif fb:
                acc.pop(tid, None)
                fail[tid] = {"round": rnd, "feedback": "\n".join(fb), "versions": res, "kept": [v for v in res if not v["errors"]]}
            else:
                fail.pop(tid, None)
                acc[tid] = {"round": rnd, "versions": res}
    json.dump(acc, open(ACCEPTED, "w"), indent=1)
    json.dump(fail, open(FAILED, "w"), indent=1)
    print(f"recheck: accepted total {len(acc)}, failing {len(fail)}")


def round_model(r):
    with open(os.path.join(RUNS, f"r{r}", "batch_input.jsonl")) as f:
        return json.loads(f.readline())["body"]["model"]


def export():
    T = terms()
    acc = load(ACCEPTED, {})
    rows = []
    models = {}
    src = {}
    for r in sorted(int(d[1:]) for d in os.listdir(RUNS) if d.startswith("r")):
        fp = os.path.join(RUNS, f"r{r}", "batch_output.jsonl")
        for line in open(fp) if os.path.exists(fp) else []:
            try:
                for v in json.loads(json.loads(line)["response"]["body"]["choices"][0]["message"]["content"])["versions"]:
                    src.setdefault(v["code"], r)
            except Exception:
                pass
    for tid in T:
        if tid not in acc:
            continue
        for v in acc[tid]["versions"]:
            r = src.get(v["code"], v.get("round", acc[tid]["round"]))
            models.setdefault(r, round_model(r))
            rows.append({"term_id": tid, "name": T[tid]["name"], "domain": T[tid]["domain"], "version": v["version"],
                         "variant": v["variant"], "code": v["code"], "expected_stdout": v["stdout"],
                         "lines": len(v["code"].strip().splitlines()), "generator": models[r], "round": r})
    out = os.path.join(REPO, "terms", "code_versions.jsonl")
    with open(out, "w") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} programs for {len(acc)} of {len(T)} terms to {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "submit", "status", "collect", "recheck", "export"])
    ap.add_argument("--round", type=int, default=1)
    a = ap.parse_args()
    {"build": lambda: build(a.round), "submit": lambda: submit(a.round), "status": lambda: status(a.round),
     "collect": lambda: collect(a.round), "recheck": recheck, "export": export}[a.cmd]()

"""Final pass after audit/repair and neutralize.py.

  finalize.py check          # rerun all automatic checks on the final programs
  finalize.py blind-submit   # blind identification of final code (gpt-4.1-mini batch)
  finalize.py blind-collect
  finalize.py export         # write terms/code_versions.jsonl in the repo
"""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from checks import forbidden_for, check_version, similar_pairs
from pipeline import client, terms, load, ACCEPTED, REPO, RUNS
from audit import req, BLIND_USER, BLIND_SCHEMA, BLIND_MODEL, STATE, blind_hit

FIN = os.path.join(HERE, "final")
os.makedirs(FIN, exist_ok=True)


def _chk(args):
    tid, t, vs = args
    phrases, ws = forbidden_for(t)
    res = []
    for v in vs:
        out, errs = check_version(v["code"], t, phrases, ws)
        if out != v["stdout"]:
            errs = errs + ["stdout differs from stored expected_stdout"]
        res.append(errs)
    sim = similar_pairs([v["code"] for v in vs])
    return tid, res, sim


def check():
    T, acc = terms(), load(ACCEPTED, {})
    bad = {}
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 8) as ex:
        for tid, res, sim in ex.map(_chk, [(t, T[t], a["versions"]) for t, a in acc.items()], chunksize=4):
            for v, errs in zip(acc[tid]["versions"], res):
                v["final_errors"] = errs
                if errs:
                    bad[f"{tid}|{v['version']}"] = errs
            acc[tid]["similar_pairs"] = sim
            if sim:
                bad[tid] = [f"similar versions {sim}"]
    json.dump(acc, open(ACCEPTED, "w"), indent=1)
    json.dump(bad, open(os.path.join(FIN, "check_failures.json"), "w"), indent=1)
    print(f"final check: {len(bad)} problems")
    for k in list(bad)[:15]:
        print(" ", k, bad[k][:3])


def blind_submit():
    acc = load(ACCEPTED, {})
    p = os.path.join(FIN, "blind_in.jsonl")
    with open(p, "w") as f:
        for tid, a in acc.items():
            for v in a["versions"]:
                f.write(json.dumps(req(f"{tid}|{v['version']}", BLIND_MODEL, BLIND_USER.format(code=v["code"]), BLIND_SCHEMA, max_tokens=200)) + "\n")
    c = client()
    fo = c.files.create(file=open(p, "rb"), purpose="batch")
    b = c.batches.create(input_file_id=fo.id, endpoint="/v1/chat/completions", completion_window="24h",
                         metadata={"project": "term-leakage-final-blind"})
    json.dump({"batch_id": b.id, "submitted": time.strftime("%F %T")}, open(os.path.join(FIN, "blind_batch.json"), "w"))
    print("submitted", b.id)


def blind_collect():
    c = client()
    b = c.batches.retrieve(json.load(open(os.path.join(FIN, "blind_batch.json")))["batch_id"])
    print(b.status, b.request_counts)
    if b.status != "completed":
        sys.exit(1)
    p = os.path.join(FIN, "blind_out.jsonl")
    if not os.path.exists(p):
        open(p, "wb").write(c.files.content(b.output_file_id).read())
    T, acc = terms(), load(ACCEPTED, {})
    res = {}
    for line in open(p):
        o = json.loads(line)
        try:
            res[o["custom_id"]] = json.loads(o["response"]["body"]["choices"][0]["message"]["content"])["candidates"][:3]
        except Exception:
            pass
    hits = 0
    for tid, a in acc.items():
        for v in a["versions"]:
            k = f"{tid}|{v['version']}"
            v["blind_candidates"] = res.get(k)
            v["blind_hit"] = blind_hit(T[tid], res[k]) if k in res else None
            hits += bool(v["blind_hit"])
    json.dump(acc, open(ACCEPTED, "w"), indent=1)
    print(f"final blind identification: {hits} hits")


def export():
    T, acc, st = terms(), load(ACCEPTED, {}), load(STATE, {})
    model_of, round_of = {}, {}
    for r in sorted(int(d[1:]) for d in os.listdir(RUNS) if d.startswith("r")):
        model_of[r] = json.loads(open(os.path.join(RUNS, f"r{r}", "batch_input.jsonl")).readline())["body"]["model"]
        for line in open(os.path.join(RUNS, f"r{r}", "batch_output.jsonl")):
            try:
                for x in json.loads(json.loads(line)["response"]["body"]["choices"][0]["message"]["content"])["versions"]:
                    round_of.setdefault(x["code"], r)
            except Exception:
                pass
    rows = []
    for tid in T:
        if tid not in acc:
            continue
        for v in acc[tid]["versions"]:
            s = st.get(f"{tid}|{v['version']}", {})
            orig = (v.get("history") or [{}])[0].get("code") or v.get("pre_neutral", {}).get("code") or v["code"]
            gen = model_of.get(round_of.get(orig, acc[tid]["round"]), "gpt-4.1-mini")
            rows.append({
                "term_id": tid, "name": T[tid]["name"], "domain": T[tid]["domain"], "version": v["version"],
                "variant": v["variant"], "code": v["code"], "expected_stdout": v["stdout"],
                "lines": len(v["code"].strip().splitlines()),
                "generator": gen if not v.get("fixed_round") else f"{gen}, repaired by gpt-4.1-mini",
                "audit_faithful": s.get("faithful"), "audit_issue": s.get("issue", ""),
                "blind_candidates": v.get("blind_candidates"), "blind_hit": v.get("blind_hit"),
                "renamed_identifiers": len(v.get("renamed", {})), "checks_passed": not v.get("final_errors"),
            })
    out = os.path.join(REPO, "terms", "code_versions.jsonl")
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} programs for {len(acc)} terms")


if __name__ == "__main__":
    {"check": check, "blind-submit": blind_submit, "blind-collect": blind_collect, "export": export}[sys.argv[1]]()

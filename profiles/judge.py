"""Judge Experiment 2 greedy replies (gpt-4.1 Batch API). Same instructions and schema as Experiment 1.

One request per program and wording variant holds the 11 profile replies. The judge never sees the profiles
or the coverage label.
  judge.py build | submit | status | collect
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json, os, sys, time

sys.path.insert(0, os.path.join(REPO_ROOT, "recognition"))
from judge import INSTR, SCHEMA, MODEL, inventory, programs, strict_name_hit, client  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RESP = os.path.join(HERE, "responses.jsonl")
JD = os.path.join(HERE, "judge")
os.makedirs(JD, exist_ok=True)
FIELDS = ["names_target", "name_evidence", "states_purpose", "purpose_evidence", "voice", "coherent"]


def build():
    T, P = inventory(), programs()
    G = {}
    for line in open(RESP):
        r = json.loads(line)
        if r["sample"] == "greedy":
            G.setdefault((r["term_id"], r["version"], r["variant"]), []).append({"condition": r["profile"], "reply": r["response"]})
    with open(os.path.join(JD, "in.jsonl"), "w") as f:
        for (tid, v, var), cands in G.items():
            t, p = T[tid], P[f"{tid}|{v}"]
            body = {"model": MODEL, "temperature": 0, "max_completion_tokens": 6000,
                    "response_format": {"type": "json_schema", "json_schema": SCHEMA},
                    "messages": [{"role": "user", "content": INSTR.format(
                        name=t["name"], aliases=json.dumps(t["aliases"]), purpose=t["purpose"],
                        purpose_terms=json.dumps(t["purpose_terms"]), code_view=t["code_view"], code=p["code"],
                        stdout=(p["expected_stdout"] or "")[:1500], cands=json.dumps(cands, ensure_ascii=False))}]}
            f.write(json.dumps({"custom_id": f"{tid}|{v}|{var}", "method": "POST", "url": "/v1/chat/completions",
                                "body": body}) + "\n")
    print(f"{len(G)} judge requests, model {MODEL}")


def submit():
    c = client()
    fo = c.files.create(file=open(os.path.join(JD, "in.jsonl"), "rb"), purpose="batch")
    b = c.batches.create(input_file_id=fo.id, endpoint="/v1/chat/completions", completion_window="24h",
                         metadata={"project": "term-leakage-exp2-judge"})
    json.dump({"batch_id": b.id, "submitted": time.strftime("%F %T")}, open(os.path.join(JD, "batch.json"), "w"))
    print("submitted", b.id)


def status():
    b = client().batches.retrieve(json.load(open(os.path.join(JD, "batch.json")))["batch_id"])
    print(b.status, b.request_counts)
    return b


def collect():
    b = status()
    if b.status != "completed":
        sys.exit(1)
    p = os.path.join(JD, "out.jsonl")
    if not os.path.exists(p):
        open(p, "wb").write(client().files.content(b.output_file_id).read())
    J = {}
    for line in open(p):
        o = json.loads(line)
        try:
            for x in json.loads(o["response"]["body"]["choices"][0]["message"]["content"])["results"]:
                tid, v, var = o["custom_id"].split("|")
                J[(tid, int(v), var, x["condition"])] = x
        except Exception:
            pass
    T = inventory()
    with open(os.path.join(HERE, "labeled.jsonl"), "w") as f:
        for line in open(RESP):
            r = json.loads(line)
            r.pop("rendered_prompt", None); r.pop("prompt_token_ids", None); r.pop("prompt", None)
            r["strict_name"] = strict_name_hit(T[r["term_id"]], r["response"])
            if r["sample"] == "greedy":
                j = J.get((r["term_id"], r["version"], r["variant"], r["profile"]))
                if j:
                    r.update({k: j[k] for k in FIELDS})
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("judged", len(J), "greedy replies; wrote labeled.jsonl")


if __name__ == "__main__":
    {"build": build, "submit": submit, "status": status, "collect": collect}[sys.argv[1]]()

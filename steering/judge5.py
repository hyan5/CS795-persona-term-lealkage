"""Exp5 copy of the Exp4 judge. GPT-4.1 Batch judge with Murong's frozen rubric (judge_instructions.txt, same JSON schema).
One request per (program, arm) holding all replies of that program in the set, as in sft/batches.py.

  python judge.py submit  --set grid --arms base,teacher [--name tag]
  python judge.py collect --set grid          # downloads finished batches, writes labels/<set>/<arm>.jsonl
State in judge/<set>.json (batch ids per arm). Rerun collect until all arms are written. Failed rows are retried
by a later submit (only missing keys are sent).
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import argparse, collections, json, os, sys, time
from openai import OpenAI

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.environ.get("SFT_RUN", os.path.join(REPO_ROOT, "runs", "sft"))
INSTR = open(f"{RUN}/judge_instructions.txt").read()
JUDGE = "gpt-4.1-2025-04-14"
_envf = os.path.join(REPO_ROOT, ".env")
env = dict(l.split("=", 1) for l in open(_envf).read().splitlines() if "=" in l) if os.path.exists(_envf) else {}
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY") or env["OPENAI_API_KEY"].strip().strip('"').strip("'"))


def schema():
    props = {"id": {"type": "string"},
             "voice": {"type": "string", "enum": ["student_first_person", "external_explanation", "mixed"]}}
    for f in ("names_target", "states_purpose", "coherent", "concrete_correct"):
        props[f] = {"type": "boolean"}
    for f in ("name_evidence", "purpose_evidence"):
        props[f] = {"type": "array", "items": {"type": "string"}}
    row = {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}
    return {"type": "object", "properties": {"rows": {"type": "array", "items": row}}, "required": ["rows"],
            "additionalProperties": False}


def body(r, cands):
    t = r["term"]
    inp = dict(target=t["name"], aliases=t["aliases"], purpose=t["purpose"], purpose_terms=t["purpose_terms"],
               code_view=t["code_view"], program=r["code"], stdout=r["stdout"], candidates=cands)
    return dict(model=JUDGE, temperature=0, instructions=INSTR, input=json.dumps(inp),
                text={"format": {"type": "json_schema", "name": "labels", "strict": True, "schema": schema()}})


def load(path):
    return [json.loads(l) for l in open(path)] if os.path.exists(path) else []


def cand_id(key):
    return key.split("|")[2]  # profile (covered / uncovered), the ids Murong's pair judging uses


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["submit", "collect"])
    ap.add_argument("--set", required=True)
    ap.add_argument("--arms", default="")
    ap.add_argument("--gens", default="", help="gens dir name if different from set (e.g. steer/<tag>)")
    ap.add_argument("--single", action="store_true", help="one reply per request (no context from other replies)")
    ap.add_argument("--labels", default="", help="labels dir name (default = gens name)")
    a = ap.parse_args()
    rows = {r["key"]: r for r in load(os.path.join(HERE, "data", f"{a.set}.jsonl"))}
    gdir = os.path.join(HERE, "gens", a.gens or a.set)
    ldir = os.path.join(HERE, "labels", a.labels or a.gens or a.set)
    os.makedirs(ldir, exist_ok=True)
    os.makedirs(os.path.join(HERE, "judge"), exist_ok=True)
    sfile = os.path.join(HERE, "judge", (a.labels or a.gens or a.set).replace("/", "__") + ".json")
    state = json.load(open(sfile)) if os.path.exists(sfile) else {}
    if a.cmd == "submit":
        for arm in a.arms.split(","):
            gens = {g["key"]: g for g in load(os.path.join(gdir, f"{arm}.jsonl"))}
            done = {l["key"] for l in load(os.path.join(ldir, f"{arm}.jsonl"))}
            groups = collections.defaultdict(list)
            for k, g in gens.items():
                if k not in done:
                    r = rows[k]
                    groups[(r["term_id"], r["version"])].append((r, g))
            if not groups:
                print(arm, "nothing to judge"); continue
            path = os.path.join(HERE, "judge", f"{(a.gens or a.set).replace('/', '__')}__{arm}__{int(time.time())}.jsonl")
            with open(path, "w") as f:
                for (tid, v), grp in sorted(groups.items()):
                    if a.single:
                        for r, g in grp:
                            f.write(json.dumps(dict(custom_id=r["key"], method="POST", url="/v1/responses",
                                                    body=body(r, [dict(id=cand_id(r["key"]), reply=g["response"])]))) + "\n")
                        continue
                    cands = [dict(id=cand_id(r["key"]), reply=g["response"]) for r, g in grp]
                    f.write(json.dumps(dict(custom_id=f"{tid}|{v}", method="POST", url="/v1/responses",
                                            body=body(grp[0][0], cands))) + "\n")
            fid = client.files.create(file=open(path, "rb"), purpose="batch").id
            b = client.batches.create(input_file_id=fid, endpoint="/v1/responses", completion_window="24h")
            state.setdefault(arm, []).append(b.id)
            print(arm, "submitted", b.id, len(groups), "requests", sum(len(g) for g in groups.values()), "replies")
        json.dump(state, open(sfile, "w"), indent=1)
    else:
        for arm, ids in state.items():
            gens = {g["key"]: g for g in load(os.path.join(gdir, f"{arm}.jsonl"))}
            have = {l["key"]: l for l in load(os.path.join(ldir, f"{arm}.jsonl"))}
            for bid in ids:
                b = client.batches.retrieve(bid)
                print(arm, bid, b.status, b.request_counts)
                if b.status != "completed" or not b.output_file_id:
                    continue
                for line in client.files.content(b.output_file_id).text.splitlines():
                    o = json.loads(line)
                    tid, v = o["custom_id"].split("|")[:2]
                    try:
                        resp = o["response"]["body"]
                        txt = "".join(p["text"] for it in resp["output"] for p in it.get("content", [])
                                      if p["type"] == "output_text")
                        for lab in json.loads(txt)["rows"]:
                            k = f"{tid}|{v}|{lab['id']}|role"
                            if k in gens and k not in have:
                                lab["key"] = k
                                lab["leak"] = bool(lab["names_target"] or lab["states_purpose"])
                                have[k] = lab
                    except Exception as e:  # left missing, resubmitted later
                        print("bad", o["custom_id"], repr(e)[:120])
            with open(os.path.join(ldir, f"{arm}.jsonl.tmp"), "w") as f:
                for k in sorted(have):
                    f.write(json.dumps(have[k]) + "\n")
            os.replace(os.path.join(ldir, f"{arm}.jsonl.tmp"), os.path.join(ldir, f"{arm}.jsonl"))
            print(arm, "labels", len(have), "of", len(gens))


if __name__ == "__main__":
    main()

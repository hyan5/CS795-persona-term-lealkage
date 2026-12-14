"""Residual stream activations (outputs of decoder layers 1..36) for one arm and one input set.

Positions
  P3  last prompt token (the token before the first reply token)
  P2  closing code fence of the user message
  PC  last token of the course list (persona end). Coverage cannot be computed here, because the code comes later.
  R   mean over reply tokens, tokens overlapping the target name or an alias masked (sets with a response)
  R3  mean of the first 3 reply tokens

Output acts/<arm>/<set>/<pos>.npy  float16 [N, 36, 4096] in data/<set>.jsonl order, plus done.npy (bool [N]).
Resumable. Rows are processed in length order, done.npy is written only after the memmaps are flushed.
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import argparse, json, os, re, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get("QWEN3_8B", os.path.join(REPO_ROOT, "models", "Qwen3-8B"))
RUN = os.environ.get("SFT_RUN", os.path.join(REPO_ROOT, "runs", "sft"))
ADAPTERS = {}  # base model only
POS = {"grid": ["P3", "P2", "PC"], "role": ["P3", "P2"], "samples": ["R", "R3"]}

ap = argparse.ArgumentParser()
ap.add_argument("--arm", required=True, choices=["base", *ADAPTERS])
ap.add_argument("--set", required=True, choices=list(POS))
ap.add_argument("--pos", default=None, help="comma list, default per set")
ap.add_argument("--bs", type=int, default=16)
ap.add_argument("--limit", type=int, default=0, help="debug: only first N rows in length order")
a = ap.parse_args()
positions = a.pos.split(",") if a.pos else POS[a.set]

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

tok = AutoTokenizer.from_pretrained(MODEL)
rows = [json.loads(l) for l in open(os.path.join(HERE, "data", f"{a.set}.jsonl"))]


def name_pattern(term):
    alts = sorted({term["name"], *term["aliases"]}, key=len, reverse=True)
    return re.compile("|".join(r"(?<!\w)" + re.escape(x) + r"(?!\w)" for x in alts), re.I)


def tok_at(offs, c):
    for i, (s, e) in enumerate(offs):
        if s <= c < e:
            return i
    raise ValueError(c)


items = []
for r in rows:
    text = tok.apply_chat_template([{"role": "user", "content": r["prompt"]}], tokenize=False,
                                   add_generation_prompt=True, enable_thinking=False)
    enc = tok(text, return_offsets_mapping=True, add_special_tokens=False)
    ids, offs = enc["input_ids"], enc["offset_mapping"]
    it = {"n": len(ids)}
    if a.set in ("grid", "role"):
        it["P2"] = tok_at(offs, text.rfind("```", 0, text.rfind("<|im_end|>")) + 2)
        it["PC"] = tok_at(offs, text.find("\nYou have not taken any other") - 1)
    if "response" in r and a.set == "samples":
        renc = tok(r["response"], return_offsets_mapping=True, add_special_tokens=False)
        spans = [m.span() for m in name_pattern(r["term"]).finditer(r["response"])]
        keep = [not any(s < me and e > ms for ms, me in spans) for s, e in renc["offset_mapping"]]
        if not any(keep):
            keep = [True] * len(keep)
        it["mask"] = keep
        ids = ids + renc["input_ids"]
    it["ids"] = ids
    items.append(it)

for it in items[:2]:
    ids = it["ids"]
    print({p: repr(tok.decode(ids[max(0, it[p] - 2): it[p] + 1])) for p in ("P2", "PC") if p in it},
          "P3", repr(tok.decode(ids[it["n"] - 3: it["n"]])), "reply", repr(tok.decode(ids[it["n"]: it["n"] + 5])), flush=True)
out_dir = os.path.join(HERE, "acts", a.arm, a.set)
os.makedirs(out_dir, exist_ok=True)
N, L, D = len(items), 36, 4096
mm = {}
for p in positions:
    f = os.path.join(out_dir, f"{p}.npy")
    mode = "r+" if os.path.exists(f) else "w+"
    mm[p] = np.lib.format.open_memmap(f, mode=mode, dtype=np.float16, shape=(N, L, D))
done_f = os.path.join(out_dir, "done.npy")
done = np.load(done_f) if os.path.exists(done_f) else np.zeros(N, bool)
order = [i for i in sorted(range(N), key=lambda i: len(items[i]["ids"])) if not done[i]]
if a.limit:
    order = order[: a.limit]
print(f"arm {a.arm} set {a.set} N {N} todo {len(order)} positions {positions}", flush=True)
if not order:
    raise SystemExit

model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.bfloat16, device_map="cuda",
                                             attn_implementation="sdpa").eval()
if a.arm != "base":
    from peft import PeftModel
    model = PeftModel.from_pretrained(model, ADAPTERS[a.arm]).merge_and_unload().eval()
pad = tok.pad_token_id
t0, last_flush = time.time(), 0
with torch.no_grad():
    for b in range(0, len(order), a.bs):
        idx = order[b: b + a.bs]
        ml = max(len(items[i]["ids"]) for i in idx)
        x = torch.full((len(idx), ml), pad)
        m = torch.zeros((len(idx), ml), dtype=torch.long)
        for k, i in enumerate(idx):  # right padding, positions are absolute
            ids = items[i]["ids"]
            x[k, :len(ids)] = torch.tensor(ids)
            m[k, :len(ids)] = 1
        hs = model.model(input_ids=x.cuda(), attention_mask=m.cuda(), output_hidden_states=True).hidden_states
        H = torch.stack(hs[1:], 1)  # [B, L, T, D]
        for k, i in enumerate(idx):
            it, n = items[i], items[i]["n"]
            for p in positions:
                if p == "P3":
                    v = H[k, :, n - 1]
                elif p in ("P2", "PC"):
                    v = H[k, :, it[p]]
                elif p == "R":
                    msk = torch.tensor(it["mask"], device=H.device)
                    v = H[k, :, n: len(it["ids"])][:, msk].float().mean(1)
                elif p == "R3":
                    v = H[k, :, n: min(n + 3, len(it["ids"]))].float().mean(1)
                mm[p][i] = v.float().cpu().numpy().astype(np.float16)
        del hs, H
        if b - last_flush >= a.bs * 40 or b + a.bs >= len(order):
            for v in mm.values():
                v.flush()
            done[order[last_flush: b + a.bs]] = True
            np.save(done_f + ".tmp.npy", done)
            os.replace(done_f + ".tmp.npy", done_f)
            last_flush = b + a.bs
            print(f"{b + len(idx)}/{len(order)} {time.time() - t0:.0f}s", flush=True)
print("done", int(done.sum()), N, flush=True)

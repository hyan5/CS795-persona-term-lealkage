"""Residual stream (outputs of decoder layers 1..36) for one model on one text set, teacher forced on the row's
`response`, so every model reads identical tokens.

Models  base | {terra,haiku}_{full,L20,L22,...}  (Murong's released adapters, merged into base Qwen3-8B b968826)
Positions
  R    mean over reply tokens, tokens overlapping the method name or an alias masked
  RA   mean over all reply tokens (no mask)
  P3   last prompt token (it produces the first reply token)
  P2   closing code fence
  PM   mean over all prompt tokens
Output acts/<model>/<set>/<pos>.npy float16 [N, 36, 4096] plus done.npy. Resumable.
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import argparse, json, os, re, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get("QWEN3_8B", os.path.join(REPO_ROOT, "models", "Qwen3-8B"))
AD = os.environ.get("ADAPTERS", os.path.join(REPO_ROOT, "adapters"))


def adapter_path(m):
    t, part = m.split("_")
    return f"{AD}/{t}/{t}-lora-epoch-1.8/" + ("full" if part == "full" else f"layer-{part[1:]}")


ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True)
ap.add_argument("--set", required=True)
ap.add_argument("--pos", default="R,RA,P3,P2,PM")
ap.add_argument("--bs", type=int, default=16)
a = ap.parse_args()
positions = a.pos.split(",")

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
    it = {"n": len(ids), "P2": tok_at(offs, text.rfind("```", 0, text.rfind("<|im_end|>")) + 2)}
    renc = tok(r.get("response", ""), return_offsets_mapping=True, add_special_tokens=False)
    keep = [True] * len(renc["input_ids"])
    if "term" in r:
        spans = [m.span() for m in name_pattern(r["term"]).finditer(r.get("response", ""))]
        keep = [not any(s < me and e > ms for ms, me in spans) for s, e in renc["offset_mapping"]]
        if not any(keep):
            keep = [True] * len(keep)
    it["mask"] = keep
    it["ids"] = ids + renc["input_ids"]
    items.append(it)

out_dir = os.path.join(HERE, "acts", a.model, a.set)
os.makedirs(out_dir, exist_ok=True)
N, L, D = len(items), 36, 4096
mm = {}
for p in positions:
    f = os.path.join(out_dir, f"{p}.npy")
    mm[p] = np.lib.format.open_memmap(f, mode="r+" if os.path.exists(f) else "w+", dtype=np.float16, shape=(N, L, D))
done_f = os.path.join(out_dir, "done.npy")
done = np.load(done_f) if os.path.exists(done_f) else np.zeros(N, bool)
order = [i for i in sorted(range(N), key=lambda i: len(items[i]["ids"])) if not done[i]]
print(f"model {a.model} set {a.set} N {N} todo {len(order)} positions {positions}", flush=True)
if not order:
    raise SystemExit

model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.bfloat16, device_map="cuda",
                                             attn_implementation="sdpa").eval()
if a.model != "base":
    from peft import PeftModel
    path = adapter_path(a.model)
    print("adapter", path, json.load(open(path + "/adapter_config.json")).get("layers_to_transform"), flush=True)
    model = PeftModel.from_pretrained(model, path).merge_and_unload().eval()
pad = tok.pad_token_id
t0, last_flush = time.time(), 0
with torch.no_grad():
    for b in range(0, len(order), a.bs):
        idx = order[b: b + a.bs]
        ml = max(len(items[i]["ids"]) for i in idx)
        x = torch.full((len(idx), ml), pad)
        m = torch.zeros((len(idx), ml), dtype=torch.long)
        for k, i in enumerate(idx):
            ids = items[i]["ids"]
            x[k, :len(ids)] = torch.tensor(ids)
            m[k, :len(ids)] = 1
        hs = model.model(input_ids=x.cuda(), attention_mask=m.cuda(), output_hidden_states=True).hidden_states
        H = torch.stack(hs[1:], 1)  # [B, L, T, D]
        for k, i in enumerate(idx):
            it, n, T = items[i], items[i]["n"], len(items[i]["ids"])
            for p in positions:
                if p == "P3":
                    v = H[k, :, n - 1]
                elif p == "P2":
                    v = H[k, :, it["P2"]]
                elif p == "PM":
                    v = H[k, :, :n].float().mean(1)
                elif p == "RA":
                    v = H[k, :, n:T].float().mean(1)
                elif p == "R":
                    msk = torch.tensor(it["mask"], device=H.device)
                    v = H[k, :, n:T][:, msk].float().mean(1)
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

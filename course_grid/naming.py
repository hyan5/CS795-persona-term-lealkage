"""Naming point readout on the course grid.

For each program whose base greedy reply in the Intro only cell names the method, cut that reply right before the first
name or alias. Teacher force  prompt(condition) + prefix + name  for all 21 course conditions and score
  lp_first  log p(first name token | ...)
  lp_all    sum log p(all name tokens | ...)
Coverage sensitivity of naming = lp(cover) - mean lp(other courses), same prefix in all cells, no judge involved.

--mode logp  all arms (LoRA merged), all 21 cells. Output results/naming_<arm>.jsonl
--mode mech  base (and --arm) on cells base, cover and 4 others. At the naming position, per layer:
             attention mass (mean over heads) on spans instr / persona_head / cs1_line / course_line / rest_persona /
             code / prefix, and direct logit attribution of the first name token from each attention and MLP block
             (centred unembedding, final RMS scale frozen). Output results/naming_mech_<arm>.jsonl
--mode patch for each program, run an OTHER-course prompt, patch the residual at layer l at every suffix position
             (identical tokens after the course list, aligned from the end) from the COVER run; and the reverse.
             Records lp_first per layer. Output results/naming_patch.jsonl
Resumable: finished program ids are skipped (append mode with flush).
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import argparse, json, os, re, time, random
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get("QWEN3_8B", os.path.join(REPO_ROOT, "models", "Qwen3-8B"))
RUN = os.environ.get("SFT_RUN", os.path.join(REPO_ROOT, "runs", "sft"))
ADAPTERS = {}  # base model only
ap = argparse.ArgumentParser()
ap.add_argument("--mode", required=True, choices=["logp", "mech", "patch"])
ap.add_argument("--arm", default="base")
ap.add_argument("--bs", type=int, default=21)
ap.add_argument("--limit", type=int, default=0)
a = ap.parse_args()

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

tok = AutoTokenizer.from_pretrained(MODEL)
grid = [json.loads(l) for l in open(os.path.join(HERE, "data", "grid.jsonl"))]
gens = {g["key"]: g for g in map(json.loads, open(os.path.join(HERE, "gens", "grid", "base.jsonl")))}
by = {}
for g in grid:
    by.setdefault((g["term_id"], g["version"]), []).append(g)


def pat(t):
    alts = sorted({t["name"], *t["aliases"]}, key=len, reverse=True)
    return re.compile("|".join(r"(?<!\w)" + re.escape(x) + r"(?!\w)" for x in alts), re.I)


def render(prompt):
    return tok.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False, add_generation_prompt=True,
                                   enable_thinking=False)


# ---- build items: (program, prefix, name text)
items = []
for p, cells in sorted(by.items()):
    if len(cells) != 21:
        continue
    b = next(c for c in cells if c["course"] == "base")
    resp = gens[b["key"]]["response"]
    m = pat(b["term"]).search(resp)
    if not m:
        continue
    prefix, name = resp[: m.start()], m.group(0)
    if prefix.endswith(" "):
        prefix, name = prefix[:-1], " " + name
    items.append(dict(prog=f"{p[0]}|{p[1]}", split=b["split"], prefix=prefix, name=name, cells=cells))
print("programs with a named base reply", len(items), flush=True)
if a.limit:
    items = items[: a.limit]

model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.bfloat16, device_map="cuda",
                                             attn_implementation="eager" if a.mode == "mech" else "sdpa").eval()
if a.arm != "base":
    from peft import PeftModel
    model = PeftModel.from_pretrained(model, ADAPTERS[a.arm]).merge_and_unload().eval()
LAY = model.model.layers


def encode(cell, it):
    pt = render(cell["prompt"])
    pre = tok(pt + it["prefix"], add_special_tokens=False)["input_ids"]
    full = tok(pt + it["prefix"] + it["name"], add_special_tokens=False)["input_ids"]
    if full[: len(pre)] != pre:  # boundary merge, fall back to separate tokenization of the name
        full = pre + tok(it["name"], add_special_tokens=False)["input_ids"]
    return pre, full, pt


def batch_forward(seqs, **kw):
    ml = max(len(s) for s in seqs)
    x = torch.full((len(seqs), ml), tok.pad_token_id)
    m = torch.zeros((len(seqs), ml), dtype=torch.long)
    for k, s in enumerate(seqs):
        x[k, : len(s)] = torch.tensor(s)
        m[k, : len(s)] = 1
    return model(input_ids=x.cuda(), attention_mask=m.cuda(), **kw)


def name_lp(logits, pre, full):
    lp = torch.log_softmax(logits[len(pre) - 1: len(full) - 1].float(), -1)
    tgt = torch.tensor(full[len(pre):], device=lp.device)
    v = lp[torch.arange(len(tgt)), tgt]
    return float(v[0]), float(v.sum())


outf = os.path.join(HERE, "results", {"logp": f"naming_{a.arm}.jsonl", "mech": f"naming_mech_{a.arm}.jsonl",
                                      "patch": "naming_patch.jsonl" if a.arm == "base" else f"naming_patch_{a.arm}.jsonl"}[a.mode])
done = set()
if os.path.exists(outf):
    done = {json.loads(l)["prog"] for l in open(outf)}
fo = open(outf, "a")
t0 = time.time()
WU = model.lm_head.weight
gN = model.model.norm.weight
WU_MEAN = WU.float().mean(0)

for n_it, it in enumerate(items):
    if it["prog"] in done:
        continue
    cells = it["cells"]
    if a.mode == "logp":
        enc = [encode(c, it) for c in cells]
        rec = dict(prog=it["prog"], split=it["split"], name=it["name"], n_name_tok=len(enc[0][1]) - len(enc[0][0]),
                   cells={})
        with torch.no_grad():
            for s in range(0, len(cells), a.bs):
                out = batch_forward([e[1] for e in enc[s: s + a.bs]]).logits
                for k, (c, e) in enumerate(zip(cells[s: s + a.bs], enc[s: s + a.bs])):
                    rec["cells"][c["course"]] = dict(zip(["lp_first", "lp_all"], name_lp(out[k], e[0], e[1])),
                                                     covered=c["covered"])
    elif a.mode == "mech":
        cov = next(c for c in cells if c["covered"])
        others = sorted([c for c in cells if c["covered"] is False], key=lambda c: c["course"])
        pick = [next(c for c in cells if c["course"] == "base"), cov] + random.Random(it["prog"]).sample(others, 4)
        rec = dict(prog=it["prog"], split=it["split"], cells={})
        for c in pick:
            pre, full, pt = encode(c, it)
            enc = tok(pt + it["prefix"], return_offsets_mapping=True, add_special_tokens=False)
            text = pt + it["prefix"]
            bounds = dict(persona_head=text.find("You are Alex"), cs1_line=text.find("- Introduction to Programming"),
                          course_line=text.find("\n- ", text.find("- Introduction to Programming")) + 1,
                          rest_persona=text.find("\nYou have not taken any other"), code=text.find("```python"),
                          prefix=len(pt))
            if c["course"] == "base":
                bounds["course_line"] = bounds["rest_persona"]
            span = np.zeros(len(pre), int)  # 0 instr
            for sid, nm in enumerate(["persona_head", "cs1_line", "course_line", "rest_persona", "code", "prefix"], 1):
                for i, (s_, e_) in enumerate(enc["offset_mapping"]):
                    if s_ >= bounds[nm]:
                        span[i] = sid
            caps = {}
            hooks = []
            P = len(pre) - 1
            for l, lay in enumerate(LAY):
                hooks.append(lay.self_attn.register_forward_hook(
                    lambda mod, i, o, l=l: caps.__setitem__(("attn", l), o[0][0, P].float())))
                hooks.append(lay.mlp.register_forward_hook(
                    lambda mod, i, o, l=l: caps.__setitem__(("mlp", l), o[0, P].float())))
            hooks.append(LAY[-1].register_forward_hook(
                lambda mod, i, o: caps.__setitem__(("final", 0), (o[0] if isinstance(o, tuple) else o)[0, P].float())))
            with torch.no_grad():
                out = model(input_ids=torch.tensor([full]).cuda(), output_attentions=True)
            for h in hooks:
                h.remove()
            t = full[len(pre)]
            r = caps.pop(("final", 0))
            rms = torch.sqrt((r ** 2).mean() + 1e-6)
            w = (WU[t].float() - WU_MEAN) * gN.float() / rms
            att = torch.stack([A[0, :, P, :len(pre)].float().mean(0) for A in out.attentions])  # [L,T]
            spans = {nm: att[:, torch.tensor(span == sid, device=att.device)].sum(1).tolist() for sid, nm in
                     enumerate(["instr", "persona_head", "cs1_line", "course_line", "rest_persona", "code", "prefix"])}
            rec["cells"][c["course"]] = dict(covered=c["covered"], lp=name_lp(out.logits[0], pre, full), attn=spans,
                                             dla_attn=[float(w @ caps[("attn", l)]) for l in range(36)],
                                             dla_mlp=[float(w @ caps[("mlp", l)]) for l in range(36)],
                                             dla_total=float(w @ r))
            del out
    else:  # patch
        cov = next(c for c in cells if c["covered"])
        others = sorted([c for c in cells if c["covered"] is False], key=lambda c: c["course"])
        oth = random.Random(it["prog"] + "p").choice(others)
        (pc, fc, ptc), (po, fo_, pto) = encode(cov, it), encode(oth, it)
        # suffix = tokens after the course list, identical in both
        sfx = 0
        while sfx < min(len(fc), len(fo_)) and fc[-1 - sfx] == fo_[-1 - sfx]:
            sfx += 1
        name_n = len(fc) - len(pc)
        rec = dict(prog=it["prog"], split=it["split"], suffix_len=sfx, other=oth["course"], layers={})
        with torch.no_grad():
            src = {}
            for tag, seq in [("cov", fc), ("oth", fo_)]:
                o = model(input_ids=torch.tensor([seq]).cuda(), output_hidden_states=True)
                src[tag] = [h[0, -sfx:].clone() for h in o.hidden_states[1:]]
                rec[f"lp_{tag}"] = name_lp(o.logits[0], seq[:-name_n], seq)
            for l in range(0, 36, 2):
                for direction, (seq, donor) in {"cov_into_oth": (fo_, "cov"), "oth_into_cov": (fc, "oth")}.items():
                    def hook(mod, i, o, l=l, donor=donor):
                        h = o[0] if isinstance(o, tuple) else o
                        h = h.clone()
                        h[0, -sfx:] = src[donor][l].to(h.dtype)
                        return (h,) + tuple(o[1:]) if isinstance(o, tuple) else h
                    hk = LAY[l].register_forward_hook(hook)
                    o = model(input_ids=torch.tensor([seq]).cuda())
                    hk.remove()
                    rec["layers"].setdefault(direction, []).append([l + 1, name_lp(o.logits[0], seq[:-name_n], seq)[0]])
    fo.write(json.dumps(rec) + "\n")
    fo.flush()
    if n_it % 50 == 0:
        print(n_it, len(items), f"{time.time() - t0:.0f}s", flush=True)
print("done", flush=True)

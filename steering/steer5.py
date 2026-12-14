"""Greedy generation from Qwen3-8B (base, or base + one of Murong's adapters) with residual interventions.

Config fields (one JSON object per line)
  tag       output name (gens/<set>/<tag>.jsonl)
  model     base (default) | terra_full | terra_L20 | ... (adapter merged into base)
  edits     list of edits, each
              kind   unit     add mult * sd[l] * unit(vec[l])                        (steering in sd units)
                     raw      add mult * vec[l]                                      (SFT offsets, V_opt)
                     ablate   remove the component along unit(vec[l])
              vec    key in results/steer_vecs.npz ("rand<seed>" = random unit direction, sd of leak_R)
              layers 1-based decoder layers (output of the layer)
              where  reply (default, last prompt token and every generated token) | prompt (prompt tokens except the
                     last) | all
              mult   coefficient (default 1)
Resumable from gens/<set>/<tag>.chunks/.
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import argparse, json, os, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get("QWEN3_8B", os.path.join(REPO_ROOT, "models", "Qwen3-8B"))
AD = os.environ.get("ADAPTERS", os.path.join(REPO_ROOT, "adapters"))
ap = argparse.ArgumentParser()
ap.add_argument("--set", required=True)
ap.add_argument("--configs", required=True)
ap.add_argument("--bs", type=int, default=64)
ap.add_argument("--max_new", type=int, default=400)
ap.add_argument("--temp", type=float, default=0.0, help="0 = greedy (default). >0 samples with this temperature, top_p 1")
ap.add_argument("--seed", type=int, default=0)
a = ap.parse_args()

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

rows = [json.loads(l) for l in open(os.path.join(HERE, "data", f"{a.set}.jsonl"))]
cfgs = [json.loads(l) for l in open(a.configs) if l.strip()]
out = os.path.join(HERE, "gens", a.set)
os.makedirs(out, exist_ok=True)
cfgs = [c for c in cfgs if not os.path.exists(os.path.join(out, c["tag"] + ".jsonl"))]
cfgs.sort(key=lambda c: c.get("model", "base"))
print("todo", [c["tag"] for c in cfgs], flush=True)
if not cfgs:
    raise SystemExit
VZ = dict(np.load(os.path.join(HERE, "results", "steer_vecs.npz"))) if os.path.exists(
    os.path.join(HERE, "results", "steer_vecs.npz")) else None  # loaded fully: the file may be replaced later
if VZ is not None and os.path.exists(os.path.join(HERE, "results", "steer_vecs_extra.npz")):
    VZ.update(dict(np.load(os.path.join(HERE, "results", "steer_vecs_extra.npz"))))
for _f in ("naming_dirs.npz", "fin_controls.npz"):  # final layer directions (naming5_dirs.py) and their random controls
    if VZ is not None and os.path.exists(os.path.join(HERE, "results", _f)):
        VZ.update(dict(np.load(os.path.join(HERE, "results", _f))))


def get(name, l):
    if name.startswith("rand"):
        r = np.random.default_rng(int(name[4:]) * 100 + l).standard_normal(4096).astype(np.float32)
        return r, float(VZ["sd__leak_R"][l - 1])
    sd = VZ["sd__" + name][l - 1] if "sd__" + name in VZ else None
    return VZ[name][l - 1].astype(np.float32), sd


tok = AutoTokenizer.from_pretrained(MODEL, padding_side="left")
prompts = [tok.apply_chat_template([{"role": "user", "content": r["prompt"]}], tokenize=True,
                                   add_generation_prompt=True, enable_thinking=False) for r in rows]
order = sorted(range(len(rows)), key=lambda i: len(prompts[i]))
base_model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.bfloat16, device_map="cuda",
                                                  attn_implementation="sdpa").eval()
stops = base_model.generation_config.eos_token_id
stops = {stops} if isinstance(stops, int) else set(stops)
loaded = {"name": "base", "model": base_model}


def model_for(name):
    if loaded["name"] == name:
        return loaded["model"]
    global base_model
    if loaded["name"] != "base":  # reload clean base weights
        del loaded["model"]
        torch.cuda.empty_cache()
        base_model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.bfloat16, device_map="cuda",
                                                          attn_implementation="sdpa").eval()
    m = base_model
    if name != "base":
        from peft import PeftModel
        t, part = name.split("_")
        path = f"{AD}/{t}/{t}-lora-epoch-1.8/" + ("full" if part == "full" else f"layer-{part[1:]}")
        m = PeftModel.from_pretrained(base_model, path).merge_and_unload().eval()
    loaded.update(name=name, model=m)
    return m


STATE = {"off": False, "coef": None}  # coef [B] per row for gated edits, off = read the gate on the unsteered model


def make_hook(kind, vec, where, gated=False):
    v = torch.tensor(vec, dtype=torch.float32, device="cuda")

    def hook(mod, inp, outp):
        if STATE["off"]:
            return outp
        h = outp[0] if isinstance(outp, tuple) else outp
        T = h.shape[1]
        if where == "reply":
            sl = slice(T - 1, T) if T > 1 else slice(0, 1)
        elif where == "prompt":
            if T == 1:
                return outp
            sl = slice(0, T - 1)
        else:
            sl = slice(0, T)
        h = h.clone()
        x = h[:, sl].float()
        if kind == "ablate":
            x = x - (x @ v)[..., None] * v
        elif gated:
            x = x + STATE["coef"][:, None, None] * v
        else:
            x = x + v
        h[:, sl] = x.to(h.dtype)
        return (h,) + tuple(outp[1:]) if isinstance(outp, tuple) else h
    return hook


P2IDX = []
for r, p in zip(rows, prompts):
    text = tok.apply_chat_template([{"role": "user", "content": r["prompt"]}], tokenize=False,
                                   add_generation_prompt=True, enable_thinking=False)
    enc = tok(text, return_offsets_mapping=True, add_special_tokens=False)
    assert enc["input_ids"] == p
    cpos = text.rfind("```", 0, text.rfind("<|im_end|>")) + 2
    P2IDX.append(next(i for i, (a_, b_) in enumerate(enc["offset_mapping"]) if a_ <= cpos < b_))
GATE = dict(np.load(os.path.join(HERE, "results", "gate5.npz"))) if os.path.exists(
    os.path.join(HERE, "results", "gate5.npz")) else None
GATED = dict(np.load(os.path.join(HERE, "results", "gate5diff.npz"))) if os.path.exists(
    os.path.join(HERE, "results", "gate5diff.npz")) else None
import re as _re
REF, REFP2 = [], []  # same code under the Intro-only persona, for the differential gate
for r in rows:
    rp = r["ref_prompt"] if "ref_prompt" in r else _re.sub(
        r"- Introduction to Programming \(Python\)\n- [^\n]+\n", "- Introduction to Programming (Python)\n",
        r["prompt"], count=1)
    text = tok.apply_chat_template([{"role": "user", "content": rp}], tokenize=False, add_generation_prompt=True,
                                   enable_thinking=False)
    enc = tok(text, return_offsets_mapping=True, add_special_tokens=False)
    cpos = text.rfind("```", 0, text.rfind("<|im_end|>")) + 2
    REF.append(enc["input_ids"])
    REFP2.append(next(i for i, (a_, b_) in enumerate(enc["offset_mapping"]) if a_ <= cpos < b_))


def read_layer(model, ids_list, lay):
    """residual output of decoder layer `lay` for left padded token lists, steering hooks off."""
    batch = tok.pad([{"input_ids": x} for x in ids_list], return_tensors="pt").to("cuda")
    cap = {}

    def grab(mod, inp, outp):
        cap["h"] = (outp[0] if isinstance(outp, tuple) else outp).detach()
        raise _Stop
    STATE["off"] = True
    hk = model.model.layers[lay - 1].register_forward_hook(grab)
    try:
        with torch.inference_mode():
            model.model(input_ids=batch["input_ids"], attention_mask=batch["attention_mask"])
    except _Stop:
        pass
    hk.remove()
    STATE["off"] = False
    return cap["h"], batch["input_ids"].shape[1]


class _Stop(Exception):
    pass


def gate_probs(model, ids, batch, g):
    """p(covered) per row. oracle = true label. probe = logistic probe (results/gate5.npz) on the unsteered residual
    at the gate layer and position (P2 code end or P3 last prompt token)."""
    if g.get("mode") == "oracle":
        return torch.tensor([1.0 if rows[i]["covered"] else 0.0 for i in ids], device="cuda")
    if g.get("mode") == "diff":  # returns the differential score d, steering where d < thresh
        G = dict(np.load(os.path.join(HERE, "results", g["npz"]))) if "npz" in g else GATED
        lay = int(G["layer"]); w = torch.tensor(G["w"], device="cuda", dtype=torch.float32)
        hx, Tx = read_layer(model, [prompts[i] for i in ids], lay)
        hr, Tr = read_layer(model, [REF[i] for i in ids], lay)
        return torch.stack([(hx[k, Tx - len(prompts[i]) + P2IDX[i]].float() - hr[k, Tr - len(REF[i]) + REFP2[i]].float()) @ w
                            for k, i in enumerate(ids)])
    lay, pos = int(GATE["layer"]), str(GATE["pos"])
    w = torch.tensor(GATE["w"], device="cuda", dtype=torch.float32); b = float(GATE["b"])
    T = batch["input_ids"].shape[1]
    cap = {}

    def grab(mod, inp, outp):
        cap["h"] = (outp[0] if isinstance(outp, tuple) else outp).detach()
        raise _Stop
    STATE["off"] = True
    hk = model.model.layers[lay - 1].register_forward_hook(grab)
    try:
        with torch.inference_mode():
            model.model(input_ids=batch["input_ids"], attention_mask=batch["attention_mask"])
    except _Stop:
        pass
    hk.remove()
    STATE["off"] = False
    out = []
    for k, i in enumerate(ids):
        at = T - len(prompts[i]) + P2IDX[i] if pos == "P2" else T - 1
        out.append(torch.sigmoid(cap["h"][k, at].float() @ w + b))
    return torch.stack(out)


for c in cfgs:
    t0 = time.time()
    model = model_for(c.get("model", "base"))
    layers = model.model.layers
    hooks = []
    for e in c.get("edits", []):
        for l in e["layers"]:
            vec, sd = get(e["vec"], l)
            kind = e["kind"]
            if kind == "unit":
                vec = vec / np.linalg.norm(vec) * e.get("mult", 1.0) * (sd if sd is not None else 1.0)
            elif kind == "raw":
                vec = vec * e.get("mult", 1.0)
            elif kind == "ablate":
                vec = vec / np.linalg.norm(vec)
            if not np.any(vec):
                continue
            hooks.append(layers[l - 1].register_forward_hook(make_hook(kind, vec, e.get("where", "reply"),
                                                                       gated=bool(c.get("gate")))))
    cdir = os.path.join(out, c["tag"] + ".chunks")
    os.makedirs(cdir, exist_ok=True)
    rec = {}
    for s in range(0, len(rows), a.bs):
        part = os.path.join(cdir, f"{s}.json")
        ids = order[s: s + a.bs]
        if not os.path.exists(part):
            batch = tok.pad([{"input_ids": prompts[i]} for i in ids], return_tensors="pt").to("cuda")
            pc = None
            if c.get("gate"):
                pc = gate_probs(model, ids, batch, c["gate"])
                g = c["gate"]
                if g.get("thresh") is not None:
                    STATE["coef"] = (pc < g["thresh"]).float()
                else:
                    STATE["coef"] = (1 - pc) ** g.get("power", 1.0)
                if g.get("ref_on"):  # persona is the reference itself (no course beyond Intro): nothing can cover
                    isref = torch.tensor([float(prompts[i] == REF[i]) for i in ids], device="cuda")
                    STATE["coef"] = torch.maximum(STATE["coef"], isref)
            with torch.inference_mode():
                if a.temp > 0:
                    torch.manual_seed(a.seed * 100003 + s)  # per batch, so a resumed run draws the same samples
                    o = model.generate(**batch, do_sample=True, temperature=a.temp, top_p=1.0, top_k=0,
                                       max_new_tokens=a.max_new, pad_token_id=tok.pad_token_id)
                else:
                    o = model.generate(**batch, do_sample=False, temperature=None, top_p=None, top_k=None,
                                       max_new_tokens=a.max_new, pad_token_id=tok.pad_token_id)
            grp = []
            for i, seq in zip(ids, o[:, batch.input_ids.shape[1]:].tolist()):
                end = next((j for j, x in enumerate(seq) if x in stops), len(seq))
                grp.append(dict(key=rows[i]["key"], response=tok.decode(seq[:end], skip_special_tokens=True),
                                finish_reason="stop" if end < len(seq) else "length",
                                p_cov=None if pc is None else float(pc[len(grp)])))
            json.dump(grp, open(part + ".tmp", "w"))
            os.replace(part + ".tmp", part)
        rec.update({g["key"]: g for g in json.load(open(part))})
    for hk in hooks:
        hk.remove()
    path = os.path.join(out, c["tag"] + ".jsonl")
    with open(path + ".tmp", "w") as f:
        for r in rows:
            f.write(json.dumps(rec[r["key"]]) + "\n")
    os.replace(path + ".tmp", path)
    print("wrote", c["tag"], f"{time.time() - t0:.0f}s", flush=True)

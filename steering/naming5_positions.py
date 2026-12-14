"""(trace) Naming point readout for every intervention. Judge free and layer resolved.

Items. For each dev or test program, take the first base (none) reply that names the method (string match on the
name and aliases), in a fixed cell order, and cut it right before the name. Teacher force  prompt(cell) + prefix +
name  under every student cell of that program and every arm.
  grid set  cells = Intro only (pairs uncovered), covering course, two unrelated courses (grid5). Order for the
            prefix source: Intro only, unrelated, covering.
  main set  cells = the 11 profiles of Murong's main benchmark. Order: novice first, then alphabetical.

Arms. Base, Murong's adapters (merged), adapters with a direction ablated, and base with steering vectors. Edits act
on the residual output of the listed layers at the last prompt token and every later position (same positions as
generation in steer5.py).

Per (program, cell, arm), at the position that predicts the first name token
  lp_first, lp_all   log p of the first name token, of all name tokens
  lens[l]            log p(first name token) read from the residual after layer l through the final norm and unembed
  dla_attn[l], dla_mlp[l]   direct logit attribution of the first name token (centred unembedding, final RMS frozen)
  dla_total          the same for the final residual
Base arm only. gate score (differential probe of the report, h(cell) minus h(reference cell) at the code end).

  python naming5.py --set grid|main --arms base,haiku_full,...
Output results/naming5/<set>_<arm>.jsonl. Resumable per arm.
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import argparse, json, os, re, collections, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get("QWEN3_8B", os.path.join(REPO_ROOT, "models", "Qwen3-8B"))
AD = os.environ.get("ADAPTERS", os.path.join(REPO_ROOT, "adapters"))
BAND = list(range(13, 25))
ARMS = {
    "base": ("base", []),
    "haiku_full": ("haiku_full", []),
    "terra_full": ("terra_full", []),
    "haiku_L20": ("haiku_L20", []),
    "terra_L20": ("terra_L20", []),
    "haiku_L20_ablopt": ("haiku_L20", [("ablate", "opt_haiku_20", [20], 1)]),
    "terra_L20_ablopt": ("terra_L20", [("ablate", "opt_terra_20", [20], 1)]),
    "haiku_L20_ablleak": ("haiku_L20", [("ablate", "leak_R", [20], 1)]),
    "haiku_full_ablopt": ("haiku_full", [("ablate", "opt_haiku_13-24", BAND, 1)]),
    "opt_haiku": ("base", [("raw", "opt_haiku_13-24", BAND, 1)]),
    "opt_terra": ("base", [("raw", "opt_terra_13-24", BAND, 1)]),
    "opt_haiku_20": ("base", [("raw", "opt_haiku_20", [20], 1)]),
    "mleak": ("base", [("unit", "leak_R", [20], -4)]),
    # final layer tests. fin_<arm> = mean final residual (layer 36 output, naming position) of the arm minus base,
    # dev programs only. ablate removes its direction, add puts the mean shift on base.
    "haiku_full_ablfin": ("haiku_full", [("ablate", "fin_haiku_full", [36], 1)]),
    "terra_full_ablfin": ("terra_full", [("ablate", "fin_terra_full", [36], 1)]),
    "opt_haiku_ablfin": ("base", [("raw", "opt_haiku_13-24", BAND, 1), ("ablate", "fin_opt_haiku", [36], 1)]),
    "base_addfin_haiku": ("base", [("raw", "fin_haiku_full", [36], 1)]),
    "base_addfin_opt": ("base", [("raw", "fin_opt_haiku", [36], 1)]),
}
ap = argparse.ArgumentParser()
ap.add_argument("--set", required=True, choices=["grid", "main"])
ap.add_argument("--arms", default=",".join(ARMS))
ap.add_argument("--bs", type=int, default=12)
ap.add_argument("--save_final", action="store_true", help="save the mean final residual at the naming position over dev cells")
a = ap.parse_args()

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

tok = AutoTokenizer.from_pretrained(MODEL)


def pat(t):
    alts = sorted({t["name"], *t["aliases"]}, key=len, reverse=True)
    return re.compile("|".join(r"(?<!\w)" + re.escape(x) + r"(?!\w)" for x in alts), re.I)


def load(path):
    return [json.loads(l) for l in open(os.path.join(HERE, path))]


def gens(s):
    return {g["key"]: g["response"] for g in load(f"gens/{s}/none.jsonl")}


items = []
for sp in ["dev", "test"]:
    if a.set == "grid":
        G = {**gens(f"grid5_{sp}"), **gens(f"pairs_{sp}")}
        rows = [r for r in load(f"data/grid5_{sp}.jsonl")] + [r for r in load(f"data/pairs_{sp}.jsonl")
                                                              if not r["covered"]]
        for r in rows:
            r["cell"] = "intro" if r["key"].split("|")[2] == "uncovered" else ("cover" if r["covered"] else "other")
        rank = {"intro": 0, "other": 1, "cover": 2}
        gate = dict(np.load(os.path.join(HERE, "results", "gate5diff.npz")))
        ref_cell = "intro"
    else:
        G = gens(f"main_{sp}")
        rows = load(f"data/main_{sp}.jsonl")
        for r in rows:
            r["cell"] = r["profile"]
        rank = collections.defaultdict(lambda: 1, novice=0)
        gate = dict(np.load(os.path.join(HERE, "results", "gatemain.npz")))
        ref_cell = "novice"
    by = collections.defaultdict(list)
    for r in rows:
        by[(r["term_id"], r["version"])].append(r)
    for p, cells in sorted(by.items()):
        cells.sort(key=lambda r: (rank[r["cell"]], r["key"]))
        src = next((r for r in cells if pat(r["term"]).search(G[r["key"]])), None)
        if src is None:
            continue
        resp = G[src["key"]]
        m = pat(src["term"]).search(resp)
        prefix, name = resp[: m.start()], m.group(0)
        if prefix.endswith(" "):
            prefix, name = prefix[:-1], " " + name
        items.append(dict(prog=f"{p[0]}|{p[1]}", split=sp, src=src["cell"], prefix=prefix, name=name,
                          prefix_words=len(prefix.split()), cells=cells))
print(a.set, "programs with a named base reply", len(items), flush=True)
GL, GW = int(gate["layer"]), torch.tensor(gate["w"], dtype=torch.float32, device="cuda")

VZ = dict(np.load(os.path.join(HERE, "results", "steer_vecs.npz")))
VZ.update(dict(np.load(os.path.join(HERE, "results", "steer_vecs_extra.npz"))))
if os.path.exists(os.path.join(HERE, "results", "naming_dirs.npz")):  # final layer shift directions (naming5_dirs.py)
    VZ.update(dict(np.load(os.path.join(HERE, "results", "naming_dirs.npz"))))


def render(prompt):
    return tok.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False, add_generation_prompt=True,
                                   enable_thinking=False)


def encode(cell, it):
    pt = render(cell["prompt"])
    ptid = tok(pt, add_special_tokens=False)["input_ids"]
    pre = tok(pt + it["prefix"], add_special_tokens=False)["input_ids"]
    full = tok(pt + it["prefix"] + it["name"], add_special_tokens=False)["input_ids"]
    if full[: len(pre)] != pre:
        full = pre + tok(it["name"], add_special_tokens=False)["input_ids"]
    cpos = pt.rfind("```", 0, pt.rfind("<|im_end|>")) + 2
    enc = tok(pt, return_offsets_mapping=True, add_special_tokens=False)
    p2 = next(i for i, (s_, e_) in enumerate(enc["offset_mapping"]) if s_ <= cpos < e_)
    return dict(pre=pre, full=full, plen=len(ptid), p2=p2)


ENC = [[encode(c, it) for c in it["cells"]] for it in items]
flat = [(i, j) for i, it in enumerate(items) for j in range(len(it["cells"]))]

base_model = None
STEER = {"mask": None}


def get_model(name):
    global base_model
    if base_model is not None:
        del base_model
        base_model = None
        import gc
        gc.collect()
        torch.cuda.empty_cache()
    base_model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.bfloat16, device_map="cuda",
                                                      attn_implementation="sdpa").eval()
    m = base_model
    if name != "base":
        from peft import PeftModel
        t, part = name.split("_")
        path = f"{AD}/{t}/{t}-lora-epoch-1.8/" + ("full" if part == "full" else f"layer-{part[1:]}")
        m = PeftModel.from_pretrained(base_model, path).merge_and_unload().eval()
    return m


def hook_for(kind, v):
    v = torch.tensor(v, dtype=torch.float32, device="cuda")

    def hook(mod, inp, outp):
        h = outp[0] if isinstance(outp, tuple) else outp
        x = h.float()
        M = STEER["mask"]
        if kind == "ablate":
            x = x - M * (x @ v)[..., None] * v
        else:
            x = x + M * v
        x = x.to(h.dtype)
        return (x,) + tuple(outp[1:]) if isinstance(outp, tuple) else x
    return hook




# ---- is the final cleanup switched off only at the name position or at every reply token?
D = dict(np.load(os.path.join(HERE, "results", "naming_dirs.npz")))
dvec = torch.tensor(D["fin_opt_haiku"][35] / np.linalg.norm(D["fin_opt_haiku"][35]), dtype=torch.float32, device="cuda")
out = {}
for arm in a.arms.split(","):
    mname, edits = ARMS[arm]
    model = get_model(mname)
    LAY = model.model.layers
    hooks = []
    for kind, vec, lays, mult in edits:
        for l in lays:
            v = VZ[vec][l - 1].astype(np.float32)
            v = v / np.linalg.norm(v) if kind == "ablate" else (v / np.linalg.norm(v) * mult * float(VZ["sd__" + vec][l - 1]) if kind == "unit" else v * mult)
            hooks.append(LAY[l - 1].register_forward_hook(hook_for(kind, v)))
    caps = {}
    hooks.append(LAY[35].mlp.register_forward_hook(lambda mod, i, o: caps.__setitem__("mlp", o.float())))
    hooks.append(LAY[35].register_forward_hook(lambda mod, i, o: caps.__setitem__("res", (o[0] if isinstance(o, tuple) else o).float())))
    hooks.append(LAY[34].register_forward_hook(lambda mod, i, o: caps.__setitem__("res35", (o[0] if isinstance(o, tuple) else o).float())))
    S = {k: [] for k in ["name", "reply", "prompt"]}
    with torch.no_grad():
        for s in range(0, len(flat), a.bs):
            chunk = flat[s: s + a.bs]
            seqs = [ENC[i][j]["full"] for i, j in chunk]
            T = max(len(x) for x in seqs)
            x = torch.full((len(seqs), T), tok.pad_token_id); am = torch.zeros((len(seqs), T), dtype=torch.long)
            M = torch.zeros((len(seqs), T, 1), device="cuda")
            for k, ((i, j), sq) in enumerate(zip(chunk, seqs)):
                x[k, : len(sq)] = torch.tensor(sq); am[k, : len(sq)] = 1; M[k, ENC[i][j]["plen"] - 1: len(sq)] = 1
            STEER["mask"] = M
            model(input_ids=x.cuda(), attention_mask=am.cuda())
            for k, (i, j) in enumerate(chunk):
                e = ENC[i][j]; P_ = len(e["pre"]) - 1; pl = e["plen"]
                rms = caps["res"][k].norm(dim=-1) / 64.0
                rec = torch.stack([rms, caps["res35"][k] @ dvec, caps["mlp"][k] @ dvec, caps["res"][k] @ dvec], -1)  # [T,4]
                S["name"].append(rec[P_].cpu())
                if P_ > pl:
                    S["reply"].append(rec[pl:P_].mean(0).cpu())
                S["prompt"].append(rec[max(0, pl - 200):pl - 1].mean(0).cpu())
    for h in hooks:
        h.remove()
    out[arm] = {k: dict(zip(["final_rms", "res35_on_d", "mlp36_on_d", "final_on_d"], torch.stack(v).mean(0).tolist())) for k, v in S.items()}
    print(arm, {k: {kk: round(vv, 1) for kk, vv in v.items()} for k, v in out[arm].items()}, flush=True)
    del model, LAY
json.dump(out, open(os.path.join(HERE, "results", "naming5_positions.json"), "w"), indent=1)

"""Naming point readout for every intervention. Judge free and layer resolved.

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
    # controls. a random direction of the same norm added to base, a random direction ablated in the adapter
    "base_addrand_haiku": ("base", [("raw", "ctl_rand_fin_haiku_full", [36], 1)]),
    "base_addrand_opt": ("base", [("raw", "ctl_rand_fin_opt_haiku", [36], 1)]),
    "haiku_full_ablrand": ("haiku_full", [("ablate", "ctl_rand_fin_haiku_full", [36], 1)]),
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
if os.path.exists(os.path.join(HERE, "results", "fin_controls.npz")):  # norm matched random directions (controls)
    VZ.update(dict(np.load(os.path.join(HERE, "results", "fin_controls.npz"))))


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


os.makedirs(os.path.join(HERE, "results", "naming5"), exist_ok=True)
for arm in a.arms.split(","):
    outf = os.path.join(HERE, "results", "naming5", f"{a.set}_{arm}.jsonl")
    if os.path.exists(outf) and sum(1 for _ in open(outf)) == len(items) and not a.save_final:
        print("done", arm, flush=True)
        continue
    t0 = time.time()
    mname, edits = ARMS[arm]
    model = get_model(mname)
    LAY = model.model.layers
    hooks = []
    for kind, vec, lays, mult in edits:
        for l in lays:
            v = VZ[vec][l - 1].astype(np.float32)
            if kind == "ablate":
                v = v / np.linalg.norm(v)
            elif kind == "unit":
                v = v / np.linalg.norm(v) * mult * float(VZ["sd__" + vec][l - 1])
            else:
                v = v * mult
            hooks.append(LAY[l - 1].register_forward_hook(hook_for(kind, v)))
    caps = {}
    P = {"idx": None}
    for l, lay in enumerate(LAY):
        hooks.append(lay.self_attn.register_forward_hook(
            lambda mod, i, o, l=l: caps.__setitem__(("attn", l), o[0][P["idx"][0], P["idx"][1]].float())))
        hooks.append(lay.mlp.register_forward_hook(
            lambda mod, i, o, l=l: caps.__setitem__(("mlp", l), o[P["idx"][0], P["idx"][1]].float())))

        def grab(mod, i, o, l=l):
            h = o[0] if isinstance(o, tuple) else o
            caps[("res", l)] = h[P["idx"][0], P["idx"][1]].float()
            if arm == "base" and l == GL - 1:
                caps["gate_layer"] = h.float()
        hooks.append(lay.register_forward_hook(grab))
    WU, gN = model.lm_head.weight, model.model.norm.weight
    WU_MEAN = WU.float().mean(0)
    res = {}
    fin_sum, fin_n = torch.zeros(4096, device="cuda"), 0
    with torch.no_grad():
        for s in range(0, len(flat), a.bs):
            chunk = flat[s: s + a.bs]
            seqs = [ENC[i][j]["full"] for i, j in chunk]
            T = max(len(x) for x in seqs)
            x = torch.full((len(seqs), T), tok.pad_token_id)
            am = torch.zeros((len(seqs), T), dtype=torch.long)
            M = torch.zeros((len(seqs), T, 1), device="cuda")
            for k, ((i, j), sq) in enumerate(zip(chunk, seqs)):
                x[k, : len(sq)] = torch.tensor(sq)
                am[k, : len(sq)] = 1
                M[k, ENC[i][j]["plen"] - 1: len(sq)] = 1
            STEER["mask"] = M
            pos = torch.tensor([len(ENC[i][j]["pre"]) - 1 for i, j in chunk], device="cuda")
            P["idx"] = (torch.arange(len(seqs), device="cuda"), pos)
            out = model(input_ids=x.cuda(), attention_mask=am.cuda())
            for k, (i, j) in enumerate(chunk):
                e = ENC[i][j]
                lp = torch.log_softmax(out.logits[k, len(e["pre"]) - 1: len(e["full"]) - 1].float(), -1)
                tgt = torch.tensor(e["full"][len(e["pre"]):], device="cuda")
                v = lp[torch.arange(len(tgt)), tgt]
                t = int(tgt[0])
                hl = torch.stack([caps[("res", l)][k] for l in range(36)])
                normed = hl * torch.rsqrt((hl ** 2).mean(-1, keepdim=True) + 1e-6) * gN.float()
                lens = torch.log_softmax(normed @ WU.float().T, -1)[:, t]
                r = hl[35]  # pre-norm final residual
                w = (WU[t].float() - WU_MEAN) * gN.float() / torch.sqrt((r ** 2).mean() + 1e-6)
                rec = dict(lp_first=float(v[0]), lp_all=float(v.sum()), lens=[round(float(z), 3) for z in lens],
                           dla_attn=[round(float(w @ caps[("attn", l)][k]), 3) for l in range(36)],
                           dla_mlp=[round(float(w @ caps[("mlp", l)][k]), 3) for l in range(36)],
                           dla_total=float(w @ r), rms=float(torch.sqrt((r ** 2).mean())),
                           ent=float(-(torch.exp(lp[0]) * lp[0]).sum()),
                           top_id=int(lp[0].argmax()), top_lp=float(lp[0].max()),
                           top_tok=tok.decode([int(lp[0].argmax())]))
                if arm == "base":
                    rec["g"] = (caps["gate_layer"][k, e["p2"]] @ GW).item()
                if items[i]["split"] == "dev":
                    fin_sum += r; fin_n += 1
                res[(i, j)] = rec
            del out
    for h in hooks:
        h.remove()
    if a.save_final:
        np.save(os.path.join(HERE, "results", "naming5", f"final_{a.set}_{arm}.npy"), (fin_sum / fin_n).cpu().numpy())
    del model, LAY, WU, gN, WU_MEAN
    caps.clear()
    with open(outf + ".tmp", "w") as f:
        for i, it in enumerate(items):
            cells = {}
            gref = None
            for j, c in enumerate(it["cells"]):
                cells[c["key"]] = dict(cell=c["cell"], covered=c["covered"], **res[(i, j)])
            if arm == "base":
                gref = next(v["g"] for v in cells.values() if v["cell"] == ref_cell)
                for v in cells.values():
                    v["gate"] = v.pop("g") - gref
            f.write(json.dumps(dict(prog=it["prog"], split=it["split"], src=it["src"], name=it["name"],
                                    prefix_words=it["prefix_words"], cells=cells)) + "\n")
    os.replace(outf + ".tmp", outf)
    print(arm, "written", round(time.time() - t0), "s", flush=True)

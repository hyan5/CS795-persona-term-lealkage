"""V_opt. Murong's response-only SFT recipe (data, seed, batch order, 16 examples per step, cosine schedule with 3%
warmup, 2 epochs, checkpoint at 1.8 epochs) with the LoRA adapter replaced by one trainable vector per layer, added to
the residual stream (decoder layer output) at the positions that produce reply tokens (last prompt token onward).
Base weights frozen.

  python train_vec.py --teacher terra|haiku --layers 20 | 13-24  [--lr 2e-2]
Output vopt/<teacher>_<layers>/vec-epoch-<x>.npy [36, 4096] (zeros outside the trained layers) + log.json. Resumes.
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import argparse, json, math, os, random
import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, get_cosine_schedule_with_warmup, set_seed

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get("QWEN3_8B", os.path.join(REPO_ROOT, "models", "Qwen3-8B"))
DATA = {"terra": os.path.join(os.environ.get("SFT_RUN", os.path.join(REPO_ROOT, "runs", "sft")), "train-teacher.jsonl"),
        "haiku": os.path.join(os.environ.get("HAIKU_RUN", os.path.join(REPO_ROOT, "runs", "haiku_teacher")), "train-haiku55.jsonl")}
SEED = 20261118
BATCH, ACCUM = 4, 4
EPOCHS = tuple(format(x / 10, ".1f") for x in range(2, 21, 2))

ap = argparse.ArgumentParser()
ap.add_argument("--teacher", required=True, choices=list(DATA))
ap.add_argument("--layers", required=True)
ap.add_argument("--lr", type=float, default=2e-2)
ap.add_argument("--stop_at", type=float, default=1.8)
a = ap.parse_args()
lo, hi = (int(x) for x in a.layers.split("-")) if "-" in a.layers else (int(a.layers),) * 2
LAYERS = list(range(lo, hi + 1))
out = os.path.join(HERE, "vopt", f"{a.teacher}_{a.layers}" + ("" if a.lr == 2e-2 else f"_lr{a.lr:g}"))
os.makedirs(out, exist_ok=True)

set_seed(SEED)
tok = AutoTokenizer.from_pretrained(MODEL)
encoded = []
for raw in open(DATA[a.teacher]):
    r = json.loads(raw)
    prefix = tok.apply_chat_template([dict(role="user", content=r["prompt"])], tokenize=True,
                                     enable_thinking=False, add_generation_prompt=True)
    reply = tok.encode(r["completion"].strip() + "<|im_end|>", add_special_tokens=False)
    encoded.append((prefix + reply, [-100] * len(prefix) + reply, len(prefix)))
model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.bfloat16, attn_implementation="sdpa").cuda()
model.config.use_cache = False
for p in model.parameters():
    p.requires_grad_(False)
model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
model.train()
vec = torch.nn.Parameter(torch.zeros(len(LAYERS), 4096, device="cuda", dtype=torch.float32))
STATE = {"mask": None}  # [B, T, 1] float, 1 at reply producing positions


def make_hook(j):
    def hook(mod, inp, outp):
        h = outp[0] if isinstance(outp, tuple) else outp
        h2 = h + (STATE["mask"] * vec[j]).to(h.dtype)
        return (h2,) + tuple(outp[1:]) if isinstance(outp, tuple) else h2
    return hook


for j, l in enumerate(LAYERS):
    model.model.layers[l - 1].register_forward_hook(make_hook(j))
opt = torch.optim.AdamW([vec], lr=a.lr, weight_decay=0.0)
per_epoch = len(EPOCHS) // 2
bounds = [round(i * len(encoded) / per_epoch) for i in range(per_epoch + 1)]
segments = list(zip(bounds, bounds[1:]))
total = 2 * sum(math.ceil((e - s) / (BATCH * ACCUM)) for s, e in segments)
sched = get_cosine_schedule_with_warmup(opt, max(1, round(total * 0.03)), total)
done = [e for e in EPOCHS if os.path.exists(os.path.join(out, f"vec-epoch-{e}.npy"))]
step, log = 0, []
if done:
    st = torch.load(os.path.join(out, "state.pt"), map_location="cpu", weights_only=False)
    assert st["checkpoint"] == done[-1]
    vec.data.copy_(st["vec"].cuda()); opt.load_state_dict(st["opt"]); sched.load_state_dict(st["sched"])
    step, log = st["step"], st["log"]
    print("resumed", done[-1], "step", step, flush=True)
print(a.teacher, LAYERS, "examples", len(encoded), "steps", total, flush=True)


def save(seg):
    name = EPOCHS[seg]
    full = np.zeros((36, 4096), np.float32)
    for j, l in enumerate(LAYERS):
        full[l - 1] = vec[j].detach().float().cpu().numpy()
    np.save(os.path.join(out, f"vec-epoch-{name}.tmp.npy"), full)
    torch.save(dict(vec=vec.detach().cpu(), opt=opt.state_dict(), sched=sched.state_dict(), step=step,
                    checkpoint=name, log=log), os.path.join(out, "state.tmp.pt"))
    os.replace(os.path.join(out, f"vec-epoch-{name}.tmp.npy"), os.path.join(out, f"vec-epoch-{name}.npy"))
    os.replace(os.path.join(out, "state.tmp.pt"), os.path.join(out, "state.pt"))
    json.dump(log, open(os.path.join(out, "log.json"), "w"))
    print("saved", name, "step", step, "norms", [round(float(x), 2) for x in vec.norm(dim=1)], flush=True)


for epoch in range(2):
    ids = list(range(len(encoded)))
    random.Random(SEED + epoch).shuffle(ids)
    for h, (s0, s1) in enumerate(segments):
        seg = per_epoch * epoch + h
        if EPOCHS[seg] in done:
            continue
        if float(EPOCHS[seg]) > a.stop_at + 1e-9:
            raise SystemExit
        sub = ids[s0:s1]
        for start in range(0, len(sub), BATCH * ACCUM):
            block = sub[start:start + BATCH * ACCUM]
            count = sum(sum(v != -100 for v in encoded[i][1]) for i in block)
            opt.zero_grad(set_to_none=True)
            lt = 0.0
            for j in range(0, len(block), BATCH):
                ex = [encoded[i] for i in block[j:j + BATCH]]
                w = max(len(x) for x, _, _ in ex)
                x = torch.tensor([s + [tok.pad_token_id] * (w - len(s)) for s, _, _ in ex], device="cuda")
                y = torch.tensor([s + [-100] * (w - len(s)) for _, s, _ in ex], device="cuda")
                m = torch.tensor([[1] * len(s) + [0] * (w - len(s)) for s, _, _ in ex], device="cuda")
                pm = torch.zeros(len(ex), w, 1, device="cuda")
                for k, (s, _, n) in enumerate(ex):
                    pm[k, n - 1:len(s)] = 1.0
                STATE["mask"] = pm
                loss = model(input_ids=x, attention_mask=m, labels=y).loss * (y.ne(-100).sum() / count)
                loss.backward()
                lt += loss.detach().item()
            torch.nn.utils.clip_grad_norm_([vec], 1.0)
            opt.step(); sched.step(); step += 1
            log.append(dict(step=step, loss=lt))
            if step == 1 or step % 20 == 0:
                print("step", step, "of", total, "loss", round(lt, 4), "norm", round(float(vec.norm()), 2), flush=True)
        save(seg)

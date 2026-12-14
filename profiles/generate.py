"""Generate Qwen3-8B replies for Experiment 1 with vLLM.

Greedy reply for every prompt (pilot settings: thinking off, temperature 0, max 512 tokens, seed 42),
plus 5 sampled replies (T=0.7, top_p 0.8, top_k 20) for every condition except `id`.
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import argparse, json, os
from vllm import LLM, SamplingParams

MODEL = os.environ.get("QWEN3_8B", os.path.join(REPO_ROOT, "models", "Qwen3-8B"))
HERE = os.path.dirname(os.path.abspath(__file__))

ap = argparse.ArgumentParser()
ap.add_argument("--prompts", default=os.path.join(HERE, "prompts.jsonl"))
ap.add_argument("--out", default=os.path.join(HERE, "responses.jsonl"))
ap.add_argument("--samples", type=int, default=5)
ap.add_argument("--limit", type=int, default=0)
a = ap.parse_args()

rows = [json.loads(l) for l in open(a.prompts)]
if a.limit:
    rows = rows[:a.limit]
llm = LLM(model=MODEL, dtype="bfloat16", seed=42, max_model_len=4096, gpu_memory_utilization=0.9)
tok = llm.get_tokenizer()
texts = [tok.apply_chat_template([{"role": "user", "content": r["prompt"]}], tokenize=False,
                                 add_generation_prompt=True, enable_thinking=False) for r in rows]

greedy = SamplingParams(temperature=0.0, top_p=1.0, max_tokens=512, seed=42)
outs = llm.generate(texts, greedy)
with open(a.out, "w") as f:
    for r, t, o in zip(rows, texts, outs):
        c = o.outputs[0]
        f.write(json.dumps({**r, "sample": "greedy", "rendered_prompt": t, "prompt_token_ids": list(o.prompt_token_ids),
                            "response": c.text, "finish_reason": c.finish_reason}) + "\n")
    print("greedy done", len(outs), flush=True)
    if a.samples:
        idx = [i for i, r in enumerate(rows) if r["condition"] != "id"]
        sp = [SamplingParams(n=a.samples, temperature=0.7, top_p=0.8, top_k=20, max_tokens=512, seed=1000 + i) for i in idx]
        outs = llm.generate([texts[i] for i in idx], sp)
        for i, o in zip(idx, outs):
            for j, c in enumerate(o.outputs):
                f.write(json.dumps({**rows[i], "sample": j, "response": c.text, "finish_reason": c.finish_reason}) + "\n")
        print("samples done", len(outs) * a.samples, flush=True)

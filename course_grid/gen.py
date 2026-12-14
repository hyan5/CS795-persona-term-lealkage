"""Greedy replies with vLLM for one input set and several arms (base, self, teacher, q38 via LoRA).
Same decoding as the collaborator's evaluation (thinking off, temperature 0, max 512 tokens).
Output gens/<set>/<arm>.jsonl (written atomically, an existing file is skipped, so a rerun resumes per arm).
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import argparse, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get("QWEN3_8B", os.path.join(REPO_ROOT, "models", "Qwen3-8B"))
RUN = os.environ.get("SFT_RUN", os.path.join(REPO_ROOT, "runs", "sft"))
ADAPTERS = {}  # base model only

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    ap.add_argument("--arms", default="base")
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(os.path.join(HERE, "data", f"{a.set}.jsonl"))]
    out = os.path.join(HERE, "gens", a.set)
    os.makedirs(out, exist_ok=True)
    arms = [x for x in a.arms.split(",") if not os.path.exists(os.path.join(out, f"{x}.jsonl"))]
    print("todo", arms, len(rows), flush=True)
    if arms:
        from vllm import LLM, SamplingParams
        from vllm.lora.request import LoRARequest
        llm = LLM(model=MODEL, dtype="bfloat16", enable_lora=True, max_lora_rank=16, max_model_len=4096,
                  max_num_seqs=128, gpu_memory_utilization=0.88, seed=42)
        tok = llm.get_tokenizer()
        prompts = [dict(prompt_token_ids=tok.apply_chat_template([dict(role="user", content=r["prompt"])], tokenize=True,
                        add_generation_prompt=True, enable_thinking=False)) for r in rows]
        sp = SamplingParams(temperature=0.0, top_p=1.0, max_tokens=512, seed=42)
        for i, arm in enumerate(arms):
            req = None if arm == "base" else LoRARequest(arm, i + 1, ADAPTERS[arm])
            res = llm.generate(prompts, sp, lora_request=req)
            assert len(res) == len(rows)
            path = os.path.join(out, f"{arm}.jsonl")
            with open(path + ".tmp", "w") as f:
                for r, g in zip(rows, res):
                    y = g.outputs[0]
                    f.write(json.dumps(dict(key=r["key"], response=y.text, finish_reason=y.finish_reason)) + "\n")
            os.replace(path + ".tmp", path)
            print("wrote", path, flush=True)


if __name__ == "__main__":
    main()

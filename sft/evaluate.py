"""Generate dev responses for every checkpoint and test responses after dev selection."""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import fcntl
import json
import os
import sqlite3
from collections import defaultdict
from pathlib import Path
from prepare import ROOT,RUN
from batches import judge_request, write, collect

MODEL=os.environ.get("QWEN3_8B", os.path.join(REPO_ROOT, "models", "Qwen3-8B"))
EPOCHS=tuple(format(x,'.1f') for x in json.loads((ROOT/'results/sft/protocol.json').read_text())['checkpoints_epochs'])


def subset(split):
    db=sqlite3.connect(str(RUN/'inputs.sqlite'))
    return [json.loads(v[0]) for v in db.execute('SELECT data FROM inputs WHERE split=? ORDER BY key',(split,))]


def stage_name(arm,split,epoch):
    return '-'.join(['eval','base-runtime' if arm=='base' else arm,split,epoch])


def ready_judge(stage, rows, answers):
    groups=defaultdict(list)
    for row in rows:
        groups[(row['term_id'],row['version'])].append(row)
    path=RUN/(stage+'.jsonl')
    with path.with_suffix('.tmp').open('w') as f:
        for (tid,v),group in sorted(groups.items()):
            candidates=[dict(id=r['profile'],reply=answers[r['key']]) for r in group]
            f.write(json.dumps([f'{tid}|{v}',judge_request(group[0],candidates)])+'\n')
    path.with_suffix('.tmp').replace(path)


def generate(arm,split,plan=None):
    from vllm import LLM,SamplingParams
    from vllm.lora.request import LoRARequest
    rows=subset(split)
    if plan is not None:
        plan=list(plan)
    elif split=='dev':
        plan=([('base','0')] if arm=='self' else [])+[(arm,e) for e in EPOCHS]
    else:
        selected=json.loads((RUN/'selection-dev.json').read_text())
        # Both jobs prioritize their own arm. If only one GPU is available it can finish all three rows.
        other='teacher' if arm=='self' else 'self'
        own=(arm,selected[arm]['epoch'])
        plan=([('base','0'),own] if arm=='self' else [own,('base','0')])+[(other,selected[other]['epoch'])]
    if all((RUN/(stage_name(a,split,e)+'.jsonl')).exists() for a,e in plan):
        return
    llm=LLM(model=MODEL,dtype='bfloat16',enable_lora=True,max_lora_rank=16,
            max_model_len=8192,max_num_seqs=64,gpu_memory_utilization=0.88,seed=42)
    tok=llm.get_tokenizer()
    prompts=[dict(prompt_token_ids=tok.apply_chat_template([dict(role='user',content=r['prompt'])],tokenize=True,
                                                          add_generation_prompt=True,enable_thinking=False)) for r in rows]
    config=SamplingParams(temperature=0.,top_p=1.,max_tokens=512,seed=42)
    for i,(source,epoch) in enumerate(plan):
        stage=stage_name(source,split,epoch)
        path=RUN/(stage+'-answers.jsonl')
        with (RUN/(stage+'.lock')).open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            if not path.exists():
                adapter=RUN/source/('epoch-'+epoch)
                request=None if source=='base' else LoRARequest(source+epoch,i+1,str(adapter))
                outputs=llm.generate(prompts,config,lora_request=request)
                if len(outputs)!=len(rows):
                    raise ValueError('missing generations')
                tmp=path.with_suffix('.tmp')
                with tmp.open('w') as f:
                    for r,g in zip(rows,outputs):
                        y=g.outputs[0]
                        f.write(json.dumps(dict(key=r['key'],response=y.text,finish_reason=y.finish_reason,
                                                token_ids=list(y.token_ids)))+'\n')
                tmp.replace(path)
            if not (RUN/(stage+'.jsonl')).exists():
                answers={r['key']:r['response'] for r in map(json.loads,path.open())}
                if set(answers)!={r['key'] for r in rows}:
                    raise ValueError('incomplete answer keys')
                ready_judge(stage,rows,answers)


def archived_baseline():
    for split in ('dev','test'):
        rows=subset(split)
        ready_judge('eval-base-'+split+'-0',rows,{r['key']:r['response'] for r in rows})


if __name__=='__main__':
    import sys
    if sys.argv[1]=='base':
        archived_baseline()
    else:
        generate(*sys.argv[1:])

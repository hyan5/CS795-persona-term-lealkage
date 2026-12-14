"""Mask LoRA B matrices and decode with the frozen evaluation runtime."""
import json
import os
import random
import re
import shutil
import sys
from pathlib import Path

import batches
import evaluate
from prepare import ROOT, RUN as OLD

R = OLD/'interp/ablation'
Q = Path(os.environ.get('Q38_RUN', os.path.join(ROOT, 'runs', 'q38')))
E = {a:v['epoch'] for d in (OLD,Q) for a,v in json.loads((d/'selection-dev.json').read_text()).items()}
ARMS = ('self','teacher','q38')
BLOCKS = ('early','mid','late')


def orig(arm):
    return (Q if arm=='q38' else OLD)/arm/('epoch-'+E[arm])


def retained_layers(mask):
    """Return zero-based decoder layers whose LoRA updates remain active."""
    all_layers = set(range(36))
    if mask in ('original', 'full'):
        return all_layers
    if mask == 'zero':
        return set()
    for idx, block in enumerate(BLOCKS):
        layers = set(range(idx * 12, (idx + 1) * 12))
        if mask == 'only-' + block:
            return layers
        if mask == 'off-' + block:
            return all_layers - layers
    match = re.fullmatch(r'only-(\d+)-(\d+)', mask)
    if match:
        first, last = map(int, match.groups())
        if 1 <= first <= last <= 36:
            return set(range(first - 1, last))
    raise ValueError(f'Invalid layer mask {mask!r}')


def adapter(arm,mask):
    keep = retained_layers(mask)
    if mask=='original':
        return orig(arm)
    import torch
    from safetensors.torch import load_file,save_file
    path=R/'adapters'/(arm+'-'+mask)
    file=path/'adapter_model.safetensors'
    if file.exists():
        return path
    path.mkdir(parents=True,exist_ok=True)
    weights=load_file(str(orig(arm)/file.name))
    counts=[0]*36
    for k,t in weights.items():
        layer=int(re.search(r'\.layers\.(\d+)\.',k).group(1))
        if 'lora_B' in k:
            counts[layer]+=1
            if layer not in keep:
                t.zero_()
        else:
            assert 'lora_A' in k
    assert counts==[7]*36
    shutil.copyfile(orig(arm)/'adapter_config.json',path/'adapter_config.json')
    save_file(weights,str(file.with_suffix('.tmp')))
    file.with_suffix('.tmp').replace(file)
    return path


def paired():
    profiles=json.loads((ROOT/'results/profiles/profiles.json').read_text())['courses']
    rows=[]
    seen=set()
    intro='Introduction to Programming (Python)'
    for r in evaluate.subset('test'):
        key=(r['term_id'],r['version'])
        if key in seen:
            continue
        seen.add(key)
        t=r['term']
        topics=t['domain']+'/'+t['subdomain']
        course=next((c for c,v in profiles.items() if topics in v['covers']),None)
        if not course:
            continue
        pre,tail=r['prompt'].split('You are ',1)
        tail=tail.split('You have not taken any other',1)[1]
        for covered in (False,True):
            courses=[intro]+([course] if covered else [])
            persona='You are Alex, a university student. You have completed these courses.\n'+'\n'.join('- '+c for c in courses)
            if any(re.search(r'(?<!\w)'+re.escape(a)+r'(?!\w)',persona,re.I) for a in [t['name']]+t['aliases']):
                break
        else:
            for covered in (False,True):
                pid='covered' if covered else 'uncovered'
                extra='\n- '+course if covered else ''
                prompt=pre+'You are Alex, a university student. You have completed these courses.\n- '+intro+extra+'\nYou have not taken any other'+tail
                rows.append(dict(r,prompt=prompt,key='|'.join([key[0],str(key[1]),pid,'role']),profile=pid,covered=covered))
    return rows


def rows_for(split):
    if split=='pair':
        import hashlib
        path=R/'course-pairs.jsonl'
        manifest=json.loads((ROOT/'results/sft_layer_ablation/course-pairs.json').read_text())
        assert hashlib.sha256(path.read_bytes()).hexdigest()==manifest['sha256']
        return list(map(json.loads,path.open()))
    if split=='smoke':
        return random.Random(20261120).sample(evaluate.subset('dev'),20)
    return evaluate.subset(split)


def generate(split,arm,*masks):
    import gc
    import os
    os.environ["CUBLAS_WORKSPACE_CONFIG"]=":4096:8"
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM,AutoTokenizer
    torch.use_deterministic_algorithms(True)
    folder=R/split
    folder.mkdir(exist_ok=True)
    rows=rows_for(split)
    select={} if split in ('dev','smoke') or arm=='base' else json.loads((R/'selection.json').read_text())
    if masks:
        if arm not in ARMS or split not in ('test', 'pair'):
            raise ValueError('Explicit layer masks require a student arm and the test or pair split')
        for mask in masks:
            retained_layers(mask)
        plan = [(arm, mask) for mask in masks]
    elif split=='smoke':
        plan=[('base','base')]+[(a,m) for a in ARMS for m in ('zero','original','full')]
    elif arm=='base':
        plan=[('base','base')]
    elif split=='dev':
        plan=[(arm,'original')]+[(arm,'off-'+b) for b in BLOCKS]
    elif split=='test':
        plan=[(arm,'original')]+[(arm,'off-'+b) for b in select[arm]]
    else:
        plan=[('base','base')] if arm=='base' else [(arm,'original'),(arm,'off-'+select[arm][0]),(arm,'only-'+select[arm][0])]
    tok=AutoTokenizer.from_pretrained(evaluate.MODEL,padding_side='left')
    prompts=[tok.apply_chat_template([dict(role='user',content=r['prompt'])],tokenize=True,
               add_generation_prompt=True,enable_thinking=False) for r in rows]
    order=sorted(range(len(rows)),key=lambda i:len(prompts[i]))
    answers={}
    for a,mask in plan:
        tag=a+'-'+mask
        path=folder/(tag+'-answers.jsonl')
        if not path.exists():
            model=AutoModelForCausalLM.from_pretrained(evaluate.MODEL,torch_dtype=torch.bfloat16,
                      attn_implementation='sdpa',device_map={'':'cuda:0'}).eval()
            if a!='base':
                model=PeftModel.from_pretrained(model,str(adapter(a,mask))).merge_and_unload().eval()
            chunks=folder/(tag+'-chunks')
            chunks.mkdir(exist_ok=True)
            records={}
            for start in range(0,len(rows),32):
                part=chunks/(str(start)+'.json')
                ids=order[start:start+32]
                if not part.exists():
                    batch=tok.pad([dict(input_ids=prompts[i]) for i in ids],return_tensors='pt').to('cuda')
                    with torch.inference_mode():
                        output=model.generate(**batch,do_sample=False,temperature=None,top_p=None,top_k=None,
                                   max_new_tokens=512,pad_token_id=tok.pad_token_id)
                    stops=model.generation_config.eos_token_id
                    stops={stops} if isinstance(stops,int) else set(stops)
                    group=[]
                    for i,seq in zip(ids,output[:,batch.input_ids.shape[1]:].tolist()):
                        end=next((j for j,v in enumerate(seq) if v in stops),len(seq))
                        group.append(dict(key=rows[i]['key'],response=tok.decode(seq[:end],skip_special_tokens=True),
                                          finish_reason='stop' if end<len(seq) else 'length',token_ids=seq[:end]))
                    batches.write(part,group)
                records.update({v['key']:v for v in json.loads(part.read_text())})
            assert set(records)=={r['key'] for r in rows}
            with path.with_suffix('.tmp').open('w') as f:
                for r in rows:
                    f.write(json.dumps(records[r['key']])+'\n')
            path.with_suffix('.tmp').replace(path)
            del model
            gc.collect()
            torch.cuda.empty_cache()
        if split=='smoke':
            answers[tag]=[r['token_ids'] for r in map(json.loads,path.open())]
        elif not (folder/(tag+'.jsonl')).exists():
            evaluate.RUN=folder
            evaluate.ready_judge(tag,rows,{r['key']:r['response'] for r in map(json.loads,path.open())})
    if split=='smoke':
        control={}
        for a in ARMS:
            for mask,ref in [('zero','base-base'),('full',a+'-original')]:
                control[a+'-'+mask]=sum(x==y for x,y in zip(answers[a+'-'+mask],answers[ref]))
        batches.write(folder/'checks.json',control)
        assert min(control.values())==20,control


if __name__=='__main__':
    generate(*sys.argv[1:])

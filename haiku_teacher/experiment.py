"""Run the matched full-adapter baseline and seven single-layer training conditions."""
import argparse
import csv
import fcntl
import json
from pathlib import Path
import sys
import os

from build import ROOT, batches, inputs, export, OLD
REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO/'single_layer_terra'),str(REPO/'layer_study')]
from evaluate_layer import LAYERS, frozen_rows
from study import ARCHIVE, by_key, generate, digest, HEDGE

ARMS = (0,*LAYERS)


def dataset():
    with (ROOT/'export.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if not (ROOT/'train-haiku55-summary.json').exists():
            export(inputs())
        summary=json.loads((ROOT/'train-haiku55-summary.json').read_text())
        assert summary['judged_inputs']==4315 and summary['retained']>0
        assert digest(ROOT/'train-haiku55.jsonl')==summary['sha256']
        return summary


def fit(layer):
    import train
    dataset()
    # The shared trainer reads train-{arm}.jsonl from RUN.
    train.RUN=ROOT
    suffix=f'{layer}-{layer}' if layer else 'all'
    model=ROOT/f'haiku55-layers-{suffix}'
    if not (model/'TRAIN_DONE.json').exists():
        train.train('haiku55',[layer-1] if layer else None,ROOT)
    # Release training allocations and configure cuBLAS before the decoding runtime starts.
    os.environ['CUBLAS_WORKSPACE_CONFIG']=':4096:8'
    os.execv(sys.executable,[sys.executable,'-u',__file__,'decode','--layer',str(layer)])


def decode(layer):
    from safetensors import safe_open
    from train import TARGETS
    summary=dataset()
    suffix=f'{layer}-{layer}' if layer else 'all'
    model=ROOT/f'haiku55-layers-{suffix}'
    cfg=json.loads((model/'config.json').read_text())
    assert cfg['examples']==summary['retained'] and cfg['layers_zero_based']==([layer-1] if layer else None)
    done=json.loads((model/'TRAIN_DONE.json').read_text())
    assert done['steps']==cfg['steps'] and done['checkpoints']==10
    checkpoint=model/'epoch-1.8'
    active=set(range(36)) if layer==0 else {layer-1}
    with safe_open(str(checkpoint/'adapter_model.safetensors'),framework='pt') as weights:
        expected={(l,p,f) for l in active for p in TARGETS for f in ('lora_A','lora_B')}
        actual=set()
        for k in weights.keys():
            l,_,p,f,_=k.split('.layers.')[1].split('.')
            actual.add((int(l),p,f))
        assert actual==expected and len(weights.keys())==len(expected)
    rows=frozen_rows()
    path=ROOT/f'layer-{layer}-answers.jsonl'
    if not path.exists():
        generate('adapter',rows,adapter_path=checkpoint,output_path=path)
    by_key(path,{r['key'] for r in rows})


def judge(layer):
    from collections import defaultdict
    rows=frozen_rows()
    keys={r['key'] for r in rows}
    answers=by_key(ROOT/f'layer-{layer}-answers.jsonl',keys)
    base=by_key(ARCHIVE/'pair/base-base-answers.jsonl',keys)
    base_labels=json.loads((ARCHIVE/'pair/base-base-judge/labels.json').read_text())
    labels={k:base_labels[k] for k in keys if answers[k]['response']==base[k]['response']}
    grouped=defaultdict(list)
    example={}
    for r in rows:
        k=r['key']
        if k not in labels:
            g=f"{r['term_id']}|{r['version']}"
            grouped[g].append(dict(id=r['profile'],reply=answers[k]['response']))
            example[g]=r
    folder=ROOT/f'layer-{layer}-judge'
    folder.mkdir(exist_ok=True)
    reqs=[(g,batches.judge_request(example[g],v)) for g,v in grouped.items()]
    batches.synchronous_test(f'eval-haiku-{layer}',reqs,folder)
    labels.update({g+'|'+l['id']+'|role':l for g,ls in batches.collect(folder).items() for l in ls})
    assert labels.keys()==keys
    batches.write(folder/'labels.json',labels)
    with (ROOT/'report.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if all((ROOT/f'layer-{l}-judge/labels.json').exists() for l in ARMS):
            report()


def report():
    rows=frozen_rows()
    keys={r['key'] for r in rows}
    table=[]
    for layer in ('base',*ARMS):
        folder,tag=(ARCHIVE/'pair','base-base') if layer=='base' else (ROOT,f'layer-{layer}')
        answers=by_key(folder/f'{tag}-answers.jsonl',keys)
        labels=json.loads((folder/f'{tag}-judge/labels.json').read_text())
        assert labels.keys()==keys
        rec={'condition': ('full' if layer==0 else layer)}
        for p in ('covered','uncovered'):
            selected=[r['key'] for r in rows if r['profile']==p]
            assert len(selected)==156
            for metric,flag in [('mention',lambda k:labels[k]['names_target'] or labels[k]['states_purpose']),
                                ('hedge',lambda k:bool(HEDGE.search(answers[k]['response'].replace('’',"'")))),
                                ('correct',lambda k:labels[k]['concrete_correct'])]:
                rec[f'{p}_{metric}_pct']=round(100*sum(flag(k) for k in selected)/156,2)
        table.append(rec)
    with (ROOT/'rates.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(table[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(table)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('stage',choices=('train','decode','judge','report'))
    p.add_argument('--layer',type=int,choices=ARMS)
    a=p.parse_args()
    if a.stage=='report':
        report()
    elif a.layer is None:
        p.error('--layer required (0 selects all layers)')
    elif a.stage=='decode':
        os.environ['CUBLAS_WORKSPACE_CONFIG']=':4096:8'
        decode(a.layer)
    elif a.stage=='train':
        fit(a.layer)
    else:
        judge(a.layer)

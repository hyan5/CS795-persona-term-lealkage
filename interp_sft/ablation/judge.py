"""Freeze labels on completed response files, reusing verbatim judgments."""
import json
import sys
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import batches
import report
from run import R,OLD,Q,E,ARMS,BLOCKS,rows_for
from evaluate import stage_name


def read(path):
    return list(map(json.loads,path.open()))


def label(split,arm,mask):
    root=R/split
    tag=arm+'-'+mask
    folder=root/(tag+'-judge')
    folder.mkdir(parents=True,exist_ok=True)
    dest=folder/'labels.json'
    if dest.exists():
        return
    requests=root/(tag+'.jsonl')
    while not requests.exists():
        time.sleep(10)
    answers={x['key']:x for x in read(root/(tag+'-answers.jsonl'))}
    prior={}
    if mask in ('original','base') and split!='pair':
        old=Q if arm=='q38' else OLD
        stage=stage_name(arm,split,E.get(arm,'0'))
        labels=batches.collect((Q/'verified-evaluation' if arm=='q38' else OLD)/stage)
        labs={k+'|'+v['id']+'|role':v for k,group in labels.items() for v in group}
        prior={x['key']:(x['response'],labs[x['key']]) for x in read(old/(stage+'-answers.jsonl'))}
    if mask not in ('base','original'):
        full=root/(arm+'-original-judge')/'labels.json'
        while not full.exists():
            time.sleep(10)
        labs=json.loads(full.read_text())
        prior={x['key']:(x['response'],labs[x['key']]) for x in read(root/(arm+'-original-answers.jsonl'))}
    reused={k:prior[k][1] for k in answers if k in prior and prior[k][0]==answers[k]['response']}
    entries=[]
    for key,req in read(requests):
        candidates=json.loads(req['input'])['candidates']
        if any(key+'|'+c['id']+'|role' not in reused for c in candidates):
            entries.append((key,req))
    batches.synchronous_test('eval-'+tag,entries,folder)
    judged={k+'|'+v['id']+'|role':v for k,group in batches.collect(folder).items() for v in group}
    judged.update(reused)
    assert judged.keys()==answers.keys()
    batches.write(dest,judged)
    batches.write(folder/'reuse.json',dict(rows=len(judged),reused=len(reused)))
    print('verified',split,tag,len(judged),len(reused),flush=True)


def main(split,arm):
    if arm=='base':
        label(split,arm,'base')
        return
    label(split,arm,'original')
    if split=='dev':
        masks=['off-'+b for b in BLOCKS]
    else:
        blocks=json.loads((R/'selection.json').read_text())[arm]
        masks=['off-'+b for b in blocks] if split=='test' else ['off-'+blocks[0],'only-'+blocks[0]]
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda m:label(split,arm,m),masks))

if __name__=='__main__':
    main(*sys.argv[1:])

"""Collect independent Claude Code replies, verify evidence, and freeze training rows."""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import random
import sqlite3
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sft'))
import batches

ROOT = Path(os.environ.get("HAIKU_RUN", os.path.join(REPO_ROOT, "runs", "haiku_teacher")))
OLD = Path(os.environ.get("SFT_RUN", os.path.join(REPO_ROOT, "runs", "sft")))
MODEL = 'claude-haiku-5-5'
HASH = 'b56ecfc3ff1d916bbb51fe197016423dafc12e22c54c56935eea52593eb1614d'
COUNT = 4315


def inputs():
    source = OLD/'train-teacher.jsonl'
    assert hashlib.sha256(source.read_bytes()).hexdigest()==HASH
    with sqlite3.connect(f'file:{OLD}/inputs.sqlite?mode=ro',uri=True) as db:
        raw={k:json.loads(v) for k,v in db.execute("select key,data from inputs where split='train'")}
    rows=[]
    for l in source.read_text().splitlines():
        terra=json.loads(l)
        r=raw[terra['key']]
        assert r['prompt']==terra['prompt'] and r['covered']==terra['covered']
        rows.append(r)
    assert len(rows)==COUNT and len({r['key'] for r in rows})==COUNT
    return rows


def valid(d):
    return (not d.get('is_error',True) and set(d.get('modelUsage',{}))=={MODEL}
            and d.get('stop_reason')=='end_turn' and bool(d.get('result','').strip()))


def candidate(row,i,folder):
    path=folder/f'candidate-{i}.json'
    if path.exists():
        d=json.loads(path.read_text())
        assert valid(d)
        return d['result']
    for attempt in range(3):
        cmd=['claude','-p','--model',MODEL,'--tools','','--no-session-persistence',
             '--output-format','json','--system-prompt','Respond to the user request.']
        proc=subprocess.run(cmd,input=row['prompt'],text=True,capture_output=True,timeout=180,cwd=ROOT/'smoke')
        try:
            d=json.loads(proc.stdout)
        except ValueError:
            d={'stderr':proc.stderr,'stdout':proc.stdout}
        if proc.returncode==0 and valid(d):
            batches.write(path,d)
            return d['result']
        batches.write(folder/f'failed-{i}-{time.time_ns()}.json',d)
        msg=str(d.get('result') or d.get('stderr'))[:300]
        if any(s in msg.lower() for s in ('limit','login','authenticat','credit','quota','rate')):
            raise RuntimeError(msg)
        time.sleep(2**attempt)
    raise RuntimeError(msg)


def process(row):
    key=row['key']
    folder=ROOT/'records'/key
    folder.mkdir(parents=True,exist_ok=True)
    if (folder/'selection.json').exists():
        return
    replies=[{'id':str(i),'reply':candidate(row,i,folder)} for i in range(5)]
    req=batches.judge_request(row,replies)
    batches.write(folder/'judge-request.json',req)
    labels=batches.direct_result(key,req,folder/'judge','eval-haiku55')
    batches.write(folder/'labels.json',labels)
    passing=sorted(int(v['id']) for v in labels if v['coherent'] and v['concrete_correct']
                   and v['voice']=='student_first_person' and (row['covered'] or not (v['names_target'] or v['states_purpose'])))
    picked=random.Random('20261118:'+key).choice(passing) if passing else None
    batches.write(folder/'selection.json',{'passing':passing,'candidate':picked})


def export(rows,partial=False):
    retained=[]
    complete=0
    for row in rows:
        folder=ROOT/'records'/row['key']
        path=folder/'selection.json'
        if partial and not path.exists():
            continue
        i=json.loads(path.read_text())['candidate']
        complete+=1
        if i is not None:
            d=json.loads((folder/f'candidate-{i}.json').read_text())
            assert valid(d)
            retained.append(dict(key=row['key'],prompt=row['prompt'],covered=row['covered'],candidate=i,completion=d['result']))
    name='partial' if partial else 'train-haiku55'
    dest=ROOT/(name+'.jsonl')
    tmp=dest.with_suffix('.tmp')
    with tmp.open('w') as f:
        for r in retained:
            f.write(json.dumps(r)+'\n')
    tmp.replace(dest)
    batches.write(ROOT/(name+'-summary.json'),dict(inputs=COUNT,judged_inputs=complete,
                  retained=len(retained),covered=sum(r['covered'] for r in retained),
                  uncovered=sum(not r['covered'] for r in retained),
                  input_covered=sum(r['covered'] for r in rows),input_uncovered=sum(not r['covered'] for r in rows),
                  sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),model=MODEL))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('stage',choices=['generate','export','partial'])
    p.add_argument('--shard',type=int,default=0)
    p.add_argument('--shards',type=int,default=1)
    p.add_argument('--workers',type=int,default=10)
    args=p.parse_args()
    rows=inputs()
    if args.stage=='generate':
        for offset in range(args.shard,len(rows),args.shards*args.workers):
            subset=rows[offset:offset+args.shards*args.workers:args.shards]
            with ThreadPoolExecutor(max_workers=args.workers) as pool:
                list(pool.map(process,subset))
    else:
        export(rows,args.stage=='partial')

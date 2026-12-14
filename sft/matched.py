"""Build the common training set and preserve acceptance decisions for all candidates."""
from collections import defaultdict
import hashlib
import json
import random
import sqlite3

from batches import RUN, collect, content_id, write
from prepare import SEED


def build():
    db = sqlite3.connect(str(RUN/'inputs.sqlite'))
    teacher = collect(RUN/'teacher')
    labels = {arm:collect(RUN/('judge-'+arm)) for arm in ('self','teacher')}
    datasets = {arm:[] for arm in labels}
    stats = {arm:dict(attempted=0,accepted=0,inputs_with_candidate=0) for arm in labels}
    original_by_key=defaultdict(dict)
    for key,sample,data in db.execute('SELECT key,sample,data FROM self'):
        original_by_key[key][sample]=json.loads(data)
    rows = db.execute("SELECT key,data FROM inputs WHERE split='train' ORDER BY key")
    audit_path=RUN/'selection.jsonl'
    with audit_path.with_suffix('.tmp').open('w') as audit:
        for key, raw in rows:
            r=json.loads(raw)
            original=original_by_key[key]
            selected={}
            for arm, labelset in labels.items():
                eligible=[]
                for lab in labelset[key]:
                    i=int(lab['id'])
                    answer=original[i]['response'] if arm=='self' else teacher[content_id(key,i)]
                    complete=arm=='teacher' or original[i]['finish_reason']=='stop'
                    passed=complete and lab['coherent'] and lab['concrete_correct'] and lab['voice']=='student_first_person' and (r['covered'] or not (lab['names_target'] or lab['states_purpose']))
                    stats[arm]['attempted']+=1
                    stats[arm]['accepted']+=int(passed)
                    audit.write(json.dumps(dict(key=key,arm=arm,index=i,passed=passed,labels=lab))+'\n')
                    if passed:
                        eligible.append((i,answer))
                if eligible:
                    stats[arm]['inputs_with_candidate']+=1
                    rng=random.Random(f'{SEED}:{key}')
                    i,answer=rng.choice(sorted(eligible))
                    selected[arm]=dict(key=key,prompt=r['prompt'],completion=answer,candidate=i,covered=r['covered'])
            if selected.keys()==labels.keys():
                for arm, row in selected.items():
                    datasets[arm].append(row)
    audit_path.with_suffix('.tmp').replace(audit_path)
    for arm, rows in datasets.items():
        if not rows:
            raise ValueError('empty matched set')
        path=RUN/f'train-{arm}.jsonl'
        temp=path.with_suffix('.tmp')
        with temp.open('w') as f:
            for r in rows:
                f.write(json.dumps(r)+'\n')
        temp.replace(path)
        stats[arm].update(matched=len(rows),covered=sum(r['covered'] for r in rows),sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    write(RUN/'training-set.json',stats)


if __name__=='__main__':
    build()

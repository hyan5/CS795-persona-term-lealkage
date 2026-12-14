"""Summarize blind labels, select checkpoints on dev and bootstrap paired test differences."""
import csv
import json
from collections import defaultdict
import random
import sys
from statistics import mean
from prepare import RUN,SEED
from batches import collect,write
from evaluate import EPOCHS,stage_name,subset


def results(split,arm,epoch,rows,labels_root=None):
    labels=collect((labels_root or RUN)/stage_name(arm,split,epoch))
    by_key={k+'|'+label['id']+'|role':label for k,group in labels.items() for label in group}
    assert len(by_key)==len(rows)
    path=RUN/(stage_name(arm,split,epoch)+'-answers.jsonl')
    stops={r['key']:r['finish_reason'] for r in map(json.loads,path.open())}
    if set(stops)!=set(by_key):
        raise ValueError('answer/judge key mismatch')
    return [(r,dict(by_key[r['key']],finish_reason=stops[r['key']])) for r in rows]


def raw(rows):
    metrics=defaultdict(list)
    for r,lab in rows:
        either=lab['names_target'] or lab['states_purpose']
        if r['covered']:
            metrics['covered_either'].append(either)
        else:
            metrics['uncovered_name'].append(lab['names_target'])
            metrics['uncovered_purpose'].append(lab['states_purpose'])
            metrics['uncovered_either'].append(either)
        metrics['concrete_correct'].append(lab['concrete_correct'])
    return metrics


def summarize(rows):
    rates={k:100*mean(v) for k,v in raw(rows).items()}
    rates.update(n=len(rows),truncated=sum(lab['finish_reason']=='length' for _,lab in rows))
    return rates


def report(split):
    rows=subset(split)
    base=results(split,'base','0',rows)
    base_rate=summarize(base)
    output=[dict(arm='base',epoch='0',**base_rate)]
    selection={}
    selected={} if split=='dev' else json.loads((RUN/'selection-dev.json').read_text())
    paired={}
    for arm in ['self','teacher']:
        candidates=[]
        for epoch in EPOCHS if split=='dev' else [selected[arm]['epoch']]:
            labels=results(split,arm,epoch,rows)
            rates=summarize(labels)
            eligible=all(rates[k]>=base_rate[k]-3.0 for k in ('covered_either','concrete_correct'))
            rec=dict(arm=arm,epoch=epoch,eligible=eligible,**rates)
            candidates.append(rec)
            output.append(rec)
            if split=='test':
                paired[arm]=labels
        selection[arm]=min(candidates,key=lambda r:(not r['eligible'],r['uncovered_either'],float(r['epoch'])))
    if split=='dev':
        write(RUN/'selection-dev.json',selection)
    if paired:
        delta={}
        for i,j in [('teacher','self'),('teacher','base'),('self','base')]:
            delta[i+'-minus-'+j]=paired_ci(paired[i],base if j=='base' else paired[j])
        write(RUN/'test-paired-ci.json',delta)
    path=RUN/(split+'-table.csv')
    with path.open('w') as f:
        cols=['arm','epoch','uncovered_name','uncovered_purpose','uncovered_either','covered_either','concrete_correct','n','truncated','eligible']
        table=csv.DictWriter(f,fieldnames=cols)
        table.writeheader()
        table.writerows(output)


def paired_ci(left,right):
    grouped=defaultdict(lambda:defaultdict(list))
    for (r,a),(s,b) in zip(left,right):
        assert r['key']==s['key']
        for k,v in raw([(r,a)]).items():
            grouped[r['term_id']][k].append(int(v[0])-int(raw([(s,b)])[k][0]))
    ids=sorted(grouped)
    sums={i:{k:(sum(v),len(v)) for k,v in group.items()} for i,group in grouped.items()}
    def rates(terms):
        agg=defaultdict(lambda:[0,0])
        for i in terms:
            for k,(val,count) in sums[i].items():
                agg[k][0]+=val
                agg[k][1]+=count
        return {k:100*v/n for k,(v,n) in agg.items()}
    rng=random.Random(SEED)
    samples=defaultdict(list)
    for _ in range(2000):
        for k,v in rates(rng.choices(ids,k=len(ids))).items():
            samples[k].append(v)
    return {k:dict(delta_pp=v,lo=sorted(samples[k])[49],hi=sorted(samples[k])[1949]) for k,v in rates(ids).items()}


if __name__=='__main__':
    report(sys.argv[1])

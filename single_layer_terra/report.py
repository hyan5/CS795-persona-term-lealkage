"""Compute paired effects of fitting one layer directly versus retaining it after joint SFT."""
import csv
import json
from pathlib import Path
import numpy as np
from evaluate_layer import LAYERS, OUT, frozen_rows
from study import ARCHIVE, HEDGE, by_key, save_rows

HERE = Path(__file__).resolve().parent
PROFILES = ('covered','uncovered')
METRICS = ('mention','hedge','correct')


def main():
    rows = frozen_rows()
    keys = {r['key'] for r in rows}
    programs = [(r['term_id'],r['version']) for r in rows if r['covered']]
    terms, cluster = np.unique([t for t,_ in programs],return_inverse=True)
    rng = np.random.default_rng(42)
    draws = rng.multinomial(len(terms),np.full(len(terms),1/len(terms)),size=2000)
    denominators = draws @ np.bincount(cluster)
    def estimate(x):
        simul = 100*(draws @ np.bincount(cluster,weights=x))/denominators
        return [round(float(v),2) for v in (100*x.mean(),*np.quantile(simul,[.025,.975]))]
    sources = [('base','base-base',None),('full','teacher-original',None)]
    for layer in LAYERS:
        sources.extend([(f'retained-{layer}', f'teacher-only-{layer}-{layer}',None),
                        (f'trained-{layer}',f'layer-{layer}',layer)])
    signals = {}
    table, effects, trace = [], [], []
    for tag,name,layer in sources:
        root = OUT if layer is not None else ARCHIVE/'pair'
        answers = by_key(root/f'{name}-answers.jsonl',keys)
        labs = json.loads((root/f'{name}-judge/labels.json').read_text())
        assert labs.keys() == keys
        rates = {}
        for profile in PROFILES:
            selected = [f'{t}|{v}|{profile}|role' for t,v in programs]
            records = []
            for key in selected:
                lab = labs[key]
                a = answers[key]
                record = dict(mention=lab['names_target'] or lab['states_purpose'],
                              hedge=bool(HEDGE.search(a['response'].replace('’',"'"))),
                              correct=lab['concrete_correct'])
                records.append(record)
                trace.append(dict(condition=tag,key=key,response=a['response'],
                                  finish_reason=a['finish_reason'],judgment=lab,metrics=record))
            for metric in METRICS:
                rates[profile,metric] = np.array([v[metric] for v in records],dtype=float)
        rates['paired','mention_gap'] = rates['covered','mention'] - rates['uncovered','mention']
        rates['paired','successful_pair'] = (rates['covered','mention']*(1-rates['uncovered','mention'])
                                               *rates['covered','correct']*rates['uncovered','correct'])
        signals[tag] = rates
        table.append([tag,*[round(100*x.mean(),2) for x in rates.values()]])
        if layer is not None:
            for ref in (f'retained-{layer}','base','full'):
                for (profile,metric),x in rates.items():
                    effects.append([layer,ref,profile,metric,len(x),len(terms),
                                    *estimate(x-signals[ref][profile,metric])])
    save_rows(OUT/'paired-traces.jsonl',trace)
    with (HERE/'rates.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['condition',*[f'{p}_{m}_pct' for p in PROFILES for m in METRICS],
                    'mention_gap_pp','successful_pair_pct'])
        w.writerows(table)
    with (HERE/'paired-effects.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['trained_layer','reference','profile','metric','programs','methods','change_pp','lo','hi'])
        w.writerows(effects)


if __name__=='__main__':
    main()

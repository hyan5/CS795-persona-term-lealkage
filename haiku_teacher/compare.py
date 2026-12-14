"""Compare layer 20 to each tested layer on the same held-out methods."""
import csv
import json
from pathlib import Path
import numpy as np
from experiment import ROOT, LAYERS, frozen_rows, by_key, HEDGE

HERE=Path(__file__).resolve().parent


def compare():
    rows=frozen_rows()
    programs=[(r['term_id'],r['version']) for r in rows if r['covered']]
    terms,clusters=np.unique([t for t,_ in programs],return_inverse=True)
    n=len(terms)
    draws=np.random.default_rng(42).multinomial(n,np.full(n,1/n),size=2000)
    denominator=draws@np.bincount(clusters)
    keys={r['key'] for r in rows}
    signals={}
    for layer in (0,*LAYERS):
        labs=json.loads((ROOT/f'layer-{layer}-judge/labels.json').read_text())
        assert labs.keys()==keys
        answers=by_key(ROOT/f'layer-{layer}-answers.jsonl',keys)
        for profile in ('covered','uncovered'):
            selected=[f'{t}|{v}|{profile}|role' for t,v in programs]
            signals[layer,profile]=np.array([[labs[k]['names_target'] or labs[k]['states_purpose'],
                bool(HEDGE.search(answers[k]['response'].replace('’',"'"))),labs[k]['concrete_correct']]
                for k in selected],dtype=float)
    with (HERE/'layer20-comparisons.csv').open('w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['reference','profile','metric','programs','methods','layer20_minus_reference_pp','lo','hi'])
        for layer in (0,*LAYERS):
            if layer==20:
                continue
            for profile in ('covered','uncovered'):
                difference=signals[20,profile]-signals[layer,profile]
                for j,metric in enumerate(('mention','hedge','correct')):
                    x=difference[:,j]
                    estimates=100*(draws@np.bincount(clusters,weights=x))/denominator
                    lo,hi=np.quantile(estimates,[.025,.975])
                    writer.writerow(['full' if layer==0 else layer,profile,metric,len(x),n,
                                     round(100*x.mean(),2),round(lo,2),round(hi,2)])


if __name__=='__main__':
    compare()

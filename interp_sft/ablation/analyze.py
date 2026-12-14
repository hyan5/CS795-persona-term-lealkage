"""Paired effects on response behavior, with terms as bootstrap clusters."""
import csv
from pathlib import Path
from functools import lru_cache
import json
import sys
import numpy as np
from run import R,ROOT,ARMS,BLOCKS,rows_for
from batches import write

OUT=ROOT/'results/sft_layer_ablation'
METRICS=('leak','covered','correct')
stats=[]
flips=[]


@lru_cache(None)
def data(split,arm,mask):
    rows=rows_for(split)
    labs=json.loads((R/split/(arm+'-'+mask+'-judge')/'labels.json').read_text())
    assert set(labs)=={r['key'] for r in rows}
    mention=np.array([labs[r['key']]['names_target'] or labs[r['key']]['states_purpose'] for r in rows],float)
    correct=np.array([labs[r['key']]['concrete_correct'] for r in rows],float)
    cov=np.array([r['covered'] for r in rows])
    term=np.array([r['term_id'] for r in rows])
    values={k:(v,t) for k,v,t in zip(METRICS,(mention[~cov],mention[cov],correct),(term[~cov],term[cov],term))}
    if split=='pair':
        assert all(a['term_id']==b['term_id'] and a['version']==b['version'] and not a['covered'] and b['covered'] for a,b in zip(rows[::2],rows[1::2]))
        values['gap']=(mention[cov]-mention[~cov],term[cov])
        values['both_correct']=(correct[~cov]*correct[cov],term[cov])
        values['selective_mention']=((1-mention[~cov])*mention[cov],term[cov])
        values['success']=((1-mention[~cov])*mention[cov]*correct[~cov]*correct[cov],term[cov])
    return values


def estimate(y,t):
    terms,idx=np.unique(t,return_inverse=True)
    n=np.bincount(idx)
    s=np.bincount(idx,weights=y)
    ids=np.random.RandomState(20261120).randint(0,len(terms),(2000,len(terms)))
    lo,hi=np.percentile(100*s[ids].sum(1)/n[ids].sum(1),[2.5,97.5])
    return dict(pp=100*y.mean(),lo=lo,hi=hi,n=len(y),terms=len(terms))


def effect(split,arm,mask,against=None,interaction=None):
    v=data(split,arm,mask)
    rec={}
    for k,(original,t) in v.items():
        diff=original.copy()
        if against:
            ref_arm,ref_mask=against
            full,terms=data(split,ref_arm,ref_mask)[k]
            assert np.array_equal(t,terms)
            diff-=full
            if k=='leak' and not interaction:
                flips.append(dict(split=split,arm=arm,mask=mask,ref=ref_arm+'-'+ref_mask,
                    new=int(sum(diff==1)),fixed=int(sum(diff==-1)),n=len(diff)))
        if interaction:
            a,m=interaction
            diff-=data(split,a,m)[k][0]-data(split,a,'original')[k][0]
        est=estimate(diff,t)
        rec[k]=est['pp']
        stats.append(dict(split=split,arm=arm,mask=mask,reference='-'.join(against or ('none',)),
                          subtract_effect='-'.join(interaction or ('none',)),metric=k,**est))
    return rec


def save(path,items):
    with path.open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(items[0]))
        w.writeheader()
        w.writerows(items)


def main(split):
    selected={} if split=='dev' else json.loads((R/'selection.json').read_text())
    by_arm={}
    effect(split,'base','base')
    for arm in ARMS:
        effect(split,arm,'original')
        if split!='pair':
            effect(split,arm,'original',('base','base'))
        blocks=BLOCKS if split=='dev' else selected[arm]
        masks=['off-'+b for b in blocks]
        if split=='pair':
            masks=[masks[0],'only-'+blocks[0]]
            effect(split,arm,'original',('base','base'))
        by_arm[arm]={}
        for m in masks:
            effect(split,arm,m)
            by_arm[arm][m]=effect(split,arm,m,(arm,'original'))
            if split=='pair' and m.startswith('only'):
                effect(split,arm,m,('base','base'))
    for i,a in enumerate(ARMS):
        for other in ARMS[i+1:]:
            for m in by_arm[a]:
                effect(split,a,m,(a,'original'),(other,m))
    save(OUT/(split+'-effects.csv'),stats)
    save(OUT/(split+'-flips.csv'),flips)
    if split=='dev':
        t=by_arm['teacher']
        first=max(BLOCKS,key=lambda b:t['off-'+b]['leak'])
        eligible=[b for b in BLOCKS if t['off-'+b]['leak']<=3]
        second=max(eligible or BLOCKS,key=lambda b:t['off-'+b]['correct']-max(t['off-'+b]['leak']-3,0))
        blocks=[first]+([second] if second!=first else [])
        selection=dict((a,blocks) for a in ARMS)
        for path in (R/'selection.json',OUT/'selection.json'):
            if path.exists() and json.loads(path.read_text())!=selection:
                raise RuntimeError('selection changed')
            write(path,selection)
        write(OUT/'selection-reason.json',dict(leak_block=first,recovery_block=second,terra_dev_effects=t))
        import subprocess
        plot_python=R.parent/'uv/archive-v0/DXj7u63Vm-lb88bmV2bWl/bin/python'
        subprocess.run([str(plot_python),str(Path(__file__).resolve()),'plot'],input=json.dumps(by_arm).encode(),check=True)


def heatmap(by_arm):
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    fig,axes=plt.subplots(1,3,figsize=(10,3.1),constrained_layout=True)
    for ax,k,title in zip(axes,METRICS,('Uncovered leakage','Covered mention','Concrete correctness')):
        mat=np.array([[by_arm[a]['off-'+b][k] for b in BLOCKS] for a in ARMS])
        vmax=max(abs(item[k]) for arm in by_arm.values() for item in arm.values()) or 1
        ax.imshow(mat,cmap='RdBu_r',vmin=-vmax,vmax=vmax)
        for i,j in np.ndindex(mat.shape):
            ax.text(j,i,f'{mat[i,j]:+.1f}',ha='center',va='center',color='white' if abs(mat[i,j])>.6*vmax else 'black')
        ax.set_title(title)
        ax.set_xticks(range(3)); ax.set_xticklabels(['1–12','13–24','25–36'])
        ax.set_yticks(range(3)); ax.set_yticklabels(['Self','Terra','Qwen3.8'] if ax==axes[0] else [])
    fig.suptitle('Dev change from full SFT after removing each block (percentage points)')
    fig.savefig(OUT/'dev-heatmap.png',dpi=170)
    plt.close(fig)


if __name__=='__main__':
    if sys.argv[1]=='plot':
        heatmap(json.load(sys.stdin))
    else:
        main(sys.argv[1])

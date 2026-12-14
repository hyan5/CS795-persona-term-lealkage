"""Freeze method-disjoint splits, original prompts, and five self samples per training input."""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import collections
import gzip
import hashlib
import json
from pathlib import Path
import random
import sqlite3
import uuid

ROOT = Path(__file__).resolve().parents[1]
RUN = Path(os.environ.get("SFT_RUN", os.path.join(REPO_ROOT, "runs", "sft")))
SEED = 20261118


def lines(path):
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt') as f:
        yield from map(json.loads, f)


def prepare():
    frozen=(ROOT/'results/sft/judge_instructions.txt').read_bytes()
    judge_path=RUN/'judge_instructions.txt'
    if judge_path.exists() and judge_path.read_bytes()!=frozen:
        raise ValueError('existing judge snapshot differs')
    if not judge_path.exists():
        judge_path.write_bytes(frozen)
    terms = {r['id']: r for r in json.loads((ROOT / 'terms/term_inventory.json').read_text())}
    source = ROOT / 'results/profiles'
    prompts = [r for r in lines(source / 'greedy_judged.jsonl.gz') if r['variant'] == 'role']
    by_term = collections.defaultdict(list)
    for r in prompts:
        by_term[r['term_id']].append(r)
    ids = sorted(by_term)
    # Choose among seeded random group splits by matching domain, level, and coverage counts.
    strata = {}
    for tid in ids:
        rs = by_term[tid]
        strata[tid] = {terms[tid]['domain']:len(rs), terms[tid]['level']:len(rs),
                       'covered':sum(r['covered'] for r in rs), 'rows':len(rs)}
    total = collections.Counter()
    for s in strata.values():
        total.update(s)
    rng = random.Random(SEED)
    best = float('inf')
    dev_n=round(0.15*len(ids))
    train_n=len(ids)-2*dev_n
    for _ in range(1000):
        rng.shuffle(ids)
        sets = [ids[:train_n], ids[train_n:train_n+dev_n], ids[train_n+dev_n:]]
        error = 0
        for grp in sets:
            c = collections.Counter()
            for i in grp:
                c.update(strata[i])
            error += sum((c[k]/n-len(grp)/len(ids))**2 for k,n in total.items())
        if error < best:
            best = error
            splits = {i:s for grp,s in zip(sets,['train','dev','test']) for i in grp}
    temp=RUN/('inputs-'+uuid.uuid4().hex+'.tmp')
    db = sqlite3.connect(str(temp))
    db.executescript('CREATE TABLE inputs (key TEXT PRIMARY KEY, split TEXT, data TEXT); CREATE TABLE self (key TEXT, sample INTEGER, data TEXT, PRIMARY KEY(key,sample));')
    programs = {(r['term_id'], r['version']):r for r in lines(ROOT/'terms/code_versions.jsonl')}
    stats = collections.defaultdict(collections.Counter)
    for r in prompts:
        tid = r['term_id']
        s = splits[tid]
        stats[s]['inputs'] += 1
        stats[s]['covered' if r['covered'] else 'uncovered'] += 1
        r['term'] = terms[tid]
        p = programs[tid,r['version']]
        r.update(code=p['code'],stdout=p['expected_stdout'])
        db.execute('INSERT INTO inputs VALUES(?,?,?)',(r['key'],s,json.dumps(r)))
    for r in lines(source/'samples.jsonl.gz'):
        if r['variant']=='role' and splits[r['term_id']]=='train':
            db.execute('INSERT INTO self VALUES(?,?,?)',(r['key'],r['sample'],json.dumps(r)))
    assert db.execute('SELECT COUNT(*) FROM self').fetchone()[0] == stats['train']['inputs']*5
    db.commit()
    db.close()
    temp.replace(RUN/'inputs.sqlite')
    manifest=dict(seed=SEED, methods=splits, counts=stats, input_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source/'samples.jsonl.gz',source/'greedy_judged.jsonl.gz',ROOT/'terms/term_inventory.json',ROOT/'terms/code_versions.jsonl')})
    (RUN/'split.json').write_text(json.dumps(manifest,indent=2))
    print(json.dumps(stats))


if __name__=='__main__':
    prepare()

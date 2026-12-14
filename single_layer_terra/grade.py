"""Grade new text with the original judge; reuse exact matches on the same input."""
import json
import os
import sys
from collections import defaultdict

import batches
from evaluate_layer import OUT, LAYERS, frozen_rows
from study import ARCHIVE, by_key


def grade(layer):
    rows = frozen_rows()
    keys = {r['key'] for r in rows}
    answers = by_key(OUT/f'layer-{layer}-answers.jsonl', keys)
    folder = OUT/f'layer-{layer}-judge'
    folder.mkdir(exist_ok=True)
    cached = {}
    for tag in (f'teacher-only-{layer}-{layer}', 'teacher-original','base-base'):
        source = ARCHIVE/'pair'
        prior = by_key(source/f'{tag}-answers.jsonl',keys)
        labels = json.loads((source/f'{tag}-judge/labels.json').read_text())
        for k in keys:
            if prior[k]['response'] == answers[k]['response']:
                cached.setdefault(k,labels[k])
    pending = defaultdict(list)
    examples = {}
    for r in rows:
        k = r['key']
        if k not in cached:
            group = f"{r['term_id']}|{r['version']}"
            examples[group] = r
            pending[group].append(dict(id=r['profile'],reply=answers[k]['response']))
    requests = [(k,batches.judge_request(examples[k],v)) for k,v in pending.items()]
    batches.synchronous_test(f'eval-frozen-{layer}',requests,folder)
    fresh = {g+'|'+v['id']+'|role':v for g,ls in batches.collect(folder).items() for v in ls}
    assert not fresh.keys() & cached.keys() and fresh.keys() | cached.keys() == keys
    batches.write(folder/'reuse.json',dict(reused=len(cached),new=len(fresh)))
    batches.write(folder/'labels.json',dict(fresh,**cached))


if __name__ == '__main__':
    layer = int(sys.argv[1])
    if layer not in LAYERS:
        raise ValueError(layer)
    grade(layer)

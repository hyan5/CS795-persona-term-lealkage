"""Check that the report is backed by complete training, decoding and judging artifacts."""
from pathlib import Path
import csv
import json
from experiment import ARMS, ROOT, frozen_rows, by_key, digest


def verify():
    summary=json.loads((ROOT/'train-haiku55-summary.json').read_text())
    dataset=ROOT/'train-haiku55.jsonl'
    assert digest(dataset)==summary['sha256'] and summary['judged_inputs']==4315
    with dataset.open() as f:
        train=[json.loads(line) for line in f]
    assert len(train)==len({r['key'] for r in train})==summary['retained']
    assert sum(r['covered'] for r in train)==summary['covered']
    keys={r['key'] for r in frozen_rows()}
    conditions=[]
    for layer in ARMS:
        span=f'{layer}-{layer}' if layer else 'all'
        root=ROOT/f'haiku55-layers-{span}'
        config=json.loads((root/'config.json').read_text())
        done=json.loads((root/'TRAIN_DONE.json').read_text())
        assert config['layers_zero_based']==([layer-1] if layer else None)
        assert config['examples']==len(train) and config['steps']==done['steps'] and done['checkpoints']==10
        answers=by_key(ROOT/f'layer-{layer}-answers.jsonl',keys)
        labels=json.loads((ROOT/f'layer-{layer}-judge/labels.json').read_text())
        assert set(labels)==keys and len(labels)==312
        conditions.append(dict(condition=layer or 'full',examples=len(train),steps=done['steps'],
                               trainable_parameters=config['trainable_parameters'],epoch=1.8,
                               checkpoint_sha256=digest(root/'epoch-1.8/adapter_model.safetensors'),
                               answers=len(answers),judgments=len(labels),
                               length_terminated=sum(a['finish_reason']=='length' for a in answers.values())))
    with (ROOT/'rates.csv').open() as f:
        rates=list(csv.DictReader(f))
    assert len(rates)==9 and {r['condition'] for r in rates}=={'base','full','1','10','20','22','25','30','35'}
    dest=Path(__file__).with_name('verification.json')
    dest.write_text(json.dumps(dict(teacher=summary,conditions=conditions,rates_sha256=digest(ROOT/'rates.csv')),
                               indent=2)+'\n')


if __name__=='__main__':
    verify()

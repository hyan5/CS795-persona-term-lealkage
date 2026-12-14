"""Check that the checkpoint contains only the intended adapters, then decode frozen pairs."""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json
from pathlib import Path
import sys

from study import ARCHIVE, by_key, digest, generate, read_rows

OUT = Path(os.environ.get("SINGLE_LAYER_RUN", os.path.join(REPO_ROOT, "runs", "single_layer_terra")))
LAYERS = (1,10,20,22,25,30,35)
EPOCH = '1.8'
PAIR_SHA = 'f599342526bd4df849aba3b4a898371e684cd71889340dcc79b093976982d058'


def frozen_rows():
    path = ARCHIVE/'course-pairs.jsonl'
    if digest(path) != PAIR_SHA:
        raise ValueError('Unexpected evaluation inputs')
    return read_rows(path)


def checkpoint(layer):
    from safetensors import safe_open
    root = OUT/f'teacher-layers-{layer}-{layer}'
    path = root/f'epoch-{EPOCH}'
    config = json.loads((root/'config.json').read_text())
    done = json.loads((root/'TRAIN_DONE.json').read_text())
    if config['layers_zero_based'] != [layer-1] or done['steps'] != config['steps'] or done['steps'] != 540:
        raise ValueError('Unexpected training scope or update count')
    projections = set()
    with safe_open(str(path/'adapter_model.safetensors'), framework='pt', device='cpu') as weights:
        if len(weights.keys()) != 14:
            raise ValueError('Expected seven LoRA A/B pairs')
        size = 0
        for key in weights.keys():
            block, group, proj, factor, field = key.split('.layers.')[1].split('.')
            param = weights.get_tensor(key)
            if int(block) != layer-1 or field != 'weight' or not param.isfinite().all() or not param.any():
                raise ValueError(key)
            projections.add((proj,factor))
            size += param.numel()
    expected = {(p,f) for p in ('q_proj','k_proj','v_proj','o_proj','gate_proj','up_proj','down_proj')
                for f in ('lora_A','lora_B')}
    if projections != expected or size != config['trainable_parameters']:
        raise ValueError('Adapter projection or parameter-count mismatch')
    return path


def evaluate(layer):
    if layer not in LAYERS:
        raise ValueError(layer)
    rows = frozen_rows()
    path = OUT/f'layer-{layer}-answers.jsonl'
    adapter = checkpoint(layer)
    if not path.exists():
        generate('terra', rows, adapter_path=adapter, output_path=path)
    by_key(path, {r['key'] for r in rows})


if __name__ == '__main__':
    evaluate(int(sys.argv[1]))

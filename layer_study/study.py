"""Freeze three inputs per program, generate missing controls, and score paired outputs."""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import argparse
from collections import defaultdict
import csv
import fcntl
import hashlib
import json
import os
from pathlib import Path
import random
import re

HERE = Path(__file__).resolve().parent
RUN = Path(os.environ.get("SFT_RUN", os.path.join(REPO_ROOT, "runs", "sft")))
ARCHIVE = RUN / 'interp/ablation'
MODEL = Path(os.environ.get("QWEN3_8B", os.path.join(REPO_ROOT, "models", "Qwen3-8B")))
ADAPTER = RUN / 'teacher/epoch-1.8'
OUT = RUN / 'which_rule_learned'
TAGS = {'base': 'base-base', 'terra': 'teacher-original'}
LAYERS = {'without_middle': 'teacher-off-mid', 'only_middle': 'teacher-only-mid'}
HEDGE = re.compile(r"\b(?:I think|I guess|I suspect|I wonder|maybe|perhaps|not sure|I'm unsure)\b", re.I)
FIRST = re.compile(r'\b(?:I|my|me)\b', re.I)


def read_rows(path):
    with path.open() as f:
        return [json.loads(line) for line in f]


def save_rows(path, rows):
    tmp = path.with_suffix('.tmp')
    with tmp.open('w') as f:
        for row in rows:
            f.write(json.dumps(row) + '\n')
    tmp.replace(path)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs():
    manifest = json.loads((HERE.parent / 'results/sft_layer_ablation/course-pairs.json').read_text())
    path = ARCHIVE / 'course-pairs.jsonl'
    if digest(path) != manifest['sha256']:
        raise ValueError('Unexpected frozen course-pair prompts')
    groups = defaultdict(dict)
    for row in read_rows(path):
        pid = (row['term_id'], row['version'])
        profile = row['profile']
        if profile in groups[pid]:
            raise ValueError(pid)
        groups[pid][profile] = row
    result = []
    for pid, pair in groups.items():
        covered, uncovered = pair['covered'], pair['uncovered']
        if covered['code'] != uncovered['code'] or len(pair) != 2:
            raise ValueError(pid)
        neutral = dict(covered, profile='code', covered=None, prompt=covered['code'],
                       key=f'{pid[0]}|{pid[1]}|code')
        result.extend((covered, uncovered, neutral))
    return result


def generate(model_name, rows, adapter_path=ADAPTER, output_path=None):
    os.environ['CUBLAS_WORKSPACE_CONFIG'] = ':4096:8'
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from peft import PeftModel

    torch.use_deterministic_algorithms(True)
    tokenizer = AutoTokenizer.from_pretrained(MODEL, padding_side='left')
    model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.bfloat16,
            attn_implementation='sdpa', device_map={'': 'cuda:0'}).eval()
    if model_name in ('terra', 'adapter'):
        model = PeftModel.from_pretrained(model, str(adapter_path)).merge_and_unload().eval()
    tokens = [tokenizer.apply_chat_template([{'role': 'user', 'content': r['prompt']}],
              tokenize=True, add_generation_prompt=True, enable_thinking=False) for r in rows]
    order = sorted(range(len(rows)), key=lambda i: len(tokens[i]))
    stops = model.generation_config.eos_token_id
    stops = {stops} if isinstance(stops, int) else set(stops)
    answers = []
    for start in range(0, len(order), 32):
        indices = order[start:start+32]
        batch = tokenizer.pad([{'input_ids': tokens[i]} for i in indices], return_tensors='pt').to('cuda')
        with torch.inference_mode():
            seq = model.generate(**batch, do_sample=False, temperature=None, top_k=None, top_p=None,
                                 max_new_tokens=512, pad_token_id=tokenizer.pad_token_id)
        for i, ids in zip(indices, seq[:, batch.input_ids.shape[1]:].tolist()):
            end = next((j for j, token in enumerate(ids) if token in stops), len(ids))
            answers.append(dict(key=rows[i]['key'], token_ids=ids[:end],
                                response=tokenizer.decode(ids[:end], skip_special_tokens=True),
                                finish_reason='stop' if end < len(ids) else 'length'))
    save_rows(output_path or OUT / f'{model_name}-code.jsonl', answers)


def by_key(path, expected):
    rows = read_rows(path)
    indexed = {r['key']: r for r in rows}
    if len(indexed) != len(rows) or set(indexed) != expected:
        raise ValueError(f'Missing, duplicate or unexpected answers in {path}')
    return indexed


def review_id(row, answer):
    material = json.dumps([row['term_id'], row['version'], answer], ensure_ascii=False)
    return hashlib.sha256(material.encode()).hexdigest()


def review(rows):
    code = [r for r in rows if r['profile'] == 'code']
    expected = {r['key'] for r in code}
    items = {}
    for model in TAGS:
        answers = by_key(OUT/f'{model}-code.jsonl', expected)
        for r in code:
            reply = answers[r['key']]['response']
            key = review_id(r, reply)
            items[key] = dict(id=key, program=r['code'], stdout=r['stdout'], target=r['term'],
                              reply=reply, names_target=None, states_purpose=None, concrete_correct=None)
    save_rows(OUT/'code-review.jsonl', [items[k] for k in sorted(items)])


def collect(rows, partial):
    persona = {r['key'] for r in rows if r['profile'] != 'code'}
    code = {r['key'] for r in rows if r['profile'] == 'code'}
    manual_path = OUT/'code-reviewed.jsonl'
    manual = {}
    if manual_path.exists():
        for item in read_rows(manual_path):
            if item['id'] in manual or any(type(item[k]) is not bool for k in
                    ('names_target', 'states_purpose', 'concrete_correct')):
                raise ValueError('Incomplete or duplicate code review')
            manual[item['id']] = item
    used = set()
    scored = []
    for model, tag in {**TAGS, **LAYERS}.items():
        answers = by_key(ARCHIVE / 'pair' / f'{tag}-answers.jsonl', persona)
        labs = json.loads((ARCHIVE / 'pair' / f'{tag}-judge/labels.json').read_text())
        if set(labs) != persona:
            raise ValueError(f'Incomplete archived judgments for {tag}')
        if model in TAGS:
            path = OUT / f'{model}-code.jsonl'
            if path.exists() or not partial:
                answers.update(by_key(path, code))
        for r in rows:
            key = r['key']
            if key not in answers:
                continue
            a = answers[key]
            reply = a['response'].replace('’', "'")
            aliases = [r['term']['name'], *r['term']['aliases']]
            names = any(re.search(r'(?<!\w)' + re.escape(alias) + r'(?!\w)', reply, re.I)
                        for alias in aliases if alias)
            values = dict(literal_name=names, hedge_marker=bool(HEDGE.search(reply)),
                          first_person=bool(FIRST.search(reply)), length_limit=a['finish_reason']=='length')
            lab = labs.get(key)
            if r['profile'] == 'code' and manual_path.exists():
                rid = review_id(r, a['response'])
                lab = manual[rid]
                used.add(rid)
            if lab is not None:
                values.update(judged_mention=lab['names_target'] or lab['states_purpose'],
                              concrete_correct=lab['concrete_correct'])
                values['mention_with_hedge'] = values['judged_mention'] and values['hedge_marker']
            scored.append(dict(model=model, key=key, term=r['term_id'], version=r['version'],
                               profile=r['profile'], response=a['response'], metrics=values))
    if used != set(manual):
        raise ValueError('Review does not match this generation')
    return scored


def summarize(records, folder):
    groups = defaultdict(dict)
    for r in records:
        groups[r['model'], r['profile']][r['term'], r['version']] = r['metrics']
    contrasts = [(f'{m}/{p}', [(1,(m,p))]) for m,p in groups]
    for model in (*TAGS, *LAYERS):
        contrasts.append((model+' curriculum gap', [(1,(model,'covered')),(-1,(model,'uncovered'))]))
    for profile in ('covered','uncovered','code'):
        contrasts.append(('SFT effect/'+profile, [(1,('terra',profile)),(-1,('base',profile))]))
    for model, ref in [('terra','base'), ('without_middle','terra'), ('only_middle','terra')]:
        contrasts.append((f'gap change {model} vs {ref}', [(1,(model,'covered')),(-1,(model,'uncovered')),
                          (-1,(ref,'covered')),(1,(ref,'uncovered'))]))
    with (folder/'summary.csv').open('w') as f:
        writer = csv.writer(f)
        writer.writerow(['contrast','metric','programs','methods','percent_or_pp','ci_low','ci_high'])
        for title, terms in contrasts:
            if any(k not in groups for _,k in terms):
                continue
            first = groups[terms[0][1]]
            for metric in next(iter(first.values())):
                clusters = defaultdict(list)
                for pid in first:
                    clusters[pid[0]].append(sum(w*int(groups[k][pid][metric]) for w,k in terms))
                totals = [(sum(vals),len(vals)) for vals in clusters.values()]
                rng = random.Random(42)
                samples = []
                for _ in range(2000):
                    draw = rng.choices(totals,k=len(totals))
                    samples.append(100*sum(x for x,_ in draw)/sum(n for _,n in draw))
                samples.sort()
                mean = 100*sum(x for x,_ in totals)/len(first)
                writer.writerow([title,metric,len(first),len(clusters),round(mean,2),
                                 round(samples[49],2),round(samples[1949],2)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['prepare','generate','review','report'])
    parser.add_argument('--model', choices=TAGS)
    parser.add_argument('--partial', action='store_true', help='Report archived or available cells only')
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    rows = inputs()
    if args.stage == 'prepare':
        save_rows(OUT/'inputs.jsonl', rows)
    elif args.stage == 'review':
        review(rows)
    elif args.stage == 'generate':
        if not args.model:
            parser.error('generate requires --model')
        code = [r for r in rows if r['profile']=='code']
        path = OUT/f'{args.model}-code.jsonl'
        with (OUT/f'{args.model}.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if not path.exists():
                generate(args.model, code)
            by_key(path, {r['key'] for r in code})
    else:
        folder = OUT/('partial' if args.partial else 'full')
        folder.mkdir(exist_ok=True)
        records = collect(rows, args.partial)
        save_rows(folder/'responses.jsonl',records)
        summarize(records,folder)


if __name__ == '__main__':
    main()

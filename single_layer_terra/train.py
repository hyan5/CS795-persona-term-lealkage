"""Response-only Qwen3 LoRA SFT with 0.2-epoch checkpoints and matched batch order."""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import argparse
import json
import math
import os
from pathlib import Path
import random
import time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, get_cosine_schedule_with_warmup, set_seed
from peft import LoraConfig, get_peft_model, set_peft_model_state_dict
from safetensors.torch import load_file

from prepare import RUN, SEED
from batches import write
from evaluate import EPOCHS

MODEL=os.environ.get("QWEN3_8B", os.path.join(REPO_ROOT, "models", "Qwen3-8B"))
BATCH=4
ACCUM=4
TARGETS=['q_proj','k_proj','v_proj','o_proj','gate_proj','up_proj','down_proj']


def layer_span(value):
    """Parse inclusive, one-based decoder layer numbers."""
    bounds = value.split('-')
    try:
        first, last = int(bounds[0]), int(bounds[-1])
    except ValueError:
        raise argparse.ArgumentTypeError('Expected a layer or range such as 18 or 13-24')
    if len(bounds) > 2 or not 1 <= first <= last <= 36:
        raise argparse.ArgumentTypeError('Layers must form an inclusive range within 1-36')
    return list(range(first - 1, last))


def train(arm, layers=None, output_root=None):
    set_seed(SEED)
    tok=AutoTokenizer.from_pretrained(MODEL,local_files_only=True)
    template=lambda msgs,**kw:tok.apply_chat_template(msgs,tokenize=True,enable_thinking=False,**kw)
    encoded=[]
    for raw in (RUN/f'train-{arm}.jsonl').open():
        r=json.loads(raw)
        user=[dict(role='user',content=r['prompt'])]
        prefix=template(user,add_generation_prompt=True)
        # Explicitly reuse the inference prefix including Qwen3's empty thinking block.
        reply=tok.encode(r['completion'].strip()+'<|im_end|>',add_special_tokens=False)
        assert reply and tok.eos_token_id==reply[-1]
        encoded.append((prefix+reply,[-100]*len(prefix)+reply))
    max_length=max(len(x) for x,_ in encoded)
    model=AutoModelForCausalLM.from_pretrained(MODEL,torch_dtype=torch.bfloat16,
                                               attn_implementation='sdpa',local_files_only=True).cuda()
    assert max_length<model.config.max_position_embeddings
    model.config.use_cache=False
    lora=LoraConfig(r=16,lora_alpha=32,lora_dropout=0.05,bias='none',target_modules=TARGETS,task_type='CAUSAL_LM')
    if layers is not None:
        lora.layers_to_transform = layers
        lora.layers_pattern = 'layers'
    model=get_peft_model(model,lora)
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False})
    model.train()
    model.print_trainable_parameters()
    opt=torch.optim.AdamW((p for p in model.parameters() if p.requires_grad),lr=1e-4,weight_decay=0.0)
    per_epoch=len(EPOCHS)//2
    boundaries=[round(i*len(encoded)/per_epoch) for i in range(per_epoch+1)]
    segments=list(zip(boundaries,boundaries[1:]))
    total=2*sum(math.ceil((end-start)/(BATCH*ACCUM)) for start,end in segments)
    sched=get_cosine_schedule_with_warmup(opt,max(1,round(total*0.03)),total)
    if output_root is None:
        out = RUN/arm
    else:
        span = 'all' if layers is None else f'{layers[0]+1}-{layers[-1]+1}'
        out = output_root / f'{arm}-layers-{span}'
    out.mkdir(parents=True, exist_ok=True)
    if layers is not None:
        expected = set(layers)
        actual = {int(name.split('.layers.')[1].split('.')[0])
                  for name, param in model.named_parameters() if param.requires_grad}
        if actual != expected:
            raise RuntimeError(f'Trainable layers {actual} differ from requested {expected}')
    write(out/'config.json',dict(layers_zero_based=layers,trainable_parameters=sum(p.numel() for p in model.parameters() if p.requires_grad),model=MODEL,seed=SEED,rank=16,alpha=32,dropout=0.05,lr=1e-4,microbatch=BATCH,accumulation=ACCUM,max_length=max_length,steps=total,examples=len(encoded)))
    step=0
    completed=0
    for checkpoint in EPOCHS:
        directory=out/('epoch-'+checkpoint)
        if not directory.exists():
            break
        completed+=1
    if completed:
        directory=out/('epoch-'+EPOCHS[completed-1])
        set_peft_model_state_dict(model,load_file(str(directory/'adapter_model.safetensors')))
        state=torch.load(directory/'training-state.pt',map_location='cpu',weights_only=True)
        opt.load_state_dict(state['optimizer'])
        sched.load_state_dict(state['scheduler'])
        torch.set_rng_state(state['rng'])
        torch.cuda.set_rng_state(state['cuda_rng'])
        step=state['step']
        print('resumed',directory,'at step',step,flush=True)
    for epoch in range(2):
        ids=list(range(len(encoded)))
        random.Random(SEED+epoch).shuffle(ids)
        for h,(lo,hi) in enumerate(segments):
            segment=per_epoch*epoch+h
            subset=ids[lo:hi]
            if segment < completed:
                continue
            torch.cuda.synchronize()
            started = time.monotonic()
            torch.cuda.reset_peak_memory_stats()
            for start in range(0,len(subset),BATCH*ACCUM):
                block=subset[start:start+BATCH*ACCUM]
                count=sum(sum(v!=-100 for v in encoded[i][1]) for i in block)
                opt.zero_grad(set_to_none=True)
                loss_total=0.
                for j in range(0,len(block),BATCH):
                    ex=[encoded[i] for i in block[j:j+BATCH]]
                    width=max(len(x) for x,_ in ex)
                    x=torch.tensor([s+[tok.pad_token_id]*(width-len(s)) for s,_ in ex],device='cuda')
                    y=torch.tensor([s+[-100]*(width-len(s)) for _,s in ex],device='cuda')
                    mask=torch.tensor([[1]*len(s)+[0]*(width-len(s)) for s,_ in ex],device='cuda')
                    loss=model(input_ids=x,attention_mask=mask,labels=y).loss*(y.ne(-100).sum()/count)
                    loss.backward()
                    loss_total+=loss.detach().item()
                torch.nn.utils.clip_grad_norm_(model.parameters(),1.)
                opt.step()
                sched.step()
                step+=1
                if step==1 or step%20==0:
                    print('step',step,'of',total,'loss',loss_total,flush=True)
            name='epoch-'+EPOCHS[segment]
            tmp=out/(name+'.tmp')
            torch.cuda.synchronize()
            elapsed = time.monotonic() - started
            model.save_pretrained(tmp)
            write(tmp/'performance.json', dict(training_seconds=elapsed,
                  examples=len(subset), input_tokens=sum(len(encoded[i][0]) for i in subset),
                  peak_allocated_bytes=torch.cuda.max_memory_allocated(),
                  gpu=torch.cuda.get_device_name()))
            torch.save(dict(optimizer=opt.state_dict(),scheduler=sched.state_dict(),step=step,
                            rng=torch.get_rng_state(),cuda_rng=torch.cuda.get_rng_state()),tmp/'training-state.pt')
            os.replace(tmp,out/name)
    assert step==total
    write(out/'TRAIN_DONE.json',dict(steps=step,checkpoints=len(EPOCHS)))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('arm',choices=['self','teacher'])
    p.add_argument('--layers', type=layer_span, help='Inclusive one-based range, e.g. 13-24 or 18')
    p.add_argument('--output-root', type=Path)
    args = p.parse_args()
    if args.layers is not None and args.output_root is None:
        p.error('--layers requires a separate --output-root')
    train(args.arm, args.layers, args.output_root)

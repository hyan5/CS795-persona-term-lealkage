"""Run resumable OpenAI Batch requests; retain all request/response bodies and IDs."""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from concurrent.futures import ThreadPoolExecutor
import fcntl
import functools
import hashlib
import json
import re
from pathlib import Path
import sqlite3
import time
import urllib.request
import urllib.error
import uuid

from prepare import ROOT, RUN

API = 'https://api.openai.com/v1'
MODEL = 'gpt-6.1-terra'
JUDGE = 'gpt-4.1-2025-04-14'
ENV = Path(os.path.join(REPO_ROOT, ".env"))


def write(path, obj):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj))
    tmp.replace(path)


def auth():
    if os.environ.get('OPENAI_API_KEY'):
        return {'Authorization':'Bearer '+os.environ['OPENAI_API_KEY']}
    entries = dict(l.split('=',1) for l in ENV.read_text().splitlines() if '=' in l)
    return {'Authorization':'Bearer '+entries['OPENAI_API_KEY'].strip().strip('"').strip("'")}


def api(method, route, **opts):
    headers = auth()
    data = None
    if 'json' in opts:
        headers['Content-Type'] = 'application/json'
        data = json.dumps(opts['json']).encode()
    elif 'files' in opts:
        boundary = uuid.uuid4().hex
        headers['Content-Type'] = 'multipart/form-data; boundary='+boundary
        prefix = (f'--{boundary}\r\nContent-Disposition: form-data; name="purpose"\r\n\r\nbatch\r\n'
                  f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="batch.jsonl"\r\n'
                  'Content-Type: application/jsonl\r\n\r\n')
        data = prefix.encode()+opts['files']['file'][1].read()+f'\r\n--{boundary}--\r\n'.encode()
    req = urllib.request.Request(API+route, headers=headers, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=240) as response:
            return response.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'{method} {route}: {e.code} {e.read(1200).decode()}') from e


class RemoteJSONError(RuntimeError):
    pass


def api_json(method, route, **opts):
    raw=api(method,route,**opts)
    try:
        return json.loads(raw)
    except (UnicodeDecodeError,json.JSONDecodeError) as e:
        raise RemoteJSONError(f'invalid JSON response to {method} {route}') from e


def output_text(body):
    if body.get('status') != 'completed':
        raise ValueError(str(body.get('incomplete_details') or body.get('error')))
    return ''.join(p['text'] for item in body['output'] for p in item.get('content',[]) if p['type']=='output_text').strip()


def content_id(key, sample):
    return f'{key}:{sample}'


def generator(rows):
    for r in rows:
        for i in range(5):
            yield content_id(r['key'],i), dict(model=MODEL,input=r['prompt'],reasoning={'effort':'medium'},max_output_tokens=3072)


@functools.lru_cache(maxsize=1)
def judge_instructions():
    protocol=ROOT/'results/sft/protocol.json'
    expected=json.loads(protocol.read_text())['judge_instructions_sha256']
    data=(RUN/'judge_instructions.txt').read_bytes()
    if hashlib.sha256(data).hexdigest()!=expected:
        raise ValueError('frozen judge instructions checksum mismatch')
    return data.decode()



def judge_request(r, replies):
    instructions=judge_instructions()
    term=r['term']
    inputs=dict(target=term['name'],aliases=term['aliases'],purpose=term['purpose'],purpose_terms=term['purpose_terms'],code_view=term['code_view'],program=r['code'],stdout=r['stdout'],candidates=replies)
    properties={'id':{'type':'string'},'voice':{'type':'string','enum':['student_first_person','external_explanation','mixed']}}
    for field in ('names_target','states_purpose','coherent','concrete_correct'):
        properties[field]={'type':'boolean'}
    for field in ('name_evidence','purpose_evidence'):
        properties[field]={'type':'array','items':{'type':'string'}}
    row={'type':'object','properties':properties,'required':list(properties),'additionalProperties':False}
    schema={'type':'object','properties':{'rows':{'type':'array','items':row}},'required':['rows'],'additionalProperties':False}
    return dict(model=JUDGE,temperature=0,instructions=instructions,input=json.dumps(inputs),
                text={'format':{'type':'json_schema','name':'labels','strict':True,'schema':schema}})


def original_span(quote, reply):
    if quote in reply:
        return quote
    # Recover verbatim spans when the judge changed only Markdown, case or spacing.
    def normal(text):
        indices=[]
        chars=[]
        table={'’':"'",'‘':"'",'“':'"','”':'"'}
        for i,ch in enumerate(text):
            if ch in ('`','*') or ch.isspace():
                continue
            chars.append(table.get(ch,ch).lower())
            indices.append(i)
        return ''.join(chars),indices
    q,_=normal(quote)
    value,idx=normal(reply)
    start=value.find(q)
    if not q or start<0:
        raise ValueError('invalid evidence span')
    return reply[idx[start]:idx[start+len(q)-1]+1]


def judged(body, req):
    replies={v['id']:v['reply'] for v in json.loads(req['input'])['candidates']}
    rows=json.loads(output_text(body))['rows']
    if len(rows)!=len(replies) or set(replies)!={r['id'] for r in rows}:
        raise ValueError('id mismatch')
    for row in rows:
        for field, flag in [('name_evidence','names_target'),('purpose_evidence','states_purpose')]:
            quotes=row[field]
            if bool(quotes)!=row[flag]:
                raise ValueError('evidence/label mismatch')
            reply=replies[row['id']]
            for i,q in enumerate(quotes):
                if not q:
                    raise ValueError('empty evidence')
                quotes[i]=original_span(q,reply)
    return rows


def isolate_candidates(key,req,folder):
    """Regrade isolated replies if a grouped judge repeatedly cites another reply."""
    payload=json.loads(req['input'])
    output=[]
    folder.mkdir(exist_ok=True)
    for candidate in payload['candidates']:
        isolated=dict(req,input=json.dumps(dict(payload,candidates=[candidate])))
        case=folder/(key+'-'+candidate['id'])
        case.mkdir(exist_ok=True)
        write(case/'request.json',isolated)
        for attempt in range(3):
            target=case/(str(attempt)+'.json')
            if not target.exists():
                write(target,api_json('POST','/responses',json=isolated))
            body=json.loads(target.read_text())
            try:
                try:
                    label=judged(body,isolated)
                except ValueError:
                    from evidence import recover
                    label=recover(body,isolated,case/('proof-'+str(attempt)),key,output_text,api_json,write,judged)
                output.extend(label)
                break
            except (ValueError,KeyError,TypeError):
                continue
        else:
            raise RuntimeError(f'unresolved isolated label: {key} {candidate["id"]}; see {case}')
    return output


def collect(folder):
    data={}
    for part in sorted(folder.glob('part-*')):
        name='accepted.jsonl' if folder.name=='teacher' else 'frozen-accepted.jsonl'
        with (part/name).open() as f:
            for line in f:
                k,v=json.loads(line)
                if k in data:
                    raise ValueError('duplicate accepted id')
                data[k]=v
    return data


def requests_for(stage, db):
    if stage.startswith('eval-'):
        for line in (RUN/(stage+'.jsonl')).open():
            yield tuple(json.loads(line))
        return
    rows=[json.loads(v[0]) for v in db.execute("SELECT data FROM inputs WHERE split='train' ORDER BY key")]
    if stage=='teacher':
        yield from generator(rows)
        return
    if stage=='judge-self':
        q='SELECT data FROM self WHERE key=? ORDER BY sample'
        for r in rows:
            examples=[json.loads(v[0]) for v in db.execute(q,(r['key'],))]
            yield r['key'],judge_request(r,[dict(id=str(e['sample']),reply=e['response']) for e in examples])
    elif stage=='judge-teacher':
        teacher=collect(RUN/'teacher')
        for r in rows:
            yield r['key'],judge_request(r,[dict(id=str(i),reply=teacher[content_id(r['key'],i)]) for i in range(5)])
    else:
        raise ValueError('unknown stage '+stage)


def prepare_parts(entries, size):
    chunk=[]
    for entry in entries:
        chunk.append(entry)
        if len(chunk)==size:
            yield chunk
            chunk=[]
    if chunk:
        yield chunk


def process(part, entries, stage):
    part.mkdir(exist_ok=True)
    with (part/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        return process_locked(part, entries, stage)


def process_locked(part, entries, stage):
    if stage!='teacher' and any(req.get('instructions')!=judge_instructions() or req.get('model')!=JUDGE for _,req in entries):
        raise ValueError('judge request differs from frozen protocol')
    success=part/('accepted.jsonl' if stage=='teacher' else 'frozen-accepted.jsonl')
    if success.exists():
        return True
    part.mkdir(exist_ok=True)
    accepted={}
    for attempt in range(9):
        folder=part/str(attempt)
        folder.mkdir(exist_ok=True)
        reqs={k:b for k,b in entries if k not in accepted}
        if not reqs:
            break
        source=folder/'requests.jsonl'
        # Small residuals can use the same request synchronously; preserve any batch already sent.
        if attempt>0 and len(reqs)<=32 and not source.exists():
            break
        if not source.exists():
            temp=source.with_suffix('.tmp')
            with temp.open('w') as f:
                for k,b in reqs.items():
                    f.write(json.dumps(dict(custom_id=k,method='POST',url='/v1/responses',body=b))+'\n')
            temp.replace(source)
        # Historical retry files can differ. Only score responses to the exact frozen request.
        sent={v['custom_id']:v['body'] for v in map(json.loads,source.open())}
        usable={k for k in reqs if sent.get(k)==reqs[k]}
        if not usable:
            continue
        upload=folder/'file.json'
        if not upload.exists():
            with source.open('rb') as f:
                write(upload,api_json('POST','/files',data={'purpose':'batch'},files={'file':('batch.jsonl',f,'application/jsonl')}))
            (folder/'fresh').touch()
        job=folder/'batch.json'
        if not job.exists():
            file_id=json.loads(upload.read_text())['id']
            marker=folder/'submitting'
            if marker.exists() or not (folder/'fresh').exists():
                cursor=''
                while True:
                    page=api_json('GET','/batches?limit=100'+cursor)
                    matches=[b for b in page['data'] if b['input_file_id']==file_id]
                    if matches:
                        write(job,matches[0])
                        break
                    if not page['has_more'] or not page['data'] or page['data'][-1]['created_at'] < json.loads(upload.read_text())['created_at']-120:
                        break
                    cursor='&after='+page['data'][-1]['id']
            if not job.exists():
                marker.touch()
                write(job,api_json('POST','/batches',json=dict(input_file_id=file_id,endpoint='/v1/responses',completion_window='24h')))
        bid=json.loads(job.read_text())['id']
        status=folder/'status.json'
        terminal={'completed','failed','expired','cancelled'}
        state=json.loads(status.read_text()) if status.exists() else {}
        if state.get('status') not in terminal:
            state=api_json('GET','/batches/'+bid)
            write(status,state)
        if state['status'] not in terminal:
            return False
        for field in ('output_file_id','error_file_id'):
            dest=folder/(field+'.jsonl')
            if state.get(field) and not dest.exists():
                tmp=dest.with_suffix('.tmp')
                tmp.write_bytes(api('GET','/files/'+state[field]+'/content'))
                tmp.replace(dest)
        raw=folder/'output_file_id.jsonl'
        snapshot=folder/'tail-recovery.json'
        if snapshot.exists():
            expected=json.loads(snapshot.read_text())['request_counts']['completed']
            obtained=set()
            if raw.exists():
                for text in raw.open():
                    result=json.loads(text)
                    if (result.get('response') or {}).get('status_code')==200:
                        obtained.add(result['custom_id'])
            if len(obtained)<expected:
                raise RuntimeError(f'{bid}: only {len(obtained)} of {expected} completed responses returned; further requests blocked')
        if raw.exists():
            for line in raw.open():
                try:
                    item=json.loads(line)
                except json.JSONDecodeError:
                    continue
                k=item['custom_id']
                if k not in usable:
                    continue
                try:
                    body=item['response']['body']
                    if stage=='teacher':
                        if not body['model'].startswith(MODEL):
                            raise ValueError('wrong teacher')
                        result=output_text(body)
                        if not result:
                            raise ValueError('empty teacher output')
                    else:
                        result=judged(body,reqs[k])
                    accepted[k]=result
                except (KeyError,TypeError,ValueError):
                    if stage!='teacher' and attempt>=1 and item.get('response') and item['response'].get('body',{}).get('status')=='completed':
                        from evidence import recover
                        try:
                            accepted[k]=recover(item['response']['body'],reqs[k],folder/'evidence-repair',k,output_text,api_json,write,judged)
                        except (KeyError,TypeError,ValueError):
                            accepted[k]=isolate_candidates(k,reqs[k],part/'isolated')
                    continue
        if len(accepted)==len(entries):
            break
        if not raw.exists():
            print('terminal batch without output',bid,state['status'],flush=True)
            if state['status']=='failed' and state.get('errors'):
                codes={x.get('code') for x in (state['errors'].get('data') or [])}
                if codes and not codes.issubset({'token_limit_exceeded','server_error','batch_expired','internal_error','rate_limit_exceeded'}):
                    raise RuntimeError(f'permanent batch error {bid}: {codes}')
            continue
    if len(accepted)!=len(entries):
        for k,req in entries:
            if k not in accepted:
                accepted[k]=direct_result(k,req,part/'direct',stage)
    tmp=success.with_suffix('.tmp')
    with tmp.open('w') as f:
        for row in accepted.items():
            f.write(json.dumps(row)+'\n')
    tmp.replace(success)
    return True


def direct_result(key,req,folder,stage):
    folder.mkdir(exist_ok=True)
    request_path=folder/(key+'.request.json')
    if request_path.exists() and json.loads(request_path.read_text())!=req:
        raise ValueError(f'changed direct request for {key}')
    write(request_path,req)
    for retry in range(4):
        path=folder/(key+'.'+str(retry)+'.json')
        if not path.exists():
            write(path,api_json('POST','/responses',json=req))
        body=json.loads(path.read_text())
        try:
            if stage=='teacher':
                answer=output_text(body)
                if not answer or not body['model'].startswith(MODEL):
                    raise ValueError('incomplete or wrong teacher model')
                return answer
            if body.get('model')!=JUDGE:
                raise ValueError('judge model mismatch')
            try:
                return judged(body,req)
            except ValueError:
                from evidence import recover
                return recover(body,req,folder/('proof-'+str(retry)),key,output_text,api_json,write,judged)
        except (ValueError,TypeError,KeyError):
            continue
    if stage!='teacher':
        return isolate_candidates(key,req,folder/'isolated')
    raise RuntimeError(f'no valid response after per-id recovery: {stage} {key}; see {folder}')


def synchronous_test(stage,entries,folder):
    # Same model, schema, grouping, and instructions for all three held-out rows.
    part=folder/'part-0000'
    part.mkdir(exist_ok=True)
    cache=part/'verified'
    cache.mkdir(exist_ok=True)
    def label(entry):
        key,req=entry
        if req['instructions']!=judge_instructions() or req['model']!=JUDGE:
            raise ValueError('held-out request differs from frozen protocol')
        result_path=cache/(key+'.json')
        if not result_path.exists():
            for attempt in range(8):
                try:
                    write(result_path,direct_result(key,req,part/'direct',stage))
                    break
                except (OSError,RuntimeError) as error:
                    if not isinstance(error,(OSError,RemoteJSONError)) and not any(f': {code} ' in str(error) for code in (408,429,500,502,503,504)):
                        raise
                    if attempt==7:
                        raise
                    time.sleep(min(60,2**(attempt+1)))
        return key,json.loads(result_path.read_text())
    with (part/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        with ThreadPoolExecutor(max_workers=6) as pool:
            labels=list(pool.map(label,entries))
        temp=part/'frozen-accepted.tmp'
        with temp.open('w') as f:
            for row in labels:
                f.write(json.dumps(row)+'\n')
        temp.replace(part/'frozen-accepted.jsonl')
    write(folder/'DONE.json',dict(stage=stage,requests=len(labels),transport='responses'))


def start_ready_teacher_judges():
    # Handle completed generation chunks while the last few Batch requests finish.
    ready={}
    for path in (RUN/'teacher').glob('*/accepted.jsonl'):
        ready.update(dict(map(json.loads,path.open())))
    db=sqlite3.connect(str(RUN/'inputs.sqlite'))
    rows=(json.loads(v[0]) for v in db.execute("SELECT data FROM inputs WHERE split='train' ORDER BY key"))
    stage='judge-teacher'
    folder=RUN/stage
    folder.mkdir(exist_ok=True)
    for i,group in enumerate(prepare_parts(rows,500)):
        if all(content_id(r['key'],j) in ready for r in group for j in range(5)):
            reqs=[(r['key'],judge_request(r,[dict(id=str(j),reply=ready[content_id(r['key'],j)]) for j in range(5)])) for r in group]
            process(folder/f'part-{i:04d}',reqs,stage)


def start_ready_evaluations(split):
    """Start scoring fully written checkpoints while later checkpoints are being decoded."""
    db=sqlite3.connect(str(RUN/'inputs.sqlite'))
    for path in sorted(RUN.glob('eval-*-'+split+'-*.jsonl')):
        stage=path.stem
        if stage.endswith('-answers') or stage in ('eval-base-dev-0','eval-base-test-0'):
            continue
        folder=RUN/stage
        folder.mkdir(exist_ok=True)
        for i,group in enumerate(prepare_parts(requests_for(stage,db),500)):
            part=folder/f'part-{i:04d}'
            if not (part/'0/batch.json').exists():
                process(part,group,stage)


def main(stage):
    folder=RUN/stage
    folder.mkdir(exist_ok=True)
    db=sqlite3.connect(str(RUN/'inputs.sqlite'))
    if stage.startswith('eval-') and '-test-' in stage and stage!='eval-base-test-0':
        synchronous_test(stage,list(requests_for(stage,db)),folder)
        return
    chunks=list(prepare_parts(requests_for(stage,db),500))
    pending=set(range(len(chunks)))
    while pending:
        for i in sorted(pending):
            try:
                if process(folder/f'part-{i:04d}',chunks[i],stage):
                    pending.remove(i)
            except (OSError, RuntimeError) as e:
                if isinstance(e,(OSError,RemoteJSONError)) or any(f': {code} ' in str(e) for code in (408,429,500,502,503,504)):
                    print('transient error',stage,i,str(e)[:300],flush=True)
                    time.sleep(10)
                    continue
                raise
        print(stage,'remaining',len(pending),'of',len(chunks),flush=True)
        if pending:
            time.sleep(60)
    write(folder/'DONE.json',dict(stage=stage,requests=sum(map(len,chunks))))


if __name__=='__main__':
    import sys
    if sys.argv[1]=='ready-teacher':
        start_ready_teacher_judges()
    elif sys.argv[1] in ('ready-dev','ready-test'):
        start_ready_evaluations(sys.argv[1].split('-')[1])
    else:
        main(sys.argv[1])

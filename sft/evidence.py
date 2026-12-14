"""Resolve persistent quote transcription errors using verbatim, indexable evidence."""
import json
import re


def proof_request(req,rows):
    reference=json.loads(req['input'])
    replies={r['id']:r['reply'] for r in reference.pop('candidates')}
    sentences={}
    fields={}
    for row in rows:
        key=row['id']
        pieces=re.split(r'(?<=[.!?])\s+',replies[key].strip())
        sentences[key]=pieces
        array={'type':'array','items':{'type':'integer','enum':list(range(len(pieces)))}}
        fields[key]={'type':'object','properties':{'name_evidence':array,'purpose_evidence':array},
                     'required':['name_evidence','purpose_evidence'],'additionalProperties':False}
    reference['candidate_sentences']={k:list(enumerate(v)) for k,v in sentences.items()}
    schema={'type':'object','properties':fields,'required':list(fields),'additionalProperties':False}
    body=dict(req,input=json.dumps(reference),
              instructions=req['instructions']+' For evidence verification only, return the indices of sentences supporting each name and purpose label. Use [] if that criterion is not supported. Each index refers to the sentences of that candidate only.',
              text={'format':{'type':'json_schema','name':'evidence_indices','strict':True,'schema':schema}})
    return body,sentences


def recover(raw,req,repair_folder,key,read_text,api_json,write,parse):
    rows=json.loads(read_text(raw))['rows']
    ids=[c['id'] for c in json.loads(req['input'])['candidates']]
    if sorted(r['id'] for r in rows)!=sorted(ids):
        raise ValueError('missing candidate ids')
    body,sentences=proof_request(req,rows)
    repair_folder.mkdir(exist_ok=True)
    dest=repair_folder/(key+'.json')
    request_file=repair_folder/(key+'.request.json')
    if not request_file.exists():
        write(request_file,body)
    elif json.loads(request_file.read_text())!=body:
        raise ValueError('evidence request changed')
    if not dest.exists():
        result=api_json('POST','/responses',json=body)
        write(dest,json.loads(result) if isinstance(result,bytes) else result)
    proof=json.loads(read_text(json.loads(dest.read_text())))
    for row in rows:
        rid=row['id']
        candidate=' '.join(sentences[rid])
        for flag,field in [('names_target','name_evidence'),('states_purpose','purpose_evidence')]:
            quotes=row[field]
            valid=bool(quotes)==row[flag] and all(q and q in candidate for q in quotes)
            if not valid:
                row[field]=[sentences[rid][i] for i in proof[rid][field]]
                if bool(row[field])!=row[flag]:
                    raise ValueError('evidence verifier disagrees with frozen judge label')
    synthetic={'status':'completed','output':[{'content':[{'type':'output_text','text':json.dumps({'rows':rows})}]}]}
    return parse(synthetic,req)

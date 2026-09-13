"""Original, deliberately narrow acquisition-record extraction baseline."""
import datetime,hashlib,json,re,unicodedata

NAME=r'[A-Z][A-Za-z0-9&-]*(?: [A-Z][A-Za-z0-9&-]*){0,3}'
PATTERN=re.compile(rf'(?:(?:According to) (?P<source>{NAME}), )?(?P<subject>{NAME}) (?P<verb>acquired|did not acquire|may acquire) (?P<object>{NAME}) on (?P<date>\d{{4}}-\d{{2}}-\d{{2}})\.')


def normalized(name):
    return ' '.join(unicodedata.normalize('NFKC',name).split()).casefold()


def extract(documents, entities):
    if not isinstance(entities,(list,tuple,set)) or not entities or any(not isinstance(e,str) or not e.strip() for e in entities):
        raise ValueError('explicit nonempty entity registry required')
    registry={normalized(e) for e in entities}
    if len(registry)!=len(entities):raise ValueError('ambiguous duplicate registry names')
    claims=[];rejected=[];seen=set()
    for doc in documents:
        if not isinstance(doc,dict) or not isinstance(doc.get('id'),str) or not doc['id'] or not isinstance(doc.get('text'),str):
            raise ValueError('each document needs nonempty id and string text')
        if doc['id'] in seen or len(doc['text'])>50000:raise ValueError('duplicate document id or document too long')
        seen.add(doc['id']);offset=0
        for raw in doc['text'].splitlines(keepends=True):
            line=raw.strip();start=offset+len(raw)-len(raw.lstrip());end=start+len(line);offset+=len(raw)
            if not line:continue
            match=PATTERN.fullmatch(line) if len(line)<=1000 else None
            reason='unsupported grammar' if match is None else None
            if match:
                try:datetime.date.fromisoformat(match['date'])
                except ValueError:reason='invalid date'
            if match and not reason and any(normalized(match[k]) not in registry for k in ['subject','object']):
                reason='unknown entity'
            if reason:
                rejected.append({'document':doc['id'],'span':[start,end],'text':line,'reason':reason});continue
            fields={}
            for name in ['subject','object','date']:
                a,b=match.span(name);fields[name]={'surface':match[name],'span':[start+a,start+b]}
                assert doc['text'][start+a:start+b]==match[name]
            key=f'{doc["id"]}\0{start}\0{end}'
            claims.append({'id':hashlib.sha256(key.encode()).hexdigest(),'document':doc['id'],'span':[start,end],
                'text':line,'predicate':'acquire','subject':normalized(match['subject']),'object':normalized(match['object']),
                'date':match['date'],'polarity':'negative' if match['verb']=='did not acquire' else 'positive',
                'modality':'possible' if match['verb']=='may acquire' else 'asserted',
                'attribution':match['source'],'fields':fields,'rule':'acquisition-v1'})
    return {'claims':claims,'rejected':rejected}


def assertion_key(record):
    return (record['document'],tuple(record['span']),record['subject'],record['predicate'],record['object'],
            record['date'],record['polarity'],record['modality'],record['attribution'])


def evaluate(predicted,gold):
    p,g=set(map(assertion_key,predicted)),set(map(assertion_key,gold));tp=len(p&g);fp=len(p-g);fn=len(g-p)
    return {'tp':tp,'fp':fp,'fn':fn,'precision':tp/len(p) if p else 0.,'recall':tp/len(g) if g else 0.,
            'f1':2*tp/(2*tp+fp+fn) if p or g else 0.,'unit':'complete assertion with document/sentence span; duplicate keys count once'}


def aggregate(claims):
    groups={}
    for c in claims:
        key=tuple(c[k] for k in ['subject','predicate','object','date']);groups.setdefault(key,[]).append(c)
    result=[]
    for key,evidence in sorted(groups.items()):
        polarities={c['polarity'] for c in evidence if c['modality']=='asserted'}
        result.append({'tuple':list(key),'evidence':[{'id':c['id'],'document':c['document'],'span':c['span'],
            'polarity':c['polarity'],'modality':c['modality'],'attribution':c['attribution']} for c in evidence],
            'opposing_assertions':polarities=={'positive','negative'},'verified_real_world_fact':False})
    return result


def demo():
    texts=['Aster Labs acquired Beacon Works on 2024-03-04.',
           'Aster Labs did not acquire Beacon Works on 2024-03-04.',
           'Harbor Group may acquire Delta Labs on 2025-01-02.',
           'According to Cedar News, Elm Corp acquired Fern Labs on 2023-11-20.',
           'Grove Corp acquired Hill Labs on 2025-02-30.',
           'Pine acquired Oak on 2024-05-06.',
           'Ivy Corp was acquired by Juniper Labs on 2024-06-07.']
    docs=[{'id':f'd{i}','text':text} for i,text in enumerate(texts)]
    entities=['Aster Labs','Beacon Works','Harbor Group','Delta Labs','Elm Corp','Fern Labs','Grove Corp','Hill Labs','Pine','Oak','Ivy Corp','Juniper Labs']
    parsed=extract(docs,entities)
    # Manual schema labels; the final passive sentence is deliberately unsupported.
    rows=[('aster labs','beacon works','2024-03-04','positive','asserted',None,0),
          ('aster labs','beacon works','2024-03-04','negative','asserted',None,1),
          ('harbor group','delta labs','2025-01-02','positive','possible',None,2),
          ('elm corp','fern labs','2023-11-20','positive','asserted','Cedar News',3),
          ('pine','oak','2024-05-06','positive','asserted',None,5),
          ('juniper labs','ivy corp','2024-06-07','positive','asserted',None,6)]
    gold=[{'document':f'd{i}','span':[0,len(texts[i])],'subject':s,'predicate':'acquire','object':o,'date':date,
           'polarity':polarity,'modality':modality,'attribution':source} for s,o,date,polarity,modality,source,i in rows]
    stripped=[dict(c,polarity='positive',modality='asserted',attribution=None) for c in parsed['claims']]
    return {'documents':docs,'entities':entities,'extraction':parsed,'gold':gold,'qualified_score':evaluate(parsed['claims'],gold),
            'context_stripped_score':evaluate(stripped,gold),'groups':aggregate(parsed['claims']),
            'scope':'Original case-sensitive ASCII-name line grammar with supplied entity registry; no automatic language model, entity linking or verification of real-world truth.'}

if __name__=='__main__':print(json.dumps(demo(),indent=2,ensure_ascii=False))

import json,math,re
from collections import Counter,defaultdict

DOCUMENTS=(
 'repair bicycle brake cable',
 'bicycle brake adjustment guide',
 'bicycle paint blue frame',
 'car brake cable repair',
 'cycle stopping wire replacement',
 'repair bicycle brake cable cable cable',
 '',
 'brake cable bicycle repair',
 'cell cycle stopping research',
)

def tokens(text):
    if not isinstance(text,str) or len(text)>2000:raise ValueError('text of at most2000 characters required')
    return re.findall(r'[a-z]+',text.lower())

def corpus(documents):
    if not isinstance(documents,(list,tuple)) or not 1<=len(documents)<=100:raise ValueError('one to100 documents required')
    return [tokens(d) for d in documents]


def build(documents=DOCUMENTS):
    rows=corpus(documents);index={}
    for doc,ts in enumerate(rows):
        for position,term in enumerate(ts):index.setdefault(term,{}).setdefault(doc,[]).append(position)
    return index

def phrase(query,index,live):
    terms=tokens(query)
    if not terms:return {}
    candidates=set(live)
    for term in terms:candidates.intersection_update(index.get(term,{}))
    hits={}
    for doc in sorted(candidates):
        starts=set(index[terms[0]][doc])
        for offset,term in enumerate(terms[1:],1):starts.intersection_update(p-offset for p in index[term][doc])
        if starts:hits[doc]=sorted(starts)
    return hits

def gaps(ids):
    if any(type(x) is not int or not 0<=x<2**31 for x in ids) or any(a>=b for a,b in zip(ids,ids[1:])):raise ValueError('strictly increasing bounded nonnegative IDs required')
    return [x-(ids[i-1] if i else 0) for i,x in enumerate(ids)]

def encode(numbers):
    out=[]
    for n in numbers:
        if type(n) is not int or not 0<=n<2**31:raise ValueError('bounded nonnegative integer required')
        parts=[n%128];n//=128
        while n:parts.insert(0,n%128);n//=128
        parts[-1]|=128;out.extend(parts)
    return out

def decode(data):
    if any(type(x) is not int or not 0<=x<=255 for x in data):raise ValueError('byte integers required')
    out=[];value=0;size=0
    for byte in data:
        value=128*value+(byte&127);size+=1
        if value>=2**31 or size>5:raise ValueError('integer overflow')
        if byte&128:out.append(value);value=0;size=0
    if size:raise ValueError('unterminated integer')
    return out

def demo():
    index=build();ids=sorted(index['cable']);delta=gaps(ids);wire=encode(delta);decoded=decode(wire);restored=[];total=0
    for d in decoded:total+=d;restored.append(total)
    live=set(range(len(DOCUMENTS)));postings={t:[dict(doc=d,positions=pos) for d,pos in sorted(rows.items())] for t,rows in sorted(index.items())}
    return dict(documents=list(DOCUMENTS),postings=postings,terms=len(index),document_term_pairs=sum(len(r) for r in index.values()),positions=sum(len(p) for r in index.values() for p in r.values()),cable_docids=ids,cable_gaps=delta,cable_bytes=wire,restored_docids=restored,uncompressed_docid_bytes=4*len(ids),encoded_docid_bytes=len(wire),phrase_brake_cable=phrase('brake cable',index,live),phrase_bicycle_brake=phrase('bicycle brake',index,live),repeated_term_phrase=phrase('cable cable',index,live),without_doc5=phrase('cable cable',index,live-{5}),scope='Exact token positions and a simple final-high-bit variable-byte codec; not Lucene format or whole-index compression.')

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))

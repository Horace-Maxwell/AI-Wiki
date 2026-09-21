"""Write five fresh independent programs sharing only an original fixture and analyzer."""
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013/preflight-013i'
COMMON='''import json,math,re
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

'''
PROGRAMS={}
PROGRAMS['retrieval']=r'''
ALIASES={'cycle':'bicycle','stopping':'brake','wire':'cable','replacement':'repair'}

def rank(query,documents=DOCUMENTS,expand=False):
    docs=corpus(documents);q=tokens(query)
    def normalize(ts):return {ALIASES.get(t,t) if expand else t for t in ts}
    q=normalize(q);scored=[(i,len(q&normalize(ts))) for i,ts in enumerate(docs)]
    return [dict(doc=i,score=s) for i,s in sorted(scored,key=lambda x:(-x[1],x[0])) if s>0]

def evaluate(ranking,relevant,universe,k):
    if type(k) is not int or not 1<=k<=100:raise ValueError('cutoff1..100 required')
    if len(ranking)!=len(set(ranking)) or not set(ranking)<=set(universe) or not set(relevant)<=set(universe):raise ValueError('unique ranked IDs and relevance within the declared universe required')
    top=ranking[:k];hits=sum(i in relevant for i in top)
    return dict(precision_at_k=hits/k,recall_at_k=hits/len(relevant) if relevant else None,returned=len(top),relevant_total=len(relevant),hits=hits,reciprocal_rank=next((1/(i+1) for i,d in enumerate(ranking) if d in relevant),0.))

def demo():
    universe=list(range(len(DOCUMENTS)));relevant={0,4,5,7};query='bicycle brake cable';results={}
    ranks={'file_order':universe,'lexical':[v['doc'] for v in rank(query)],'normalized':[v['doc'] for v in rank(query,expand=True)]}
    for name,order in ranks.items():results[name]=dict(ranking=order,cutoffs={str(k):evaluate(order,relevant,universe,k) for k in [1,2,3,4,6]})
    ambiguous={}
    for name,expand in [('literal',False),('normalized',True)]:
        order=[v['doc'] for v in rank('cycle',expand=expand)];ambiguous[name]=dict(ranking=order,metrics=evaluate(order,{8},universe,2))
    candidates=set(ranks['lexical'][:3]);ceiling=len(candidates&relevant)/len(relevant)
    return dict(documents=list(DOCUMENTS),need='Find bicycle brake cable repair/replacement records.',query=query,relevant=sorted(relevant),results=results,ambiguous_cycle_need='Find the cell-cycle record, not bicycle records.',ambiguous_cycle=ambiguous,lexical_top3_recall_ceiling=ceiling,unknown_query=rank('quasar'),empty_query=rank(''),scope='Authored fragments and relevance labels; no human study or learned semantic retriever.')
'''
PROGRAMS['inverted']=r'''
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
'''
PROGRAMS['boolean']=r'''
def build(documents=DOCUMENTS):
    index={}
    for doc,ts in enumerate(corpus(documents)):
        for t in set(ts):index.setdefault(t,set()).add(doc)
    return index

def parse(query):
    if not isinstance(query,str) or not 1<=len(query)<=200:raise ValueError('nonempty bounded query required')
    matches=list(re.finditer(r'[A-Za-z]+|[()]',query));last=0;ts=[]
    for m in matches:
        if query[last:m.start()].strip():raise ValueError('unsupported character')
        ts.append(m.group());last=m.end()
    if query[last:].strip() or not ts or len(ts)>64:raise ValueError('invalid or oversized query')
    pos=0
    def unary(depth):
        nonlocal pos
        if depth>16 or pos>=len(ts):raise ValueError('missing operand or excessive nesting')
        word=ts[pos];pos+=1
        if word=='NOT':return ('not',unary(depth+1))
        if word=='(':
            result=disjunction(depth+1)
            if pos>=len(ts) or ts[pos]!=')':raise ValueError('unmatched parenthesis')
            pos+=1;return result
        if word in ['AND','OR',')']:raise ValueError('operand required')
        return ('term',word.lower())
    def conjunction(depth):
        nonlocal pos
        node=unary(depth)
        while pos<len(ts) and ts[pos]=='AND':pos+=1;node=('and',node,unary(depth))
        return node
    def disjunction(depth):
        nonlocal pos
        node=conjunction(depth)
        while pos<len(ts) and ts[pos]=='OR':pos+=1;node=('or',node,conjunction(depth))
        return node
    tree=disjunction(0)
    if pos!=len(ts):raise ValueError('explicit operator required')
    return tree

def evaluate(tree,index,live):
    op=tree[0]
    if op=='term':return set(index.get(tree[1],set()))&set(live)
    if op=='not':return set(live)-evaluate(tree[1],index,live)
    a=evaluate(tree[1],index,live);b=evaluate(tree[2],index,live)
    if op=='and':return a&b
    if op=='or':return a|b
    raise ValueError('unknown operator')

def intersect(a,b):
    i=j=comparisons=0;out=[]
    while i<len(a) and j<len(b):
        comparisons+=1
        if a[i]==b[j]:out.append(a[i]);i+=1;j+=1
        elif a[i]<b[j]:i+=1
        else:j+=1
    return out,comparisons

def plan(terms,index,ascending):
    if not terms:raise ValueError('terms required')
    order=sorted(terms,key=lambda t:len(index.get(t,set())),reverse=not ascending);result=sorted(index.get(order[0],set()));count=0;sizes=[len(result)]
    for t in order[1:]:
        if not result:break
        result,n=intersect(result,sorted(index.get(t,set())));count+=n;sizes.append(len(result))
    return dict(order=order,result=result,comparisons=count,intermediate_sizes=sizes)

def demo():
    index=build();live=set(range(len(DOCUMENTS)))
    queries=['bicycle AND brake AND NOT paint','bicycle OR brake AND cable','(bicycle OR brake) AND cable','NOT bicycle','NOT quasar','NOT (bicycle OR car)','NOT bicycle AND NOT car']
    result={q:sorted(evaluate(parse(q),index,live)) for q in queries}
    terms=['bicycle','brake','adjustment']
    return dict(documents=list(DOCUMENTS),results=result,without_doc7=sorted(evaluate(parse('bicycle AND brake'),index,live-{7})),plans={'shortest_first':plan(terms,index,True),'longest_first':plan(terms,index,False)},empty_document_id=6,scope='Small explicit Boolean grammar: NOT before AND before OR, uppercase operators, complement over declared live IDs; not Lucene query syntax.')
'''
PROGRAMS['bm25']=r'''
def stats(documents=DOCUMENTS):
    rows=corpus(documents);counts=[Counter(ts) for ts in rows];nonempty=sum(bool(c) for c in counts);df=Counter(t for c in counts for t in c);lengths=[sum(c.values()) for c in counts]
    return dict(counts=counts,df=df,n=nonempty,lengths=lengths,average=sum(lengths)/nonempty if nonempty else 0.)

def idf(n,df,positive=True):
    if type(n) is not int or type(df) is not int or not 1<=df<=n:raise ValueError('1<=df<=n required')
    ratio=(n-df+.5)/(df+.5)
    return math.log1p(ratio) if positive else math.log(ratio)

def factor(tf,length,average,k1=1.2,b=.75):
    if type(tf) is not int or type(length) is not int or not 0<=tf<=length or not math.isfinite(average) or average<=0:raise ValueError('valid token counts and positive mean required')
    if not math.isfinite(k1) or not 0<=k1<=10 or not math.isfinite(b) or not 0<=b<=1:raise ValueError('bounded k1 and b required')
    if tf==0:return 0.
    return tf*(k1+1)/(tf+k1*(1-b+b*length/average))

def rank(query,documents=DOCUMENTS,k1=1.2,b=.75):
    factor(0,0,1,k1,b);s=stats(documents);terms=set(tokens(query));rows=[]
    if not s['n']:return []
    for doc,c in enumerate(s['counts']):
        pieces={t:idf(s['n'],s['df'][t])*factor(c[t],s['lengths'][doc],s['average'],k1,b) for t in sorted(terms) if s['df'][t] and c[t]}
        score=sum(pieces.values())
        if score>0:rows.append(dict(doc=doc,score=score,terms=pieces))
    return sorted(rows,key=lambda x:(-x['score'],x['doc']))

def demo():
    s=stats();query='bicycle brake cable';curves={str(k):[factor(tf,20,20,k,0) for tf in range(21)] for k in [0,.5,1.2,3.]}
    lengths=[2,4,8,16,32];penalty={str(b):[factor(2,n,8,1.2,b) for n in lengths] for b in [0,.75,1.]}
    return dict(documents=list(DOCUMENTS),query=query,nonempty_documents=s['n'],lengths=s['lengths'],average_length=s['average'],df=dict(s['df']),ranking=rank(query),without_length_norm=rank(query,b=0),repeated_query=rank(query+' cable cable'),tf_axis=list(range(21)),saturation=curves,length_axis=lengths,length_effect=penalty,common_term_idf=dict(term='bicycle',positive=idf(s['n'],s['df']['bicycle']),raw_rsj=idf(s['n'],s['df']['bicycle'],False)),unknown_query=rank('quasar'),empty_corpus=rank('brake',['','']),scope='Declared BM25 variant: positive IDF, k1+1 numerator, unique query terms and exact lengths; not byte-for-byte Lucene scoring.')
'''
PROGRAMS['vector']=r'''
import numpy as np

def fit(documents=DOCUMENTS):
    rows=corpus(documents);vocab=sorted(set(t for ts in rows for t in ts));counts=[Counter(ts) for ts in rows];df=np.array([sum(t in c for c in counts) for t in vocab]);idf=np.log((1+len(rows))/(1+df))+1
    return dict(vocab=vocab,idf=idf,counts=counts)

def weights(counts,vocab,idf,use_idf=True):
    v=np.array([1+math.log(counts[t]) if counts[t]>0 else 0. for t in vocab]);return v*idf if use_idf else v

def unit(v):
    v=np.asarray(v,dtype=float)
    if v.ndim!=1 or not np.isfinite(v).all():raise ValueError('finite vector required')
    # Rescale before squaring so finite extreme inputs retain their direction.
    scale=float(np.max(np.abs(v))) if v.size else 0.
    if scale==0:return np.zeros_like(v)
    w=v/scale;return w/np.linalg.norm(w)

def rank(query,documents=DOCUMENTS,document_idf=True):
    model=fit(documents);vocab=model['vocab'];idf=model['idf'];q=unit(weights(Counter(tokens(query)),vocab,idf));matrix=np.array([unit(weights(c,vocab,idf,document_idf)) for c in model['counts']]);scores=matrix@q
    return [dict(doc=i,score=float(scores[i])) for i in sorted(range(len(scores)),key=lambda i:(-scores[i],i)) if scores[i]>0]

def demo():
    model=fit();vocab=model['vocab'];idf=model['idf'];q=weights(Counter(tokens('bicycle brake cable')),vocab,idf);matrix=np.array([weights(c,vocab,idf) for c in model['counts']]);normed=np.array([unit(v) for v in matrix]);scores=normed@unit(q)
    geometry=[]
    for scale in [.5,1,2,4]:
        v=np.array([1.,1.])*scale;query=np.array([1.,0.]);geometry.append(dict(scale=scale,dot=float(v@query),cosine=float(unit(v)@unit(query)),squared_distance=float(np.sum((unit(v)-unit(query))**2))))
    return dict(documents=list(DOCUMENTS),vocabulary=vocab,idf=idf.tolist(),vectors=matrix.tolist(),normalized_vectors=normed.tolist(),query_vector=q.tolist(),scores=scores.tolist(),ranking=rank('bicycle brake cable'),document_without_idf=rank('bicycle brake cable',document_idf=False),order_collision=bool(np.array_equal(matrix[0],matrix[7])),geometry=geometry,unknown_query=rank('quasar'),empty_query=rank(''),scope='Sparse lexical coordinates stored densely for nine authored documents; no learned embeddings. Smoothed IDF, log TF and cosine are explicit conventions.')
'''
def main():
 outputs={P/(name+'.py'):COMMON+body+"\nif __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))\n" for name,body in PROGRAMS.items()}
 for path in outputs:assert not path.exists(),path
 for path,body in outputs.items():
  with path.open('x') as f:f.write(body)
 print('Five original standalone retrieval programs created.')
if __name__=='__main__':main()

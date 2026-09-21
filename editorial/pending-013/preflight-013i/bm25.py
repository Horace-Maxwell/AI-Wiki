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

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))

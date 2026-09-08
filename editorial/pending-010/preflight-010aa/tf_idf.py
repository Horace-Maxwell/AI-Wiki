"""Original inspectable TF-IDF and retrieval experiment on supplied token lists.

Named weighting formulas are separate from tokenization, vocabulary fitting,
normalization and scoring. No scikit-learn import or claimed full API clone.
"""
from collections import Counter
import json
import math


def document(row):
    if not isinstance(row,(list,tuple)) or any(not isinstance(t,str) or not t or any(0xD800<=ord(c)<=0xDFFF for c in t) for t in row):
        raise ValueError('Supply nonempty Unicode tokens without surrogates in a list')
    return list(row)


def corpus(rows,allow_empty=False):
    if not isinstance(rows,(list,tuple)) or (not rows and not allow_empty):raise ValueError('A document collection is required')
    return [document(row) for row in rows]


def fit(reference,tf='raw',idf='sklearn-smooth',norm='l2',log_base=math.e):
    reference=corpus(reference)
    if tf not in ['raw','binary','sublinear']:raise ValueError('Choose raw, binary or sublinear TF')
    if idf not in ['ir-book','sklearn-smooth','sklearn-no-smooth','none']:raise ValueError('Choose a named IDF formula')
    if norm not in ['none','l1','l2']:raise ValueError('Choose none, l1 or l2 normalization')
    if isinstance(log_base,bool) or not isinstance(log_base,(int,float)) or not math.isfinite(log_base) or log_base<=1:raise ValueError('Finite log base greater than one required')
    df=Counter();cf=Counter()
    for row in reference:df.update(set(row));cf.update(row)
    vocabulary=tuple(sorted(df))
    if not vocabulary:raise ValueError('The reference collection has no terms')
    n=len(reference);weights=[]
    for token in vocabulary:
        if idf=='none':value=1.
        elif idf=='sklearn-smooth':value=math.log((n+1)/(df[token]+1))/math.log(log_base)+1
        else:value=math.log(n/df[token])/math.log(log_base)+int(idf=='sklearn-no-smooth')
        weights.append(value)
    return {'vocabulary':vocabulary,'index':{t:i for i,t in enumerate(vocabulary)},'idf_weights':tuple(weights),
            'document_frequency':tuple(df[t] for t in vocabulary),'collection_frequency':tuple(cf[t] for t in vocabulary),
            'reference_documents':n,'tf':tf,'idf':idf,'norm':norm,'log_base':float(log_base)}


def transform(model,rows):
    result=[]
    for row in corpus(rows,allow_empty=True):
        counts=Counter(row);raw=[counts[t] for t in model['vocabulary']];weights=[]
        for count,idf in zip(raw,model['idf_weights']):
            if count==0:tf=0.
            elif model['tf']=='binary':tf=1.
            elif model['tf']=='sublinear':tf=1+math.log(count)
            else:tf=float(count)
            weights.append(tf*idf)
        length=math.hypot(*weights) if model['norm']=='l2' else math.fsum(abs(v) for v in weights)
        denominator=length if model['norm']!='none' else 1.
        if not math.isfinite(denominator):raise ValueError('Vector norm overflow')
        vector=[v/denominator for v in weights] if denominator else weights
        zero=not any(vector);unknown={t:c for t,c in sorted(counts.items()) if t not in model['index']}
        reason=('empty_input' if not row else 'all_oov' if not any(raw) else 'zero_idf_weights') if zero else None
        result.append({'counts':raw,'weighted':weights,'vector':vector,'zero_vector':zero,'zero_reason':reason,
                       'normalizer':denominator,'oov':unknown})
    return result


def checked_vectors(a,b):
    if not isinstance(a,(list,tuple)) or not isinstance(b,(list,tuple)) or len(a)!=len(b):raise ValueError('Matching vector shapes required')
    if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in [*a,*b]):raise ValueError('Finite vector entries required')


def dot(a,b):
    checked_vectors(a,b)
    try:value=math.fsum(x*y for x,y in zip(a,b))
    except OverflowError as error:raise ValueError('Dot product overflow') from error
    if not math.isfinite(value):raise ValueError('Dot product overflow')
    return value


def cosine(a,b):
    checked_vectors(a,b);na=math.hypot(*a);nb=math.hypot(*b)
    if not math.isfinite(na) or not math.isfinite(nb):raise ValueError('Vector norm overflow')
    if na==0 or nb==0:return None  # The cosine is mathematically undefined.
    return dot([v/na for v in a],[v/nb for v in b])


def rank(model,rows,query,metric='cosine'):
    if metric not in ['cosine','dot']:raise ValueError('Choose cosine or dot')
    rows=corpus(rows,allow_empty=True);query=document(query)
    q=transform(model,[query])[0];d=transform(model,rows)
    if q['zero_vector']:return {'status':'zero_query','query':q,'results':[],
                                'policy':'A zero query produces no ranking; it is not a perfectly matching query.'}
    results=[]
    for i,row in enumerate(d):
        value=cosine(q['vector'],row['vector']) if metric=='cosine' else dot(q['vector'],row['vector'])
        results.append({'document':i,'score':value if value is not None else 0.,'zero_document':row['zero_vector']})
    return {'status':'scored','query':q,'results':sorted(results,key=lambda x:(-x['score'],x['document'])),
            'policy':'Undefined zero-document cosine assigned retrieval score0; ties use original document index. No relevance labels or performance claim.'}


def describe(model):
    return {k:(list(v) if isinstance(v,tuple) else v) for k,v in model.items() if k!='index'}


def demo():
    reference=[['guide','orbit','orbit','satellite'],['guide','ocean','tide'],
               ['guide','orbit','tide'],['guide','ocean','ocean','tide']]
    query=['orbit','satellite'];variants={}
    for scheme in ['ir-book','sklearn-smooth','sklearn-no-smooth','none']:
        model=fit(reference,idf=scheme)
        variants[scheme]={'model':describe(model),'documents':transform(model,reference),
                          'ranking':rank(model,reference,query),'common_query':rank(model,reference,['guide'])}
    base=fit(reference,idf='ir-book');shifted=fit(reference+[['satellite']]*4,idf='ir-book')
    unnormalized=fit(reference,idf='ir-book',norm='none');binary=fit(reference,idf='ir-book',tf='binary')
    sublinear=fit(reference,idf='ir-book',tf='sublinear')
    return {'reference':reference,'query':query,'variants':variants,
            'dot_without_normalization':rank(unnormalized,reference,query,metric='dot'),
            'binary_documents':transform(binary,reference),'sublinear_documents':transform(sublinear,reference),
            'zero_cases':transform(base,[[],['unknownword'],['guide']]),
            'reference_shift':{'additional_documents':[['satellite']]*4,'old_idf':list(base['idf_weights']),
                               'new_idf':list(shifted['idf_weights']),'vocabulary':list(base['vocabulary']),
                               'old_model_documents':transform(base,reference),'new_model_documents':transform(shifted,reference)},
            'scope':'Original four-document collection. Raw tokens supplied; log-base affects IDF, while sublinear TF uses natural log. Reference statistics stay fixed during transform/rank. No tokenizer/API equivalence or real retrieval benchmark.'}


if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))

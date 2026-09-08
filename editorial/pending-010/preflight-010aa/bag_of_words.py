"""Original sparse count-vector teaching implementation on supplied token lists.

No tokenizer, automatic lowercasing, pretrained vocabulary or hidden UNK column.
Ordered n-grams retain local adjacency but their bag still loses global order.
"""
from collections import Counter
import json
import math


def tokens(document):
    if not isinstance(document,(list,tuple)):
        raise ValueError('Supply a token list, not a raw string')
    if any(not isinstance(t,str) or not t or any(0xD800<=ord(c)<=0xDFFF for c in t) for t in document):
        raise ValueError('Tokens must be nonempty Unicode strings without surrogates')
    return list(document)


def documents(corpus,allow_empty=False):
    if not isinstance(corpus,(list,tuple)) or (not corpus and not allow_empty):
        raise ValueError('Supply a document collection')
    return [tokens(row) for row in corpus]


def feature_counts(document,order=1,stop_words=()):
    row=tokens(document)
    if type(order) is not int or not 1<=order<=3:raise ValueError('Feature orders are1–3')
    stop=set(tokens(stop_words));kept=[word for word in row if word not in stop]
    return Counter(tuple(kept[i:i+order]) for i in range(max(0,len(kept)-order+1)))


def fit(corpus,order=1,min_df=1,max_features=None,stop_words=()):
    corpus=documents(corpus)
    if type(min_df) is not int or not 1<=min_df<=len(corpus):raise ValueError('min_df is an integer document count in1…N')
    if max_features is not None and (type(max_features) is not int or max_features<1):raise ValueError('Positive max_features or None required')
    stop=tuple(sorted(set(tokens(stop_words))));cf=Counter();df=Counter()
    for row in corpus:
        counts=feature_counts(row,order,stop);cf.update(counts);df.update(counts.keys())
    eligible=[f for f in cf if df[f]>=min_df]
    selected=sorted(eligible,key=lambda f:(-cf[f],f))[:max_features]
    vocabulary=tuple(sorted(selected))
    if not vocabulary:raise ValueError('No feature survives the declared training policy')
    return {'vocabulary':vocabulary,'index':{f:i for i,f in enumerate(vocabulary)},
            'document_frequency':tuple(df[f] for f in vocabulary),
            'collection_frequency':tuple(cf[f] for f in vocabulary),
            'training_documents':len(corpus),'order':order,'stop_words':stop,
            'min_df':min_df,'max_features':max_features}


def transform(model,corpus,binary=False):
    if type(binary) is not bool:raise ValueError('binary must be a Boolean')
    corpus=documents(corpus,allow_empty=True);indptr=[0];indices=[];data=[];unknown=[];occurrences=[]
    for row in corpus:
        counts=feature_counts(row,model['order'],model['stop_words']);items=[];missing=[]
        for feature,count in counts.items():
            if feature in model['index']:items.append((model['index'][feature],1 if binary else count))
            else:missing.append({'feature':list(feature),'occurrences':count})
        for column,value in sorted(items):indices.append(column);data.append(value)
        indptr.append(len(indices));unknown.append(sorted(missing,key=lambda x:x['feature']))
        occurrences.append(sum(counts.values()))
    return {'shape':[len(corpus),len(model['vocabulary'])],'indptr':indptr,'indices':indices,'data':data,
            'unknown_features':unknown,'generated_feature_occurrences':occurrences,'binary':binary}


def dense(matrix):
    n,d=matrix['shape'];result=[[0]*d for _ in range(n)]
    for row in range(n):
        for i in range(matrix['indptr'][row],matrix['indptr'][row+1]):
            result[row][matrix['indices'][i]]=matrix['data'][i]
    return result


def linear_scores(matrix,weights,bias=0.):
    if not isinstance(weights,(tuple,list)) or len(weights)!=matrix['shape'][1]:raise ValueError('One weight per vocabulary column required')
    if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in [*weights,bias]):raise ValueError('Finite scalar weights and bias required')
    scores=[]
    for row in range(matrix['shape'][0]):
        try:score=math.fsum([bias]+[weights[matrix['indices'][i]]*matrix['data'][i] for i in range(matrix['indptr'][row],matrix['indptr'][row+1])])
        except OverflowError as error:raise ValueError('Linear score overflow') from error
        if not math.isfinite(score):raise ValueError('Linear score overflow')
        scores.append(score)
    return scores


def storage_counts(matrix):
    n,d=matrix['shape'];nnz=len(matrix['data'])
    return {'dense_cells':n*d,'nonzero_cells':nnz,'csr_numeric_entries':2*nnz+n+1,
            'density':nnz/(n*d) if n*d else 0.,
            'scope':'Entry counts only; Python object overhead and vocabulary storage are not bytes measured here.'}


def demo():
    train=[['nurses','train','pilots'],['pilots','train','nurses'],['pilots','train','pilots'],['quiet','trains','arrive']]
    model=fit(train);matrix=transform(model,train);binary=transform(model,train,binary=True)
    weights=[{'nurses':2.,'pilots':-1.,'train':.5}.get(f[0],0.) for f in model['vocabulary']]
    bigram=fit(train,order=2)
    # The same multiset of directed bigrams can still form different sequences.
    walks=[list('abaca'),list('acaba')];walk_model=fit(walks,order=2)
    stop_examples=[['tea','not','hot'],['tea','hot']]
    stop_model=fit(stop_examples,stop_words=('not',))
    pruned=fit(train,max_features=2)
    return {'training':train,'vocabulary':[list(f) for f in model['vocabulary']],
            'document_frequency':list(model['document_frequency']),'collection_frequency':list(model['collection_frequency']),
            'counts':matrix,'dense_counts':dense(matrix),'binary_counts':dense(binary),'storage':storage_counts(matrix),
            'linear_weights':weights,'linear_scores':linear_scores(matrix,weights),
            'unigram_role_swap_equal':dense(matrix)[0]==dense(matrix)[1],
            'bigram_role_swap_equal':dense(transform(bigram,train[:2]))[0]==dense(transform(bigram,train[:2]))[1],
            'bigram_walk_collision':{'sequences':walks,'vocabulary':[list(f) for f in walk_model['vocabulary']],
                                     'counts':dense(transform(walk_model,walks))},
            'stopword_collision':{'documents':stop_examples,'stop_words':['not'],'counts':dense(transform(stop_model,stop_examples))},
            'held_out':transform(model,[['nurses','newword','newword'],[],['Nurses']]),
            'pruned_vocabulary':[list(f) for f in pruned['vocabulary']],
            'scope':'Original tiny supplied token lists, deterministic training-only vocabulary and CSR entry counts. No classifier fitting, tokenizer or retrieval-quality benchmark.'}


if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))

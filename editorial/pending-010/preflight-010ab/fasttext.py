"""Original inspectable subword-vector lab; NumPy 1.26.4.

Explicit Unicode code-point n-grams, legacy signed-byte FNV hashing, repeated
bucket contributions and exact sum/mean chain rules. Trains a fixed tiny SGNS
objective; not an API clone, pretrained language model or quality benchmark.
"""
from collections import Counter
import json,math
import numpy as np


def word_ok(word):
    if not isinstance(word,str) or not word or any(c.isspace() or c in '<>' or 0xD800<=ord(c)<=0xDFFF for c in word):raise ValueError('One nonempty token, without whitespace, reserved boundaries or surrogates, required')
    return word


def positive_integer(value):
    if type(value) is not int or value<1:raise ValueError('Positive integer required')
    return value


def substrings(word,minn=3,maxn=6):
    word_ok(word);positive_integer(minn);positive_integer(maxn)
    if minn>maxn:raise ValueError('minn must not exceed maxn')
    framed='<'+word+'>';result=[]
    for i in range(len(framed)):
        for length in range(minn,min(maxn,len(framed)-i)+1):
            if length==1 and (i==0 or i+length==len(framed)):continue
            result.append(framed[i:i+length])
    return result


def hash32(text,signed_bytes=True):
    if not isinstance(text,str) or any(0xD800<=ord(c)<=0xDFFF for c in text):raise ValueError('Unicode scalar string required')
    if type(signed_bytes) is not bool:raise ValueError('Boolean hash compatibility policy required')
    h=2166136261
    for byte in text.encode('utf-8'):
        value=byte-256 if signed_bytes and byte>=128 else byte
        h=((h^(value&0xffffffff))*16777619)&0xffffffff
    return h


def build(sentences,minn=3,maxn=4,buckets=61,dim=3,seed=17):
    positive_integer(buckets);positive_integer(dim)
    if type(seed) is not int or seed<0:raise ValueError('Nonnegative integer seed required')
    if not isinstance(sentences,(list,tuple)) or not sentences:raise ValueError('Tokenized sentences required')
    for row in sentences:
        if not isinstance(row,(list,tuple)):raise ValueError('Each sentence must be a token list')
        for w in row:word_ok(w)
    counts=Counter(w for row in sentences for w in row);words=tuple(sorted(counts))
    if not words:raise ValueError('No training vocabulary')
    grams={g for w in words for g in substrings(w,minn,maxn)};rng=np.random.default_rng(seed)
    return {'words':words,'index':{w:i for i,w in enumerate(words)},'counts':np.array([counts[w] for w in words],dtype=float),
            'minn':minn,'maxn':maxn,'buckets':buckets,'gram_inventory':grams,'touched_rows':set(),
            'parameters':{'input':rng.uniform(-.1,.1,(len(words)+buckets,dim)),'output':rng.uniform(-.1,.1,(len(words),dim))}}


def features(model,word):
    word_ok(word);v=len(model['words']);rows=[]
    if word in model['index']:rows.append({'id':model['index'][word],'text':word,'kind':'whole_word','seen_gram':None})
    for gram in substrings(word,model['minn'],model['maxn']):
        rows.append({'id':v+hash32(gram)%model['buckets'],'text':gram,'kind':'subword','seen_gram':gram in model['gram_inventory']})
    return rows


def vector(model,word,aggregation='mean'):
    if aggregation not in ('sum','mean'):raise ValueError('Choose sum or mean')
    trace=features(model,word);params=model['parameters'];ids=[r['id'] for r in trace]
    value=params['input'][ids].sum(axis=0) if ids else np.zeros(params['input'].shape[1])
    if aggregation=='mean' and ids:value=value/len(ids)
    return {'word':word,'known_word':word in model['index'],'aggregation':aggregation,'feature_count':len(ids),'trace':trace,'vector':value.tolist(),
            'used_in_update_occurrences':sum(i in model['touched_rows'] for i in ids),'zero_reason':'no_subwords' if not ids else ('zero_sum' if not np.any(value) else None)}


def index_list(values,size,empty=False):
    if not isinstance(values,(list,tuple)) or (not values and not empty) or any(type(i) is not int or not 0<=i<size for i in values):raise ValueError('Valid index list required')
    return list(values)


def sigmoid(x):
    out=np.empty_like(x);positive=x>=0;out[positive]=1/(1+np.exp(-x[positive]));e=np.exp(x[~positive]);out[~positive]=e/(1+e)
    return out


def loss_gradient(parameters,inputs,target,negatives,aggregation='sum'):
    if not isinstance(parameters,dict) or set(parameters)!= {'input','output'}:raise ValueError('Input and output matrices required')
    a,b=(np.asarray(parameters[k],dtype=float) for k in ('input','output'))
    if a.ndim!=2 or b.ndim!=2 or not all(a.shape) or not all(b.shape) or a.shape[1]!=b.shape[1] or not np.isfinite(a).all() or not np.isfinite(b).all():raise ValueError('Finite compatible parameter matrices required')
    inputs=index_list(inputs,len(a));index_list([target],len(b));negatives=index_list(negatives,len(b),True)
    if target in negatives:raise ValueError('This lab requires negative draws to exclude the positive target')
    if aggregation not in ('sum','mean'):raise ValueError('Choose sum or mean')
    scale=1/len(inputs) if aggregation=='mean' else 1.
    with np.errstate(over='raise',invalid='raise'):
        try:
            h=a[inputs].sum(axis=0)*scale;targets=[target]+negatives;scores=b[targets]@h
            signs=np.ones(len(targets));signs[0]=-1;loss=float(np.logaddexp(0,signs*scores).sum());delta=sigmoid(scores);delta[0]-=1
            da=np.zeros_like(a);db=np.zeros_like(b);np.add.at(da,inputs,scale*(delta@b[targets]));np.add.at(db,targets,delta[:,None]*h)
        except FloatingPointError as error:raise ValueError('Objective arithmetic overflow') from error
    if not math.isfinite(loss) or not np.isfinite(da).all() or not np.isfinite(db).all():raise ValueError('Nonfinite objective or gradient')
    return loss,{'input':da,'output':db}


def fixed_events(model,sentences,k=2,seed=23):
    if type(k) is not int or k<0 or type(seed) is not int or seed<0:raise ValueError('Nonnegative integer draws and seed required')
    rng=np.random.default_rng(seed);result=[]
    if not isinstance(sentences,(list,tuple)):raise ValueError('Sentence collection required')
    for sentence in sentences:
        if not isinstance(sentence,(list,tuple)) or any(word_ok(w) not in model['index'] for w in sentence):raise ValueError('Fixed training words required')
        for i,word in enumerate(sentence):
            for j in [i-1,i+1]:
                if not 0<=j<len(sentence):continue
                target=model['index'][sentence[j]];weights=np.sqrt(model['counts']);weights[target]=0
                if k and not weights.sum():raise ValueError('No supported negative target remains')
                negatives=rng.choice(len(weights),size=k,replace=True,p=weights/weights.sum()).tolist() if k else []
                result.append({'word':word,'input':[r['id'] for r in features(model,word)],'target':target,'negative':negatives})
    return result


def batch(parameters,events,aggregation):
    if not events:raise ValueError('Nonempty fixed training event list required')
    gradient={k:np.zeros_like(v) for k,v in parameters.items()};total=0.
    for row in events:
        value,g=loss_gradient(parameters,row['input'],row['target'],row['negative'],aggregation);total+=value
        for key in gradient:gradient[key]+=g[key]
    return total/len(events),{k:v/len(events) for k,v in gradient.items()}


def train(model,events,steps=60,rate=.2,aggregation='sum'):
    if type(steps) is not int or steps<0:raise ValueError('Nonnegative integer steps required')
    if isinstance(rate,bool) or not isinstance(rate,(int,float)) or not math.isfinite(rate) or rate<=0:raise ValueError('Positive finite rate required')
    result={**model,'parameters':{k:v.copy() for k,v in model['parameters'].items()},'touched_rows':set(model['touched_rows'])}
    p=result['parameters'];value,grad=batch(p,events,aggregation);trace=[value]
    for _ in range(steps):
        norm=sum(float(np.sum(g*g)) for g in grad.values())
        if norm<1e-24:break
        step=rate
        for attempt in range(40):
            candidate={k:p[k]-step*grad[k] for k in p}
            try:new,ng=batch(candidate,events,aggregation)
            except ValueError:new=math.inf
            if new<=value-1e-4*step*norm:break
            step*=.5
        else:raise ValueError('No decreasing step found')
        p,value,grad=candidate,new,ng;trace.append(value)
        result['touched_rows'].update(i for row in events for i in row['input'])
    result['parameters']=p
    return result,trace


def demo():
    sentences=[['cats','play'],['dogs','play'],['cat','plays'],['dog','plays'],['cats','walk'],['dogs','walk']]
    model=build(sentences);events=fixed_events(model,sentences);fitted,trace=train(model,events)
    tiny=build([['cat','dog']],minn=3,maxn=3,buckets=1);left=vector(tiny,'zzzz');right=vector(tiny,'qqqq')
    short=build([['longword','otherword']],minn=6,maxn=6)
    return {'training':sentences,'vocabulary':list(model['words']),'counts':model['counts'].tolist(),'events':len(events),
            'config':{'minn':model['minn'],'maxn':model['maxn'],'buckets':model['buckets'],'training_aggregation':'sum','export_aggregation':'mean','noise_power':.5,'exclude_positive':True},
            'loss_trace':trace,'queries':[vector(fitted,w) for w in ['cats','catlike','東京']],
            'known_sum':vector(fitted,'cats','sum'),'known_mean':vector(fitted,'cats','mean'),
            'collision':{'left':left,'right':right,'equal_vectors':left['vector']==right['vector'],'shared_raw_grams':sorted(set(r['text'] for r in left['trace'])&set(r['text'] for r in right['trace']))},
            'short_oov':vector(short,'a'),'hash_examples':{word:{'legacy_signed':hash32(word),'unsigned_fnv1a':hash32(word,False)} for word in ['a','é','研究']},
            'scope':'Original fixed tiny subword-SGNS objective. Unicode scalar n-grams, repeated hashed occurrences and separate whole-word rows. Paper-style sum training and explicit mean export; not the author unsupervised gradient scaling or API. Touched rows mean participation in accepted updates, not semantic quality. Unused random buckets can contribute to OOV vectors.'}


if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))

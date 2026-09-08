"""Original small Word2vec objective lab; NumPy 1.26.4.

Full-softmax CBOW/skip-gram and explicitly fixed SGNS draws. Deterministic batch
steps are teaching choices, not the threaded author C implementation. No claim
of semantic quality, calibrated SGNS probabilities or hierarchical softmax.
"""
from collections import Counter
import json,math
import numpy as np


def integer(x,minimum=1):
    if type(x) is not int or x<minimum:raise ValueError('Integer outside supported range')
    return x


def vocabulary(sentences):
    if not isinstance(sentences,(list,tuple)) or not sentences:raise ValueError('Supply tokenized sentences')
    rows=[]
    for row in sentences:
        if not isinstance(row,(list,tuple)) or any(not isinstance(w,str) or not w or any(0xD800<=ord(c)<=0xDFFF for c in w) for w in row):raise ValueError('Nonempty Unicode tokens without surrogates required')
        rows.append(list(row))
    counts=Counter(w for row in rows for w in row);words=tuple(sorted(counts))
    if not words:raise ValueError('No training words')
    return {'words':words,'index':{w:i for i,w in enumerate(words)},'counts':np.array([counts[w] for w in words],dtype=float),'sentences':rows}


def examples(vocab,window=1,kind='skipgram'):
    integer(window)
    if kind not in ('skipgram','cbow'):raise ValueError('Choose skipgram or cbow')
    result=[]
    for row in vocab['sentences']:
        ids=[vocab['index'][w] for w in row]
        for i,center in enumerate(ids):
            context=[ids[j] for j in range(max(0,i-window),min(len(ids),i+window+1)) if j!=i]
            if kind=='cbow' and context:result.append({'input':context,'target':center})
            if kind=='skipgram':result.extend({'input':[center],'target':target} for target in context)
    return result


def initialize(size,dim=3,seed=7):
    integer(size);integer(dim);integer(seed,0);rng=np.random.default_rng(seed)
    return {k:rng.uniform(-.1,.1,(size,dim)) for k in ('input','output')}


def matrices(model):
    if not isinstance(model,dict) or set(model)!= {'input','output'}:raise ValueError('Input and output matrices required')
    a,b=(np.asarray(model[k],dtype=float) for k in ('input','output'))
    if a.ndim!=2 or not all(a.shape) or b.shape!=a.shape or not np.isfinite(a).all() or not np.isfinite(b).all():raise ValueError('Finite matching vocabulary-by-dimension matrices required')
    return a,b


def ids(values,size,empty=False):
    if not isinstance(values,(list,tuple)) or (not values and not empty) or any(type(i) is not int or not 0<=i<size for i in values):raise ValueError('Valid vocabulary index list required')
    return list(values)


def sigmoid(values):
    x=np.asarray(values,dtype=float);out=np.empty_like(x);positive=x>=0
    out[positive]=1/(1+np.exp(-x[positive]));e=np.exp(x[~positive]);out[~positive]=e/(1+e)
    return out


def loss_gradient(model,inputs,target,negative=None):
    a,b=matrices(model);inputs=ids(inputs,len(a));ids([target],len(a))
    with np.errstate(over='raise',invalid='raise',divide='raise'):
        try:
            h=a[inputs].mean(axis=0);da=np.zeros_like(a);db=np.zeros_like(b)
            if negative is None:
                scores=b@h;shifted=scores-scores.max();weights=np.exp(shifted);prob=weights/weights.sum()
                loss=float(np.log(weights.sum())-shifted[target]);delta=prob.copy();delta[target]-=1
                db=delta[:,None]*h;dh=delta@b
                diagnostics={'kind':'softmax','probabilities':prob.tolist(),'probability_sum':float(prob.sum())}
            else:
                targets=[target]+ids(negative,len(a),empty=True);scores=b[targets]@h
                signs=np.ones(len(targets));signs[0]=-1
                loss=float(np.logaddexp(0,signs*scores).sum());delta=sigmoid(scores);delta[0]-=1
                np.add.at(db,targets,delta[:,None]*h);dh=delta@b[targets]
                diagnostics={'kind':'sgns','draws':targets[1:],'logits':scores.tolist(),'binary_scores':sigmoid(scores).tolist()}
            np.add.at(da,inputs,dh/len(inputs))
        except FloatingPointError as error:raise ValueError('Objective arithmetic overflow') from error
    if not math.isfinite(loss) or not np.isfinite(da).all() or not np.isfinite(db).all():raise ValueError('Nonfinite objective or gradient')
    return loss,{'input':da,'output':db},diagnostics


def noise_distribution(counts,power=.75,exclude=None):
    c=np.asarray(counts,dtype=float)
    if c.ndim!=1 or not len(c) or not np.isfinite(c).all() or np.any(c<=0):raise ValueError('Positive finite training counts required')
    if isinstance(power,bool) or not isinstance(power,(int,float)) or not math.isfinite(power) or not 0<=power<=1:raise ValueError('Noise power must lie in [0,1]')
    logweights=power*np.log(c);weights=np.exp(logweights-logweights.max())
    if exclude is not None:ids([exclude],len(c));weights[exclude]=0
    if not weights.sum():raise ValueError('No supported negative target remains')
    return weights/weights.sum()


def fixed_negatives(rows,counts,k=2,seed=11,exclude_positive=False):
    integer(k,0);integer(seed,0)
    if type(exclude_positive) is not bool:raise ValueError('Boolean exclusion policy required')
    rng=np.random.default_rng(seed);result=[]
    for row in rows:
        distribution=noise_distribution(counts,exclude=row['target'] if exclude_positive and k else None)
        result.append({**row,'negative':rng.choice(len(distribution),size=k,replace=True,p=distribution).tolist()})
    return result


def batch(model,rows):
    a,b=matrices(model)
    if not isinstance(rows,(list,tuple)) or not rows:raise ValueError('Nonempty event list required')
    gradient={'input':np.zeros_like(a),'output':np.zeros_like(b)};loss=0.
    for row in rows:
        value,g,_=loss_gradient(model,row['input'],row['target'],row.get('negative'))
        loss+=value
        for key in gradient:gradient[key]+=g[key]
    for key in gradient:gradient[key]/=len(rows)
    return loss/len(rows),gradient


def train(initial,rows,steps=60,rate=1.):
    integer(steps,0)
    if isinstance(rate,bool) or not isinstance(rate,(int,float)) or not math.isfinite(rate) or rate<=0:raise ValueError('Positive finite initial step required')
    matrices(initial);model={k:np.array(v,dtype=float,copy=True) for k,v in initial.items()};value,grad=batch(model,rows);trace=[value]
    for _ in range(steps):
        norm=sum(float(np.sum(g*g)) for g in grad.values())
        if norm<1e-24:break
        step=rate
        for attempt in range(40):
            candidate={k:model[k]-step*grad[k] for k in model}
            try:new,ng=batch(candidate,rows)
            except ValueError:new=math.inf
            if new<=value-1e-4*step*norm:break
            step*=.5
        else:raise ValueError('No decreasing step found')
        model,value,grad=candidate,new,ng;trace.append(value)
    return model,trace


def demo():
    text=[['blue','bird','flies'],['red','bird','flies'],['blue','fish','swims'],['red','fish','swims']]+[['blue','bird','flies']]*3
    vocab=vocabulary(text);sg=examples(vocab);cbow=examples(vocab,kind='cbow');fixed=fixed_negatives(sg,vocab['counts'])
    initial=initialize(len(vocab['words']));runs={}
    for name,rows in [('skipgram_softmax',sg),('cbow_softmax',cbow),('sgns_fixed_draws',fixed)]:
        model,trace=train(initial,rows)
        runs[name]={'events':len(rows),'loss_trace':trace,'input_vectors':model['input'].tolist(),'output_vectors':model['output'].tolist()}
    hand={'input':np.array([[1.,0.],[0.,1.],[1.,1.]]),'output':np.zeros((3,2))}
    soft,softgrad,sd=loss_gradient(hand,[0,1],2);neg,ng,nd=loss_gradient(hand,[0],1,[2,2])
    return {'training':text,'vocabulary':list(vocab['words']),'counts':vocab['counts'].tolist(),'skipgram_events':sg,'cbow_events':cbow,
            'noise_distribution_power075':noise_distribution(vocab['counts']).tolist(),'fixed_negative_events':fixed,'runs':runs,
            'hand':{'softmax_loss':soft,'softmax':sd,'softmax_output_gradient':softgrad['output'].tolist(),'sgns_loss':neg,'sgns':nd,'sgns_output_gradient':ng['output'].tolist()},
            'scope':'Original small fixed-window corpus. Batch mean per event; fixed replacement noise draws may include the positive target. Exact chain-rule mean-CBOW gradients; no threaded C, random windows, subsampling, hierarchical softmax or semantic-quality reproduction.'}


if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))

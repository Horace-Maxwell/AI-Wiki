"""Original tiny GloVe objective and co-occurrence laboratory; NumPy 1.26.4.

Uses a half-scaled weighted-square sum over positive counts and deterministic
full-batch descent. It does not reproduce author AdaGrad/Hogwild code, claim
semantic quality, or replace absent co-occurrences by observed zero targets.
"""
from collections import Counter
import json,math
import numpy as np


def positive_integer(value):
    if type(value) is not int or value<1:raise ValueError('Positive integer required')
    return value


def cooccurrences(sentences,window=2,weighted=True,symmetric=True):
    positive_integer(window)
    if type(weighted) is not bool or type(symmetric) is not bool:raise ValueError('Boolean counting policies required')
    if not isinstance(sentences,(list,tuple)) or not sentences:raise ValueError('Tokenized sentence collection required')
    rows=[]
    for row in sentences:
        if not isinstance(row,(list,tuple)) or any(not isinstance(w,str) or not w or any(0xD800<=ord(c)<=0xDFFF for c in w) for w in row):raise ValueError('Nonempty Unicode tokens without surrogates required')
        rows.append(list(row))
    counts=Counter(w for row in rows for w in row);words=tuple(sorted(counts))
    if not words:raise ValueError('No training words')
    index={w:i for i,w in enumerate(words)};x=np.zeros((len(words),len(words)))
    for row in rows:
        for i,w in enumerate(row):
            for j in range(max(0,i-window),i):
                amount=1/(i-j) if weighted else 1.;a,b=index[w],index[row[j]]
                x[a,b]+=amount
                if symmetric:x[b,a]+=amount
    return {'vocabulary':words,'index':index,'matrix':x,'token_counts':dict(counts),'window':window,'weighted':weighted,'symmetric':symmetric}


def initialize(size,dim=3,seed=13):
    positive_integer(size);positive_integer(dim)
    if type(seed) is not int or seed<0:raise ValueError('Nonnegative integer seed required')
    rng=np.random.default_rng(seed)
    return {'word':rng.uniform(-.1,.1,(size,dim)),'context':rng.uniform(-.1,.1,(size,dim)),
            'word_bias':np.zeros(size),'context_bias':np.zeros(size)}


def checked(model,x):
    keys={'word','context','word_bias','context_bias'}
    if not isinstance(model,dict) or set(model)!=keys:raise ValueError('Two matrices and two bias vectors required')
    p={k:np.asarray(v,dtype=float) for k,v in model.items()};a=p['word'];x=np.asarray(x,dtype=float)
    if a.ndim!=2 or not all(a.shape) or p['context'].shape!=a.shape or p['word_bias'].shape!=(len(a),) or p['context_bias'].shape!=(len(a),):raise ValueError('Parameter shapes disagree')
    if x.shape!=(len(a),len(a)) or not np.isfinite(x).all() or np.any(x<0) or any(not np.isfinite(v).all() for v in p.values()):raise ValueError('Finite parameters and nonnegative square counts required')
    return p,x


def weighting(x,xmax=3.,alpha=.75):
    if any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in (xmax,alpha)) or xmax<=0 or not 0<alpha<=1:raise ValueError('Positive xmax and alpha in (0,1] required')
    x=np.asarray(x,dtype=float)
    if not np.isfinite(x).all() or np.any(x<0):raise ValueError('Nonnegative finite counts required')
    f=np.zeros_like(x);low=(x>0)&(x<xmax);f[low]=(x[low]/xmax)**alpha;f[x>=xmax]=1.
    return f


def loss_gradient(model,x,xmax=3.,alpha=.75):
    p,x=checked(model,x);mask=x>0;f=weighting(x,xmax,alpha);target=np.zeros_like(x);target[mask]=np.log(x[mask])
    with np.errstate(over='raise',invalid='raise'):
        try:
            prediction=p['word']@p['context'].T+p['word_bias'][:,None]+p['context_bias'][None,:]
            residual=np.zeros_like(x);residual[mask]=prediction[mask]-target[mask]
            delta=f*residual;loss=float(.5*np.sum(delta*residual))
            grad={'word':delta@p['context'],'context':delta.T@p['word'],'word_bias':delta.sum(axis=1),'context_bias':delta.sum(axis=0)}
        except FloatingPointError as error:raise ValueError('Objective arithmetic overflow') from error
    if not math.isfinite(loss) or any(not np.isfinite(g).all() for g in grad.values()):raise ValueError('Nonfinite loss or gradient')
    return loss,grad,{'prediction':prediction,'residual':residual,'weight':f,'observed':mask,'target':target}


def train(initial,x,steps=100,rate=.1,xmax=3.,alpha=.75):
    checked(initial,x)
    if type(steps) is not int or steps<0:raise ValueError('Nonnegative integer step count required')
    if isinstance(rate,bool) or not isinstance(rate,(int,float)) or not math.isfinite(rate) or rate<=0:raise ValueError('Positive finite step required')
    model={k:np.array(v,dtype=float,copy=True) for k,v in initial.items()};value,grad,_=loss_gradient(model,x,xmax,alpha);trace=[value]
    for _ in range(steps):
        norm=sum(float(np.sum(g*g)) for g in grad.values())
        if norm<1e-24:break
        step=rate
        for attempt in range(40):
            candidate={k:model[k]-step*grad[k] for k in model}
            try:new,ng,_=loss_gradient(candidate,x,xmax,alpha)
            except ValueError:new=math.inf
            if new<=value-1e-4*step*norm:break
            step*=.5
        else:raise ValueError('No decreasing step found')
        model,value,grad=candidate,new,ng;trace.append(value)
    return model,trace


def cosine(a,b):
    a=np.asarray(a,dtype=float);b=np.asarray(b,dtype=float)
    if a.ndim!=1 or b.shape!=a.shape or not np.isfinite(a).all() or not np.isfinite(b).all():raise ValueError('Finite vectors with matching dimensions required')
    na=math.hypot(*a);nb=math.hypot(*b)
    if not math.isfinite(na) or not math.isfinite(nb):raise ValueError('Norm overflow')
    return None if not na or not nb else float((a/na)@(b/nb))


def demo():
    sentences=[['blue','bird','flies'],['red','bird','flies'],['blue','fish','swims'],['red','fish','swims']]+[['blue','bird','flies']]*3
    counts=cooccurrences(sentences);x=counts['matrix'];model,trace=train(initialize(len(x)),x)
    _,_,d=loss_gradient(model,x);fits=[]
    for i,j in zip(*np.nonzero(x)):
        fits.append({'word':counts['vocabulary'][i],'context':counts['vocabulary'][j],'count':float(x[i,j]),'weight':float(d['weight'][i,j]),
                     'log_target':float(d['target'][i,j]),'score':float(d['prediction'][i,j]),'residual':float(d['residual'][i,j])})
    a=np.array([[1.,0.],[1.,1.]]);b=np.array([[.2,.5],[-.4,.3]]);transform=np.diag([2.,.5]);aa=a@transform;bb=b@np.linalg.inv(transform).T
    return {'training':sentences,'vocabulary':list(counts['vocabulary']),'cooccurrences':x.tolist(),'weighting':{'xmax':3.,'alpha':.75},
            'loss_trace':trace,'observed_fits':fits,'unobserved_pairs':int(np.count_nonzero(x==0)),
            'word_vectors':model['word'].tolist(),'context_vectors':model['context'].tolist(),'sum_vectors':(model['word']+model['context']).tolist(),
            'word_bias':model['word_bias'].tolist(),'context_bias':model['context_bias'].tolist(),
            'nonidentifiability':{'old_pair_scores':(a@b.T).tolist(),'new_pair_scores':(aa@bb.T).tolist(),
                                 'old_word_cosine':cosine(a[0],a[1]),'new_word_cosine':cosine(aa[0],aa[1])},
            'scope':'Original tiny symmetric inverse-distance counts; sentence boundaries retained. Half-scaled weighted-square sum on positive cells only; xmax3 is a teaching choice, not paper default100. Full-batch backtracking, not author AdaGrad/Hogwild. No semantic-quality benchmark.'}


if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))

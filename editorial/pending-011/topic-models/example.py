"""Original dense pLSA teaching baseline: ordinary EM, not tempered EM."""
import json, math, sys
import numpy as np


def counts(value):
    raw=np.asarray(value)
    if raw.dtype.kind=='b':raise ValueError('Counts must be integers, not booleans')
    x=np.asarray(value,dtype=float)
    if x.ndim!=2 or min(x.shape)<1 or x.shape[0]>128 or x.shape[1]>256:raise ValueError('Use 1..128 documents and 1..256 words')
    if not np.isfinite(x).all() or (x<0).any() or (x!=np.floor(x)).any() or x.sum()>1e7:raise ValueError('Use finite nonnegative integer counts, total at most1e7')
    return x


def state(x,theta,phi):
    x=counts(x);theta=np.asarray(theta,dtype=float);phi=np.asarray(phi,dtype=float)
    if theta.ndim!=2 or phi.ndim!=2 or theta.shape[0]!=len(x) or phi.shape[1]!=x.shape[1] or theta.shape[1]!=len(phi):raise ValueError('Incompatible state dimensions')
    k=len(phi)
    if not 1<=k<=16 or x.size*k>1000000:raise ValueError('Teaching state exceeds its dense size cap')
    for a in (theta,phi):
        if not np.isfinite(a).all() or (a<0).any() or not np.allclose(a.sum(1),1,rtol=0,atol=1e-12):raise ValueError('State rows must be probability distributions')
    return x,theta,phi


def expectation(x,theta,phi):
    x,theta,phi=state(x,theta,phi);joint=theta[:,:,None]*phi[None,:,:];p=joint.sum(1)
    if ((p==0)&(x>0)).any():raise ValueError('An observed word has zero model probability')
    q=np.divide(joint,p[:,None,:],out=np.zeros_like(joint),where=p[:,None,:]>0)
    observed=x>0;ll=float(np.sum(x[observed]*np.log(p[observed])))
    return q,ll


def step(x,theta,phi,freeze_phi=False):
    x,theta,phi=state(x,theta,phi);q,before=expectation(x,theta,phi);expected=x[:,None,:]*q
    doc=expected.sum(2);n=doc.sum(1,keepdims=True)
    new_theta=np.divide(doc,n,out=theta.copy(),where=n>0)
    new_phi=phi.copy()
    if not freeze_phi:
        word=expected.sum(0);total=word.sum(1,keepdims=True);new_phi=np.divide(word,total,out=phi.copy(),where=total>0)
    _,after=expectation(x,new_theta,new_phi)
    if after<before-1e-10*(1+abs(before)):raise ArithmeticError('EM likelihood decreased beyond rounding tolerance')
    return new_theta,new_phi,after


def iterations(value):
    if isinstance(value,bool) or not isinstance(value,(int,np.integer)) or not 0<=value<=2000:raise ValueError('Use 0..2000 iterations')
    return int(value)


def fit(x,k=2,steps=80,seed=7):
    x=counts(x);steps=iterations(steps)
    if isinstance(k,bool) or not isinstance(k,(int,np.integer)) or not 1<=k<=16 or x.size*k>1000000:raise ValueError('Invalid topic count or dense size')
    if x.sum()==0:raise ValueError('Training corpus must contain a word')
    rng=np.random.default_rng(seed);theta=rng.random((len(x),k))+.1;theta/=theta.sum(1,keepdims=True)
    phi=rng.random((k,x.shape[1]))+.1;phi/=phi.sum(1,keepdims=True);trace=[expectation(x,theta,phi)[1]]
    for _ in range(steps):theta,phi,ll=step(x,theta,phi);trace.append(ll)
    return {'theta':theta,'phi':phi,'log_likelihood':trace}


def fold_in(x,phi,steps=80):
    x=counts(x);phi=np.asarray(phi,dtype=float)
    if phi.ndim!=2 or len(phi)<1:raise ValueError('Supply a topic-word matrix')
    theta=np.full((len(x),len(phi)),1/len(phi));trace=[expectation(x,theta,phi)[1]]
    for _ in range(iterations(steps)):theta,_,ll=step(x,theta,phi,True);trace.append(ll)
    return {'theta':theta,'log_likelihood':trace}


def vocabulary(documents):
    if not documents or any(not isinstance(doc,list) or any(not isinstance(w,str) or not w for w in doc) for doc in documents):raise ValueError('Supply lists of nonempty token strings')
    vocab=sorted({w for doc in documents for w in doc})
    if not 1<=len(vocab)<=256:raise ValueError('Training vocabulary must have 1..256 words')
    return vocab


def vectorize(documents,vocab):
    if len(set(vocab))!=len(vocab) or not vocab or len(vocab)>256 or any(not isinstance(w,str) or not w for w in vocab):raise ValueError('Invalid vocabulary')
    if not documents or len(documents)>128:raise ValueError('Use1..128 documents')
    index={w:i for i,w in enumerate(vocab)};x=np.zeros((len(documents),len(vocab)));ignored=[]
    for d,doc in enumerate(documents):
        if not isinstance(doc,list) or any(not isinstance(w,str) or not w for w in doc):raise ValueError('Supply token lists')
        ignored.append([w for w in doc if w not in index])
        for word in doc:
            if word in index:x[d,index[word]]+=1
    return counts(x),ignored


def score(x,theta,phi):
    x=counts(x);_,ll=expectation(x,theta,phi);n=int(x.sum())
    lp=-ll/n if n else None;status='empty_target' if lp is None else ('overflow' if lp>math.log(sys.float_info.max) else 'finite')
    return {'tokens':n,'log_likelihood':ll,'log_perplexity':lp,'perplexity':math.exp(lp) if status=='finite' else None,'perplexity_status':status,'scope':'Conditional known-vocabulary token score; no bag multinomial coefficient; empty target has no perplexity.'}


def demo():
    train=[s.split() for s in ['apple apple pear orchard','pear orchard apple','rocket orbit planet rocket','planet orbit rocket','apple rocket pear planet','orchard apple orbit rocket']]
    observed=[s.split() for s in ['apple pear','orbit rocket','apple orbit','unseen']]
    target=[s.split() for s in ['orchard','planet','pear planet','rocket']]
    vocab=vocabulary(train);x,_=vectorize(train,vocab);model=fit(x);seen,ignored=vectorize(observed,vocab);held,_=vectorize(target,vocab);folded=fold_in(seen,model['phi'])
    base=x.sum(0,keepdims=True)/x.sum();hand_x=np.array([[2,1]]);hand_theta=np.array([[.6,.4]]);hand_phi=np.array([[.8,.2],[.1,.9]])
    q,before=expectation(hand_x,hand_theta,hand_phi);new_theta,new_phi,after=step(hand_x,hand_theta,hand_phi)
    return {'training':train,'observed':observed,'targets':target,'vocabulary':vocab,'theta':model['theta'].tolist(),'phi':model['phi'].tolist(),'log_likelihood':model['log_likelihood'],'folded_theta':folded['theta'].tolist(),'ignored_observed':ignored,'held_out':score(held,folded['theta'],model['phi']),'unigram':score(held,np.ones((len(held),1)),base),'hand':{'responsibilities':q.tolist(),'theta_after':new_theta.tolist(),'phi_after':new_phi.tolist(),'before':before,'after':after},'scope':'Invented tokenized documents, ordinary dense maximum-likelihood pLSA with fixed iterations; not TEM, real-corpus performance, human interpretability or a discovered true topic count.'}
if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))

"""Original jointly encoded pair MLP on six ordered triples; not BERT."""
import json
import numpy as np
TRIPLES=[('Rin','helps','Sol'),('Sol','helps','Rin'),('Ada','follows','Bo'),
         ('Bo','follows','Ada'),('Rin','follows','Ada'),('Ada','helps','Rin')]

def fixture():
    vocabulary={t:i for i,t in enumerate(sorted({t for row in TRIPLES for t in row}))}
    features=np.zeros((6,3*len(vocabulary)))
    for i,row in enumerate(TRIPLES):
        for position,t in enumerate(row):features[i,position*len(vocabulary)+vocabulary[t]]=1
    pairs=np.array([np.concatenate([q,d]) for q in features for d in features])
    return pairs,np.eye(6).ravel(),features

def objective(parameters,x,y):
    w1,b1,w2,b2=parameters;z=x@w1+b1;h=np.maximum(z,0);logits=h@w2+b2
    if not np.isfinite(logits).all() or np.shape(y)!=np.shape(logits):raise ValueError('finite matched labels and logits required')
    weights=np.where(y==1,5.,1.);den=weights.sum()
    loss=float(np.sum(weights*(np.logaddexp(0,logits)-y*logits))/den)
    prob=np.exp(-np.logaddexp(0,-logits));g=weights*(prob-y)/den
    gh=g[:,None]*w2[None,:]*(z>0)
    gradients=(x.T@gh,gh.sum(axis=0),h.T@g,np.array(g.sum()))
    return loss,gradients,logits

def initial():
    x,_,_=fixture();rng=np.random.default_rng(19)
    return (rng.normal(0,.25,(x.shape[1],32)),np.full(32,.03),rng.normal(0,.25,32),np.array(0.))

def candidates(query_id,depth):
    if type(query_id) is not int or not 0<=query_id<6 or type(depth) is not int or not 1<=depth<=6:
        raise ValueError('query ID 0..5 and depth 1..6 required')
    q=set(TRIPLES[query_id])
    return sorted(range(6),key=lambda i:(-len(q&set(TRIPLES[i])),i))[:depth]

def train(steps=600):
    if type(steps) is not int or not 0<=steps<=2000:raise ValueError('steps in 0..2000 required')
    x,y,_=fixture();parameters=initial();first=objective(parameters,x,y)[0]
    for _ in range(steps):
        _,grad,_=objective(parameters,x,y)
        parameters=tuple(p-.3*g for p,g in zip(parameters,grad))
    loss,_,logits=objective(parameters,x,y)
    return first,loss,logits.reshape(6,6)

def demo():
    first,last,scores=train();rows=[]
    for depth in [1,2,6]:
        pools=[candidates(i,depth) for i in range(6)]
        chosen=[max(pool,key=lambda j:(float(scores[i,j]),-j)) for i,pool in enumerate(pools)]
        rows.append(dict(depth=depth,pair_evaluations=6*depth,
                         candidate_coverage=sum(i in p for i,p in enumerate(pools))/6,
                         top1_accuracy=sum(i==j for i,j in enumerate(chosen))/6,ids=chosen))
    return dict(initial_loss=first,final_loss=last,first_stage_ids=[candidates(i,1)[0] for i in range(6)],
                depths=rows,scope='Resubstitution on 36 training pairs of six ordered triples; no natural-language generalization measured.')

if __name__=='__main__':print(json.dumps(demo(),sort_keys=True,allow_nan=False))

"""Original directed relation classifier with entity-pair bags and family metrics."""
from collections import Counter
import json,math
import numpy as np
LABELS=('employment:e1-e2','employment:e2-e1','location:e1-e2','location:e2-e1','other')


def group_key(record):
    ids=[record.get(k) for k in ('e1','e2')]
    if any(not isinstance(x,str) or not x for x in ids) or ids[0]==ids[1]:raise ValueError('distinct stable entity IDs required')
    return tuple(sorted(ids))


def features(record):
    group_key(record);rows=record.get('sentences')
    if not isinstance(rows,list) or not 1<=len(rows)<=50:raise ValueError('one to50 sentences required')
    counts=Counter()
    for row in rows:
        tokens=row['tokens'];spans=[row['span1'],row['span2']]
        if not isinstance(tokens,list) or not 1<=len(tokens)<=100 or any(not isinstance(w,str) or not w for w in tokens):
            raise ValueError('one to100 nonempty tokens required')
        for span in spans:
            if len(span)!=2 or any(type(x) is not int for x in span) or not 0<=span[0]<span[1]<=len(tokens):raise ValueError('invalid entity span')
        a,b=sorted(spans)
        if a[1]>b[0]:raise ValueError('entity spans must not overlap')
        order='first' if spans[0]==a else 'second';counts['order:'+order]+=1
        # Entity surface tokens are intentionally excluded, avoiding name memorization.
        for word in tokens[a[1]:b[0]]:
            counts['between:'+word.casefold()]+=1;counts['directed:'+order+':'+word.casefold()]+=1
    return counts


def vocabulary(records):
    return ['<UNK>']+sorted(set().union(*(features(r).keys() for r in records)))


def transform(records,vocab):
    if not vocab or vocab[0]!='<UNK>' or len(set(vocab))!=len(vocab):raise ValueError('unique training vocabulary with UNK required')
    index={w:i for i,w in enumerate(vocab)};x=np.zeros((len(records),len(vocab)))
    for row,record in enumerate(records):
        for term,count in features(record).items():x[row,index.get(term,0)]+=count
    return x


def objective(x,y,w,b):
    x,y,w,b=np.asarray(x,dtype=float),np.asarray(y),np.asarray(w,dtype=float),np.asarray(b,dtype=float)
    if x.ndim!=2 or not len(x) or w.shape!=(x.shape[1],len(LABELS)) or b.shape!=(len(LABELS),):raise ValueError('feature/model shapes')
    if y.shape!=(len(x),) or y.dtype.kind not in 'iu' or np.any(y<0) or np.any(y>=len(LABELS)):raise ValueError('class indices')
    if any(not np.isfinite(a).all() or np.any(np.abs(a)>1e100) for a in (x,w,b)):raise ValueError('finite bounded arrays required')
    scores=x@w+b;shifted=scores-scores.max(axis=1,keepdims=True);z=np.exp(shifted).sum(axis=1,keepdims=True)
    probabilities=np.exp(shifted)/z;loss=float(np.mean(np.log(z[:,0])-shifted[np.arange(len(x)),y]))
    residual=probabilities.copy();residual[np.arange(len(x)),y]-=1;residual/=len(x)
    return loss,x.T@residual,residual.sum(axis=0),probabilities


def fit(records,labels,steps=80):
    if len(labels)!=len(records) or any(y not in LABELS for y in labels):raise ValueError('one supported label per bag required')
    if type(steps) is not int or not 0<=steps<=1000:raise ValueError('steps must be0..1000')
    vocab=vocabulary(records);x=transform(records,vocab);y=np.array([LABELS.index(c) for c in labels],dtype=int)
    w=np.zeros((len(vocab),len(LABELS)));b=np.zeros(len(LABELS));trace=[]
    for step in range(steps+1):
        loss,gw,gb,_=objective(x,y,w,b);trace.append(loss)
        if step==steps:break
        rate=1.
        for _ in range(40):
            nw,nb=w-rate*gw,b-rate*gb;nl,_,_,_=objective(x,y,nw,nb)
            if nl<=loss-1e-4*rate*float(np.sum(gw*gw)+gb@gb):w,b=nw,nb;break
            rate*=.5
        else:raise ArithmeticError('line search failed')
    return {'vocabulary':vocab,'weights':w,'bias':b,'loss_trace':trace}


def predict(model,records):
    x=transform(records,model['vocabulary'])
    if not len(x):return [],[]
    _,_,_,p=objective(x,np.zeros(len(x),dtype=int),model['weights'],model['bias'])
    return [LABELS[i] for i in np.argmax(p,axis=1)],p.tolist()


def metrics(gold,predicted):
    if len(gold)!=len(predicted) or any(x not in LABELS for x in list(gold)+list(predicted)):raise ValueError('aligned supported labels required')
    scores={}
    for family in ('employment','location'):
        g=sum(x.startswith(family+':') for x in gold);p=sum(x.startswith(family+':') for x in predicted)
        tp=sum(a==b and a.startswith(family+':') for a,b in zip(gold,predicted))
        scores[family]={'tp':tp,'fp':p-tp,'fn':g-tp,'f1':2*tp/(g+p) if g+p else 0.}
    return {'families':scores,'macro_f1':sum(s['f1'] for s in scores.values())/len(scores),
            'accuracy':sum(a==b for a,b in zip(gold,predicted))/len(gold) if gold else 0.,
            'policy':'Two declared families, exact direction required, other excluded from the mean but its mistakes count; not the official SemEval scorer.'}


def assert_disjoint_groups(train,test):
    overlap={group_key(r) for r in train}&{group_key(r) for r in test}
    if overlap:raise ValueError('entity-pair leakage across split')


def example(a,b,words,reverse=False):
    row={'tokens':[a,*words,b],'span1':[0,1],'span2':[len(words)+1,len(words)+2]}
    if reverse:row['span1'],row['span2']=row['span2'],row['span1']
    return {'e1':b if reverse else a,'e2':a if reverse else b,'sentences':[row]}


def demo():
    train=[example('Ava','Birch',['works','for']),example('Cora','Delta',['works','for'],True),
           example('Elm','Fjord',['is','in']),example('Grove','Harbor',['is','in'],True),
           example('Ivy','Juniper',['met']),example('Kite','Larch',['met'])]
    labels=list(LABELS[:4])+['other','other'];model=fit(train,labels)
    test=[example('Mora','Nova',['works','for']),example('Opal','Pine',['is','in'],True),example('Quartz','Reed',['met'])]
    assert_disjoint_groups(train,test);pred,prob=predict(model,test)
    gold=['employment:e1-e2','location:e2-e1','other']
    hand_gold=['employment:e1-e2','employment:e2-e1','location:e1-e2','other']
    hand_pred=['employment:e2-e1','employment:e2-e1','other','location:e1-e2']
    return {'training':train,'labels':labels,'test':test,'gold':gold,'predictions':pred,'probabilities':prob,
            'vocabulary':model['vocabulary'],'loss_trace':model['loss_trace'],'test_metrics':metrics(gold,pred),
            'direction_error':metrics(hand_gold,hand_pred),'other_inflation':metrics(hand_gold+['other']*20,hand_pred+['other']*20),
            'scope':'Original lexical bag classifier with supplied entity IDs/spans and labels; synthetic test changes names, not templates. No knowledge-base alignment or semantic generalization claim.'}

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))

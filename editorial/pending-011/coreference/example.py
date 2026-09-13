"""Original antecedent-score teaching model and explicitly scoped partition metrics."""
import json,math
import numpy as np


def validate(mentions,pairs):
    m=np.asarray(mentions,dtype=float);p=np.asarray(pairs,dtype=float)
    if m.ndim!=1 or len(m)>80 or p.shape!=(len(m),len(m)):
        raise ValueError('at most80 mentions and a square pair matrix required')
    if not np.isfinite(m).all() or not np.isfinite(p).all() or np.any(np.abs(m)>1e100) or np.any(np.abs(p)>1e100):
        raise ValueError('finite bounded scores required')
    return m,p


def distribution(mentions,pairs,allowed=None):
    m,p=validate(mentions,pairs);n=len(m)
    if allowed is None: allowed=np.tril(np.ones((n,n),dtype=bool),-1)
    allowed=np.asarray(allowed)
    if allowed.shape!=(n,n) or allowed.dtype!=bool or np.any(np.triu(allowed)):
        raise ValueError('boolean mask may allow earlier mentions only')
    rows=[]
    for i in range(n):
        js=[-1]+[j for j in range(i) if allowed[i,j]]
        scores=np.array([0.]+[m[i]+m[j]+p[i,j] for j in js[1:]])
        shifted=scores-np.max(scores);log_norm=math.log(float(np.exp(shifted).sum()))
        log_probs=shifted-log_norm
        rows.append({'antecedents':js,'scores':scores.tolist(),'log_probabilities':log_probs.tolist(),
                     'probabilities':np.exp(log_probs).tolist()})
    return rows


def clusters(antecedents):
    roots=[];groups={}
    for i,j in enumerate(antecedents):
        if type(j) is not int or not -1<=j<i:raise ValueError('antecedents must precede mentions')
        root=i if j==-1 else roots[j];roots.append(root);groups.setdefault(root,[]).append(i)
    return list(groups.values())


def decode(mentions,pairs,allowed=None):
    rows=distribution(mentions,pairs,allowed)
    links=[r['antecedents'][int(np.argmax(r['probabilities']))] for r in rows]
    log_probability=sum(r['log_probabilities'][r['antecedents'].index(j)] for r,j in zip(rows,links))
    return {'antecedents':links,'clusters':clusters(links),'log_probability':log_probability,'rows':rows}


def loss_gradient(mentions,pairs,gold,allowed=None):
    m,p=validate(mentions,pairs);rows=distribution(m,p,allowed)
    if len(gold)!=len(m) or any(x is not None and (type(x) is not int or x<0) for x in gold):
        raise ValueError('gold labels must be nonnegative integers or None')
    gm=np.zeros_like(m);gp=np.zeros_like(p);loss=0.
    for i,row in enumerate(rows):
        ids=row['antecedents'];correct=[k for k,j in enumerate(ids) if j>=0 and gold[i] is not None and gold[j]==gold[i]]
        if not correct:correct=[0]
        logs=np.asarray(row['log_probabilities']);gold_logs=logs[correct]
        center=float(np.max(gold_logs));log_mass=center+math.log(float(np.exp(gold_logs-center).sum()));loss-=log_mass
        residual=np.asarray(row['probabilities']);residual[correct]-=np.exp(gold_logs-log_mass)
        for k,j in enumerate(ids):
            if j>=0:gm[i]+=residual[k];gm[j]+=residual[k];gp[i,j]+=residual[k]
    return loss,gm,gp


def partition(values):
    result=[];seen=set()
    for group in values:
        if not group or any(not isinstance(x,str) or not x for x in group):raise ValueError('nonempty string mentions required')
        current=set(group)
        if len(current)!=len(group) or seen&current:raise ValueError('mentions must occur exactly once per partition')
        result.append(current);seen|=current
    return result


def measures(key,response):
    k,r=partition(key),partition(response)
    # Exact maximum-weight bipartite matching by bitmask DP, for small examples.
    if min(len(k),len(r))>10 or max(len(k),len(r))>100:raise ValueError('teaching alignment limit')
    def ratio(a,b):return a/b if b else 0.
    def prf(precision,recall):return {'precision':precision,'recall':recall,'f1':ratio(2*precision*recall,precision+recall)}
    def muc(left,right):
        num=den=0;covered=set().union(*right) if right else set()
        for group in left:
            parts=sum(bool(group&other) for other in right)+len(group-covered)
            num+=len(group)-parts;den+=len(group)-1
        return ratio(num,den)
    def b3(left,right):
        return ratio(sum(len(a&b)**2/len(a) for a in left for b in right),sum(map(len,left)))
    small,large=(k,r) if len(k)<=len(r) else (r,k);dp={0:0.}
    for a in large:
        nxt=dict(dp)
        for mask,value in dp.items():
            for j,b in enumerate(small):
                if not mask&(1<<j):
                    target=mask|(1<<j);score=value+2*len(a&b)/(len(a)+len(b));nxt[target]=max(nxt.get(target,0.),score)
        dp=nxt
    alignment=max(dp.values());muc_result=prf(muc(r,k),muc(k,r));b3_result=prf(b3(r,k),b3(k,r));ceaf=prf(ratio(alignment,len(r)),ratio(alignment,len(k)))
    return {'muc':muc_result,'b3':b3_result,'ceaf_e':ceaf,'mean_f1':sum(x['f1'] for x in [muc_result,b3_result,ceaf])/3,
            'policy':'Score supplied partitions including singletons; missing/spurious mentions retained; zero denominators map to0. Not an official CoNLL file scorer.'}


def fit(mentions,pairs,gold,steps=50):
    m,p=validate(mentions,pairs);m=m.copy();p=p.copy();trace=[]
    if type(steps) is not int or not 0<=steps<=1000:raise ValueError('steps must be0..1000')
    for step in range(steps+1):
        loss,gm,gp=loss_gradient(m,p,gold);trace.append(loss)
        if step==steps:break
        rate=1.
        for _ in range(40):
            new_m=m-rate*gm;new_p=p-rate*gp;new,_,_=loss_gradient(new_m,new_p,gold)
            if new<=loss-1e-4*rate*float(gm@gm+np.sum(gp*gp)):m,p=new_m,new_p;break
            rate*=.5
        else:raise ArithmeticError('line search did not accept a step')
    return m,p,trace


def demo():
    m=np.zeros(4);p=np.zeros((4,4));gold=[0,1,0,1]
    trained_m,trained_p,trace=fit(m,p,gold)
    counter=np.zeros((3,3));counter[1,0]=math.log(11/9);counter[2,:2]=math.log(3/4)
    return {'initial':decode(m,p),'trained':decode(trained_m,trained_p),'gold':gold,'loss_trace':trace,
            'mention_scores':trained_m.tolist(),'pair_scores':trained_p.tolist(),'map_forest_counterexample':decode(np.zeros(3),counter),
            'split_example':measures([['a','b','c']],[['a','b'],['c']]),
            'missing_spurious_example':measures([['a','b','c'],['d','e','f','g']],[['a','b'],['c','d'],['f','g','h','i']]),
            'scope':'Fixed ordered mentions; optimize scalar mention/pair scores, not a trained text encoder, mention detector, or corpus benchmark.'}

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))

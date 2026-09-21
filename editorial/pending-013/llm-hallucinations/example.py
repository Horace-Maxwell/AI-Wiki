"""Original fictional archive facts: consistency, document support and truth differ."""
import json,math


def support(claim,evidence):
    if not isinstance(claim,(tuple,list)) or len(claim)!=2 or not all(isinstance(v,str) and v for v in claim):raise ValueError('claim must be a nonempty key/value pair')
    if not isinstance(evidence,dict) or not all(isinstance(k,str) and isinstance(v,str) for k,v in evidence.items()):raise ValueError('string fact table required')
    key,value=claim
    if key not in evidence:return 'unknown'
    return 'supported' if evidence[key]==value else 'contradicted'


def consistency(claim,samples):
    if not isinstance(samples,(list,tuple)) or not 1<=len(samples)<=100:raise ValueError('one to100 comparison samples required')
    labels=[support(claim,s) for s in samples];n=len(labels)
    return dict(match=labels.count('supported'),conflict=labels.count('contradicted'),missing=labels.count('unknown'),inconsistency=1-labels.count('supported')/n)


def detection(scores,false_labels,threshold=.5):
    if not scores or len(scores)!=len(false_labels) or any(type(y) is not int or y not in [0,1] for y in false_labels):raise ValueError('aligned binary labels required')
    if not math.isfinite(threshold) or not 0<=threshold<=1 or any(not math.isfinite(x) or not 0<=x<=1 for x in scores):raise ValueError('scores and threshold must be in[0,1]')
    predicted=[int(x>=threshold) for x in scores];tp=sum(p==1 and y==1 for p,y in zip(predicted,false_labels));fp=sum(p==1 and y==0 for p,y in zip(predicted,false_labels));fn=sum(p==0 and y==1 for p,y in zip(predicted,false_labels));tn=len(scores)-tp-fp-fn
    return dict(tp=tp,fp=fp,fn=fn,tn=tn,precision=tp/(tp+fp) if tp+fp else None,recall=tp/(tp+fn) if tp+fn else None)


def answered(accept,truth):
    if not accept or len(accept)!=len(truth) or any(type(v) is not bool for v in accept+truth):raise ValueError('aligned nonempty boolean lists required')
    count=sum(accept);correct=sum(a and t for a,t in zip(accept,truth))
    return dict(coverage=count/len(accept),accuracy_among_answers=correct/count if count else None,no_false_claims=all(not a or t for a,t in zip(accept,truth)))


def demo():
    world={'year':'1920','city':'Linden','founder':'Mara','collection':'maps'}
    document={'year':'1921','city':'Linden','collection':'maps'}
    claims=[('year','1921'),('city','Linden'),('founder','Mara'),('collection','coins'),('year','1920')]
    samples=[{'year':'1921','city':'Linden','collection':'coins' if i==0 else 'maps',**({'founder':'Mara'} if i<2 else {})} for i in range(6)]
    rows=[dict(claim=list(c),document=support(c,document),world=support(c,world),**consistency(c,samples)) for c in claims]
    truth=[r['world']=='supported' for r in rows];scores=[r['inconsistency'] for r in rows]
    policies={'consistent':[s<.5 for s in scores],'document_supported':[r['document']=='supported' for r in rows],'abstain_all':[False]*len(rows)}
    return dict(world=world,document=document,samples=samples,claims=rows,detection=detection(scores,[int(not t) for t in truth]),policies={k:answered(v,truth) for k,v in policies.items()},scope='All names and fact tables are fictional; literal comparisons are not natural-language entailment.')

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))

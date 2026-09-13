"""Original joint span/NULL decoder and marginal-label loss with exact gradients.

Endpoint logits are supplied teaching values, not predictions of a trained
language encoder. Offsets count Python Unicode characters, not UTF-8 bytes.
"""
import json
import math
import re
import numpy as np


def tokenize(passage):
    if not isinstance(passage,str) or len(passage)>10000:raise ValueError('Use a short passage')
    return [dict(token=m.group(),start=m.start(),end=m.end()) for m in re.finditer(r'\w+|[^\w\s]',passage)]


def distribution(start,end,null_score=0.,max_length=8):
    a=np.asarray(start,dtype=float);b=np.asarray(end,dtype=float)
    if a.ndim!=1 or b.shape!=a.shape or len(a)>64 or not np.isfinite(a).all() or not np.isfinite(b).all() or (abs(a)>100).any() or (abs(b)>100).any():raise ValueError('Use matching endpoint vectors, length0..64, finite logits within100')
    if isinstance(null_score,bool) or not np.isscalar(null_score) or not np.isfinite(null_score) or abs(null_score)>100:raise ValueError('NULL score must be finite and within100')
    if isinstance(max_length,bool) or not isinstance(max_length,int) or not 1<=max_length<=16:raise ValueError('Maximum span length must be1..16')
    spans=[None]+[(i,j) for i in range(len(a)) for j in range(i,min(len(a),i+max_length))]
    scores=np.array([float(null_score)]+[a[i]+b[j] for i,j in spans[1:]])
    shifted=scores-scores.max();log_z=float(scores.max()+np.log(np.exp(shifted).sum()));log_p=scores-log_z
    return dict(spans=spans,scores=scores,probabilities=np.exp(log_p),log_probabilities=log_p,log_partition=log_z)


def loss_grad(start,end,null_score,gold,max_length=8):
    d=distribution(start,end,null_score,max_length);accepted=[]
    for item in gold:
        if item is not None:
            if not isinstance(item,(tuple,list)) or len(item)!=2 or any(isinstance(v,bool) or not isinstance(v,(int,np.integer)) for v in item):raise ValueError('Gold spans must be integer pairs or NULL')
            item=tuple(item)
        if item not in d['spans']:raise ValueError('Gold span violates order, passage or length constraint')
        if item not in accepted:accepted.append(item)
    if not accepted or (None in accepted and len(accepted)>1):raise ValueError('Supply at least one alternative span, or NULL alone')
    ids=[d['spans'].index(item) for item in accepted];lp=d['log_probabilities'][ids]
    log_gold=float(lp.max()+np.log(np.exp(lp-lp.max()).sum()))
    ds=d['probabilities'].copy();ds[ids]-=np.exp(lp-log_gold)
    ga=np.zeros(len(start));gb=np.zeros(len(end))
    for value,span in zip(ds[1:],d['spans'][1:]):ga[span[0]]+=value;gb[span[1]]+=value
    return dict(loss=-log_gold,start_gradient=ga,end_gradient=gb,null_gradient=float(ds[0]))


def decode(passage,start,end,null_score=0.,max_length=8,threshold=0.):
    tok=tokenize(passage)
    if len(tok)!=len(start):raise ValueError('One endpoint logit per token is required')
    if isinstance(threshold,bool) or not np.isscalar(threshold) or not np.isfinite(threshold) or abs(threshold)>100:raise ValueError('Use a finite threshold within100')
    d=distribution(start,end,null_score,max_length)
    if len(d['spans'])==1:return dict(answer=None,token_span=None,character_span=None,status='empty_passage',null_probability=1.)
    best=1+int(np.argmax(d['scores'][1:]));span=d['spans'][best]
    # Equal scores abstain. The margin is a policy setting, not calibration.
    if d['scores'][best]<=null_score+threshold:
        return dict(answer=None,token_span=None,character_span=None,status='abstained',null_probability=float(d['probabilities'][0]))
    left=tok[span[0]]['start'];right=tok[span[1]]['end']
    return dict(answer=passage[left:right],token_span=list(span),character_span=[left,right],status='answered',null_probability=float(d['probabilities'][0]),span_probability=float(d['probabilities'][best]))


def demo():
    a=np.log([1.,4.,1.]);b=np.log([4.,1.,1.]);d=distribution(a,b,math.log(2),max_length=2)
    independent=np.outer(np.exp(a)/np.exp(a).sum(),np.exp(b)/np.exp(b).sum())
    legal=sum(independent[i,j] for i,j in d['spans'][1:])
    loss=loss_grad(a,b,math.log(2),[(1,1)],max_length=2)
    passage='Ada moved from Pine to Cedar.';tok=tokenize(passage)
    sa=np.zeros(len(tok));sb=sa.copy();sa[5]=sb[5]=3.
    answer=decode(passage,sa,sb,max_length=3)
    null=decode(passage,np.zeros(len(tok)),np.zeros(len(tok)),null_score=5.,max_length=3)
    return dict(hand=dict(start=a.tolist(),end=b.tolist(),spans=d['spans'],probabilities=d['probabilities'].tolist(),
        partition=math.exp(d['log_partition']),independent_argmax=[int(np.argmax(a)),int(np.argmax(b))],
        independent_illegal_mass=float(1-legal),gold_loss=loss['loss'],
        start_gradient=loss['start_gradient'].tolist(),end_gradient=loss['end_gradient'].tolist(),null_gradient=loss['null_gradient']),
        passage=passage,tokens=tok,answer=answer,null_case=null,
        conditions='Manually supplied endpoint scores; exact legal-span/NULL normalization and character evidence; no learned language-comprehension accuracy')


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))

"""Original tiny image-to-sequence CNN/BiRNN with complete CTC gradients.

Synthetic A/B glyphs only. Tanh recurrent units replace the original CRNN's
LSTMs. No text detector, layout parser, language model or pretrained OCR engine.
"""
import json
import unicodedata
import numpy as np


def finite(value, rank):
    x=np.asarray(value,float)
    if x.ndim!=rank or not np.isfinite(x).all():raise ValueError('finite array of specified rank required')
    return x


def logsum(values):
    values=np.asarray(values,float)
    if values.size==0:return -np.inf
    maximum=values.max()
    if maximum==-np.inf:return -np.inf
    return float(maximum+np.log(np.exp(values-maximum).sum()))


def log_softmax(logits):
    z=finite(logits,2)
    if z.shape[1]<2:raise ValueError('at least blank and one label required')
    shifted=z-z.max(axis=1,keepdims=True)
    return shifted-np.log(np.exp(shifted).sum(axis=1,keepdims=True))


def validate_blank(blank,classes):
    if type(blank) is not int or not 0<=blank<classes:raise ValueError('valid integer blank index required')


def collapse(path,blank=0):
    """Merge consecutive repeats BEFORE removing blanks."""
    labels=np.asarray(path)
    if labels.ndim!=1 or (len(labels) and (labels.dtype.kind not in 'iu' or np.any(labels<0))):
        raise ValueError('nonnegative integer path required')
    if type(blank) is not int or blank<0:raise ValueError('nonnegative blank index required')
    out=[];previous=None
    for symbol in labels:
        if symbol!=previous and symbol!=blank:out.append(int(symbol))
        previous=symbol
    return tuple(out)


def ctc(logits,target,blank=0):
    """Log-space single-sequence CTC; beta EXCLUDES the current emission.

    Returns loss, logit gradient, diagnostics. Infeasible targets have infinite
    loss and gradient=None, never a silent zero gradient. Empty/empty is valid.
    """
    lp=log_softmax(logits);time,classes=lp.shape;validate_blank(blank,classes)
    target=np.asarray(target)
    if target.ndim!=1 or (len(target) and (target.dtype.kind not in 'iu' or np.any(target<0) or np.any(target>=classes) or np.any(target==blank))):
        raise ValueError('target labels must be valid nonblank integers')
    target=target.astype(int);length=len(target)
    minimum=length+int((target[1:]==target[:-1]).sum())
    if time<minimum:
        return float('inf'),None,{'feasible':False,'minimumFrames':minimum,'logProbability':-float('inf')}
    if time==0:
        return 0.,np.empty_like(lp),{'feasible':True,'minimumFrames':0,'logProbability':0.,'posterior':np.empty_like(lp)}
    states=np.full(2*length+1,blank,int);states[1::2]=target;size=len(states)
    incoming=[]
    for s in range(size):
        prior=[s]
        if s>=1:prior.append(s-1)
        if s>=2 and states[s]!=blank and states[s]!=states[s-2]:prior.append(s-2)
        incoming.append(prior)
    outgoing=[[] for _ in range(size)]
    for s,prior in enumerate(incoming):
        for previous in prior:outgoing[previous].append(s)
    alpha=np.full((time,size),-np.inf);alpha[0,0]=lp[0,blank]
    if length:alpha[0,1]=lp[0,target[0]]
    for t in range(1,time):
        for s in range(size):alpha[t,s]=lp[t,states[s]]+logsum(alpha[t-1,incoming[s]])
    ends=[size-1] if length==0 else [size-2,size-1]
    log_probability=logsum(alpha[-1,ends])
    beta=np.full_like(alpha,-np.inf);beta[-1,ends]=0
    for t in range(time-2,-1,-1):
        for s in range(size):
            following=outgoing[s]
            beta[t,s]=logsum(lp[t+1,states[following]]+beta[t+1,following])
    posterior=np.zeros_like(lp)
    state_posterior=np.exp(alpha+beta-log_probability)
    for s,symbol in enumerate(states):posterior[:,symbol]+=state_posterior[:,s]
    gradient=np.exp(lp)-posterior
    return -log_probability,gradient,{'feasible':True,'minimumFrames':minimum,
            'logProbability':log_probability,'posterior':posterior}


def greedy_decode(logits,blank=0):
    lp=log_softmax(logits);validate_blank(blank,lp.shape[1])
    return collapse(lp.argmax(axis=1),blank)


def prefix_beam(logits,beam_size=32,blank=0):
    """Pruned prefix beam with separate blank/nonblank ending masses; no LM.

    Returned scores retain only paths surviving pruning; finite beams do not
    guarantee the global most probable transcription. Ties sort lexicographically.
    """
    lp=log_softmax(logits);validate_blank(blank,lp.shape[1])
    if type(beam_size) is not int or not 1<=beam_size<=1024:raise ValueError('beam size1..1024 required')
    beam={():[0.,-np.inf]}
    for row in lp:
        updated={}
        def add(prefix,kind,value):
            masses=updated.setdefault(prefix,[-np.inf,-np.inf]);masses[kind]=np.logaddexp(masses[kind],value)
        for prefix,(pb,pn) in beam.items():
            total=np.logaddexp(pb,pn);add(prefix,0,total+row[blank])
            for symbol in range(len(row)):
                if symbol==blank:continue
                if prefix and prefix[-1]==symbol:
                    add(prefix,1,pn+row[symbol])
                    add(prefix+(symbol,),1,pb+row[symbol])
                else:add(prefix+(symbol,),1,total+row[symbol])
        ranked=sorted(updated.items(),key=lambda item:(-np.logaddexp(*item[1]),item[0]))
        beam=dict(ranked[:beam_size])
    return [(prefix,float(np.logaddexp(*mass))) for prefix,mass in sorted(beam.items(),key=lambda item:(-np.logaddexp(*item[1]),item[0]))]


def edit_counts(reference,hypothesis):
    """Token edit DP. Equal-cost paths prefer diagonal, then deletion, insertion."""
    a,b=list(reference),list(hypothesis);n,m=len(a),len(b)
    cost=np.zeros((n+1,m+1),int);trace=np.zeros_like(cost)
    cost[:,0]=np.arange(n+1);cost[0,:]=np.arange(m+1);trace[1:,0]=1;trace[0,1:]=2
    for i in range(1,n+1):
        for j in range(1,m+1):
            candidates=[cost[i-1,j-1]+(a[i-1]!=b[j-1]),cost[i-1,j]+1,cost[i,j-1]+1]
            trace[i,j]=int(np.argmin(candidates));cost[i,j]=candidates[trace[i,j]]
    substitutions=deletions=insertions=0;i,j=n,m
    while i or j:
        if trace[i,j]==0:
            substitutions+=int(a[i-1]!=b[j-1]);i-=1;j-=1
        elif trace[i,j]==1:deletions+=1;i-=1
        else:insertions+=1;j-=1
    return {'substitutions':substitutions,'deletions':deletions,'insertions':insertions,
            'distance':int(cost[n,m]),'referenceLength':n}


def error_rate(references,hypotheses,unit='character',normalization=None):
    """Micro edit rate: Python Unicode code points or whitespace-delimited words.

    Optional NFC only. No punctuation/case/space removal, grapheme segmentation,
    Chinese word segmentation, or silently defined rate for an empty denominator.
    """
    if len(references)!=len(hypotheses) or unit not in ['character','word'] or normalization not in [None,'NFC']:
        raise ValueError('paired strings, declared unit and optional NFC required')
    total={'substitutions':0,'deletions':0,'insertions':0,'distance':0,'referenceLength':0}
    exact=0
    for reference,hypothesis in zip(references,hypotheses):
        if not isinstance(reference,str) or not isinstance(hypothesis,str):raise ValueError('string samples required')
        if normalization:
            reference=unicodedata.normalize(normalization,reference);hypothesis=unicodedata.normalize(normalization,hypothesis)
        a,b=(list(reference),list(hypothesis)) if unit=='character' else (reference.split(),hypothesis.split())
        counts=edit_counts(a,b)
        for key in total:total[key]+=counts[key]
        exact+=int(a==b)
    total['rate']=total['distance']/total['referenceLength'] if total['referenceLength'] else None
    total['exactMatch']=exact/len(references) if len(references) else None
    return total


def differentiable_binary(probability,threshold,k=50.):
    """Local DB sigmoid operator, not a text detector or polygon postprocessor."""
    p,t=finite(probability,2),finite(threshold,2)
    if p.shape!=t.shape or min(p.shape)<1 or np.any((p<0)|(p>1)|(t<0)|(t>1)) or not np.isfinite(k) or k<=0:
        raise ValueError('matching probability/threshold maps in[0,1] and positive k required')
    z=k*(p-t);out=np.exp(-np.logaddexp(0,-z));derivative=k*out*(1-out)
    return out,derivative,-derivative


def conv(image,k,b):
    h,w,_=image.shape;size=k.shape[0];pad=size//2
    padded=np.pad(image,((pad,pad),(pad,pad),(0,0)));out=np.broadcast_to(b,(h,w,len(b))).copy()
    for y in range(size):
        for x in range(size):out+=padded[y:y+h,x:x+w] @ k[y,x]
    return out


def conv_backward(image,k,gradient):
    h,w,_=image.shape;size=k.shape[0];pad=size//2
    padded=np.pad(image,((pad,pad),(pad,pad),(0,0)));dx=np.zeros_like(padded);dk=np.zeros_like(k)
    for y in range(size):
        for x in range(size):
            dk[y,x]=np.einsum('hwc,hwf->cf',padded[y:y+h,x:x+w],gradient)
            dx[y:y+h,x:x+w]+=gradient @ k[y,x].T
    return dx[pad:pad+h,pad:pad+w],dk,gradient.sum(axis=(0,1))


def rnn(sequence,parameters):
    wx,wh,b=parameters;hidden=np.zeros((len(sequence),len(b)));previous=np.zeros(len(b))
    for t,x in enumerate(sequence):hidden[t]=np.tanh(x @ wx+previous @ wh+b);previous=hidden[t]
    return hidden


def rnn_backward(sequence,hidden,parameters,gradient):
    wx,wh,b=parameters;dx=np.zeros_like(sequence);dwx=np.zeros_like(wx);dwh=np.zeros_like(wh);db=np.zeros_like(b);carry=np.zeros_like(b)
    for t in range(len(sequence)-1,-1,-1):
        dz=(gradient[t]+carry)*(1-hidden[t]**2);previous=hidden[t-1] if t else np.zeros_like(b)
        dwx+=np.outer(sequence[t],dz);dwh+=np.outer(previous,dz);db+=dz
        dx[t]=dz @ wx.T;carry=dz @ wh.T
    return dx,[dwx,dwh,db]


def parameters(seed=17):
    rng=np.random.default_rng(seed)
    return [rng.normal(0,.2,(3,3,1,3)),np.full(3,.1),
            rng.normal(0,.2,(3,3)),rng.normal(0,.2,(3,3)),np.zeros(3),
            rng.normal(0,.2,(3,3)),rng.normal(0,.2,(3,3)),np.zeros(3),
            rng.normal(0,.2,(6,3)),np.zeros(3)]


def forward(image,p):
    image=finite(image,3)
    if min(image.shape)<1 or image.shape[2]!=1:raise ValueError('nonempty H,W,1 image required')
    feature=np.tanh(conv(image,p[0],p[1]));sequence=feature.mean(axis=0)
    left=rnn(sequence,p[2:5]);right_reversed=rnn(sequence[::-1],p[5:8])
    joined=np.concatenate([left,right_reversed[::-1]],axis=1)
    return joined @ p[8]+p[9],(image,feature,sequence,left,right_reversed,joined)


def backward(p,cache,gradient):
    image,feature,sequence,left,right_reversed,joined=cache;gradient=finite(gradient,2)
    if gradient.shape!=(image.shape[1],3):raise ValueError('matching time,class gradient required')
    dw=joined.T @ gradient;db=gradient.sum(axis=0);dh=gradient @ p[8].T
    dx_left,dp_left=rnn_backward(sequence,left,p[2:5],dh[:,:3])
    dx_reverse,dp_right=rnn_backward(sequence[::-1],right_reversed,p[5:8],dh[:,3:][::-1])
    ds=dx_left+dx_reverse[::-1]
    df=np.broadcast_to(ds[None]/image.shape[0],feature.shape)*(1-feature**2)
    dx,dk,dc=conv_backward(image,p[0],df)
    return [dk,dc]+dp_left+dp_right+[dw,db],dx


def glyph_line(text):
    glyphs={'A':['01110','10001','10001','11111','10001','10001','10001'],
            'B':['11110','10001','10001','11110','10001','10001','11110']}
    if not isinstance(text,str) or not text or any(c not in glyphs for c in text):raise ValueError('nonempty synthetic A/B string required')
    pieces=[]
    for i,c in enumerate(text):
        if i:pieces.append(np.zeros((7,1)))
        pieces.append(np.array([[float(v) for v in row] for row in glyphs[c]]))
    return np.concatenate(pieces,axis=1)[...,None]


def demo():
    image=glyph_line('AA');p=parameters();logits,cache=forward(image,p)
    before,gradient,diagnostic=ctc(logits,[1,1]);dp,dx=backward(p,cache,gradient)
    for value,derivative in zip(p,dp):value-=.05*derivative
    after_logits,_=forward(image,p);after=ctc(after_logits,[1,1])[0];assert after<before
    ambiguous=np.log([[.4,.35,.25],[.4,.35,.25]])
    beams=prefix_beam(ambiguous,32)
    db,dprob,dthreshold=differentiable_binary([[.4,.5,.6]],[[.5,.5,.5]])
    return {'parameters':sum(v.size for v in p),'inputShape':list(image.shape),'frames':len(logits),
            'target':[1,1],'minimumFrames':diagnostic['minimumFrames'],'lossBefore':before,'lossAfterOneStep':after,
            'inputGradientNorm':float(np.linalg.norm(dx)),'networkGreedyAfter':list(greedy_decode(after_logits)),
            'blankSeparatedRepeat':list(collapse([1,1,0,1])),'greedyCounterexample':list(greedy_decode(ambiguous)),
            'bestPrefixCounterexample':list(beams[0][0]),'bestLabelProbability':float(np.exp(beams[0][1])),
            'emptyLabelProbability':float(np.exp(-ctc(ambiguous,[])[0])),
            'cerExample':error_rate(['book','A'],['bok','ABC']),
            'dbValues':db.tolist(),'dbProbabilityGradient':dprob.tolist(),
            'scope':'one synthetic AA update; separate decoding/metric/DB fixtures; not a pretrained or page-level OCR result'}


if __name__=='__main__':print(json.dumps(demo(),indent=2))

"""Original small tanh encoder-decoder trained to reverse binary symbol strings.

Separate encoder/decoder weights, full BPTT, token-mean teacher-forced loss,
greedy and beam decoding. This is not the multilayer LSTM in Sutskever et al.
Input lengths are explicit; output EOS=2 and decoder BOS=2 have separate roles.
"""
import itertools
import json
import math
import numpy as np

EOS, BOS = 2, 2


def integer(x,low,high):
    if isinstance(x,(bool,np.bool_)) or not isinstance(x,(int,np.integer)) or not low<=x<=high:
        raise ValueError(f'Expected integer in [{low},{high}]')
    return int(x)


def symbols(s):
    s=list(s);integer(len(s),0,32)
    for x in s:integer(x,0,1)
    return s


def initialize(hidden=8,seed=11):
    h=integer(hidden,1,16);rng=np.random.default_rng(integer(seed,0,2**32-1))
    shapes=dict(Es=(2,h),A=(h,h),a=(h,),Et=(3,h),W=(h,h),b=(h,),V=(3,h),c=(3,))
    return {k:rng.normal(0,.3,shape) if len(shape)==2 else np.zeros(shape) for k,shape in shapes.items()}


def parameters(p):
    if set(p)!={'Es','A','a','Et','W','b','V','c'}:raise ValueError('Unexpected parameter keys')
    p={k:np.asarray(v,dtype=float) for k,v in p.items()}
    if p['a'].ndim!=1:raise ValueError('Encoder bias must be a vector')
    h=integer(len(p['a']),1,16)
    shapes=dict(Es=(2,h),A=(h,h),a=(h,),Et=(3,h),W=(h,h),b=(h,),V=(3,h),c=(3,))
    if any(p[k].shape!=s or not np.isfinite(p[k]).all() or (abs(p[k])>100).any() for k,s in shapes.items()):
        raise ValueError('Invalid parameter shape, nonfinite value or magnitude above 100')
    return p


def logsoftmax(z):
    z=z-z.max()
    return z-np.log(np.exp(z).sum())


def encode(p,source):
    p=parameters(p);source=symbols(source);states=[np.zeros(len(p['a']))]
    for word in source:states.append(np.tanh(p['Es'][word]+p['A']@states[-1]+p['a']))
    return states


def step(p,h,previous):
    h=np.tanh(p['Et'][previous]+p['W']@h+p['b'])
    return h,logsoftmax(p['V']@h+p['c'])


def loss_grad(p,pairs):
    p=parameters(p);pairs=list(pairs);integer(len(pairs),1,64)
    pairs=[(symbols(x),symbols(y)) for x,y in pairs]
    total=sum(len(y)+1 for _,y in pairs);loss=0.;g={k:np.zeros_like(v) for k,v in p.items()}
    for source,target in pairs:
        enc=encode(p,source);states=[enc[-1]];probs=[];ys=target+[EOS];xs=[BOS]+target
        for prev,answer in zip(xs,ys):
            h,lp=step(p,states[-1],prev);states.append(h);probs.append(np.exp(lp));loss-=lp[answer]
        carry=np.zeros(len(p['a']))
        for t in range(len(ys)-1,-1,-1):
            dz=probs[t].copy();dz[ys[t]]-=1;dz/=total
            g['V']+=np.outer(dz,states[t+1]);g['c']+=dz
            da=(p['V'].T@dz+carry)*(1-states[t+1]**2)
            g['Et'][xs[t]]+=da;g['W']+=np.outer(da,states[t]);g['b']+=da
            carry=p['W'].T@da
        for t in range(len(source)-1,-1,-1):
            da=carry*(1-enc[t+1]**2)
            g['Es'][source[t]]+=da;g['A']+=np.outer(da,enc[t]);g['a']+=da
            carry=p['A'].T@da
    return float(loss/total),g


def sequence_log_probability(p,source,target):
    p=parameters(p);target=symbols(target);h=encode(p,source)[-1];previous=BOS;value=0.
    for answer in target+[EOS]:
        h,lp=step(p,h,previous);value+=float(lp[answer]);previous=answer
    return value


def decode(p,source,width=1,max_steps=12):
    """Keep the top width candidates, including completed ones, at each depth.

    Raw log-probability ranking, lexicographic tie-breaks, no length bonus.
    Return the best retained candidate with an explicit termination flag.
    Width 1 is greedy; completed candidates are never expanded. This variant
    differs from keeping separate unlimited completed and active queues.
    """
    p=parameters(p);width=integer(width,1,64);max_steps=integer(max_steps,1,32)
    beam=[((),0.,encode(p,source)[-1],BOS,False)]
    for _ in range(max_steps):
        candidates=[]
        for tokens,score,h,prev,done in beam:
            if done:
                candidates.append((tokens,score,h,prev,done));continue
            next_h,lp=step(p,h,prev)
            for token in range(3):
                candidates.append((tokens+(token,),score+float(lp[token]),next_h,token,token==EOS))
        beam=sorted(candidates,key=lambda item:(-item[1],item[0]))[:width]
        if all(item[-1] for item in beam):break
    tokens,score,_,_,done=beam[0]
    return dict(tokens=list(tokens),log_probability=score,terminated=bool(done),beam_width=width)


def demo():
    pairs=[(list(x),list(reversed(x))) for n in range(4) for x in itertools.product((0,1),repeat=n)]
    p=initialize();before,_=loss_grad(p,pairs)
    for _ in range(700):
        _,g=loss_grad(p,pairs);p={k:v-.3*g[k] for k,v in p.items()}
    after,_=loss_grad(p,pairs);predictions=[]
    for source,target in pairs:
        greedy=decode(p,source);beam=decode(p,source,width=4)
        predictions.append(dict(source=source,target=target,greedy=greedy,beam=beam,
            training_exact=greedy['tokens']==target+[EOS] and greedy['terminated']))
    return dict(seed=11,hidden=8,steps=700,training_pairs=len(pairs),
        initial_token_nll=before,final_token_nll=after,
        training_exact_matches=sum(x['training_exact'] for x in predictions),
        predictions=predictions,conditions='All length 0..3 binary strings are training data; no held-out score')


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))

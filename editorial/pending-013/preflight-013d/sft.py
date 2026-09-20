"""Response loss masks and weighting in an authored five-token bigram model."""
import json
import numpy as np

# BOS=0, USER=1, ASSISTANT=2, Y=3, EOS=4; no padding in either record.
RECORDS=[([0,1,2,3,4],3),([0,1,2,3,3,3,4],3)]
def examples(records=RECORDS,mode='token',include_prompt=False):
    if mode not in ('token','sequence') or not records:raise ValueError('A nonempty batch and known reduction required')
    contexts=[];targets=[];weights=[]
    for tokens,start in records:
        if len(tokens)<2 or not isinstance(start,int) or not 1<=start<len(tokens):raise ValueError('Response must contain a target')
        if any(type(t) is not int or not 0<=t<5 for t in tokens):raise ValueError('Token outside vocabulary')
        mask=np.ones(len(tokens)-1) if include_prompt else (np.arange(1,len(tokens))>=start).astype(float)
        if mode=='sequence':mask/=mask.sum()
        contexts.extend(tokens[:-1]);targets.extend(tokens[1:]);weights.extend(mask)
    weights=np.array(weights);weights/=weights.sum()
    return np.array(contexts),np.array(targets),weights
def objective(logits,rows):
    z=np.asarray(logits,float)
    if z.shape!=(5,5) or not np.isfinite(z).all():raise ValueError('Finite5x5 logits required')
    x,y,w=rows;v=z[x];v=v-v.max(axis=1,keepdims=True);logp=v-np.log(np.exp(v).sum(axis=1,keepdims=True))
    loss=-float(w@logp[np.arange(len(y)),y]);g=np.exp(logp);g[np.arange(len(y)),y]-=1;g*=w[:,None]
    out=np.zeros_like(z);np.add.at(out,x,g)
    return loss,out
def train(mode='token',steps=1200):
    if type(steps) is not int or not 0<=steps<=10000:raise ValueError('Bounded integer steps required')
    rows=examples(mode=mode);z=np.zeros((5,5));history=[]
    for i in range(steps+1):
        loss,g=objective(z,rows)
        if i%200==0 or i==steps:history.append(dict(step=i,loss=loss))
        if i<steps:z-=g
    p=np.exp(z-z.max(axis=1,keepdims=True));p/=p.sum(axis=1,keepdims=True)
    return z,p,history
def demo():
    result={}
    for mode in ['token','sequence']:
        z,p,history=train(mode);x,y,w=examples(mode=mode)
        result[mode]=dict(weights=w.tolist(),eos_after_y=float(p[3,4]),initial_loss=history[0]['loss'],final_loss=history[-1]['loss'],trace=history,prompt_rows_unchanged=bool(np.array_equal(z[:2],np.zeros((2,5)))))
    x,y,w=examples();result.update(contexts=x.tolist(),targets=y.tolist(),response_tokens=int(np.count_nonzero(w)),scope='Two authored transcripts; response mask includes EOS; bigram context deliberately limited; no padding or cross-record packing')
    return result
if __name__=='__main__':print(json.dumps(demo(),allow_nan=False))

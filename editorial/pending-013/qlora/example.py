"""NF4 codebook, real nibble packing, frozen quantized base and trained factors.

Codebook numbers: Dettmers et al. QLoRA v1 Appendix E. Float64 arithmetic;
scale double quantization below is a uniform integer teaching proxy, not FP8.
"""
import json
import numpy as np

NF4=np.array([-1.,-.6961928009986877,-.5250730514526367,-.39491748809814453,-.28444138169288635,-.18477343022823334,-.09105003625154495,0.,.07958029955625534,.16093020141124725,.24611230194568634,.33791524171829224,.44070982933044434,.5626170039176941,.7229568362236023,1.])
def encode(weights,block=8):
    w=np.asarray(weights,float)
    if not w.size or not np.isfinite(w).all() or type(block) is not int or block<1:raise ValueError('Finite nonempty weights and positive block required')
    flat=w.ravel();codes=np.empty(flat.size,np.uint8);scales=[]
    for start in range(0,len(flat),block):
        v=flat[start:start+block];s=float(np.max(abs(v)));scales.append(s)
        norm=v/s if s else np.zeros_like(v);codes[start:start+len(v)]=np.argmin(abs(norm[:,None]-NF4),axis=1)
    padded=np.pad(codes,(0,len(codes)%2));packed=padded[::2]|(padded[1::2]<<4)
    return dict(packed=packed,scales=np.array(scales),shape=w.shape,block=block,count=len(flat))
def decode(state,scales=None):
    packed=state['packed'];codes=np.empty(2*len(packed),np.uint8);codes[::2]=packed&15;codes[1::2]=packed>>4;codes=codes[:state['count']]
    s=state['scales'] if scales is None else np.asarray(scales,float)
    if s.shape!=state['scales'].shape or not np.isfinite(s).all() or (s<0).any():raise ValueError('Matching finite nonnegative scales required')
    values=NF4[codes]*s[np.arange(len(codes))//state['block']]
    return values.reshape(state['shape'])
def quantize_scales(scales):
    x=np.asarray(scales,float)
    if x.ndim!=1 or not x.size or not np.isfinite(x).all() or (x<0).any():raise ValueError('Positive scale vector required')
    mean=float(x.mean());center=x-mean;radius=float(np.max(abs(center)))
    codes=np.zeros(len(x),np.int8) if radius==0 else np.rint(127*center/radius).astype(np.int8)
    return codes,mean,radius,np.maximum(0,mean+codes.astype(float)*radius/127)
def objective(a,b,base,x,y):
    err=x@(base+b@a).T-y;g=err.T@x/len(x)
    return float(np.sum(err**2)/(2*len(x))),b.T@g,g@a.T

def demo():
    rng=np.random.default_rng(19);w=rng.normal(size=(6,6));state=encode(w);base=decode(state);before=state['packed'].copy();scales=state['scales'].copy()
    x=np.eye(6);desired=w+np.outer(np.linspace(-.5,.5,6),np.array([.3,-.4,.1,.7,-.2,.5]));y=x@desired.T
    a=rng.normal(0,.1,(2,6));b=np.zeros((6,2));history=[]
    for i in range(2001):
        loss,ga,gb=objective(a,b,base,x,y)
        if i%250==0:history.append(dict(step=i,loss=loss))
        if i<2000:a-=.3*ga;b-=.3*gb
    delta=desired-base;sv=np.linalg.svd(delta,compute_uv=False);dq=quantize_scales(scales)
    return dict(quantization_rmse=float(np.sqrt(np.mean((w-base)**2))),packed_bytes=int(state['packed'].nbytes),weight_count=w.size,scale_count=len(scales),scale_proxy_max_error=float(np.max(abs(dq[3]-scales))),proxy_weight_rmse=float(np.sqrt(np.mean((w-decode(state,dq[3]))**2))),initial_loss=history[0]['loss'],final_loss=history[-1]['loss'],rank2_oracle_loss=float(np.sum(sv[2:]**2)/12),frozen=bool(np.array_equal(before,state['packed']) and np.array_equal(scales,state['scales'])),trace=history,theoretical_bits=dict(single=4+32/64,double=4+8/64+32/(64*256)),scope='36 weights packed to18 bytes plus float64 scales; scale proxy is not paper FP8; cost formula ignores metadata and is not process memory; no paged optimizer or GPU kernel')
if __name__=='__main__':print(json.dumps(demo(),allow_nan=False))

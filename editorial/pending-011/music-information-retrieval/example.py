"""Original tiny MIR pipeline: synthetic audio, chroma, subsequence DTW and AP.

Fixed fs=4096, nonoverlapping 1024-sample symmetric-Hann frames; not librosa
settings or an audio fingerprint system. Chroma deliberately discards octave.
"""
import json
import numpy as np

def bounded(value,lo,hi,maximum=32768):
    x=np.asarray(value)
    if x.dtype.kind not in 'fiu' or not 1<=x.size<=maximum or not np.isfinite(x).all() or np.any((x<lo)|(x>hi)):raise ValueError('Invalid bounded real array')
    return x.astype(float)

def synth(pitches):
    p=np.asarray(pitches)
    if p.dtype.kind not in 'iu' or p.ndim!=1 or not 1<=len(p)<=32 or np.any((p<48)|(p>84)):raise ValueError('Use 1 to 32 MIDI pitches from 48 to 84')
    f=440*2**((p.astype(float)-69)/12);t=np.arange(1024)/4096
    return (.8*np.sin(2*np.pi*f[:,None]*t)).ravel()

def pool_power(power,frequencies):
    a=bounded(power,0,1e6);f=bounded(frequencies,0,2048)
    if a.ndim!=2 or f.ndim!=1 or a.shape[1]!=len(f) or len(a)>64:raise ValueError('Expected frame x bin power')
    pitch=np.full(len(f),-999,int);positive=f>0
    pitch[positive]=np.floor(69+12*np.log2(f[positive]/440)+.5).astype(int)
    out=np.zeros((len(a),12))
    for c in range(12):out[:,c]=a[:,(pitch>=0)&(pitch<=127)&(pitch%12==c)].sum(axis=1)
    return out

def features(signal):
    x=bounded(signal,-1,1)
    if x.ndim!=1 or len(x)%1024:raise ValueError('Use complete 1024-sample frames')
    frames=x.reshape(-1,1024);s=np.fft.rfft(frames*np.hanning(1024),axis=1,norm='ortho');power=abs(s)**2
    chroma=pool_power(power,np.fft.rfftfreq(1024,1/4096));norm=np.linalg.norm(chroma,axis=1)
    normalized=np.divide(chroma,norm[:,None],out=np.zeros_like(chroma),where=norm[:,None]>1e-12)
    compressed=np.log1p(10*abs(s));flux=np.r_[0.,np.maximum(np.diff(compressed,axis=0),0).sum(axis=1)]
    return dict(chroma=normalized,power=chroma,non_silent=norm>1e-12,flux=flux,frame_rate=4)

def cost_matrix(query,document):
    x=bounded(query,0,1,1536);y=bounded(document,0,1,1536)
    if x.ndim!=2 or y.ndim!=2 or x.shape[1]!=12 or y.shape[1]!=12 or len(x)>64 or len(y)>128:raise ValueError('Use frame x 12 chroma')
    xn=np.linalg.norm(x,axis=1);yn=np.linalg.norm(y,axis=1)
    if np.any(xn<1e-12) or np.any(yn<1e-12):raise ValueError('Silent chroma requires a separate policy')
    return np.clip(1-(x/xn[:,None])@(y/yn[:,None]).T,0,2)

def subsequence(cost):
    c=bounded(cost,0,2,8192)
    if c.ndim!=2 or c.shape[0]>64 or c.shape[1]>128:raise ValueError('Invalid cost matrix')
    n,m=c.shape;d=np.empty_like(c);d[:,0]=np.cumsum(c[:,0]);d[0]=c[0];back={}
    for i in range(1,n):
        for j in range(1,m):
            value,_,prev=min((d[i-1,j-1],0,(i-1,j-1)),(d[i-1,j],1,(i-1,j)),(d[i,j-1],2,(i,j-1)))
            d[i,j]=c[i,j]+value;back[i,j]=prev
    j=int(np.argmin(d[-1]));end=j;i=n-1;path=[(i,j)]
    while i:
        i,j=(i-1,0) if j==0 else back[i,j];path.append((i,j))
    path.reverse()
    return dict(cost=float(d[-1,end]),cost_per_query_frame=float(d[-1,end]/n),start=j,end=end,path=path,accumulated=d)

def match(query,document,transpose=True):
    if type(transpose) is not bool:raise ValueError('transpose must be boolean')
    candidates=[]
    for shift in range(12 if transpose else 1):
        c=cost_matrix(query,np.roll(document,shift,axis=1));r=subsequence(c);candidates.append((r['cost'],shift,r,c))
    _,shift,r,c=min(candidates,key=lambda t:(t[0],t[1]))
    return dict(shift=shift,**r,local=c)

def average_precision(ranked,relevant):
    if not isinstance(ranked,list) or not 1<=len(ranked)<=32 or any(type(x) is not str for x in ranked) or len(set(ranked))!=len(ranked) or not isinstance(relevant,set) or not relevant<=set(ranked):raise ValueError('Use unique full ranking and known relevant IDs')
    hits=0;precision=[];total=0
    for rank,name in enumerate(ranked,1):
        hit=name in relevant;hits+=hit;p=hits/rank;precision.append(p)
        if hit:total+=p
    return dict(ap=total/len(relevant) if relevant else None,precision=precision,relevant_count=len(relevant))

def periodicity(novelty,frame_rate):
    x=bounded(novelty,0,100,256)
    if x.ndim!=1 or len(x)<8 or type(frame_rate) not in (int,float) or not 1<=frame_rate<=100:raise ValueError('Invalid novelty/rate')
    lags=np.arange(1,len(x)//2+1);raw=np.array([x[k:]@x[:-k] for k in lags]);normalized=raw/(len(x)-lags)
    return dict(lags=lags,bpm=60*frame_rate/lags,raw=raw,overlap_normalized=normalized)

def clean(x):
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [clean(v) for v in x]
    if isinstance(x,np.ndarray):return x.tolist()
    if isinstance(x,np.generic):return x.item()
    return x

def demo():
    query=[60,64,67,60];a=features(synth(query));octave=features(synth([p+12 for p in query]));doc=[65,65,62,62,66,66,69,69,62,62,65];b=features(synth(doc));aligned=match(a['chroma'],b['chroma']);plain=match(a['chroma'],b['chroma'],False)
    distractors={'changed_order':[60,67,64,60],'wrong_intervals':[60,62,65,60]};scores={'transposed_stretched':aligned['cost_per_query_frame']}
    for name,pitches in distractors.items():scores[name]=match(a['chroma'],features(synth(pitches))['chroma'])['cost_per_query_frame']
    ranking=sorted(scores,key=lambda k:(scores[k],k));pulses=np.zeros(64);pulses[::8]=1;tempo=periodicity(pulses,16)
    exact=pool_power([[1,0],[0,1]],[440,880])
    return clean(dict(query_pitches=query,document_pitches=doc,query_chroma=a['chroma'],document_chroma=b['chroma'],query_flux=a['flux'],query_wave=synth(query)[:64],aligned=aligned,without_transposition=plain['cost_per_query_frame'],ranking=ranking,scores=scores,evaluation=average_precision(ranking,{'transposed_stretched'}),octave_chroma_distance=float(np.linalg.norm(a['chroma']-octave['chroma'])),exact_octave_pooling=exact,tempo=tempo,scope='Synthetic tones and supplied periodic novelty, no real recording retrieval benchmark; free DTW may collapse durations.'))

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))

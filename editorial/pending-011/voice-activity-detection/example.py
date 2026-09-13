"""Original energy baseline and explicit streaming hysteresis; not Silero/WebRTC."""
import json
import numpy as np


def numeric(value):
    return type(value) in (int,float) and np.isfinite(value)


def frame_features(samples,sample_rate=16000,frame_ms=20):
    raw=np.asarray(samples)
    if raw.ndim!=1 or raw.dtype.kind not in 'fiu':raise ValueError('Mono real sample vector required')
    x=raw.astype(float)
    if type(sample_rate) is not int or sample_rate not in (8000,16000,32000,48000):
        raise ValueError('Supported sample rate required')
    if type(frame_ms) is not int or frame_ms not in (10,20,30):raise ValueError('Use10/20/30ms nonoverlapping frames')
    n=sample_rate*frame_ms//1000
    if not 1<=len(x)<=sample_rate*2 or not np.isfinite(x).all() or np.max(abs(x))>1:
        raise ValueError('At most2 seconds, finite normalized PCM within [-1,1]')
    count=(len(x)+n-1)//n;energy=[];crossing=[];valid=[]
    for t in range(count):
        frame=x[t*n:min((t+1)*n,len(x))];valid.append(len(frame))
        # Partial final frames use actual length; no silent zero-padding dilution.
        energy.append(float(np.mean(frame**2)))
        crossing.append(float(np.mean((frame[:-1]>=0)!=(frame[1:]>=0))) if len(frame)>1 else 0.)
    return dict(energy=energy,db=[10*np.log10(max(e,1e-12)) for e in energy],
                zero_crossing=crossing,valid_samples=valid,frame_samples=n,sample_rate=sample_rate)


def energy_mask(features,threshold_db=-30.):
    if not numeric(threshold_db) or not -120<=threshold_db<=0:raise ValueError('Threshold in [-120,0] dB required')
    return [bool(value>=threshold_db) for value in features['db']]


class Hysteresis:
    def __init__(self,on=.6,off=.4,min_speech=2,min_silence=2):
        if not numeric(on) or not numeric(off) or not 0<=off<on<=1:raise ValueError('Require0<=off<on<=1')
        if type(min_speech) is not int or type(min_silence) is not int or not 1<=min_speech<=32 or not 1<=min_silence<=32:
            raise ValueError('Durations must be1..32 complete frames')
        self.on,self.off,self.min_speech,self.min_silence=on,off,min_speech,min_silence
        self.reset()

    def reset(self):
        self.index=0;self.start=None;self.low=None;self.spans=[];self.events=[];self.finished=False

    def _close(self,end,detected):
        keep=end-self.start>=self.min_speech
        self.events.append(dict(start=self.start,end=end,detected_at=detected,kept=keep))
        if keep:self.spans.append([self.start,end])
        self.start=None;self.low=None

    def feed(self,probabilities):
        p=np.asarray(probabilities)
        if self.finished:raise ValueError('Reset before a new stream')
        if p.ndim!=1 or p.dtype.kind not in 'fiu' or not np.isfinite(p).all() or not ((p>=0)&(p<=1)).all() or self.index+len(p)>1024:
            raise ValueError('At most1024 finite supplied probabilities in [0,1]')
        for value in p:
            t=self.index;self.index+=1
            if self.start is None:
                if value>=self.on:self.start=t
                continue
            if value<self.off:
                if self.low is None:self.low=t
                if self.index-self.low>=self.min_silence:self._close(self.low,self.index)
            else:
                # This toy requires consecutive low frames, unlike every library policy.
                self.low=None
        return [list(span) for span in self.spans]

    def finish(self):
        if not self.finished:
            # A short unconfirmed low run at EOF remains inside the active segment.
            if self.start is not None:self._close(self.index,self.index)
            self.finished=True
        return dict(spans=[list(s) for s in self.spans],events=[dict(e) for e in self.events],frames=self.index)


def padding(spans,total_frames,pad=1):
    if type(total_frames) is not int or not 0<=total_frames<=1024 or type(pad) is not int or not 0<=pad<=32:
        raise ValueError('Bounded frame count and padding required')
    if not isinstance(spans,(list,tuple)):raise ValueError('Explicit frame intervals required')
    merged=[];previous=0
    for pair in spans:
        if not isinstance(pair,(list,tuple)) or len(pair)!=2 or any(type(x) is not int for x in pair):raise ValueError('Integer frame boundaries required')
        a,b=pair
        if not previous<=a<b<=total_frames:raise ValueError('Sorted disjoint intervals required')
        previous=b;a=max(0,a-pad);b=min(total_frames,b+pad)
        if merged and a<=merged[-1][1]:merged[-1][1]=max(merged[-1][1],b)
        else:merged.append([a,b])
    return merged


def frame_metrics(reference,prediction,durations):
    r,p=np.asarray(reference),np.asarray(prediction);w=np.asarray(durations)
    if r.ndim!=1 or p.shape!=r.shape or w.shape!=r.shape or not 1<=len(r)<=1024 or r.dtype.kind!='b' or p.dtype.kind!='b' or w.dtype.kind not in 'fiu':
        raise ValueError('Matching Boolean frame labels and positive durations required')
    if not np.isfinite(w).all() or not ((w>0)&(w<=1)).all():raise ValueError('Frame durations in (0,1] seconds')
    tp=float(w[r&p].sum());fn=float(w[r&~p].sum());fp=float(w[~r&p].sum());tn=float(w[~r&~p].sum())
    return dict(true_positive=tp,miss=fn,false_alarm=fp,true_negative=tn,
                miss_rate=fn/(tp+fn) if tp+fn else None,false_alarm_rate=fp/(fp+tn) if fp+tn else None,
                precision=tp/(tp+fp) if tp+fp else None,recall=tp/(tp+fn) if tp+fn else None)


def demo():
    fs=16000;n=320;t=np.arange(n)/fs;tone=np.sin(2*np.pi*1000*t)
    x=np.concatenate([np.zeros(n),.01*tone,.1*tone,.1*np.sign(tone),np.zeros(n//2)])
    features=frame_features(x);mask=energy_mask(features)
    probs=[.1,.7,.55,.2,.5,.7,.2,.1,.65,.2,.1,.2]
    machine=Hysteresis();machine.feed(probs);state=machine.finish();padded=padding(state['spans'],len(probs))
    chunked=Hysteresis()
    for a,b in [(0,3),(3,7),(7,len(probs))]:chunked.feed(probs[a:b])
    return dict(features=features,energy_mask=mask,energy_metrics=frame_metrics([False,True,True,False,False],mask,np.array(features['valid_samples'])/fs),
                probabilities=probs,segmentation=state,chunked=chunked.finish(),padded=padded,
                scope='Synthetic amplitudes and assigned labels plus supplied probabilities; not actual speech detection accuracy.')


if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))

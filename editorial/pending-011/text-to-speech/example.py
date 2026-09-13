"""Original bounded TTS front-end and duration components; no speech waveform.

Small declared English vocabulary, supplied homograph sense, log1p duration
regression and explicit half-up length rounding. Not Flite or FastSpeech.
"""
import json
import re
import numpy as np

ONES='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS=['','','twenty','thirty','forty','fifty','sixty','seventy','eighty','ninety']
LEXICON={'call':['K','AO','L'],'one':['W','AH','N'],'two':['T','UW'],'three':['TH','R','IY'],
         'twelve':['T','W','EH','L','V'],'zero':['Z','IY','R','OW'],'oh':['OW']}


def normalize(text,number_mode='cardinal'):
    if type(text) is not str or not 1<=len(text)<=200 or number_mode not in ('cardinal','digits'):raise ValueError('Use bounded text and an explicit number mode')
    if not re.fullmatch(r'[A-Za-z0-9 ,.!?]+',text) or re.search(r'\d[.,]\d|[A-Za-z]\d|\d[A-Za-z]',text):raise ValueError('Unsupported text, decimal, grouped number or mixed token')
    result=[]
    for token in re.findall(r'[A-Za-z]+|\d+|[,!.?]',text.lower()):
        if token.isdigit():
            if len(token)>2:raise ValueError('Only one or two digit tokens are supported')
            if number_mode=='digits':result.extend(ONES[int(c)] for c in token);continue
            if len(token)>1 and token[0]=='0':raise ValueError('Leading zeros require an explicit digit reading')
            n=int(token);result.extend([ONES[n]] if n<20 else [TENS[n//10]]+([ONES[n%10]] if n%10 else []))
        else:result.append(token)
    if not result or len(result)>40:raise ValueError('Empty or excessive token sequence')
    return result


def pronounce(words,read_sense=None):
    if not isinstance(words,(list,tuple)) or not 1<=len(words)<=40:raise ValueError('Use a bounded token sequence')
    if read_sense not in (None,'present','past'):raise ValueError('Unknown reading sense')
    phones=[];word_index=[]
    for i,word in enumerate(words):
        if type(word) is not str:raise ValueError('Each token must be a string')
        if word in ',.!?' and len(word)==1:unit=['PAUSE']
        elif word=='read':
            if read_sense is None:raise ValueError('Choose present or past for the homograph read')
            unit=['R','IY' if read_sense=='present' else 'EH','D']
        elif word in LEXICON:unit=LEXICON[word]
        else:raise ValueError('Word absent from the declared toy lexicon: '+str(word))
        phones.extend(unit);word_index.extend([i]*len(unit))
    if len(phones)>64:raise ValueError('Too many phone units')
    return dict(phones=phones,word_index=word_index)


def duration_labels(attention):
    a=np.asarray(attention)
    if a.dtype.kind not in 'fiu' or a.ndim!=2 or not 1<=a.shape[0]<=128 or not 1<=a.shape[1]<=32 or not np.isfinite(a).all() or np.any(a<0) or not np.allclose(a.sum(axis=1),1,atol=1e-12,rtol=0):raise ValueError('Use a finite row-stochastic alignment')
    path=a.argmax(axis=1);counts=np.bincount(path,minlength=a.shape[1])
    return dict(durations=counts,path=path,focus=float(a.max(axis=1).mean()),backward_steps=int(np.sum(np.diff(path)<0)),uncovered=np.flatnonzero(counts==0))


def duration_loss(features,weights,durations,penalty=.01):
    x=np.asarray(features);w=np.asarray(weights);d=np.asarray(durations)
    if x.dtype.kind not in 'fiu' or w.dtype.kind not in 'fiu' or d.dtype.kind not in 'iu' or x.ndim!=2 or not 1<=x.shape[0]<=128 or not 1<=x.shape[1]<=16 or w.shape!=(x.shape[1],) or d.shape!=(len(x),):raise ValueError('Invalid duration regression shapes')
    if not np.isfinite(x).all() or not np.isfinite(w).all() or np.any((x < -8)|(x > 8)) or np.any((w < -8)|(w > 8)) or np.any((d<0)|(d>32)) or type(penalty) not in (int,float) or not 0<=penalty<=1:raise ValueError('Invalid regression values')
    x=x.astype(float);w=w.astype(float);residual=x@w-np.log1p(d)
    loss=np.mean(residual**2)+penalty*np.sum(w*w);gradient=2*x.T@residual/len(x)+2*penalty*w
    return dict(loss=float(loss),gradient=gradient,predicted=np.expm1(np.clip(x@w,0,np.log(33))))


def fit_durations(features,durations,steps=150,rate=.05):
    x=np.asarray(features)
    if x.ndim!=2 or type(steps) is not int or not 0<=steps<=500 or type(rate) not in (int,float) or not 0<rate<=.1:raise ValueError('Invalid fit settings')
    w=np.zeros(x.shape[1]);history=[]
    for _ in range(steps):
        r=duration_loss(x,w,durations);history.append(r['loss']);w-=rate*r['gradient']
    r=duration_loss(x,w,durations);history.append(r['loss'])
    return dict(weights=w,history=history,predicted=r['predicted'])


def expand(states,durations,alpha=1.):
    h=np.asarray(states);d=np.asarray(durations)
    if h.dtype.kind not in 'fiu' or h.ndim!=2 or not 1<=len(h)<=64 or not 1<=h.shape[1]<=16 or not np.isfinite(h).all() or np.any((h < -8)|(h > 8)) or d.shape!=(len(h),) or d.dtype.kind not in 'fiu' or not np.isfinite(d).all() or np.any((d<0)|(d>32)):raise ValueError('Invalid states/durations')
    if type(alpha) not in (int,float) or not .1<=alpha<=4:raise ValueError('Invalid duration multiplier')
    counts=np.floor(d.astype(float)*alpha+.5).astype(int)
    if counts.sum()>512:raise ValueError('Expanded sequence is too long')
    ids=np.repeat(np.arange(len(h)),counts);bounds=np.r_[0,np.cumsum(counts)]
    return dict(values=h[ids],phone_indices=ids,counts=counts,boundaries=bounds)


def demo():
    words=normalize('Read 12.');phones=pronounce(words,'present');n=len(phones['phones'])
    vowel=np.array([p in ['IY','EH','UW','AH','AO','OW'] for p in phones['phones']],dtype=float)
    boundary=np.array([p=='PAUSE' for p in phones['phones']],dtype=float);features=np.column_stack([np.ones(n),vowel,boundary])
    target=np.where(boundary,6,np.where(vowel,4,2));learned=fit_durations(features,target)
    states=np.column_stack([vowel,boundary]);normal=expand(states,learned['predicted']);fast=expand(states,learned['predicted'],.5)
    original=duration_labels(np.eye(4)[[0,0,1,2,2,3]]);reverse=duration_labels(np.eye(4)[[3,2,2,1,0,0]])
    paper=expand(np.eye(4),[2,2,3,1],.5)
    return dict(cardinal=words,digits=normalize('Read 12.',number_mode='digits'),present=phones,past=pronounce(words,'past'),
        training=dict(first=learned['history'][0],last=learned['history'][-1],weights=learned['weights'].tolist(),history=learned['history'][::15],predicted=learned['predicted'].tolist()),
        normal=dict(counts=normal['counts'].tolist(),boundaries=normal['boundaries'].tolist(),phone_indices=normal['phone_indices'].tolist()),
        fast=dict(counts=fast['counts'].tolist(),length=len(fast['values'])),
        alignments={name:dict(focus=a['focus'],durations=a['durations'].tolist(),backward_steps=a['backward_steps'],path=a['path'].tolist()) for name,a in [('forward',original),('reverse',reverse)]},
        half_up=dict(counts=paper['counts'].tolist(),indices=paper['phone_indices'].tolist()),
        missing_phone=expand([[1],[2]],[.4,2],.5)['counts'].tolist())


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))

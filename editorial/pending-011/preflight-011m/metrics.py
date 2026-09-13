"""Original bounded speech-evaluation components, no speech model or listening.

Exact-token unit-cost WER with explicit empty-reference policy; paired cluster
bootstrap enumeration; supplied-band STOI-2010-style envelope component; and
aggregation of invented listener ratings. This is not official STOI/DNSMOS.
"""
import itertools
import json
import numpy as np


def tokens(value):
    if type(value) is not str or len(value)>4096:raise ValueError('Use bounded transcript text')
    words=value.split()
    if len(words)>128 or any(len(w)>64 for w in words):raise ValueError('Too many or overlong tokens')
    return words


def align(reference,hypothesis):
    ref=tokens(reference);hyp=tokens(hypothesis);n,m=len(ref),len(hyp)
    cost=np.zeros((n+1,m+1),int);cost[:,0]=np.arange(n+1);cost[0]=np.arange(m+1);back={}
    for i in range(1,n+1):
        for j in range(1,m+1):
            same=ref[i-1]==hyp[j-1]
            value,_,op=min((cost[i-1,j-1]+(not same),0,'H' if same else 'S'),(cost[i-1,j]+1,1,'D'),(cost[i,j-1]+1,2,'I'))
            cost[i,j]=value;back[i,j]=op
    i,j=n,m;operations=[];counts={k:0 for k in 'HSDI'}
    while i or j:
        op='I' if i==0 else 'D' if j==0 else back[i,j];counts[op]+=1;operations.append(op)
        if op in ('H','S','D'):i-=1
        if op in ('H','S','I'):j-=1
    edits=int(cost[n,m])
    return dict(reference_words=n,hypothesis_words=m,edits=edits,wer=edits/n if n else None,empty_reference=(n==0),sentence_error=(edits>0),counts=counts,operations=operations[::-1])


def evaluate(records):
    if not isinstance(records,list) or not 1<=len(records)<=16:raise ValueError('Use 1 to 16 paired records')
    ids=[];rows=[]
    for row in records:
        if not isinstance(row,dict) or set(row)!={'id','speaker','reference','a','b'} or any(type(row[k]) is not str or not 1<=len(row[k])<=40 for k in ['id','speaker']):raise ValueError('Invalid paired record')
        ids.append(row['id']);a=align(row['reference'],row['a']);b=align(row['reference'],row['b']);rows.append(dict(id=row['id'],speaker=row['speaker'],a=a,b=b))
    if len(ids)!=len(set(ids)):raise ValueError('Record identifiers must be unique')
    total=sum(row['a']['reference_words'] for row in rows);summary={}
    for key in ['a','b']:
        edits=sum(row[key]['edits'] for row in rows);defined=[row[key]['wer'] for row in rows if row[key]['wer'] is not None]
        summary[key]=dict(edits=edits,pooled_wer=edits/total if total else None,macro_wer=float(np.mean(defined)) if defined else None,sentence_error_rate=float(np.mean([row[key]['sentence_error'] for row in rows])),empty_reference_insertions=sum(row[key]['counts']['I'] for row in rows if row[key]['empty_reference']))
    return dict(reference_words=total,summary=summary,rows=rows)


def paired_bootstrap(records):
    evaluation=evaluate(records);rows=evaluation['rows'];names=sorted({row['speaker'] for row in rows})
    if not 2<=len(names)<=4:raise ValueError('Exact bootstrap uses 2 to 4 speaker clusters')
    clusters=[]
    for name in names:
        group=[row for row in rows if row['speaker']==name];n=sum(row['a']['reference_words'] for row in group)
        if not n:raise ValueError('Every resampling cluster must contain reference words')
        clusters.append((n,sum(row['a']['edits'] for row in group),sum(row['b']['edits'] for row in group)))
    differences=[]
    for indices in itertools.product(range(len(names)),repeat=len(names)):
        n,a,b=np.sum([clusters[i] for i in indices],axis=0);differences.append(float((a-b)/n))
    return dict(cluster_names=names,replicates=len(differences),differences=differences,observed_delta=evaluation['summary']['a']['pooled_wer']-evaluation['summary']['b']['pooled_wer'],percentile_95=np.quantile(differences,[.025,.975],method='linear').tolist(),method='Paired speaker resampling with replacement; finite bootstrap approximation, not a coverage guarantee')


def envelope_component(reference,processed,beta=-15):
    x=np.asarray(reference);y=np.asarray(processed)
    if x.dtype.kind not in 'fiu' or y.dtype.kind not in 'fiu' or x.ndim!=1 or not 2<=len(x)<=64 or y.shape!=x.shape or not np.isfinite(x).all() or not np.isfinite(y).all() or np.any((x<0)|(x>8)) or np.any((y<0)|(y>8)) or type(beta) not in (int,float) or not -30<=beta<=-1:raise ValueError('Use bounded nonnegative supplied envelopes and negative beta')
    x=x.astype(float);y=y.astype(float);nx=np.linalg.norm(x);ny=np.linalg.norm(y)
    if min(nx,ny)<=1e-12:return dict(status='degenerate-energy',score=None,alpha=None,clipped=None)
    alpha=nx/ny;clipped=np.minimum(alpha*y,(1+10**(-beta/20))*x);xc=x-x.mean();yc=clipped-clipped.mean();den=np.linalg.norm(xc)*np.linalg.norm(yc)
    if den<=1e-12:return dict(status='constant-envelope',score=None,alpha=float(alpha),clipped=clipped.tolist())
    return dict(status='defined',score=float(np.clip(xc@yc/den,-1,1)),alpha=float(alpha),clipped=clipped.tolist())


def ratings_summary(a,b):
    x=np.asarray(a);y=np.asarray(b)
    if x.dtype.kind not in 'fiu' or y.dtype.kind not in 'fiu' or x.ndim!=3 or not 2<=x.shape[0]<=4 or not 1<=x.shape[1]<=8 or x.shape[2]!=3 or y.shape!=x.shape or not np.isfinite(x).all() or not np.isfinite(y).all() or np.any((x<1)|(x>5)) or np.any((y<1)|(y>5)):raise ValueError('Use paired listener x clip x three-dimension ratings in [1,5]')
    x=x.astype(float);y=y.astype(float);delta=(x-y).mean(axis=1);replicates=[]
    for indices in itertools.product(range(len(x)),repeat=len(x)):replicates.append(delta[list(indices)].mean(axis=0))
    return dict(dimensions=['SIG','BAK','OVRL'],a=x.mean(axis=(0,1)).tolist(),b=y.mean(axis=(0,1)).tolist(),paired_mean_delta=delta.mean(axis=0).tolist(),listener_bootstrap_95=np.quantile(replicates,[.025,.975],axis=0,method='linear').T.tolist(),replicates=len(replicates),scope='Invented paired ratings; listener resampling for this fixed clip set, not a real listening study or predicted MOS')


def demo():
    sentence='one two three four five six seven eight nine'
    records=[dict(id='short',speaker='S1',reference='yes',a='no',b='yes'),dict(id='long',speaker='S2',reference=sentence,a=sentence,b='X Y Z four five six seven eight nine')]
    empty=align('','invented extra words');a=[[[3,5,3],[4,4,4]],[[3,4,3],[3,5,3]],[[4,5,4],[4,4,4]]];b=[[[4,3,4],[4,4,4]],[[4,3,4],[4,4,4]],[[5,4,5],[4,3,4]]]
    return dict(protocol='Exact whitespace tokens, case-sensitive, punctuation retained; unit edit costs, diagonal/deletion/insertion tie order',corpus=evaluate(records),bootstrap=paired_bootstrap(records),empty_reference=empty,
        normalization=align('Hello, world','hello world'),over_100_percent=align('yes','no extra words'),
        envelope_cases={key:envelope_component([1,2,3,4],value) for key,value in [('same',[1,2,3,4]),('gain',[2,4,6,8]),('reversed',[4,3,2,1]),('silent',[0,0,0,0]),('constant',[2,2,2,2])]},ratings=ratings_summary(a,b))


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))

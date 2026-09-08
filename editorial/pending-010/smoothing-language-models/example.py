"""Original exact small-bigram smoothing laboratory.

Count tables share one vocabulary and one EOS per sentence. Fractions keep mass
accounting exact for small examples; this is not an efficient production LM.
Stupid Backoff is exposed as a score and is rejected by probability evaluation.
"""
from collections import Counter, defaultdict
from fractions import Fraction
import json
import math

BOS='<s>';EOS='</s>';UNK='<unk>'
METHODS=('mle','add-k','interpolation','witten-bell','absolute','kneser-ney','stupid-backoff')


def sentence(row):
    if not isinstance(row,(list,tuple)) or any(not isinstance(w,str) or not w or w in (BOS,EOS,UNK) or any(0xD800<=ord(c)<=0xDFFF for c in w) for w in row):
        raise ValueError('Supply nonempty Unicode tokens without reserved markers or surrogates')
    return list(row)


def corpus(rows):
    if not isinstance(rows,(list,tuple)) or not rows:raise ValueError('A nonempty sentence collection is required')
    return [sentence(row) for row in rows]


def number(value,low=0,high=None,strict_low=False):
    if isinstance(value,bool) or not isinstance(value,(int,float)) or (isinstance(value,float) and not math.isfinite(value)):
        raise ValueError('Finite numeric parameter required')
    if value<low or (strict_low and value==low) or (high is not None and value>high):raise ValueError('Parameter outside declared bounds')
    # A supplied float is interpreted by its round-trip decimal spelling.
    return Fraction(str(value))


def fit(rows,min_count=1):
    rows=corpus(rows)
    if type(min_count) is not int or min_count<1:raise ValueError('Positive integer min_count required')
    frequency=Counter(w for row in rows for w in row);kept={w for w,c in frequency.items() if c>=min_count}
    vocabulary=tuple(sorted(kept|{EOS,UNK}));counts=defaultdict(Counter);unigram=Counter();predecessors=defaultdict(set)
    for row in rows:
        mapped=[w if w in kept else UNK for w in row];previous=BOS
        for word in mapped+[EOS]:
            counts[previous][word]+=1;unigram[word]+=1;predecessors[word].add(previous);previous=word
    total=sum(unigram.values());types=sum(len(c) for c in counts.values())
    return {'vocabulary':vocabulary,'counts':dict(counts),'unigram':dict(unigram),
            'predecessor_types':{w:len(predecessors[w]) for w in vocabulary},'bigram_types':types,
            'events':total,'sentences':len(rows),'min_count':min_count}


def history_key(model,history):
    if history is None or history==BOS:return BOS
    if not isinstance(history,str) or not history or history==EOS or any(0xD800<=ord(c)<=0xDFFF for c in history):
        raise ValueError('History is one pre-EOS token, or None for BOS')
    return history if history in model['vocabulary'] else UNK


def probabilities(model,history,method='kneser-ney',alpha=.5,weight=.5,discount=.5,backoff=.4):
    if method not in METHODS:raise ValueError('Unknown smoothing method')
    a=number(alpha,strict_low=True);mix=number(weight,high=1);d=number(discount,high=1);factor=number(backoff,high=1)
    h=history_key(model,history);row=model['counts'].get(h,{});n=sum(row.values());t=len(row);v=model['vocabulary']
    base={w:Fraction(model['unigram'].get(w,0),model['events']) for w in v}
    continuation={w:Fraction(model['predecessor_types'][w],model['bigram_types']) for w in v}
    if method=='add-k':return {w:(row.get(w,0)+a)/(n+a*len(v)) for w in v}
    if not n:
        if method=='mle':raise ValueError('No MLE distribution for an unobserved history')
        if method=='stupid-backoff':return {w:factor*base[w] for w in v}
        return continuation if method=='kneser-ney' else base
    high={w:Fraction(row.get(w,0),n) for w in v}
    if method=='mle':return high
    if method=='interpolation':return {w:mix*high[w]+(1-mix)*base[w] for w in v}
    if method=='witten-bell':return {w:Fraction(row.get(w,0),n+t)+Fraction(t,n+t)*base[w] for w in v}
    if method=='stupid-backoff':return {w:high[w] if row.get(w,0) else factor*base[w] for w in v}
    lower=continuation if method=='kneser-ney' else base
    return {w:max(Fraction(row.get(w,0))-d,Fraction(0))/n+d*t/n*lower[w] for w in v}


def inspect(model,history,method,**options):
    p=probabilities(model,history,method,**options);mass=sum(p.values());h=history_key(model,history)
    return {'history':h,'method':method,'probabilities_or_scores':{w:float(v) for w,v in p.items()},
            'exact_values':{w:str(v) for w,v in p.items()},'total_mass':float(mass),'exact_mass':str(mass),
            'is_probability_model':method!='stupid-backoff','normalized_at_this_history':mass==1,
            'numeric_underflow_targets':[w for w,v in p.items() if v>0 and float(v)==0]}


def evaluate(model,rows,method='kneser-ney',**options):
    if method=='stupid-backoff':raise ValueError('Unnormalized Stupid Backoff scores are not probability perplexities')
    rows=corpus(rows);terms=[];zero_events=[];events=0
    for index,row in enumerate(rows):
        mapped=[w if w in model['vocabulary'] else UNK for w in row];events+=len(mapped)+1;h=BOS
        for position,w in enumerate(mapped+[EOS]):
            p=probabilities(model,h,method,**options)[w]
            if p==0:zero_events.append({'sentence':index,'event':position,'reason':'zero_target'});break
            terms.append(math.log(p.numerator)-math.log(p.denominator));h=w
    if zero_events:return {'status':'zero_probability','events':events,'mean_nll_nats':None,'perplexity':None,'zero_events':zero_events}
    loss=-math.fsum(terms)/events
    try:pp=math.exp(loss)
    except OverflowError:pp=None
    return {'status':'finite_log_probability','events':events,'mean_nll_nats':loss,'perplexity':pp,'perplexity_overflow':pp is None}


def tune_interpolation(model,development,grid=(0.,.25,.5,.75,1.)):
    development=corpus(development)
    if not isinstance(grid,(list,tuple)) or not grid:raise ValueError('Supply a nonempty candidate-weight list')
    trials=[]
    for weight in grid:
        number(weight,high=1);score=evaluate(model,development,'interpolation',weight=weight)
        trials.append({'weight':weight,'evaluation':score})
    finite=[(t['evaluation']['mean_nll_nats'],i) for i,t in enumerate(trials) if t['evaluation']['status']=='finite_log_probability']
    if not finite:raise ValueError('No finite development likelihood on this grid')
    _,index=min(finite)
    return {'weight':trials[index]['weight'],'trials':trials,'scope':'Finite declared grid, chosen by development event-weighted loss; not a continuous optimizer or test-set selection.'}


def good_turing_diagnostic(model):
    buckets=Counter(c for row in model['counts'].values() for c in row.values());entries=[]
    for r,nr in sorted(buckets.items()):
        following=buckets.get(r+1,0)
        entries.append({'count':r,'types':nr,'next_types':following,
                        'raw_adjusted_count':float(Fraction((r+1)*following,nr)) if following else None,
                        'status':'raw_ratio' if following else 'next_bucket_missing'})
    return {'count_of_counts':entries,'unseen_mass_estimate':float(Fraction(buckets.get(1,0),model['events'])),
            'scope':'Global observed-bigram count-of-counts diagnostic only. Missing next buckets are flagged, not assigned zero probability. No smoothed frequency-of-frequency model, unseen-type allocation or complete Katz implementation.'}


def demo():
    train=[['harbor','quay'] for _ in range(8)]+[['old','route'],['new','route'],['coastal','route'],['old','bridge']]
    development=[['new','quay'],['old','route']];test=[['coastal','bridge']];model=fit(train)
    chosen=tune_interpolation(model,development)
    rows={method:inspect(model,'old',method) for method in METHODS}
    scores={method:{'known':evaluate(model,[['harbor','quay']],method),
                    'recombined':evaluate(model,[['new','quay']],method),
                    'oov':evaluate(model,[['novel','route']],method)} for method in METHODS if method!='stupid-backoff'}
    rare=fit(train,min_count=2)
    return {'training':train,'events':model['events'],'vocabulary':list(model['vocabulary']),'bigram_types':model['bigram_types'],
            'unigram_counts':model['unigram'],'predecessor_types':model['predecessor_types'],
            'after_old':rows,'scores':scores,'good_turing':good_turing_diagnostic(model),
            'development_selection':{'development':development,'selection':chosen,'test':test,
                                     'test_after_selection':evaluate(model,test,'interpolation',weight=chosen['weight'])},
            'trained_unk':{'vocabulary':list(rare['vocabulary']),'unk_targets':rare['unigram'].get(UNK,0),
                           'oov_score':evaluate(rare,[['novel','route']],'kneser-ney')},
            'scope':'Original small bigram experiment with exact rational mass accounting. Base is unigram MLE, KN is single-discount interpolated bigram KN, not modified KN. Reserved but unseen UNK can still have zero mass. No benchmark claim.'}


if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))

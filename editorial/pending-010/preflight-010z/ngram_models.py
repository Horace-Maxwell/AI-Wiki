"""Original finite-context language model with an explicit event convention.

Input is pretokenized, case-preserving sentences. Training-only vocabulary,
order-1 BOS pads and exactly one predicted EOS per sentence. Supports MLE and a
declared additive baseline; no advanced smoothing or external model dependency.
"""
import json
import math
import random
from collections import Counter,defaultdict

BOS='<s>';EOS='</s>';UNK='<unk>';SPECIAL={BOS,EOS,UNK}


def checked_sentence(sentence):
    if not isinstance(sentence,(list,tuple)):raise ValueError('A pretokenized list or tuple is required')
    for token in sentence:
        if not isinstance(token,str) or not token or token in SPECIAL or any(0xD800<=ord(c)<=0xDFFF for c in token):
            raise ValueError('Nonempty Unicode tokens without reserved markers or surrogates required')
    return list(sentence)


def fit(sentences,order=2,alpha=0.,min_count=1):
    if type(order) is not int or not 1<=order<=4:raise ValueError('Teaching orders are1–4')
    if type(min_count) is not int or min_count<1:raise ValueError('Positive integer frequency threshold required')
    if isinstance(alpha,bool) or not isinstance(alpha,(int,float)) or not math.isfinite(alpha) or alpha<0:
        raise ValueError('Finite nonnegative additive smoothing required')
    if not isinstance(sentences,(list,tuple)) or not sentences:raise ValueError('Nonempty sentence collection required')
    sentences=[checked_sentence(s) for s in sentences];frequency=Counter(word for s in sentences for word in s)
    kept={w for w,count in frequency.items() if count>=min_count};vocabulary=sorted(kept|{EOS,UNK})
    if not math.isfinite(alpha*len(vocabulary)):raise ValueError('Smoothing mass overflow')
    counts=defaultdict(Counter);unknown=0;events=0
    for sentence in sentences:
        mapped=[word if word in kept else UNK for word in sentence];unknown+=mapped.count(UNK)
        padded=[BOS]*(order-1)+mapped+[EOS]
        for i in range(order-1,len(padded)):
            history=tuple(padded[i-order+1:i]) if order>1 else ()
            counts[history][padded[i]]+=1;events+=1
    return {'order':order,'alpha':float(alpha),'min_count':min_count,'vocabulary':vocabulary,
            'counts':dict(counts),'frequency':dict(frequency),'training_sentences':len(sentences),
            'training_prediction_events':events,'observed_unk_targets':unknown}


def mapped_tokens(model,sentence):
    sentence=checked_sentence(sentence);vocabulary=set(model['vocabulary'])
    return [word if word in vocabulary else UNK for word in sentence]


def context_key(model,history):
    if not isinstance(history,(list,tuple)):raise ValueError('A token-history sequence is required')
    mapped=[];seen_word=False;vocabulary=set(model['vocabulary'])
    for token in history:
        if not isinstance(token,str) or not token or token==EOS or any(0xD800<=ord(c)<=0xDFFF for c in token):raise ValueError('A valid token history before EOS is required')
        if token==BOS:
            if seen_word:raise ValueError('BOS is a prefix marker, not a token in the middle')
            mapped.append(BOS)
        else:seen_word=True;mapped.append(token if token in vocabulary else UNK)
    k=model['order']-1
    return tuple(([BOS]*k+mapped)[-k:]) if k else ()


def conditional_logs(model,history):
    context=context_key(model,history);counts=model['counts'].get(context,{})
    denominator=sum(counts.values())+model['alpha']*len(model['vocabulary'])
    if not math.isfinite(denominator):raise ValueError('Conditional normalizer overflow')
    if denominator==0:raise ValueError('Unseen history has no MLE conditional distribution')
    result={}
    for token in model['vocabulary']:
        numerator=counts.get(token,0)+model['alpha']
        result[token]=math.log(numerator)-math.log(denominator) if numerator else None
    return result


def distribution(model,history):
    return {word:(math.exp(value) if value is not None else 0.) for word,value in conditional_logs(model,history).items()}


def sequence_score(model,sentence):
    mapped=mapped_tokens(model,sentence);history=[BOS]*(model['order']-1);terms=[];events=len(mapped)+1
    for index,token in enumerate(mapped+[EOS]):
        value=conditional_logs(model,history)[token]
        if value is None:
            return {'status':'zero_probability','mapped_tokens':mapped,'prediction_events':events,
                    'first_zero_event':index,'log_probability':None,'probability':0.,'mean_nll_nats':None,
                    'perplexity':None,'log_terms_before_zero':terms,'note':'Null NLL/perplexity represents positive infinity; EOS is included.'}
        terms.append(value);history=(history+[token])[-(model['order']-1):] if model['order']>1 else []
    logp=math.fsum(terms);mean_nll=-logp/events;probability=math.exp(logp)
    try:perplexity=math.exp(mean_nll)
    except OverflowError:perplexity=None
    return {'status':'finite_log_probability','mapped_tokens':mapped,'prediction_events':events,
            'log_probability':logp,'probability':probability,'probability_underflow':probability==0.,
            'mean_nll_nats':mean_nll,'perplexity':perplexity,'perplexity_overflow':perplexity is None,'log_terms':terms}


def evaluate(model,sentences):
    if not isinstance(sentences,(list,tuple)) or not sentences:raise ValueError('A nonempty evaluation collection is required')
    scores=[sequence_score(model,s) for s in sentences];events=sum(s['prediction_events'] for s in scores)
    impossible=sum(s['status']=='zero_probability' for s in scores)
    mean_nll=None if impossible else -math.fsum(s['log_probability'] for s in scores)/events
    try:perplexity=math.exp(mean_nll) if mean_nll is not None else None
    except OverflowError:perplexity=None
    return {'sentences':len(scores),'prediction_events':events,'zero_probability_sentences':impossible,
            'mean_nll_nats':mean_nll,'perplexity':perplexity,
            'null_scope':'Null means mathematically infinite after a zero event, or numeric exp overflow; inspect zero_probability_sentences and mean_nll_nats.'}


def generate(model,seed=7,max_new_tokens=20,prefix=()):
    if type(seed) is not int or type(max_new_tokens) is not int or max_new_tokens<0:raise ValueError('Integer seed and nonnegative generation cap required')
    prefix=mapped_tokens(model,prefix);history=list(context_key(model,prefix));rng=random.Random(seed);generated=[];ended=False
    for _ in range(max_new_tokens):
        probabilities=distribution(model,history);positive=[(w,p) for w,p in probabilities.items() if p>0]
        threshold=rng.random()*math.fsum(p for _,p in positive);cumulative=0.;chosen=positive[-1][0]
        for word,probability in positive:
            cumulative+=probability
            if threshold<cumulative:chosen=word;break
        if chosen==EOS:ended=True;break
        generated.append(chosen);history=(history+[chosen])[-(model['order']-1):] if model['order']>1 else []
    return {'mapped_prefix':prefix,'generated':generated,'ended_with_eos':ended,
            'stop_reason':'EOS' if ended else 'length_cap','prediction_draws':len(generated)+int(ended),
            'seed':seed,'max_new_tokens':max_new_tokens}


def demo():
    train=[['red','birds','sing'],['blue','birds','fly'],['red','birds','fly'],['blue','fish','swim']]
    tests={'seen':['red','birds','fly'],'recombined':['blue','birds','sing'],'unknown':['green','birds','fly']}
    configurations=[('unigram_mle',1,0.),('bigram_mle',2,0.),('trigram_mle',3,0.),('trigram_add_half',3,.5)]
    models={name:fit(train,order,alpha) for name,order,alpha in configurations};results={}
    for name,model in models.items():
        results[name]={'order':model['order'],'alpha':model['alpha'],'vocabulary':model['vocabulary'],
                       'training':evaluate(model,train),'test_scores':{key:sequence_score(model,s) for key,s in tests.items()},
                       'sample':generate(model),'contexts':len(model['counts'])}
    coarse=fit(train,2,.5,min_count=2)
    return {'training_sentences':train,'training_prediction_events':16,'conditions':tests,'results':results,
            'bigram_birds_distribution':distribution(models['bigram_mle'],['birds']),
            'vocabulary_change':{'vocabulary':coarse['vocabulary'],'observed_unk_targets':coarse['observed_unk_targets'],
                                 'mapped_training':[mapped_tokens(coarse,s) for s in train],
                                 'scores':{name:sequence_score(coarse,s) for name,s in tests.items()},
                                 'comparable_to_full_vocabulary':False},
            'scope':'Original tiny pretokenized corpus, training-only vocabulary and one scored EOS per sentence. Add-half is a baseline, not advanced smoothing. Perplexity compares the same events/vocabulary convention; no real-language benchmark.'}


if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))

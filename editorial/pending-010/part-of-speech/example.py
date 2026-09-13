"""Original first-order POS HMM with train-only vocabulary, EOS and exact decoding.

This is not TnT: no trigram interpolation, suffix model or beam pruning.
Tokenization and gold tags are supplied explicitly. Toy VERB merges auxiliaries
and lexical verbs; 'they can fish' is annotated with the canning reading. NumPy is the only dependency.
"""
from collections import Counter,defaultdict
import json,math
import numpy as np
UNK='<UNK>'


def token(value):
    if not isinstance(value,str) or not value or value==UNK or any(c.isspace() or 0xD800<=ord(c)<=0xDFFF for c in value):
        raise ValueError('Nonempty token without whitespace, surrogates or reserved UNK required')
    return value


def fit(sentences,alpha=.5,min_count=1):
    if isinstance(alpha,bool) or not isinstance(alpha,(int,float)) or not math.isfinite(alpha) or alpha<0:raise ValueError('Finite nonnegative smoothing required')
    if type(min_count) is not int or min_count<1:raise ValueError('Positive minimum count required')
    if not isinstance(sentences,(list,tuple)) or not sentences:raise ValueError('Labeled sentence collection required')
    rows=[]
    for sentence in sentences:
        if not isinstance(sentence,(list,tuple)):raise ValueError('A sentence is a sequence of word/tag pairs')
        row=[]
        for pair in sentence:
            if not isinstance(pair,(list,tuple)) or len(pair)!=2:raise ValueError('Word/tag pair required')
            row.append((token(pair[0]),token(pair[1])))
        rows.append(row)
    frequencies=Counter(w for row in rows for w,_ in row);tag_counts=Counter(t for row in rows for _,t in row)
    if not frequencies:raise ValueError('At least one labeled token required')
    vocabulary=[UNK]+sorted(w for w,count in frequencies.items() if count>=min_count)
    tags=sorted(tag_counts);word_id={w:i for i,w in enumerate(vocabulary)};tag_id={t:i for i,t in enumerate(tags)}
    k=len(tags);transitions=np.full((k+1,k+1),alpha);emissions=np.full((k,len(vocabulary)),alpha)
    by_word=defaultdict(Counter)
    for row in rows:
        previous=k
        for word,tag in row:
            current=tag_id[tag];transitions[previous,current]+=1;emissions[current,word_id.get(word,0)]+=1
            by_word[word][tag]+=1;previous=current
        transitions[previous,k]+=1
    def winner(counts):return min(counts,key=lambda t:(-counts[t],t))
    def normalized(table):
        scaled=table/table.max(axis=1,keepdims=True)
        return scaled/scaled.sum(axis=1,keepdims=True)
    return {'tags':tags,'vocabulary':vocabulary,'transition':normalized(transitions),
            'emission':normalized(emissions),'word_majority':{w:winner(c) for w,c in by_word.items()},
            'default_tag':winner(tag_counts),'alpha':float(alpha),'min_count':min_count}


def checked(model,words):
    if not isinstance(words,(list,tuple)):raise ValueError('Pretokenized sentence required')
    words=[token(w) for w in words];tags=model['tags'];vocab=model['vocabulary'];k=len(tags)
    if not k or len(set(tags))!=k or not vocab or vocab[0]!=UNK or len(set(vocab))!=len(vocab):raise ValueError('Unique tags and vocabulary with leading UNK required')
    a=np.asarray(model['transition'],dtype=float);b=np.asarray(model['emission'],dtype=float)
    if a.shape!=(k+1,k+1) or b.shape!=(k,len(vocab)):raise ValueError('HMM table dimensions disagree')
    for table in [a,b]:
        if not np.isfinite(table).all() or np.any(table<0) or not np.allclose(table.sum(axis=1),1,rtol=0,atol=1e-12):raise ValueError('Stochastic nonnegative tables required')
    index={w:i for i,w in enumerate(vocab)}
    with np.errstate(divide='ignore'):return np.log(a),np.log(b),[index.get(w,0) for w in words]


def logsumexp(values):
    values=np.asarray(values,dtype=float)
    if np.isnan(values).any() or np.isposinf(values).any():raise ValueError('Invalid log scores')
    maximum=float(np.max(values))
    return -math.inf if maximum==-math.inf else maximum+math.log(float(np.exp(values-maximum).sum()))


def log_joint(model,words,tags):
    a,b,ids=checked(model,words);k=len(model['tags']);lookup={t:i for i,t in enumerate(model['tags'])}
    if not isinstance(tags,(list,tuple)) or len(tags)!=len(ids) or any(t not in lookup for t in tags):raise ValueError('One known tag per token required')
    previous=k;score=0.
    for word,tag in zip(ids,tags):
        current=lookup[tag];score+=a[previous,current]+b[current,word];previous=current
    return float(score+a[previous,k])


def decode(model,words):
    a,b,ids=checked(model,words);k=len(model['tags']);n=len(ids)
    if not n:
        value=float(a[k,k]);return {'status':'ok' if math.isfinite(value) else 'impossible','tags':[],
            'log_joint':value if math.isfinite(value) else None,'log_evidence':value if math.isfinite(value) else None,'posteriors':[],'oov_positions':[]}
    forward=np.empty((n,k));best=np.empty((n,k));back=np.zeros((n,k),dtype=int)
    forward[0]=best[0]=a[k,:k]+b[:,ids[0]]
    for i in range(1,n):
        for j in range(k):
            forward[i,j]=logsumexp(forward[i-1]+a[:k,j])+b[j,ids[i]]
            scores=best[i-1]+a[:k,j];back[i,j]=int(np.argmax(scores));best[i,j]=scores[back[i,j]]+b[j,ids[i]]
    evidence=logsumexp(forward[-1]+a[:k,k]);last=int(np.argmax(best[-1]+a[:k,k]));score=float(best[-1,last]+a[last,k])
    oov=[i for i,word in enumerate(words) if word not in model['vocabulary']]
    if not math.isfinite(evidence):return {'status':'impossible','tags':None,'log_joint':None,'log_evidence':None,'posteriors':None,'oov_positions':oov}
    path=[last]
    for i in range(n-1,0,-1):path.append(int(back[i,path[-1]]))
    path.reverse();backward=np.empty((n,k));backward[-1]=a[:k,k]
    for i in range(n-2,-1,-1):
        for j in range(k):backward[i,j]=logsumexp(a[j,:k]+b[:,ids[i+1]]+backward[i+1])
    post=np.exp(forward+backward-evidence)
    return {'status':'ok','tags':[model['tags'][j] for j in path],'log_joint':score,'log_evidence':evidence,
            'posteriors':post.tolist(),'oov_positions':oov}


def majority(model,words):
    checked(model,words)
    return [model['word_majority'].get(w,model['default_tag']) for w in words]


def accuracy(gold,predicted):
    if len(gold)!=len(predicted):raise ValueError('Aligned sentences required')
    correct=total=exact=0
    for g,p in zip(gold,predicted):
        if p is None or len(g)!=len(p):raise ValueError('Aligned predicted tags required')
        correct+=sum(a==b for a,b in zip(g,p));total+=len(g);exact+=g==p
    return {'tokens':total,'correct':correct,'token_accuracy':correct/total if total else None,
            'sentences':len(gold),'exact_sentences':exact,'sentence_accuracy':exact/len(gold) if gold else None}


def demo():
    training=[[('they','PRON'),('can','VERB'),('fish','NOUN')],[('a','DET'),('can','NOUN'),('rusts','VERB')],
              [('fish','NOUN'),('swim','VERB')],[('they','PRON'),('fish','VERB')],[('a','DET'),('fish','NOUN'),('swims','VERB')],
              [('can','VERB'),('they','PRON'),('fish','VERB')]]
    model=fit(training);queries=[['they','fish'],['a','can'],['they','jump']]
    gold=[['PRON','VERB'],['DET','NOUN'],['PRON','VERB']]
    decoded=[decode(model,q) for q in queries];baseline=[majority(model,q) for q in queries]
    rare=fit(training,min_count=2)
    return {'training':training,'tags':model['tags'],'vocabulary':model['vocabulary'],'transition':model['transition'].tolist(),
        'emission':model['emission'].tolist(),'queries':queries,'gold':gold,'decoded':decoded,'majority':baseline,
        'hmm_accuracy':accuracy(gold,[d['tags'] for d in decoded]),'majority_accuracy':accuracy(gold,baseline),
        'rare_vocabulary':rare['vocabulary'],'rare_unk_emissions':rare['emission'][:,0].tolist(),
        'unsmoothed_unknown':decode(fit(training,alpha=0),['jump']),
        'scope':'Original small first-order POS HMM, fixed train-only vocabulary with UNK and explicit EOS. Dense tables, exact log-space Viterbi/forward-backward; not TnT trigram/suffix/beam implementation or a treebank accuracy benchmark.'}
if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))

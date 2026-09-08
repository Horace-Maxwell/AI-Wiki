"""Original task-contract experiment; synthetic ASCII English, no external data.

Fits multinomial naive Bayes from training sources only. Compares a bag of words
with an explicitly limited last-clause policy, then retains a negation failure.
"""
import json
import math
import re
from collections import Counter


def tokens(text):
    if not isinstance(text,str) or not text.isascii():raise ValueError('This teaching tokenizer accepts ASCII strings only')
    return re.findall(r'[a-z]+',text.lower())


def checked_rows(rows):
    rows=list(rows)
    if not rows:raise ValueError('At least one labeled row required')
    ids=set()
    for row in rows:
        if not isinstance(row,dict) or set(row)!={'id','source','text','label'}:raise ValueError('Explicit id, source, text and label required')
        if type(row['label']) is not int or row['label'] not in (0,1):raise ValueError('Binary integer labels required')
        if any(not isinstance(row[k],str) or not row[k] for k in ['id','source']):raise ValueError('Nonempty identifiers required')
        if row['id'] in ids:raise ValueError('Duplicate row identifier')
        ids.add(row['id']);tokens(row['text'])
    return rows


def disjoint_sources(train,test):
    train=checked_rows(train);test=checked_rows(test)
    shared={r['source'] for r in train}&{r['source'] for r in test}
    if shared:raise ValueError('Source groups overlap: '+str(sorted(shared)))
    if {r['id'] for r in train}&{r['id'] for r in test}:raise ValueError('Row identifiers overlap')
    return True


def fit(rows,alpha=1.):
    rows=checked_rows(rows)
    if not isinstance(alpha,(int,float)) or isinstance(alpha,bool) or not math.isfinite(alpha) or alpha<=0:raise ValueError('Positive finite smoothing required')
    counts=[Counter(),Counter()];documents=[0,0]
    for row in rows:
        label=row['label'];documents[label]+=1;counts[label].update(tokens(row['text']))
    vocabulary=sorted(set(counts[0])|set(counts[1]))
    if not all(documents) or not vocabulary:raise ValueError('Both classes and a nonempty training vocabulary required')
    probabilities=[]
    for c in [0,1]:
        denominator=sum(counts[c].values())+alpha*len(vocabulary)
        probabilities.append({word:(counts[c][word]+alpha)/denominator for word in vocabulary})
    return {'vocabulary':vocabulary,'prior':[n/len(rows) for n in documents],
            'probability':probabilities,'alpha':float(alpha),'training_sources':sorted({r['source'] for r in rows})}


def features(text,policy='bag'):
    words=tokens(text)
    if policy=='last-clause' and 'but' in words:words=words[len(words)-words[::-1].index('but'):]
    elif policy not in ['bag','last-clause']:raise ValueError('Unknown feature policy')
    return Counter(words)


def scores(text,model,policy='bag'):
    counts=features(text,policy)
    # Sorted keys make equal count vectors follow the same floating-point order.
    terms=sorted((word,n) for word,n in counts.items() if word in model['probability'][0])
    return [math.log(model['prior'][c])+math.fsum(n*math.log(model['probability'][c][w]) for w,n in terms) for c in [0,1]]


def predict(text,model,policy='bag'):
    values=scores(text,model,policy)
    return int(values[1]>values[0])  # Exact ties select class zero.


def metrics(truth,predicted):
    truth=list(truth);predicted=list(predicted)
    if not truth or len(truth)!=len(predicted):raise ValueError('Equal nonempty label sequences required')
    if any(type(v) is not int or v not in [0,1] for v in truth+predicted):raise ValueError('Binary integer labels required')
    matrix=[[0,0],[0,0]]
    for y,p in zip(truth,predicted):matrix[y][p]+=1
    per_class=[]
    for c in [0,1]:
        tp=matrix[c][c];fp=matrix[1-c][c];fn=matrix[c][1-c]
        precision=tp/(tp+fp) if tp+fp else 0.;recall=tp/(tp+fn) if tp+fn else 0.
        f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0.
        per_class.append({'precision':precision,'recall':recall,'f1':f1})
    return {'n':len(truth),'confusion_true_rows':matrix,'accuracy':sum(matrix[c][c] for c in [0,1])/len(truth),
            'macro_f1':sum(v['f1'] for v in per_class)/2,'per_class':per_class}


def corpus(domains,kind):
    if kind not in ['train','plain','contrast','negation']:raise ValueError('Unknown synthetic condition')
    pairs=[('good','bad'),('pleasant','awful'),('excellent','terrible'),('helpful','useless')];rows=[]
    for domain in domains:
        for pair_index,(positive,negative) in enumerate(pairs):
            for label in [0,1]:
                chosen=positive if label else negative;opposite=negative if label else positive
                text=f'the {domain} was {chosen}' if kind=='train' else f'the {domain} is {chosen}'
                if kind=='contrast':text=f'the {domain} is {opposite} but {chosen}'
                if kind=='negation':text=f'the {domain} is not {opposite}'
                rows.append({'id':f'{kind}:{domain}:{pair_index}:{label}','source':domain,'text':text,'label':label})
    return checked_rows(rows)


def evaluate(rows,model,policy):
    rows=checked_rows(rows);truth=[r['label'] for r in rows];predictions=[predict(r['text'],model,policy) for r in rows]
    return metrics(truth,predictions)


def representation_bound(rows,policy):
    """Best possible empirical accuracy for any deterministic map of these features."""
    groups={}
    for row in checked_rows(rows):
        key=tuple(sorted(features(row['text'],policy).items()));groups.setdefault(key,[0,0])[row['label']]+=1
    return {'groups':len(groups),'best_deterministic_accuracy':sum(max(v) for v in groups.values())/sum(sum(v) for v in groups.values())}


def demo():
    train=corpus(['meal','service','film'],'train');model=fit(train)
    tests={kind:corpus(['room','delivery'],kind) for kind in ['plain','contrast','negation']}
    for rows in tests.values():disjoint_sources(train,rows)
    results={policy:{kind:evaluate(rows,model,policy) for kind,rows in tests.items()} for policy in ['bag','last-clause']}
    pair=tests['contrast'][:2]
    return {'training_rows':len(train),'training_sources':model['training_sources'],'test_sources':['room','delivery'],
            'vocabulary_size':len(model['vocabulary']),'alpha':model['alpha'],'results':results,
            'contrast_bounds':{policy:representation_bound(tests['contrast'],policy) for policy in ['bag','last-clause']},
            'minimal_pair':[r['text'] for r in pair],'bag_pair_same_counts':features(pair[0]['text'])==features(pair[1]['text']),
            'scope':'Original synthetic English rubric: final contrast clause determines its label; negation labels are declared probes. Not a real-review benchmark, a full NLP pipeline or calibrated-probability claim.'}


if __name__=='__main__':print(json.dumps(demo(),indent=2))

"""Original train/validation/test text-classification pipeline with abstention."""
from collections import Counter
import json,math
import numpy as np


def checked(rows,labels=True):
    if not isinstance(rows,list) or len(rows)>1000:raise ValueError('at most1000 document records required')
    for row in rows:
        if not isinstance(row,dict) or not isinstance(row.get('group'),str) or not row['group']:raise ValueError('group id required')
        tokens=row.get('tokens')
        if not isinstance(tokens,list) or len(tokens)>200 or any(not isinstance(t,str) or not t for t in tokens):raise ValueError('at most200 nonempty string tokens per document')
        if labels and (not isinstance(row.get('label'),str) or not row['label']):raise ValueError('label required')
    return rows


def check_splits(*splits):
    seen=set()
    for split in splits:
        groups={r['group'] for r in checked(split)}
        if seen&groups:raise ValueError('group leakage across splits')
        seen|=groups


def fit(rows,alpha=1.,min_df=1):
    checked(rows)
    if not rows:raise ValueError('training set cannot be empty')
    if type(alpha) not in (int,float) or not math.isfinite(alpha) or not 0<alpha<=1e100:raise ValueError('bounded positive smoothing required')
    if type(min_df) is not int or not 1<=min_df<=len(rows):raise ValueError('invalid document frequency threshold')
    df=Counter(t for r in rows for t in set(r['tokens']));vocab=sorted(t for t,count in df.items() if count>=min_df)
    classes=sorted({r['label'] for r in rows});index={t:i for i,t in enumerate(vocab)};ci={c:i for i,c in enumerate(classes)}
    counts=np.zeros((len(classes),len(vocab)));doc_counts=np.zeros(len(classes))
    for row in rows:
        c=ci[row['label']];doc_counts[c]+=1
        for word in row['tokens']:
            if word in index:counts[c,index[word]]+=1
    log_prior=np.log(doc_counts)-math.log(len(rows))
    # Log differences retain very small positive smoothing without dividing to0.
    log_terms=np.log(counts+alpha)-np.log(counts.sum(axis=1,keepdims=True)+alpha*len(vocab)) if vocab else counts.copy()
    return {'classes':classes,'vocabulary':vocab,'log_prior':log_prior,'log_terms':log_terms,'alpha':alpha,'min_df':min_df}


def predict(model,rows,threshold=0.):
    checked(rows,labels=False)
    if type(threshold) not in (int,float) or not math.isfinite(threshold) or not 0<=threshold<=1:raise ValueError('threshold must be0..1')
    vocab={t:i for i,t in enumerate(model['vocabulary'])};results=[]
    for row in rows:
        counts=Counter(t for t in row['tokens'] if t in vocab);scores=model['log_prior'].copy()
        for term,n in counts.items():scores+=n*model['log_terms'][:,vocab[term]]
        shifted=scores-scores.max();logp=shifted-math.log(float(np.exp(shifted).sum()));p=np.exp(logp);best=int(np.argmax(p))
        results.append({'label':model['classes'][best] if p[best]>=threshold else None,'top_label':model['classes'][best],
                        'probabilities':p.tolist(),'log_probabilities':logp.tolist(),'known_tokens':sum(counts.values()),
                        'total_tokens':len(row['tokens']),'ignored_tokens':[t for t in row['tokens'] if t not in vocab]})
    return results


def metrics(gold,predicted,classes):
    if not classes or len(set(classes))!=len(classes) or len(gold)!=len(predicted) or any(y not in classes for y in gold) or any(y is not None and y not in classes for y in predicted):
        raise ValueError('aligned gold, predicted and declared classes required')
    result={}
    for c in classes:
        tp=sum(a==b==c for a,b in zip(gold,predicted));g=gold.count(c);p=predicted.count(c)
        result[c]={'tp':tp,'fp':p-tp,'fn':g-tp,'f1':2*tp/(g+p) if g+p else 0.}
    accepted=sum(y is not None for y in predicted);correct=sum(a==b for a,b in zip(gold,predicted))
    return {'classes':result,'macro_f1':sum(c['f1'] for c in result.values())/len(classes),
            'coverage':accepted/len(gold) if gold else 0.,'accuracy_all':correct/len(gold) if gold else 0.,
            'accuracy_accepted':correct/accepted if accepted else 0.}


def select_alpha(train,validation,grid=(.25,1.,4.)):
    check_splits(train,validation)
    if not validation or not grid:raise ValueError('nonempty validation and grid required')
    best=None;trials=[]
    for alpha in grid:
        model=fit(train,alpha);pred=[r['label'] for r in predict(model,validation)]
        score=metrics([r['label'] for r in validation],pred,model['classes'])['macro_f1'];trials.append({'alpha':alpha,'macro_f1':score})
        if best is None or score>best[0]:best=(score,model)
    return best[1],trials


def row(group,text,label):return {'group':group,'tokens':text.split(),'label':label}


def demo():
    train=[row('t1','invoice charge payment','billing'),row('t2','refund charge invoice','billing'),
           row('t3','login password error','technical'),row('t4','password reset login','technical'),
           row('t5','parcel shipment late','delivery'),row('t6','delivery parcel tracking','delivery')]
    validation=[row('v1','invoice refund','billing'),row('v2','login reset','technical'),row('v3','late parcel','delivery')]
    test=[row('q1','invoice payment','billing'),row('q2','login password','technical'),row('q3','parcel tracking','delivery'),
          row('q4','charge error','technical'),row('q5','unseen jargon','delivery'),row('q6','','billing')]
    check_splits(train,validation,test);model,trials=select_alpha(train,validation)
    automatic=predict(model,test);selective=predict(model,test,threshold=.7);gold=[r['label'] for r in test]
    majority=Counter(r['label'] for r in train);baseline=max(sorted(majority),key=majority.get)
    return {'train':train,'validation':validation,'test':test,'vocabulary':model['vocabulary'],'classes':model['classes'],
            'alpha':model['alpha'],'validation_trials':trials,'automatic':automatic,'selective':selective,
            'automatic_metrics':metrics(gold,[r['label'] for r in automatic],model['classes']),
            'selective_metrics':metrics(gold,[r['label'] for r in selective],model['classes']),
            'majority_metrics':metrics(gold,[baseline]*len(test),model['classes']),
            'scope':'Original single-label synthetic tickets; vocabulary/priors fitted on training only, smoothing selected on validation only. Threshold0.7 is illustrative, not a calibrated guarantee; fixed intended label on ambiguous charge error.'}

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))

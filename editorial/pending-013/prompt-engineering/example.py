"""Original prompt-evaluation harness and selection-bias experiment; no LM calls."""
import json,math
import numpy as np


def positive_int(n,maximum):
    if isinstance(n,bool) or not isinstance(n,int) or not 1<=n<=maximum:raise ValueError('integer outside declared bounds')


def build_prompt(text):
    if not isinstance(text,str) or len(text)>2000:raise ValueError('bounded text required')
    data=json.dumps({'text':text},ensure_ascii=False)
    return 'Classify the sentiment of the text field. Return only positive, negative, or abstain.\nInput JSON:\n'+data


def metrics(outputs,labels):
    if not outputs or len(outputs)!=len(labels):raise ValueError('nonempty aligned records required')
    if any(type(y) is not int or y not in [0,1] for y in labels):raise ValueError('labels must be0 or1')
    if any(x is not None and (type(x) is not int or x not in [0,1]) for x in outputs):raise ValueError('outputs must be0,1 orNone')
    valid=sum(x is not None for x in outputs);correct=sum(x is not None and x==y for x,y in zip(outputs,labels))
    return dict(coverage=valid/len(labels),accuracy_on_valid=correct/valid if valid else None,end_to_end_accuracy=correct/len(labels))


def expected_selected_accuracy(candidates,trials,p=.5):
    positive_int(candidates,1000);positive_int(trials,100)
    if isinstance(p,bool) or not math.isfinite(p) or not 0<=p<=1:raise ValueError('probability required')
    probabilities=[math.comb(trials,k)*p**k*(1-p)**(trials-k) for k in range(trials+1)]
    cdf=np.cumsum(probabilities)
    return float(sum(1-min(1,float(x))**candidates for x in cdf[:-1])/trials)


def select(validation,test,validation_ids,test_ids):
    v=np.asarray(validation);t=np.asarray(test)
    if v.ndim!=2 or t.ndim!=2 or not v.size or not t.size or v.shape[0]!=t.shape[0]:raise ValueError('nonempty candidate-by-case matrices required')
    if v.shape[1]!=len(validation_ids) or t.shape[1]!=len(test_ids):raise ValueError('IDs must match cases')
    if len(set(validation_ids))!=len(validation_ids) or len(set(test_ids))!=len(test_ids) or set(validation_ids)&set(test_ids):raise ValueError('separate unique split IDs required')
    if not np.isin(v,[0,1]).all() or not np.isin(t,[0,1]).all():raise ValueError('binary correctness required')
    chosen=int(np.argmax(v.mean(axis=1)))
    return dict(chosen=chosen,validation=float(v[chosen].mean()),test=float(t[chosen].mean()))


def demo():
    rng=np.random.default_rng(71);counts=[1,4,16,64];curves=[]
    for m in counts:
        validation=rng.binomial(8,.5,size=(4000,m));winner=validation.argmax(axis=1)
        independent_test=rng.binomial(64,.5,size=(4000,m))
        curves.append(dict(candidates=m,exact_validation=expected_selected_accuracy(m,8),simulated_validation=float(np.mean(validation[np.arange(4000),winner])/8),simulated_test=float(np.mean(independent_test[np.arange(4000),winner])/64)))
    chosen=select([[1,1,1,1],[1,1,0,1]],[[0,0,1,0],[1,1,1,0]],['v1','v2','v3','v4'],['t1','t2','t3','t4'])
    return dict(prompt=build_prompt('Good display.\nThe battery failed.'),metrics=metrics([0,1,None,0],[0,1,1,1]),curves=curves,chosen_fixture=chosen,all_candidates_true_accuracy=.5,simulation_repeats=4000)

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))

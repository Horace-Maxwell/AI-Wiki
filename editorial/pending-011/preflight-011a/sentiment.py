"""Original transparent aspect-polarity rules, with deliberate failure examples."""
import json,re
LEXICON={'good':2.,'great':3.,'excellent':3.,'bad':-2.,'terrible':-3.,'slow':-1.5,'boring':-2.}
NEGATIONS={'not','never','no'};BOOSTERS={'very':1.5,'slightly':.5};LABELS=('positive','negative','neutral','conflict')


def polarity(positive,negative):
    if positive and negative:return 'conflict'
    if positive:return 'positive'
    if negative:return 'negative'
    return 'neutral'


def analyze(text,aspects=('food','service','battery','screen'),negation_window=3):
    if not isinstance(text,str) or len(text)>10000:raise ValueError('text must have at most10000 characters')
    if type(negation_window) is not int or not 0<=negation_window<=5:raise ValueError('negation window must be0..5')
    if not aspects or any(not isinstance(a,str) or not re.fullmatch('[a-z]+',a) for a in aspects) or len(set(aspects))!=len(aspects):
        raise ValueError('unique lowercase single-word aspect terms required')
    tokens=[];clause=0
    for match in re.finditer(r"[A-Za-z]+(?:'[A-Za-z]+)?|[^\s]",text):
        word=match[0].casefold();tokens.append({'word':word,'span':list(match.span()),'clause':clause})
        if word in {'.',',','!','?',';','but'}:clause+=1
    mentions=[(i,t['word'],t['clause']) for i,t in enumerate(tokens) if t['word'] in aspects]
    totals={a:[0.,0.] for _,a,_ in mentions};evidence=[]
    for i,token in enumerate(tokens):
        word=token['word']
        if word not in LEXICON:continue
        previous=[t['word'] for t in tokens[max(0,i-negation_window):i] if t['clause']==token['clause']]
        negated=sum(w in NEGATIONS for w in previous)%2==1
        modifier=BOOSTERS.get(tokens[i-1]['word'],1.) if i and tokens[i-1]['clause']==token['clause'] else 1.
        value=LEXICON[word]*modifier*(-1 if negated else 1)
        candidates=[(abs(i-j),0 if j<i else 1,j,a) for j,a,c in mentions if c==token['clause'] and abs(i-j)<=6]
        owner=min(candidates)[3] if candidates else None
        if owner is not None:totals[owner][0 if value>0 else 1]+=abs(value)
        evidence.append({'word':word,'span':token['span'],'base':LEXICON[word],'modifier':modifier,'negated':negated,'value':value,'aspect':owner})
    result={a:{'positive':p,'negative':n,'net':p-n,'label':polarity(p,n)} for a,(p,n) in sorted(totals.items())}
    return {'tokens':tokens,'aspects':result,'evidence':evidence,'unassigned_opinions':sum(e['aspect'] is None for e in evidence)}


def metrics(gold,predicted):
    if len(gold)!=len(predicted) or any(v not in LABELS for v in list(gold)+list(predicted)):raise ValueError('aligned supported labels required')
    classes={}
    for label in LABELS:
        g=gold.count(label);p=predicted.count(label);tp=sum(a==b==label for a,b in zip(gold,predicted))
        classes[label]={'tp':tp,'fp':p-tp,'fn':g-tp,'f1':2*tp/(g+p) if g+p else 0.}
    return {'accuracy':sum(a==b for a,b in zip(gold,predicted))/len(gold) if gold else 0.,
            'macro_f1':sum(c['f1'] for c in classes.values())/len(LABELS),'classes':classes}


def demo():
    # Gold intent is explicitly chosen for these invented examples; no corpus claim.
    cases=[('food is good','food','positive'),('service is not good','service','negative'),
           ('battery lasts hours','battery','neutral'),('food good but food bad','food','conflict'),
           ('service is not only good','service','positive'),('service great another delay','service','negative')]
    results=[];raw=[];gold=[];pred=[]
    for text,target,label in cases:
        full=analyze(text);baseline=analyze(text,negation_window=0);gold.append(label);pred.append(full['aspects'][target]['label']);raw.append(baseline['aspects'][target]['label'])
        results.append({'text':text,'target':target,'gold_intent':label,'prediction':pred[-1],'without_negation':raw[-1],'analysis':full})
    return {'cases':results,'with_negation':metrics(gold,pred),'without_negation':metrics(gold,raw),
            'mixed_aspects':analyze('food good but service bad'),'intensifier':analyze('service is not very good'),
            'scope':'Given aspect-term inventory, local English lexicon/window rules. No target extraction benchmark, learned classifier, sarcasm detector or VADER reproduction.'}

if __name__=='__main__':print(json.dumps(demo(),indent=2))

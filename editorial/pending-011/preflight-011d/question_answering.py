"""Original tiny retrieve-then-read QA pipeline with auditable evidence.

The reader accepts only 'Where is NAME?' and 'NAME is in PLACE.' facts.
TF-IDF cosine scores are retrieval scores, not answer confidence probabilities.
No real Wikipedia corpus, neural reader or DrQA benchmark is reproduced.
"""
from collections import Counter
import json
import math
import re
import numpy as np

STOP={'where','is','in','the','a','an'}


def tokens(s):
    if not isinstance(s,str) or len(s)>20000:raise ValueError('Use a bounded English teaching string')
    return [x for x in re.findall('[a-z]+',s.lower()) if x not in STOP]


def index(documents):
    docs=[dict(d) for d in documents]
    if not 1<=len(docs)<=64:raise ValueError('Use1..64 documents')
    if any(set(d)!={'id','text'} or not isinstance(d['id'],str) or not d['id'] for d in docs):raise ValueError('Documents need a nonempty ID and text')
    if len({d['id'] for d in docs})!=len(docs):raise ValueError('Document IDs must be unique')
    counts=[Counter(tokens(d['text'])) for d in docs];vocabulary=sorted(set().union(*(set(c) for c in counts)))
    if len(vocabulary)>2048:raise ValueError('Teaching vocabulary cap is2048')
    df=np.array([sum(word in c for c in counts) for word in vocabulary])
    idf=np.log((len(docs)+1)/(df+1))+1
    vectors=np.array([[c[word] for word in vocabulary] for c in counts],dtype=float)*idf
    lengths=np.linalg.norm(vectors,axis=1,keepdims=True)
    vectors=np.divide(vectors,lengths,out=np.zeros_like(vectors),where=lengths>0)
    return dict(documents=docs,vocabulary=vocabulary,idf=idf,vectors=vectors)


def retrieve(store,question,k=2):
    if isinstance(k,bool) or not isinstance(k,int) or not 1<=k<=64:raise ValueError('Use retrieval depth1..64')
    counts=Counter(tokens(question));q=np.array([counts[w] for w in store['vocabulary']],float)*store['idf']
    norm=np.linalg.norm(q)
    if norm==0:return []
    scores=store['vectors']@(q/norm)
    order=sorted(range(len(scores)),key=lambda i:(-float(scores[i]),store['documents'][i]['id']))
    return [dict(document=store['documents'][i],score=float(scores[i])) for i in order[:k] if scores[i]>0]


def read_fact(document,entity):
    results=[];text=document['text']
    for segment in re.finditer(r'[^.!?]+[.!?]?',text):
        raw=segment.group();sentence=raw.strip()
        match=re.fullmatch(r'([A-Za-z]+(?: [A-Za-z]+)*) is in ([A-Za-z]+(?: [A-Za-z]+)*)\.',sentence)
        if match and match[1].lower()==entity.lower():
            start=segment.start()+len(raw)-len(raw.lstrip());end=start+len(sentence)
            results.append(dict(answer=match[2],document_id=document['id'],start=start,end=end,quote=text[start:end]))
    return results


def answer(store,question,k=2):
    tokens(question)
    parsed=re.fullmatch(r'Where is ([A-Za-z]+(?: [A-Za-z]+)*)\?',question)
    if not parsed:return dict(answer=None,status='unsupported_question',retrieved=[],evidence=[])
    hits=retrieve(store,question,k);evidence=[e for hit in hits for e in read_fact(hit['document'],parsed[1])]
    values={e['answer'].lower() for e in evidence}
    if not values:status='no_supported_answer';value=None
    elif len(values)>1:status='conflicting_evidence';value=None
    else:status='answered';value=evidence[0]['answer']
    return dict(answer=value,status=status,retrieved=[dict(id=h['document']['id'],score=h['score']) for h in hits],evidence=evidence)


def evaluate(store,examples,k):
    examples=list(examples)
    if not examples:raise ValueError('Need at least one evaluation example')
    rows=[];answerable=0;retrieved_support=0;answered=0;correct=0;answerable_correct=0
    for ex in examples:
        prediction=answer(store,ex['question'],k);pred=prediction['answer']
        gold=ex['answers'];has_answer=bool(gold);answerable+=has_answer
        ids={d['id'] for d in prediction['retrieved']};support=bool(ids&set(ex['support_ids']))
        retrieved_support+=has_answer and support
        ok=pred.lower() in {s.lower() for s in gold} if pred is not None else not has_answer
        answered+=pred is not None;correct+=ok;answerable_correct+=has_answer and ok
        rows.append(dict(question=ex['question'],prediction=prediction,correct=ok,support_retrieved=support))
    return dict(rows=rows,total=len(rows),answerable=answerable,answered=answered,correct=correct,
        accuracy=correct/len(rows),coverage=answered/len(rows),
        accuracy_when_answered=sum(r['correct'] and r['prediction']['answer'] is not None for r in rows)/answered if answered else None,
        support_recall= retrieved_support/answerable if answerable else None,
        answerable_accuracy=answerable_correct/answerable if answerable else None)


def demo():
    docs=[dict(id='river-no-answer',text=('River Hall '*20)+'has historical notes but no current location.'),
          dict(id='river-current',text='River Hall is in Cedar.'),
          dict(id='museum-current',text='Cedar Museum is in Aspen.'),
          dict(id='river-past',text='River Hall was in Birch.')]
    store=index(docs)
    examples=[dict(question='Where is River Hall?',answers=['Cedar'],support_ids=['river-current']),
              dict(question='Where is Cedar Museum?',answers=['Aspen'],support_ids=['museum-current']),
              dict(question='Where is Stone Lab?',answers=[],support_ids=[])]
    return dict(documents=docs,vocabulary=store['vocabulary'],idf=store['idf'].tolist(),
        depth1=evaluate(store,examples,1),depth2=evaluate(store,examples,2),
        conditions='Invented documents and explicit fact grammar; support recall concerns supplied annotations; no calibrated answer probability')


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))

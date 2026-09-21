import json,math,re
from collections import Counter,defaultdict

DOCUMENTS=(
 'repair bicycle brake cable',
 'bicycle brake adjustment guide',
 'bicycle paint blue frame',
 'car brake cable repair',
 'cycle stopping wire replacement',
 'repair bicycle brake cable cable cable',
 '',
 'brake cable bicycle repair',
 'cell cycle stopping research',
)

def tokens(text):
    if not isinstance(text,str) or len(text)>2000:raise ValueError('text of at most2000 characters required')
    return re.findall(r'[a-z]+',text.lower())

def corpus(documents):
    if not isinstance(documents,(list,tuple)) or not 1<=len(documents)<=100:raise ValueError('one to100 documents required')
    return [tokens(d) for d in documents]


ALIASES={'cycle':'bicycle','stopping':'brake','wire':'cable','replacement':'repair'}

def rank(query,documents=DOCUMENTS,expand=False):
    docs=corpus(documents);q=tokens(query)
    def normalize(ts):return {ALIASES.get(t,t) if expand else t for t in ts}
    q=normalize(q);scored=[(i,len(q&normalize(ts))) for i,ts in enumerate(docs)]
    return [dict(doc=i,score=s) for i,s in sorted(scored,key=lambda x:(-x[1],x[0])) if s>0]

def evaluate(ranking,relevant,universe,k):
    if type(k) is not int or not 1<=k<=100:raise ValueError('cutoff1..100 required')
    if len(ranking)!=len(set(ranking)) or not set(ranking)<=set(universe) or not set(relevant)<=set(universe):raise ValueError('unique ranked IDs and relevance within the declared universe required')
    top=ranking[:k];hits=sum(i in relevant for i in top)
    return dict(precision_at_k=hits/k,recall_at_k=hits/len(relevant) if relevant else None,returned=len(top),relevant_total=len(relevant),hits=hits,reciprocal_rank=next((1/(i+1) for i,d in enumerate(ranking) if d in relevant),0.))

def demo():
    universe=list(range(len(DOCUMENTS)));relevant={0,4,5,7};query='bicycle brake cable';results={}
    ranks={'file_order':universe,'lexical':[v['doc'] for v in rank(query)],'normalized':[v['doc'] for v in rank(query,expand=True)]}
    for name,order in ranks.items():results[name]=dict(ranking=order,cutoffs={str(k):evaluate(order,relevant,universe,k) for k in [1,2,3,4,6]})
    ambiguous={}
    for name,expand in [('literal',False),('normalized',True)]:
        order=[v['doc'] for v in rank('cycle',expand=expand)];ambiguous[name]=dict(ranking=order,metrics=evaluate(order,{8},universe,2))
    candidates=set(ranks['lexical'][:3]);ceiling=len(candidates&relevant)/len(relevant)
    return dict(documents=list(DOCUMENTS),need='Find bicycle brake cable repair/replacement records.',query=query,relevant=sorted(relevant),results=results,ambiguous_cycle_need='Find the cell-cycle record, not bicycle records.',ambiguous_cycle=ambiguous,lexical_top3_recall_ceiling=ceiling,unknown_query=rank('quasar'),empty_query=rank(''),scope='Authored fragments and relevance labels; no human study or learned semantic retriever.')

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))

import numpy as np

DOC_IDS=['d0','d1','d2','d3','d4','d5']
DOCS=np.array([[1.,0],[.9,.1],[0,1],[.1,.9],[2,2],[-1,0]])
QUERIES=np.array([[1.,0],[.9,.1],[0,1],[-1,0]])
JUDGMENTS=[{'d0':2,'d1':1},{'d1':2,'d0':1},{'d2':2,'d3':1},{'d4':1}]
DOMAINS=['A','A','A','B']


def ranking(query,documents,ids,cosine=True):
    q=np.asarray(query,dtype=float);d=np.asarray(documents,dtype=float)
    if len(ids)!=len(d) or len(set(ids))!=len(ids) or not np.isfinite(d).all() or not np.isfinite(q).all():raise ValueError('Use finite vectors and unique matching document IDs.')
    if cosine:
        norms=np.linalg.norm(d,axis=1);qn=np.linalg.norm(q)
        if qn==0 or np.any(norms==0):raise ValueError('Cosine similarity needs nonzero vectors.')
        scores=d@q/(norms*qn)
    else:scores=d@q
    return [key for key,score in sorted(zip(ids,scores),key=lambda item:(-item[1],item[0]))]


def metrics(order,relevance,k=2):
    if len(order)!=len(set(order)) or k<1 or any(not np.isfinite(v) or v<0 for v in relevance.values()):raise ValueError('Use unique ranked IDs and positive k.')
    positives={key for key,value in relevance.items() if value>0}
    if not positives:return None
    top=order[:k];hits=[i+1 for i,key in enumerate(top) if key in positives];gains=np.array([2.**relevance.get(key,0)-1 for key in top]);discount=np.log2(np.arange(2,len(top)+2));dcg=float(np.sum(gains/discount));ideal=sorted([2.**v-1 for v in relevance.values() if v>0],reverse=True)[:k];idcg=float(np.sum(np.array(ideal)/np.log2(np.arange(2,len(ideal)+2))))
    return np.array([len(hits)/len(positives),0. if not hits else 1/hits[0],dcg/idcg])


def evaluate(cosine=True):
    rows=np.array([metrics(ranking(q,DOCS,DOC_IDS,cosine),r) for q,r in zip(QUERIES,JUDGMENTS)]);domain_means=[rows[np.array(DOMAINS)==domain].mean(axis=0) for domain in sorted(set(DOMAINS))];return rows,rows.mean(axis=0),np.mean(domain_means,axis=0)


if __name__=='__main__':
    for cosine in (False,True):
        rows,micro,macro=evaluate(cosine);print('cosine' if cosine else 'dot product','per-query Recall/MRR/nDCG@2',rows.round(9).tolist());print('query mean',micro.round(9).tolist(),'equal-domain mean',macro.round(9).tolist())
    print('no positive judgments',metrics(DOC_IDS,{},2),'policy: exclude and report separately, not a measured zero')

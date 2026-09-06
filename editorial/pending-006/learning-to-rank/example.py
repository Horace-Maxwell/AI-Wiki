from math import exp, isfinite, log1p, log2


def real(v,bound):
    return type(v) in (int,float) and isfinite(v) and abs(v)<=bound


def pairwise_objective(queries, weight, penalty=.1):
    queries=[list(q) for q in queries]
    if not 1<=len(queries)<=8 or not real(weight,1000) or not real(penalty,10) or penalty<0:
        raise ValueError('bounded queries, weight and nonnegative penalty required')
    losses=[];gradients=[]
    for query in queries:
        if not 2<=len(query)<=16 or any(len(row)!=2 or not real(row[0],10) or type(row[1]) is not int or not 0<=row[1]<=4 for row in query):
            raise ValueError('each query needs two to16 feature/grade pairs')
        loss=gradient=0.;count=0
        for xi,ri in query:
            for xj,rj in query:
                if ri<=rj:continue
                difference=xi-xj;margin=weight*difference
                loss+=max(-margin,0)+log1p(exp(-abs(margin)))
                wrong=exp(-margin)/(1+exp(-margin)) if margin>=0 else 1/(1+exp(margin))
                gradient-=wrong*difference;count+=1
        if not count:raise ValueError('each training query must contain an unequal-grade pair')
        losses.append(loss/count);gradients.append(gradient/count)
    return sum(losses)/len(queries)+penalty*weight*weight/2,sum(gradients)/len(queries)+penalty*weight


def fit_ranker(queries, steps=300, rate=.1):
    queries=[list(q) for q in queries]
    if type(steps) is not int or not 1<=steps<=2000 or not real(rate,.1) or rate<=0:
        raise ValueError('one to2000 steps and learning rate in(0,.1] required')
    weight=1.;history=[pairwise_objective(queries,weight)[0]]
    for _ in range(steps):
        _,gradient=pairwise_objective(queries,weight)
        weight-=rate*gradient;history.append(pairwise_objective(queries,weight)[0])
    return weight,history


def ndcg(scores, grades, k):
    scores,grades=list(scores),list(grades);n=len(scores)
    if not 1<=n<=16 or len(grades)!=n or any(not real(v,1e6) for v in scores) or any(type(r) is not int or not 0<=r<=4 for r in grades):
        raise ValueError('matching bounded scores and integer grades required')
    if type(k) is not int or not 1<=k<=n:raise ValueError('valid integer cutoff required')
    order=sorted(range(n),key=lambda i:(-scores[i],i))
    dcg=sum((2**grades[i]-1)/log2(pos+2) for pos,i in enumerate(order[:k]))
    ideal=sum((2**r-1)/log2(pos+2) for pos,r in enumerate(sorted(grades,reverse=True)[:k]))
    return dcg/ideal if ideal else None


if __name__=='__main__':
    queries=[[(0,2),(1,1),(2,0)],[(1,1),(3,0)]]
    weight,history=fit_ranker(queries)
    print('initial and final objective:',f'{history[0]:.12f}',f'{history[-1]:.12f}')
    print('fitted scalar weight:',f'{weight:.12f}')
    for i,query in enumerate(queries):
        x=[v for v,_ in query];grades=[r for _,r in query]
        print('query',i,'NDCG before/after:',f'{ndcg(x,grades,len(x)):.12f}',f'{ndcg([weight*v for v in x],grades,len(x)):.12f}')
    print('zero-weight single-query loss/gradient:',*[f'{v:.12f}' for v in pairwise_objective([queries[0]],0)])

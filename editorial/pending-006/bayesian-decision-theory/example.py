from fractions import Fraction as F


def probabilities(values):
    values=list(values)
    if not 1<=len(values)<=8 or any(type(x) not in (int,F) or not 0<=x<=1 for x in values) or sum(values,F(0))!=1:
        raise ValueError('one to eight rational probabilities summing to one required')
    return list(map(F,values))


def posterior(prior, likelihood):
    prior=probabilities(prior);likelihood=list(likelihood)
    if len(likelihood)!=len(prior) or any(type(x) not in (int,F) or not 0<=x<=1 for x in likelihood):
        raise ValueError('matching rational event likelihoods between zero and one required')
    weights=[p*F(v) for p,v in zip(prior,likelihood)];evidence=sum(weights,F(0))
    if not evidence:raise ValueError('conditioning event has zero probability')
    return [v/evidence for v in weights],evidence


def decision(probability, losses):
    p=probabilities(probability);losses=[list(row) for row in losses]
    if not 1<=len(losses)<=8 or any(len(row)!=len(p) for row in losses):
        raise ValueError('one to eight action rows with one loss per state required')
    if any(type(v) not in (int,F) or not 0<=v<=1000000 for row in losses for v in row):
        raise ValueError('bounded nonnegative rational losses required')
    risks=[sum((p[j]*F(v) for j,v in enumerate(row)),F(0)) for row in losses]
    best=min(risks)
    return risks,[i for i,v in enumerate(risks) if v==best]


def perfect_information_value(probability, direct_losses, cost=0):
    p=probabilities(probability);losses=[list(row) for row in direct_losses]
    risks,_=decision(p,losses)
    if type(cost) not in (int,F) or not 0<=cost<=1000000:
        raise ValueError('bounded nonnegative rational information cost required')
    after=sum((p[j]*min(F(row[j]) for row in losses) for j in range(len(p))),F(0))
    gross=min(risks)-after
    return gross,gross-F(cost)


if __name__=='__main__':
    p,evidence=posterior([F(9,10),F(1,10)],[F(2,5),F(9,10)])
    direct=[[0,10],[1,0]];losses=direct+[[F(1,2),F(1,2)]]
    risks,best=decision(p,losses);names=['ship','block','perfect inspection']
    print('event probability:',evidence,'posterior:',*[str(v) for v in p])
    print('action risks:',*[str(v) for v in risks])
    print('minimum-risk actions:',*[names[i] for i in best])
    print('perfect information gross value and net benefit:',*[str(v) for v in perfect_information_value(p,direct,F(1,2))])
    for defective in [F(1,20),F(1,2)]:
        _,ties=decision([1-defective,defective],losses)
        print('defect probability:',defective,'tied best actions:',*[names[i] for i in ties])

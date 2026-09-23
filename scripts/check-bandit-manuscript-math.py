"""Exact small-number checks for 014i prose; not statistical convergence proofs."""
from fractions import Fraction as F
from math import comb,log,sqrt,isclose
import argparse,json
from pathlib import Path

def integral(a,b,power=0):
    # Integrate x^(a-1+power)*(1-x)^(b-1) by polynomial expansion.
    return sum(((-1)**j*F(comb(b-1,j),a+power+j) for j in range(b)),F(0))

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();assert not args.output.exists()
    rows={}
    for a,b in [(1,1),(2,1),(10,10),(3,2)]:
        mass=integral(a,b);mean=integral(a,b,1)/mass;var=integral(a,b,2)/mass-mean**2
        assert mean==F(a,a+b) and var==F(a*b,(a+b)**2*(a+b+1))
        rows[f'beta_{a}_{b}']=dict(mean=str(mean),variance=str(var))
    assert rows['beta_10_10']['variance']=='1/84'
    gaps=[F(9,20),F(1,4),F(0)];counts=[2,1,3];pseudo=sum(g*n for g,n in zip(gaps,counts))
    selected=F(1,4)*2+F(9,20)+F(7,10)*3;noise=4-selected;shortfall=6*F(7,10)-4
    assert (pseudo,noise,shortfall)==(F(23,20),F(19,20),F(1,5));assert pseudo-noise==shortfall
    rows['reward_accounting']=dict(pseudo=str(pseudo),noise=str(noise),shortfall=str(shortfall),epsilon_floor=str(F(1,10)/3*sum(gaps)))
    for n in range(4,101):
        assert F(1,n*n)<=F(1,n-1)-F(1,n)
    assert sum((F(1,t-1)-F(1,t) for t in range(4,101)),F(0))==F(1,3)-F(1,100)
    rows['fast_schedule']='Pointwise telescoping domination verified for t4..100; general inequality follows from t(t-1)<t² for t>1. Infinite bound1/3 by the telescoping limit.'
    q=[.55,.4];counts=[90,10];radii=[sqrt(2*log(100)/n) for n in counts];scores=[a+b for a,b in zip(q,radii)]
    assert scores[1]>scores[0]
    for low,high in [(-2,3),(0,100)]:
        scaled=[low+(high-low)*a+(high-low)*r for a,r in zip(q,radii)]
        assert all(isclose(v,low+(high-low)*score,abs_tol=1e-12) for v,score in zip(scaled,scores))
    rows['ucb_index']=dict(radii=radii,scores=scores)
    # Invert the hand-derived symmetric2x2 matrix via its adjugate.
    determinant=F(2*5-2*2);theta=[(F(5)-4)/determinant,(F(-2)+4)/determinant]
    assert theta==[F(1,6),F(1,3)] and theta[0]+2*theta[1]==F(5,6)
    table=[[F(4,5),F(3,10)],[F(1,5),F(9,10)]]
    constant=max(sum(row[a] for row in table)/2 for a in range(2));oracle=sum(max(row) for row in table)/2
    assert constant==F(3,5) and oracle==F(17,20)
    rows['contextual']=dict(coefficients=list(map(str,theta)),prediction='5/6',best_constant=str(constant),oracle=str(oracle))
    with args.output.open('x') as f:json.dump(dict(status='passed',scope='Original finite arithmetic checks, not a proof of concentration, regret, Bayesian optimality or replay validity.',calculations=rows),f,indent=2);f.write('\n')
    print('Exact manuscript arithmetic and affine UCB scaling passed.')
if __name__=='__main__':main()

"""Independent exact worked-example and answer arithmetic; no convergence proof."""
from pathlib import Path
from fractions import Fraction as F
import argparse
import hashlib
import itertools
import json
import math

R=Path(__file__).resolve().parents[1]
TOPICS=('double-dqn','dueling-dqn','prioritized-replay','distributional-rl')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--production',action='store_true')
    args=parser.parse_args();assert not args.output.exists()
    rows={}
    assert F(2)+F(9,10)*1==F(29,10)
    assert F(2)+F(9,10)*3==F(47,10)
    outcomes=[]
    for e0,e1 in itertools.product([-1,1],repeat=2):
        values=[F(e0),F(1,2)+e1]
        outcomes.append(0 if values[0]>=values[1] else 1)
    assert outcomes.count(1)==3
    evaluation=F(outcomes.count(1),4)*F(1,2)
    assert evaluation==F(3,8)
    seed_mean=(4*F(9,10)**3+4*F(1,5))/8
    assert seed_mean==F(929,2000)
    rows['double']=dict(nonterminal='29/10',switched_action='47/10',terminal='2',independent_unequal=str(evaluation),both_seed_means=str(seed_mean))
    raw=[F(1),F(2),F(3)];mean=sum(raw)/3
    assert [2+x-mean for x in raw]==raw
    assert [2+(x+7)-(mean+7) for x in raw]==raw
    derivatives=[3*(F(i==1)-F(1,3)) for i in range(3)]
    assert derivatives==[-1,2,-1] and sum(derivatives)==0
    q=[F(0),F(0),F(4)];value=sum(q)/3;adv=[x-value for x in q]
    assert value==F(4,3) and adv==[F(-4,3),F(-4,3),F(8,3)]
    rows['dueling']=dict(gradient=list(map(str,derivatives)),value=str(value),centered=list(map(str,adv)))
    priorities=[F(1),F(2),F(4)];prob=[p/sum(priorities) for p in priorities]
    weights=[1/(3*p) for p in prob];norm=[w/max(weights) for w in weights];gradient=[-2,1,4]
    means=[F(sum(gradient),3),sum(p*g for p,g in zip(prob,gradient)),sum(p*w*g for p,w,g in zip(prob,weights,gradient)),sum(p*w*g for p,w,g in zip(prob,norm,gradient))]
    assert means==[1,F(16,7),1,F(3,7)]
    assert abs(F(69,10))+F(1,10)==7
    rows['replay']=dict(probabilities=list(map(str,prob)),weights=list(map(str,weights)),expected_gradients=list(map(str,means)),duplicate_raw='7')
    atoms=list(map(F,[-2,-1,0,1,2]));p=[F(0)]+[F(1,4)]*4
    mean=sum(z*w for z,w in zip(atoms,p));variance=sum((z-mean)**2*w for z,w in zip(atoms,p))
    assert mean==F(1,2) and variance==F(5,4)
    transformed=[F(-1,2),F(3,2)]
    original_variance=sum((z-mean)**2 for z in transformed)/2
    assert original_variance==1 and variance-original_variance==F(1,4)
    assert min(F(2),F(3)+F(1,2)*(-2))==min(F(2),F(3)+F(1,2)*2)==2
    entropy=-sum(float(w)*math.log(float(w)) for w in p if w)
    assert math.isclose(entropy,math.log(4),rel_tol=0,abs_tol=1e-15)
    rows['categorical']=dict(projected_mean=str(mean),projected_variance=str(variance),added_variance='1/4',clipped_mean='2',entropy=entropy)
    files={Path(__file__)}
    for topic in TOPICS:
        for lang in ['en','zh']:
            path=R/(f'src/content/articles/{lang}/{topic}.mdx' if args.production else f'editorial/pending-015/drafts-015a/{topic}/{lang}.mdx')
            assert path.is_file();files.add(path)
    with args.output.open('x') as f:
        json.dump(dict(status='passed',calculations=rows,scope='Exact arithmetic for current worked examples and exercise answers. File binding does not independently certify prose or general algorithm convergence.',
                       files={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}),f,indent=2);f.write('\n')
    print('Exact target,selection,centering,IS expectation,projection and answer arithmetic passed.')


if __name__=='__main__':main()

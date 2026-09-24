"""Independent worked-example arithmetic for 015b; binds the actual manuscripts."""
from pathlib import Path
from fractions import Fraction as F
import argparse,hashlib,itertools,json,math
R=Path(__file__).resolve().parents[1]
TOPICS=('policy-gradients','reinforce','actor-critic','advantage-estimation','trpo','ppo')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--production',action='store_true');a=p.parse_args();assert not a.output.exists()
    records={};gamma=F(9,10)
    gradient=[F(0)]*3;value=F(0)
    for first,second in itertools.product((0,1),repeat=2):
        r0=-F(first,10);r1=F(second) if first else F(2,5)*(1-second)
        value+=F(1,4)*(r0+gamma*r1)
        gradient[0]+=F(1,4)*(F(first)-F(1,2))*(r0+gamma*r1)
        gradient[1+first]+=F(1,4)*gamma*(F(second)-F(1,2))*r1
    assert value==F(53,200) and gradient==[F(17,400),F(-9,200),F(9,80)]
    records['policy-gradients']=dict(value=str(value),gradient=list(map(str,gradient)),gamma_zero_gradient=['-1/40','0','0'])
    prob=F(4,5);rows=[]
    for baseline in (F(0),prob,F(1,5),F(7,10)):
        terms=[(1-prob,-prob*(-baseline)),(prob,(1-prob)*(1-baseline))]
        mean=sum(w*g for w,g in terms);variance=sum(w*(g-mean)**2 for w,g in terms)
        assert mean==F(4,25);rows.append(dict(baseline=str(baseline),mean=str(mean),variance=str(variance)))
    assert [r['variance'] for r in rows]==['4/625','36/625','0','1/25']
    records['reinforce']=rows
    assert 2-F(2,5)==F(8,5) and 2+gamma*10-F(2,5)==F(53,5)
    assert gamma*F(1,2)*F(1,2)==F(9,40)
    records['actor-critic']=dict(terminal='8/5',time_limit='53/5',right_value_error_bias='9/40',inexact_terminal_baseline_mean='4/25')
    delta=[F(29,25),F(107,50),F(78,25)]
    advantages=[sum((gamma*F(4,5))**k*d for k,d in enumerate(delta[t:])) for t in range(3)]
    assert advantages==[F(67472,15625),F(5483,1250),F(78,25)]
    endpoint=1+gamma*2+gamma**2*3+gamma**3*F(4,5)-F(1,5)
    assert endpoint==F(14033,2500)
    records['advantage-estimation']=dict(deltas=list(map(str,delta)),advantages=list(map(str,advantages)),lambda_one=str(endpoint),reset_boundary='14/5')
    x=[F(1,11),F(7,11)];assert [4*x[0]+x[1],x[0]+3*x[1]]==[1,2]
    rare=.5*math.log(.5/.99)+.5*math.log(.5/.01);assert .001*rare<.01<rare
    records['trpo']=dict(cg_solution=list(map(str,x)),rare_kl=rare,mean_kl=.001*rare)
    ratios=[F(7,10),F(1),F(13,10)];clipped={}
    for advantage in (F(-2),F(0),F(2)):
        clipped[str(advantage)]=[str(min(r*advantage,max(F(4,5),min(F(6,5),r))*advantage)) for r in ratios]
    assert clipped['-2']==['-8/5','-2','-13/5'] and clipped['2']==['7/5','2','12/5']
    ratio=2/(1+math.exp(-5));kl=math.log(math.cosh(2.5));assert ratio>1.2 and kl>.02
    records['ppo']=dict(contributions=clipped,large_step_logit=5,ratio=ratio,kl=kl)
    files={Path(__file__)}
    markers={'policy-gradients':['0.0425','0.1125'],'reinforce':['36/625','0.16'],'actor-critic':['0.225','10.6'],
             'advantage-estimation':['4.318208','5.6132'],'trpo':['1/11','7/11'],'ppo':['1.986614','-2.6']}
    for topic in TOPICS:
        for lang in ('en','zh'):
            path=R/(f'src/content/articles/{lang}/{topic}.mdx' if a.production else f'editorial/pending-015/drafts-015b/{topic}/{lang}.mdx')
            text=path.read_text().replace('−','-')
            assert all(s in text for s in markers[topic]);files.add(path)
    data=dict(status='passed',calculations=records,
        scope='Exact fractions, independently expanded finite sums, known linear solution and scalar KL checks for worked examples and answers. Overlaps algorithm tests; not additional independent benchmark tests or a general proof audit.',
        files={str(f.relative_to(R)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(files)})
    with a.output.open('x') as out:json.dump(data,out,indent=2);out.write('\n')
    print('Independent arithmetic for six topics and their worked answers passed.')


if __name__=='__main__':main()

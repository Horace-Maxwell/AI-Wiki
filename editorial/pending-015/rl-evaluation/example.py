"""Original synthetic benchmark audit. No real RL algorithm is trained here."""
import json
import math
import random
import statistics

RANDOM_SCORES = [-5., 0., 10., 20., 100., 1000.]
REFERENCE_SCORES = [5., 20., 30., 60., 200., 1100.]
MEANS = {'A': [.9, 1., 1.1, .8, .95, 1.05], 'B': [.6, .8, .85, .65, .9, 5.]}


def validate(rows):
    if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError('A nonempty rectangular run-by-task matrix is required')
    if any(not math.isfinite(x) for row in rows for x in row):
        raise ValueError('Scores must be finite; do not silently drop failed runs')


def normalize(raw, low=RANDOM_SCORES, high=REFERENCE_SCORES):
    validate(raw)
    if len(low) != len(high) or len(low) != len(raw[0]) or any(not math.isfinite(a+b) or b<=a for a,b in zip(low,high)):
        raise ValueError('Each higher-is-better reference must exceed its baseline')
    return [[(x-a)/(b-a) for x,a,b in zip(row,low,high)] for row in raw]


def flatten(rows):
    validate(rows)
    return [x for row in rows for x in row]


def mean(rows):return statistics.mean(flatten(rows))


def iqm(rows):
    scores=sorted(flatten(rows));trim=len(scores)//4
    return statistics.mean(scores[trim:len(scores)-trim])


def metrics(rows):
    scores=flatten(rows);tasks=len(rows[0]);runs=len(rows)
    return dict(mean=statistics.mean(scores),iqm=iqm(rows),
                median_task_means=statistics.median([sum(row[t] for row in rows)/runs for t in range(tasks)]),
                gap=sum(max(1-x,0) for x in scores)/len(scores))


def improvement(a,b):
    validate(a);validate(b)
    if len(a[0])!=len(b[0]):raise ValueError('Task identities must align')
    return sum((x[t]>y[t])+.5*(x[t]==y[t]) for t in range(len(a[0])) for x in a for y in b)/(len(a)*len(b)*len(a[0]))


def profile(rows,thresholds):
    scores=flatten(rows)
    return [sum(x>t for x in scores)/len(scores) for t in thresholds]


def resample(rows,rng):
    validate(rows);n,m=len(rows),len(rows[0])
    # Fixed tasks, independently trained runs within each task; not whole-row pairing.
    return [[rows[rng.randrange(n)][t] for t in range(m)] for _ in range(n)]


def quantile(values,q):
    if not values or not 0<=q<=1:raise ValueError('Nonempty values and quantile in [0,1] required')
    values=sorted(values);index=(len(values)-1)*q;i=int(index);fraction=index-i
    return values[i]*(1-fraction)+values[min(i+1,len(values)-1)]*fraction


def interval(values):return [quantile(values,.025),quantile(values,.975)]


def synthetic(seed):
    """Four synthetic training outcomes per task, ten evaluation episodes each."""
    raw,episodes={},{}
    for index,(name,centers) in enumerate(MEANS.items()):
        rng=random.Random(seed*1000+100+index);raw[name]=[];episodes[name]=[]
        for _ in range(4):
            row,episode_row=[],[]
            for task,center in enumerate(centers):
                latent=rng.gauss(center,.15 if name=='A' else .25)
                values=[rng.gauss(latent,.1) for _ in range(10)]
                episode_row.append(values)
                score=statistics.mean(values)
                row.append(RANDOM_SCORES[task]+score*(REFERENCE_SCORES[task]-RANDOM_SCORES[task]))
            raw[name].append(row);episodes[name].append(episode_row)
    return raw,episodes


def experiment(seed=0,repetitions=1000):
    if not isinstance(repetitions,int) or repetitions<2:raise ValueError('At least two bootstrap replications required')
    raw,episodes=synthetic(seed);a,b=[normalize(raw[name]) for name in ('A','B')]
    # Incorrect independence model: 40 episodes/task instead of four training units.
    naive=[[episodes['A'][i//10][t][i%10] for t in range(6)] for i in range(40)]
    rng=random.Random(seed+9000);naive_rng=random.Random(seed+12000)
    draws={'iqm_difference':[],'a_mean':[],'naive_a_mean':[]}
    for _ in range(repetitions):
        aa=resample(a,rng);bb=resample(b,rng)
        draws['iqm_difference'].append(iqm(aa)-iqm(bb));draws['a_mean'].append(mean(aa))
        draws['naive_a_mean'].append(mean(resample(naive,naive_rng)))
    intervals={key:interval(values) for key,values in draws.items()}
    thresholds=[0.,.5,1.,2.,4.]
    return dict(seed=seed,synthetic=True,training_runs_per_task=4,tasks=6,episodes_per_run=10,
                episode_returns=episodes,raw_scores=raw,normalized={'A':a,'B':b},
                metrics={'A':metrics(a),'B':metrics(b)},improvement_a_over_b=improvement(a,b),
                thresholds=thresholds,profiles={'A':profile(a,thresholds),'B':profile(b,thresholds)},
                iqm_difference=iqm(a)-iqm(b),intervals=intervals,
                theoretical_a_mean=statistics.mean(MEANS['A']),
                bootstrap_repetitions=repetitions,bootstrap_draws=draws,
                mean_point_matches_naive=abs(mean(a)-mean(naive))<1e-12,
                optimality_gap_threshold=1.)


if __name__=='__main__':
    result=experiment()
    print(json.dumps({k:v for k,v in result.items() if k not in ('episode_returns','bootstrap_draws','raw_scores')},indent=2))

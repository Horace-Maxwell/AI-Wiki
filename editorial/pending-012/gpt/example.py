"""One-parameter fine-tuning versus fixed two-rule Bayesian conditioning."""
import json
import numpy as np


def loss_grad(weight, inverted=False):
    x=np.array([-1.,1.]);target=np.array([.1,.9])
    if inverted:target=1-target
    z=weight*x;p=np.exp(-np.logaddexp(0,-z))
    return float(np.mean(np.logaddexp(0,z)-target*z)),float(np.mean((p-target)*x))


def train(weight, inverted=False, steps=300):
    if steps<0 or not np.isfinite(weight):raise ValueError('Invalid training input')
    trace=[]
    for step in range(steps+1):
        loss,grad=loss_grad(weight,inverted)
        if step%50==0:trace.append([step,loss,float(weight)])
        if step<steps:weight-=.5*grad
    return float(weight),trace


def condition(examples, query, noise=.1):
    if query not in (0,1) or not 0<noise<.5:raise ValueError('Binary query and noise in (0,.5) required')
    logp=np.log(np.array([.5,.5]))
    for x,y in examples:
        if x not in (0,1) or y not in (0,1):raise ValueError('Binary demonstrations required')
        for rule in range(2):
            logp[rule]+=np.log(1-noise if y==(x^rule) else noise)
    posterior=np.exp(logp-logp.max());posterior/=posterior.sum()
    likelihood=np.array([1-noise if (query^rule)==1 else noise for rule in range(2)])
    return float(posterior@likelihood),posterior


def demo():
    pretrained, pretrace=train(0.)
    tuned, trace=train(pretrained,True)
    examples=[(0,1),(1,0)]
    predictions=[condition(examples[:n],0)[0] for n in range(3)]
    return dict(pretrained_weight=pretrained, fine_tuned_weight=tuned,
                target_loss_before=loss_grad(pretrained,True)[0], target_loss_after=loss_grad(tuned,True)[0],
                pretraining_trace=pretrace, fine_tuning_trace=trace,
                conditioning_predictions=predictions, posterior_inverted=float(condition(examples,0)[1][1]),
                scope='Separate toy mechanisms: logistic parameter update versus fixed Bayesian rules; not GPT in-context implementation')


if __name__=='__main__':
    print(json.dumps(demo(),indent=2))

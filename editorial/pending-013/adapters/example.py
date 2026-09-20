"""Train one residual tanh bottleneck; frozen identity backbone, synthetic target."""
import json
import numpy as np

def initialize(seed=31,zero_up=True):
    rng=np.random.default_rng(seed)
    return dict(d=rng.normal(0,.1,(1,2)),u=np.zeros((2,1)) if zero_up else rng.normal(0,.1,(2,1)),bd=np.zeros(1),bu=np.zeros(2))
def forward(p,x):
    z=x@p['d'].T+p['bd'];h=np.tanh(z)
    return x+h@p['u'].T+p['bu'],h

def objective(p,x,y):
    pred,h=forward(p,x);err=pred-y;g=err/len(x);hidden=(g@p['u'])*(1-h*h)
    return float(np.sum(err**2)/(2*len(x))),dict(d=hidden.T@x,u=g.T@h,bd=hidden.sum(axis=0),bu=g.sum(axis=0))
def teacher():return dict(d=np.array([[1.,-.5]]),u=np.array([[.8],[-.6]]),bd=np.array([.2]),bu=np.array([.1,-.2]))
def jacobian(p,x):
    h=np.tanh(p['d']@x+p['bd']);return np.eye(len(x))+p['u']@np.diag(1-h*h)@p['d']
def train(steps=2500):
    if type(steps) is not int or not 0<=steps<=10000:raise ValueError('Bounded integer steps required')
    x=np.array([(a,b) for a in [-1.,0.,1.] for b in [-1.,0.,1.]])
    y,_=forward(teacher(),x);p=initialize();history=[]
    for i in range(steps+1):
        loss,g=objective(p,x,y)
        if i%250==0 or i==steps:history.append(dict(step=i,loss=loss))
        if i<steps:
            for k in p:p[k]-=.15*g[k]
    return p,x,y,history

def demo():
    p,x,y,history=train();grid=np.array([(a,b) for a in np.linspace(-1,1,7) for b in np.linspace(-1,1,7)]);truth,_=forward(teacher(),grid);prediction,_=forward(p,grid)
    design=np.c_[x,np.ones(len(x))];affine=np.linalg.lstsq(design,y,rcond=None)[0]
    points=np.array([[0.,0.],[.8,.1],[-.2,.7],[.6,.8]]);v,_=forward(p,points)
    return dict(parameters={k:a.tolist() for k,a in p.items()},trace=history,trainable=sum(v.size for v in p.values()),large_module_parameters=2*768*64+768+64,grid_loss=float(np.sum((prediction-truth)**2)/(2*len(grid))),affine_training_loss=float(np.sum((design@affine-y)**2)/(2*len(x))),nonaffinity=float(np.linalg.norm(v[3]-v[1]-v[2]+v[0])),scope='One tanh residual module; no layer norm or task head; seven parameters on2D toy do not imply savings versus four backbone entries')
if __name__=='__main__':print(json.dumps(demo(),allow_nan=False))

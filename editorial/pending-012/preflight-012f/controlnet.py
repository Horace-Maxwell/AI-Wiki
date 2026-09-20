"""Original two-channel residual control block with two zero projections."""
import itertools,json
import numpy as np
BASE=np.array([[.7,.2],[-.1,.9]])

def dataset():
    values=np.array(list(itertools.product([-1.,1.],repeat=4)))
    return values[:,:2],values[:,2:]

def initial():return np.r_[np.zeros(6),BASE.ravel(),np.zeros(6)]

def objective(theta,x,c,target):
    theta=np.asarray(theta,float);x=np.asarray(x,float);c=np.asarray(c,float);target=np.asarray(target,float)
    if theta.shape!=(16,) or x.ndim!=2 or x.shape[1]!=2 or c.shape!=x.shape or target.shape!=x.shape or not len(x) or not all(np.isfinite(a).all() for a in [theta,x,c,target]):raise ValueError('Invalid parameters or matched two-channel arrays')
    a=theta[:4].reshape(2,2);b1=theta[4:6];w=theta[6:10].reshape(2,2);b=theta[10:14].reshape(2,2);b2=theta[14:]
    v=x+c@a+b1;h=np.tanh(v@w);prediction=np.tanh(x@BASE)+h@b+b2;error=prediction-target;g=error/error.size
    gb=h.T@g;gb2=g.sum(axis=0);gz=(g@b.T)*(1-h*h);gw=v.T@gz;gv=gz@w.T;ga=c.T@gv;gb1=gv.sum(axis=0)
    return float(np.mean(error**2)/2),np.r_[ga.ravel(),gb1,gw.ravel(),gb.ravel(),gb2],prediction

def train(updates=3000):
    if not isinstance(updates,int) or isinstance(updates,bool) or not 0<=updates<=6000:raise ValueError('Invalid updates')
    x,c=dataset();target=np.tanh(x@BASE)+.3*x+.6*c;theta=initial();history=[];gradients=[]
    for step in range(updates+1):
        loss,g,_=objective(theta,x,c,target)
        if step%500==0 or step==updates:history.append(loss)
        if step<3:gradients.append(dict(condition=float(np.linalg.norm(g[:6])),copy=float(np.linalg.norm(g[6:10])),output=float(np.linalg.norm(g[10:]))))
        if step<updates:theta-=.1*g
    return theta,history,gradients

def output(theta,x,c,strength=1.):
    if not np.isfinite(strength) or not 0<=strength<=2:raise ValueError('Strength must be in[0,2]')
    prediction=objective(theta,x,c,np.zeros_like(x))[2];base=np.tanh(np.asarray(x)@BASE)
    return base+strength*(prediction-base)

def demo():
    x,c=dataset();theta,history,gradients=train();base=np.tanh(x@BASE);zero=initial();dead_target=base+.6*c;dead_loss,dead_grad,_=objective(zero,x,c,dead_target)
    return dict(training_half_mse=history,first_gradients=gradients,initial_base_error=float(np.max(abs(output(zero,x,c)-base))),disabled_branch_error=float(np.max(abs(output(theta,x,c,0)-base))),zero_condition_branch_change=float(np.max(abs(output(theta,x,np.zeros_like(c))-base))),balanced_control_only_loss=dead_loss,balanced_control_only_gradient=float(np.linalg.norm(dead_grad)),parameters=theta.tolist(),scope='Two-channel tanh block with16 trained parameters on a balanced synthetic grid; no U-Net, diffusion training or spatial-image benchmark.')
if __name__=='__main__':print(json.dumps(demo(),indent=2))

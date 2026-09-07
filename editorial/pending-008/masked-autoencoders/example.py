import numpy as np


def initial():return np.random.default_rng(7).normal(0,.2,39)


def unpack(theta):return theta[:18].reshape(6,3),theta[18:21],theta[21:33].reshape(4,3),theta[33:39].reshape(3,2)


def predict(patches,visible,theta,cache=False):
    patches=np.asarray(patches,dtype=float);ids=np.asarray(visible,dtype=int)
    if patches.shape!=(4,2) or not 1<=len(ids)<=3 or len(set(ids.tolist()))!=len(ids) or np.any(ids<0) or np.any(ids>=4):raise ValueError('Use four two-pixel patches and 1..3 unique visible patch IDs.')
    e,mask,pos,d=unpack(theta);features=np.c_[patches[ids],np.eye(4)[ids]];encoded=np.tanh(features@e);tokens=np.tile(mask,(4,1));tokens[ids]=encoded;hidden=np.tanh(tokens+tokens.mean(axis=0)+pos);prediction=hidden@d
    return (prediction,(features,encoded,tokens,hidden,ids)) if cache else prediction


def objective(theta):
    e,mask,pos,d=unpack(theta);loss=0.;gradient=np.zeros(39);count=0
    offsets=np.array([[-.3,.1],[-.1,-.1],[.1,.2],[.3,-.2]])
    for signal in ([ -.8,-.4],[-.4,.7],[.5,-.6],[.8,.6]):
        patches=np.array(signal)+offsets
        for visible in range(4):
            pred,(features,encoded,tokens,hidden,ids)=predict(patches,[visible],theta,True);masked=np.ones(4,dtype=bool);masked[ids]=False;error=(pred-patches)*masked[:,None];loss+=np.sum(error**2)/6;gp=2*error/6;gd=hidden.T@gp;gh=(gp@d.T)*(1-hidden**2);gt=gh+gh.sum(axis=0)/4;ge=features.T@(gt[ids]*(1-encoded**2));gm=gt[masked].sum(axis=0);gradient+=np.r_[ge.ravel(),gm,gh.ravel(),gd.ravel()];count+=1
    return loss/count,gradient/count


def train(steps=1800):
    theta=initial();start=objective(theta)[0]
    for _ in range(steps):theta-=.05*objective(theta)[1]
    return theta,start,objective(theta)[0]


if __name__=='__main__':
    t,start,end=train();patches=np.array([.5,-.6])+np.array([[-.3,.1],[-.1,-.1],[.1,.2],[.3,-.2]]);out=predict(patches,[2],t);print('masked pixel MSE before/after',round(start,9),round(end,9));print('visible IDs',[2],'encoded tokens',1,'decoder tokens',4,'prediction',out.round(6).tolist())
    corrupted=patches.copy();corrupted[[0,1,3]]+=100;print('hidden-input leakage discrepancy',float(np.max(np.abs(predict(corrupted,[2],t)-out))))

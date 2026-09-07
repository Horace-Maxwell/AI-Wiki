import numpy as np


def grid(values):return np.array([(a,b) for a in values for b in values],dtype=float)


def features(x,expanded=False):return np.c_[x,x[:,0]*x[:,1]] if expanded else x.copy()


def fit(train,labels,regularization=.01):
    mean=train.mean(axis=0);scale=train.std(axis=0);scale=np.where(scale<1e-12,1,scale);h=np.c_[(train-mean)/scale,np.ones(len(train))];penalty=np.diag([regularization]*(h.shape[1]-1)+[0.]);w=np.linalg.solve(h.T@h/len(h)+penalty,h.T@labels/len(h));return mean,scale,w


def predict(model,x):
    mean,scale,w=model;return np.c_[(x-mean)/scale,np.ones(len(x))]@w


def labels(x):return np.where(x[:,0]*x[:,1]>0,1.,-1.)


def experiment(expanded=False):
    train=grid([-1.,-.5,.5,1.]);validation=grid([-.8,-.2,.2,.8]);test=grid([-1.2,-.6,.6,1.2]);y=labels(train);chosen=None
    for lam in (.01,.1,1.):
        model=fit(features(train,expanded),y,lam);mse=float(np.mean((predict(model,features(validation,expanded))-labels(validation))**2))
        if chosen is None or mse<chosen[0]:chosen=(mse,lam,model)
    score=predict(chosen[2],features(test,expanded));accuracy=float(np.mean(np.where(score>=0,1,-1)==labels(test)));return chosen[1],accuracy,float(np.mean((score-labels(test))**2)),chosen[2]


if __name__=='__main__':
    for expanded in (False,True):
        lam,accuracy,mse,model=experiment(expanded);print('features',('x1,x2,product' if expanded else 'x1,x2'),'validation-selected lambda',lam,'test accuracy',accuracy,'test score MSE',round(mse,9))
    train=grid([-1.,-.5,.5,1.]);test=grid([-1.2,-.6,.6,1.2]);rng=np.random.default_rng(19);scores=[]
    for _ in range(100):
        model=fit(features(train,True),rng.permutation(labels(train)),.01);control_test=rng.permutation(labels(test));scores.append(np.mean(np.where(predict(model,features(test,True))>=0,1,-1)==control_test))
    print('independent row-label permutation control mean accuracy',float(np.mean(scores)),'trials',len(scores))

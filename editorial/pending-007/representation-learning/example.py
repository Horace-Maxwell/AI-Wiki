import numpy as np


def data():
    x=np.array([[-3.,-1],[-3,1],[3,-1],[3,1]])
    return x,x[:,1]


def pca_direction(x):
    z=np.asarray(x,dtype=float);z=z-z.mean(axis=0);_,_,vt=np.linalg.svd(z,full_matrices=False);w=vt[0];return w if w[np.argmax(np.abs(w))]>=0 else -w


def probe(x,y,w):
    x,y,w=np.asarray(x),np.asarray(y),np.asarray(w);design=np.c_[x@w,np.ones(len(x))];coef=np.linalg.lstsq(design,y,rcond=None)[0];return coef


def accuracy(x,y,w,coef):return float(np.mean(np.where(np.c_[x@w,np.ones(len(x))]@coef>=0,1,-1)==y))


def reconstruction_error(x,w):return float(np.mean(np.sum((x-np.outer(x@w,w))**2,axis=1)))


if __name__ == '__main__':
    x,y=data();pca=pca_direction(x);supervised=x.T@y;supervised/=np.linalg.norm(supervised)
    for name,w in [('PCA',pca),('label covariance',supervised)]:
        coef=probe(x,y,w);print(name,'direction',w.round(9).tolist(),'reconstruction MSE',round(reconstruction_error(x,w),9),'balanced-table accuracy',accuracy(x,y,w,coef))
    train=np.array([[-3.,-1],[-3,-1],[3,1],[3,1]]);labels=train[:,1];w=train.T@labels;w/=np.linalg.norm(w);coef=probe(train,labels,w)
    print('spurious representation',w.round(9).tolist(),'train accuracy',accuracy(train,labels,w,coef),'independent-factor accuracy',accuracy(x,y,w,coef))

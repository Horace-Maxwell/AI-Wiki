import numpy as np

def stripes(positions, repeats=12, seed=0, noise=.02):
    positions=tuple(positions)
    if not positions or any(type(p) is not int or not 0<=p<8 for p in positions):
        raise ValueError('positions must be nonempty integers from 0 through 7')
    if type(repeats) is not int or repeats<1 or not np.isfinite(noise) or noise<0:
        raise ValueError('need positive repeats and finite nonnegative noise')
    rng=np.random.default_rng(seed);images=[];labels=[]
    for label in (0,1):
        for position in positions:
            for _ in range(repeats):
                a=np.zeros((8,8))
                if label==0:a[position,:]=1
                else:a[:,position]=1
                images.append(a+rng.normal(scale=noise,size=a.shape));labels.append(label)
    return np.array(images),np.array(labels)

def sigmoid(scores):
    # This branch-free identity avoids exp overflow for large logits.
    return np.exp(-np.logaddexp(0,-scores))

def fit(images, labels, steps=400, rate=.5):
    a=np.asarray(images,dtype=float);y=np.asarray(labels)
    if a.ndim!=3 or a.shape[1:]!=(8,8) or len(a)<1 or y.shape!=(len(a),):
        raise ValueError('need N grayscale 8x8 images and N labels')
    if not np.isfinite(a).all() or not np.isin(y,[0,1]).all():
        raise ValueError('need finite images and binary labels')
    if type(steps) is not int or steps<1 or not np.isfinite(rate) or rate<=0:
        raise ValueError('invalid training settings')
    x=a.reshape(len(a),-1);w=np.zeros(64);bias=0.
    for _ in range(steps):
        residual=sigmoid(x@w+bias)-y
        w-=rate*(x.T@residual)/len(x);bias-=rate*residual.mean()
    return w,bias

def probabilities(images,model):
    a=np.asarray(images,dtype=float)
    if a.ndim!=3 or a.shape[1:]!=(8,8) or not np.isfinite(a).all():
        raise ValueError('need finite N by 8 by 8 images')
    w,bias=model;return sigmoid(a.reshape(len(a),64)@w+bias)

def orientation_rule(images):
    a=np.asarray(images,dtype=float)
    if a.ndim!=3 or a.shape[1:]!=(8,8) or not np.isfinite(a).all():
        raise ValueError('need finite N by 8 by 8 images')
    horizontal=np.abs(np.diff(a,axis=2)).sum(axis=(1,2))
    vertical=np.abs(np.diff(a,axis=1)).sum(axis=(1,2))
    return (horizontal>vertical).astype(int)

def measure(labels,probability):
    y,p=np.asarray(labels),np.asarray(probability,dtype=float)
    if y.ndim!=1 or not len(y) or p.shape!=y.shape or not np.isin(y,[0,1]).all() or not np.isfinite(p).all() or np.any((p<0)|(p>1)):
        raise ValueError('need binary labels and matching probabilities in [0,1]')
    predicted=(p>=.5).astype(int)
    matrix=np.zeros((2,2),dtype=int)
    np.add.at(matrix,(y.astype(int),predicted),1)
    return dict(accuracy=float((predicted==y).mean()),confusion=matrix.tolist())

if __name__=='__main__':
    train,y_train=stripes([1,2],seed=1)
    validation,y_validation=stripes([1,2],seed=2)
    shifted,y_shifted=stripes([5,6],seed=3)
    model=fit(train,y_train)
    for name,x,y in [('train',train,y_train),('same-position validation',validation,y_validation),('shifted test',shifted,y_shifted)]:
        result=measure(y,probabilities(x,model))
        print(name,'accuracy:',result['accuracy'],'confusion:',result['confusion'])
        print('constant-label baseline:',float((y==0).mean()),'orientation rule:',float((orientation_rule(x)==y).mean()))
    clean,labels=stripes(range(8),repeats=1,noise=0)
    print('all-position class-mean images equal:',np.allclose(clean[labels==0].mean(axis=0),clean[labels==1].mean(axis=0)))

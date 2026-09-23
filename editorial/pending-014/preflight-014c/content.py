"""Original item-attribute ridge profile; scores are not calibrated probabilities."""
import json
import numpy as np


def normalize(features):
    x=np.asarray(features,float)
    if x.ndim!=2 or x.shape[1]==0 or not np.isfinite(x).all():raise ValueError('finite item-feature matrix required')
    lengths=np.linalg.norm(x,axis=1,keepdims=True)
    return np.divide(x,lengths,out=np.zeros_like(x),where=lengths>0)


def fit(features,labels,regularization=.2):
    x=normalize(features);y=np.asarray(labels,float)
    if len(x)==0 or y.shape!=(len(x),) or not np.isfinite(y).all() or not np.isfinite(regularization) or regularization<=0:
        raise ValueError('nonempty labeled profile and positive regularization required')
    design=np.column_stack([np.ones(len(x)),x]);penalty=np.diag([0.]+[regularization]*x.shape[1])
    return np.linalg.solve(design.T@design+penalty,design.T@y)


def predict(features,model):
    x=normalize(features);w=np.asarray(model,float)
    if w.shape!=(x.shape[1]+1,) or not np.isfinite(w).all():raise ValueError('compatible finite profile required')
    return w[0]+x@w[1:]


def explain(features,model):
    x=normalize(features);predict(features,model)
    return dict(intercept=float(model[0]),contributions=(x*model[1:]).tolist())


def recommend(features,model,seen,k=3):
    scores=predict(features,model)
    if not isinstance(k,int) or k<0 or any(i<0 or i>=len(scores) for i in seen):raise ValueError('valid history and nonnegative k required')
    return sorted([i for i in range(len(scores)) if i not in seen],key=lambda i:(-scores[i],i))[:k]


def demo():
    # Attributes: science, music, gardening, long. IDs 4 and 8 have identical metadata.
    x=np.array([[1,0,0,1],[1,0,0,0],[0,1,0,1],[0,0,1,0],[1,0,0,1],[0,1,0,0],[0,0,0,1],[0,0,1,1],[1,0,0,1]],float)
    model=fit(x[:4],[1,1,-1,-1]);scores=predict(x,model)
    return dict(features=x.tolist(),profile=model.tolist(),scores=scores.tolist(),
                recommendations=recommend(x,model,{0,1,2,3}),explanation=explain(x,model),
                indistinguishable=[float(scores[4]),float(scores[8])],
                zero_feature_score=float(predict(np.zeros((1,4)),model)[0]))


if __name__=='__main__':print(json.dumps(demo(),allow_nan=False))

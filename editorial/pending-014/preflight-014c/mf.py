"""Original biased matrix factorization with observed-only ridge ALS."""
import json
import numpy as np


def validate(ratings):
    r = np.asarray(ratings, float)
    if r.ndim != 2 or min(r.shape) == 0 or np.isinf(r).any() or not np.isfinite(r).any():
        raise ValueError('nonempty matrix with finite observations or NaN required')
    return r


def predict(model):
    mu, bu, bi, p, q = model
    return mu+bu[:,None]+bi[None,:]+p@q.T


def objective(ratings, model, regularization):
    mask = np.isfinite(ratings); errors = (predict(model)-ratings)[mask]
    return float(errors@errors+regularization*sum(np.sum(x*x) for x in model[1:]))


def fit(ratings, rank=2, regularization=.08, steps=40, seed=7):
    r = validate(ratings)
    if not isinstance(rank,int) or rank < 0 or not isinstance(steps,int) or steps < 0 or not np.isfinite(regularization) or regularization <= 0:
        raise ValueError('nonnegative rank/steps and positive regularization required')
    users,items = r.shape; rng = np.random.default_rng(seed)
    mu = float(np.nanmean(r)); bu = np.zeros(users); bi = np.zeros(items)
    p = rng.normal(0,.1,(users,rank)); q = rng.normal(0,.1,(items,rank))
    model = (mu,bu,bi,p,q); history = [objective(r,model,regularization)]
    penalty = regularization*np.eye(rank+1)
    for _ in range(steps):
        for u in range(users):
            seen = np.isfinite(r[u]); design = np.column_stack([np.ones(seen.sum()),q[seen]])
            solution = np.linalg.solve(design.T@design+penalty, design.T@(r[u,seen]-mu-bi[seen]))
            bu[u],p[u] = solution[0],solution[1:]
        history.append(objective(r,model,regularization))
        for i in range(items):
            seen = np.isfinite(r[:,i]); design = np.column_stack([np.ones(seen.sum()),p[seen]])
            solution = np.linalg.solve(design.T@design+penalty, design.T@(r[seen,i]-mu-bu[seen]))
            bi[i],q[i] = solution[0],solution[1:]
        history.append(objective(r,model,regularization))
    return model, history


def fixture():
    rng = np.random.default_rng(14)
    p = rng.uniform(-1,1,(18,2)); q = rng.uniform(-1,1,(14,2))
    truth = 3+rng.uniform(-.2,.2,(18,1))+rng.uniform(-.2,.2,(1,14))+.6*p@q.T
    mask = rng.random(truth.shape)<.65
    return truth,np.where(mask,truth,np.nan),~mask


def demo():
    truth,train,test = fixture(); baseline,_ = fit(train,rank=0); model,history = fit(train)
    rmse = lambda prediction,mask:float(np.sqrt(np.mean((prediction[mask]-truth[mask])**2)))
    mu = np.full(truth.shape,float(np.nanmean(train)))
    return dict(train_count=int(np.isfinite(train).sum()),test_count=int(test.sum()),
                history=history,train_rmse=rmse(predict(model),~test),
                test_rmse=[rmse(mu,test),rmse(predict(baseline),test),rmse(predict(model),test)],
                predictions=predict(model)[0].tolist(),truth=truth[0].tolist(),observed=(~test)[0].tolist())


if __name__=='__main__':print(json.dumps(demo(),allow_nan=False))

"""Original four-quadrant cold-start audit with a ridge feature-cross baseline."""
import json
import numpy as np


def features(pairs,user_attributes,item_attributes,known_users,known_items,metadata=True):
    users=np.asarray(user_attributes,float);items=np.asarray(item_attributes,float);pairs=np.asarray(pairs)
    if users.ndim!=2 or items.ndim!=2 or not np.isfinite(users).all() or not np.isfinite(items).all() or pairs.ndim!=2 or pairs.shape[1]!=2 or pairs.dtype.kind not in 'iu':raise ValueError('finite attributes and integer pairs required')
    if (pairs<0).any() or (pairs[:,0]>=len(users)).any() or (pairs[:,1]>=len(items)).any():raise ValueError('pair outside attribute table')
    ku=tuple(sorted(set(known_users)));ki=tuple(sorted(set(known_items)))
    if any(not isinstance(u,(int,np.integer)) or u<0 or u>=len(users) for u in ku) or any(not isinstance(i,(int,np.integer)) or i<0 or i>=len(items) for i in ki):raise ValueError('known IDs outside tables')
    rows=[]
    for u,i in pairs:
        row=[1.]+[float(u==v) for v in ku]+[float(i==j) for j in ki]
        if metadata:row+=np.outer(users[u],items[i]).ravel().tolist()
        rows.append(row)
    width=1+len(ku)+len(ki)+(users.shape[1]*items.shape[1] if metadata else 0)
    return np.asarray(rows,float).reshape(len(pairs),width)


def fit(x,y,regularization=.1):
    x=np.asarray(x,float);y=np.asarray(y,float)
    if x.ndim!=2 or min(x.shape)==0 or y.shape!=(len(x),) or not np.isfinite(x).all() or not np.isfinite(y).all() or not np.isfinite(regularization) or regularization<=0:raise ValueError('nonempty finite design and positive ridge required')
    penalty=regularization*np.eye(x.shape[1]);penalty[0,0]=0
    if not np.all(x[:,0]==1):raise ValueError('first column must be an intercept')
    return np.linalg.solve(x.T@x+penalty,x.T@y)


def quadrant(pair,known_users,known_items):
    u,i=pair;return ('warm' if u in known_users else 'new-user')+'/'+('warm' if i in known_items else 'new-item')


def audit(pairs,truth,prediction,known_users,known_items):
    pairs=np.asarray(pairs);truth=np.asarray(truth,float);prediction=np.asarray(prediction,float)
    if pairs.ndim!=2 or pairs.shape[1]!=2 or truth.shape!=(len(pairs),) or prediction.shape!=truth.shape or not np.isfinite(truth).all() or not np.isfinite(prediction).all():raise ValueError('aligned finite evaluation arrays required')
    rows={}
    for label in ['warm/warm','new-user/warm','warm/new-item','new-user/new-item']:
        mask=np.array([quadrant(p,known_users,known_items)==label for p in pairs]);n=int(mask.sum())
        rows[label]=dict(count=n,rmse=float(np.sqrt(np.mean((truth[mask]-prediction[mask])**2))) if n else None)
    return rows


def fixture():
    rng=np.random.default_rng(31);u=rng.uniform(-1,1,(8,2));i=rng.uniform(-1,1,(8,2));truth=2+u@np.array([[.8,.1],[-.2,.6]])@i.T
    pairs=np.array([(a,b) for a in range(8) for b in range(8)]);train=np.array([a<6 and b<6 and (a+b)%4!=0 for a,b in pairs])
    return u,i,pairs,truth[pairs[:,0],pairs[:,1]],train


def demo():
    users,items,pairs,y,train=fixture();ku=set(pairs[train,0]);ki=set(pairs[train,1]);rows={}
    for metadata in [False,True]:
        x=features(pairs,users,items,ku,ki,metadata);w=fit(x[train],y[train]);rows['hybrid' if metadata else 'id-only']=audit(pairs[~train],y[~train],(x@w)[~train],ku,ki)
    x=features(pairs,users,items,ku,ki,True);w=fit(x[train],y[train]);missing=users.copy();missing[6:]=0
    lost=features(pairs,missing,items,ku,ki,True)@w
    return dict(training_pairs=int(train.sum()),test_pairs=int((~train).sum()),known_users=sorted(map(int,ku)),known_items=sorted(map(int,ki)),
                metrics=rows,missing_user_metadata=audit(pairs[~train],y[~train],lost[~train],ku,ki),
                both_cold_features=features(np.array([[6,6]]),users,items,ku,ki,True)[0].tolist(),
                coefficients=w.tolist(),scope='Synthetic metadata available before interaction; identity-only and linear-cross ridge baselines, not LightFM.')


if __name__=='__main__':print(json.dumps(demo(),allow_nan=False))

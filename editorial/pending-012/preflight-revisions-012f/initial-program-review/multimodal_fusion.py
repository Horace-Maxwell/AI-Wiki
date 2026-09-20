"""Original fusion examples: interaction, missingness and correlated noise."""
import itertools,json
import numpy as np

def design(a,b,kind='tensor'):
    a=np.asarray(a,float);b=np.asarray(b,float)
    if a.ndim!=1 or a.shape!=b.shape or len(a)==0 or not np.isfinite(a).all() or not np.isfinite(b).all():raise ValueError('Matched finite vectors required')
    if kind=='concat':return np.c_[np.ones(len(a)),a,b]
    if kind=='tensor':return np.c_[np.ones(len(a)),a,b,a*b]
    raise ValueError('Unknown fusion')

def fit(a,b,y,kind='tensor'):
    x=design(a,b,kind);y=np.asarray(y,float)
    if y.shape!=(len(x),) or not np.isfinite(y).all():raise ValueError('Invalid target')
    theta=np.linalg.lstsq(x,y,rcond=None)[0]
    return theta,float(np.mean((x@theta-y)**2))

def tensor_features(*vectors):
    if not 2<=len(vectors)<=4:raise ValueError('Use 2..4 modalities')
    z=np.array([1.])
    for v in vectors:
        v=np.asarray(v,float)
        if v.ndim!=1 or len(v)>8 or not np.isfinite(v).all():raise ValueError('Small finite vectors required')
        z=np.multiply.outer(z,np.r_[1.,v]).ravel()
    return z

def precision_fusion(cov):
    cov=np.asarray(cov,float)
    if cov.shape!=(2,2) or not np.isfinite(cov).all() or not np.allclose(cov,cov.T) or np.linalg.eigvalsh(cov).min()<=0:raise ValueError('Positive definite covariance required')
    weights=np.linalg.solve(cov,np.ones(2));weights/=weights.sum()
    return weights,float(weights@cov@weights)

def masked_predict(theta,a,b,observed,kind='tensor'):
    mask=np.asarray(observed)
    if mask.dtype!=bool or mask.shape!=np.asarray(b).shape:raise ValueError('Explicit boolean observation mask required')
    # Zero imputation is a declared baseline, not guaranteed missing-modality inference.
    return design(a,np.where(mask,b,0),kind)@np.asarray(theta)

def demo():
    x=np.array(list(itertools.product([-1.,1.],repeat=2)));a,b=x.T;y=a*b
    concat,lc=fit(a,b,y,'concat');tensor,lt=fit(a,b,y)
    erased=masked_predict(tensor,a,b,np.zeros(4,dtype=bool));permuted=design(a,-b)@tensor
    cov=np.array([[1.,.8],[.8,4.]]);w,v=precision_fusion(cov);naive=np.array([.8,.2]);missing=fit(a,b,np.where(b==1,y,0))[0]
    return dict(concat_mse=lc,tensor_mse=lt,concat_coefficients=concat.tolist(),tensor_coefficients=tensor.tolist(),missing_b_mse=float(np.mean((erased-y)**2)),reversed_pair_mse=float(np.mean((permuted-y)**2)),precision_weights=w.tolist(),true_fused_variance=v,independence_assumed_variance=.8,naive_actual_variance=float(naive@cov@naive),tensor_dimension_2_3_4=int(len(tensor_features([0]*2,[0]*3,[0]*4))),scope='Balanced synthetic interaction and Gaussian error covariance; no sentiment benchmark.')
if __name__=='__main__':print(json.dumps(demo(),indent=2))

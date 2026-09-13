"""Orthonormal DCT-II of supplied Mel power, with truncation and optional lifter.

Natural log, absolute floor, coefficient zero retained, no learned recognizer.
"""
import json
import numpy as np


def basis(bands):
    if type(bands) is not int or not 2<=bands<=16:raise ValueError('Use 2–16 Mel bands')
    k=np.arange(bands)[:,None];j=np.arange(bands)[None,:];a=np.full((bands,1),np.sqrt(2/bands));a[0]=1/np.sqrt(bands)
    return a*np.cos(np.pi*(j+.5)*k/bands)


def lifter_weights(count,lifter):
    if not np.isfinite(lifter) or isinstance(lifter,bool) or not 0<=lifter<=100:raise ValueError('Lifter must be finite in [0,100]')
    return np.ones(count) if lifter==0 else 1+.5*lifter*np.sin(np.pi*(np.arange(count)+1)/lifter)


def transform(power,coefficients=None,lifter=0.,floor=1e-12):
    x=np.asarray(power)
    if np.iscomplexobj(x):raise ValueError('Real Mel power required')
    x=np.asarray(x,dtype=float)
    if x.ndim!=2 or not 2<=x.shape[0]<=16 or not 1<=x.shape[1]<=64 or not np.isfinite(x).all() or (x<0).any() or (x>1e12).any():raise ValueError('Use bounded nonnegative Mel-band by frame powers')
    if not np.isfinite(floor) or not 1e-12<=floor<=1:raise ValueError('Floor must be in [1e-12,1]')
    bands=x.shape[0];count=bands if coefficients is None else coefficients
    if type(count) is not int or not 1<=count<=bands:raise ValueError('Invalid coefficient count')
    z=np.log(np.maximum(x,floor));full=basis(bands)@z;weights=lifter_weights(count,lifter)
    return dict(features=weights[:,None]*full[:count],full=full,log_power=z,weights=weights,floor=floor)


def inverse_log(features,bands,lifter=0.):
    c=basis(bands);a=np.asarray(features,dtype=float)
    if a.ndim!=2 or not 1<=a.shape[0]<=bands or not 1<=a.shape[1]<=64 or not np.isfinite(a).all() or np.max(abs(a))>1e6:raise ValueError('Invalid finite coefficient matrix')
    weights=lifter_weights(a.shape[0],lifter)
    if (abs(weights)<1e-12).any():raise ValueError('A zero lifter weight prevents inversion')
    return c[:a.shape[0]].T@(a/weights[:,None])


def center(features):
    x=np.asarray(features,dtype=float)
    if x.ndim!=2 or not x.size or not np.isfinite(x).all():raise ValueError('A finite coefficient-by-frame matrix is required')
    return x-x.mean(axis=1,keepdims=True)


def demo():
    z=np.array([[0,1,2],[1,1.5,2],[2,1,0],[.5,1,1.5]],float);energy=np.exp(z);full=transform(energy);short=transform(energy,2);back=inverse_log(short['features'],4)
    gained=transform(4*energy);floor_case=transform([[0.,1e-12],[1e-10,1.]])
    covariance=np.cov(full['features'],bias=True);off=covariance-np.diag(np.diag(covariance))
    return dict(mel_power=energy.tolist(),basis=basis(4).tolist(),full=full['features'].tolist(),truncated=short['features'].tolist(),reconstructed_log=back.tolist(),
                full_inverse_error=float(np.max(abs(inverse_log(full['features'],4)-z))),
                truncation_error_energy=float(np.sum((back-z)**2)),discarded_coefficient_energy=float(np.sum(full['full'][2:]**2)),
                gain_shift=(gained['features']-full['features']).tolist(),expected_c0_shift=float(2*np.log(4)),
                centered=center(full['features']).tolist(),covariance=covariance.tolist(),max_offdiagonal_covariance=float(np.max(abs(off))),
                floor_log=floor_case['log_power'].tolist(),lifter6=lifter_weights(4,6).tolist(),lifter2=lifter_weights(4,2).tolist(),
                scope='A full DCT inverts floored log-Mel values, not phase or audio; truncated coefficients are a projection, not a lossless representation.')


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))

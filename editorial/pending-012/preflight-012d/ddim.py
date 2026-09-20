"""Original DDIM skip/eta experiment using an analytic Gaussian denoiser, no training."""
import json
import numpy as np

MU, VAR = .7, .36


def alpha(time):
    t = np.asarray(time, float)
    if not np.all(np.isfinite(t)) or np.any((t < 0) | (t > 1)):
        raise ValueError('Normalized times must be finite in [0,1].')
    return np.exp(-5*t)


def epsilon(x, time):
    a = alpha(time); x = np.asarray(x, float)
    return np.sqrt(1-a)*(x-np.sqrt(a)*MU)/(a*VAR+1-a)


def step(x, time, earlier, eta=0., noise=0.):
    if not np.isfinite(eta) or not 0 <= eta <= 1 or not 0 <= earlier < time <= 1:
        raise ValueError('Require0<=earlier<time<=1 and0<=eta<=1.')
    x, noise = np.asarray(x, float), np.asarray(noise, float)
    if x.ndim > 1 or x.size == 0 or x.size > 65536 or not np.all(np.isfinite(x)) or np.max(abs(x)) > 1e4:
        raise ValueError('Finite scalar or bounded nonempty vector required.')
    if noise.shape not in [(),x.shape] or not np.all(np.isfinite(noise)) or np.max(abs(noise)) > 1e4:
        raise ValueError('Noise must be a finite scalar or match x.')
    a, previous = alpha(time), alpha(earlier)
    predicted_noise = epsilon(x, time)
    clean = (x-np.sqrt(1-a)*predicted_noise)/np.sqrt(a)
    sigma2 = eta**2*(1-previous)/(1-a)*(1-a/previous)
    direction2 = 1-previous-sigma2
    if direction2 < -1e-12: raise ValueError('Invalid DDIM direction variance.')
    return np.sqrt(previous)*clean+np.sqrt(max(0.,direction2))*predicted_noise+np.sqrt(sigma2)*noise


def grid(steps):
    if type(steps) is not int or not 1 <= steps <= 1024: raise ValueError('steps must be in [1,1024].')
    return np.linspace(1.,0.,steps+1)


def moments(steps, eta=0., terminal='true'):
    times = grid(steps); a = alpha(1.)
    if terminal == 'true': mean,var = np.sqrt(a)*MU,a*VAR+1-a
    elif terminal == 'standard': mean,var = 0.,1.
    else: raise ValueError('Unknown terminal distribution.')
    for t,s in zip(times[:-1],times[1:]):
        intercept = float(step(0.,t,s,eta)); slope = float(step(1.,t,s,eta))-intercept
        noise_scale = float(step(0.,t,s,eta,1.))-intercept
        mean,var = slope*mean+intercept,slope*slope*var+noise_scale*noise_scale
    return np.array([mean,var])


def sample(initial, steps, eta=0., seed=1):
    x = np.asarray(initial,float).copy(); rng = np.random.default_rng(seed); times = grid(steps)
    for t,s in zip(times[:-1],times[1:]):
        x = step(x,t,s,eta,rng.normal(size=x.shape))
    return x


def demo():
    a=alpha(1.);z=np.random.default_rng(21).normal(size=8192)
    terminal=np.sqrt(a)*MU+np.sqrt(a*VAR+1-a)*z
    result={str(n):{'eta0':moments(n,0).tolist(),'eta1':moments(n,1).tolist()} for n in [1,4,16,64,256]}
    one=sample(terminal,16,0,1);two=sample(terminal,16,0,2)
    random=sample(terminal,16,1,1)
    return dict(target=[MU,VAR],steps=result,deterministic_seed_error=float(np.max(abs(one-two))),
                deterministic_output_variance=float(one.var()),stochastic_output_variance=float(random.var()),
                standard_prior_16=moments(16,0,'standard').tolist(),
                one_jump_variance=float(a*VAR*VAR/(a*VAR+1-a)))


if __name__ == '__main__':print(json.dumps(demo(),indent=2))

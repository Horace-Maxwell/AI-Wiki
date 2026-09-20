"""Original Gaussian DDPM lesson: train48 coefficients and expose variance choices."""
import json
import numpy as np

MU, VAR = .7, .36


def schedule(steps=24):
    if type(steps) is not int or not 2 <= steps <= 256:
        raise ValueError('steps must be an integer in [2,256].')
    beta = np.linspace(.02, .25, steps)
    alpha = 1-beta
    cumulative = np.cumprod(alpha)
    previous = np.r_[1., cumulative[:-1]]
    return beta, alpha, cumulative, previous


def coefficients(steps=24):
    beta, alpha, abar, prev = schedule(steps)
    return (np.sqrt(prev)*beta/(1-abar), np.sqrt(alpha)*(1-prev)/(1-abar), beta*(1-prev)/(1-abar))


def training_data(steps=24):
    # Product Gaussian quadrature, exact for this quadratic regression objective.
    _, _, abar, _ = schedule(steps)
    nodes, weights = np.polynomial.hermite.hermgauss(9)
    z = np.sqrt(2)*nodes; weights = weights/np.sqrt(np.pi)
    clean, noise = np.meshgrid(MU+np.sqrt(VAR)*z, z, indexing='ij')
    clean, noise = clean.ravel(), noise.ravel()
    x = np.sqrt(abar[:, None])*clean+np.sqrt(1-abar[:, None])*noise
    return x, np.broadcast_to(noise, x.shape), np.outer(weights, weights).ravel()


def objective(theta, data):
    theta = np.asarray(theta, float)
    x, noise, weight = data
    if theta.shape != (len(x), 2) or not np.all(np.isfinite(theta)) or np.max(np.abs(theta)) > 20:
        raise ValueError('Expected finite Tx2 coefficients of magnitude <=20.')
    residual = theta[:, :1]*x+theta[:, 1:]-noise
    loss = np.mean(np.sum(weight*residual**2, axis=1))
    gradient = 2/len(x)*np.column_stack([np.sum(weight*residual*x, axis=1), np.sum(weight*residual, axis=1)])
    return float(loss), gradient


def optimal(steps=24):
    _, _, abar, _ = schedule(steps)
    mean, variance = np.sqrt(abar)*MU, abar*VAR+1-abar
    slope = np.sqrt(1-abar)/variance
    return np.column_stack([slope, -slope*mean])


def train():
    data = training_data(); theta = np.zeros((24, 2)); history = [objective(theta, data)[0]]
    for step in range(1200):
        theta -= 2.*objective(theta, data)[1]
        if (step+1) % 200 == 0: history.append(objective(theta, data)[0])
    return theta, history


def reverse_parameters(theta, variance='posterior'):
    theta = np.asarray(theta, float)
    if theta.ndim != 2 or theta.shape[1] != 2 or not np.all(np.isfinite(theta)) or np.max(np.abs(theta)) > 20:
        raise ValueError('Expected finite Tx2 parameters of magnitude <=20.')
    beta, alpha, abar, prev = schedule(len(theta))
    slope = (1-beta*theta[:, 0]/np.sqrt(1-abar))/np.sqrt(alpha)
    offset = -beta*theta[:, 1]/np.sqrt(alpha*(1-abar))
    if variance == 'posterior':
        noise_var = coefficients(len(theta))[2]
    elif variance == 'beta':
        noise_var = beta.copy(); noise_var[0] = 0  # Algorithm2 noiseless display step.
    elif variance == 'exact-gaussian':
        # Reference reverse conditional for continuous Gaussian data, including t=1.
        noise_var = beta*(prev*VAR+1-prev)/(abar*VAR+1-abar)
    else:
        raise ValueError('Unknown reverse variance choice.')
    return slope, offset, noise_var


def reverse_moments(theta, variance='posterior', terminal='true'):
    _, _, abar, _ = schedule(len(theta))
    if terminal == 'true': mean, var = np.sqrt(abar[-1])*MU, abar[-1]*VAR+1-abar[-1]
    elif terminal == 'standard': mean, var = 0., 1.
    else: raise ValueError('terminal must be true or standard.')
    slope, offset, noise_var = reverse_parameters(theta, variance)
    for a, b, v in zip(slope[::-1], offset[::-1], noise_var[::-1]):
        mean, var = a*mean+b, a*a*var+v
    return np.array([mean, var])


def sample(theta, seed=12, count=16384, variance='posterior'):
    if type(count) is not int or not 1 <= count <= 65536: raise ValueError('count must be in [1,65536].')
    rng = np.random.default_rng(seed); x = rng.normal(size=count)
    for a, b, v in zip(*(v[::-1] for v in reverse_parameters(theta, variance))):
        x = a*x+b+np.sqrt(v)*rng.normal(size=count)
    return x


def demo():
    theta, history = train(); oracle = optimal(); samples = sample(theta)
    beta, alpha, abar, prev = schedule()
    return dict(training_mse=history, coefficient_error=float(np.max(np.abs(theta-oracle))),
                cumulative_last=float(abar[-1]), target=[MU, VAR],
                reverse={v:reverse_moments(oracle, v).tolist() for v in ['posterior','beta','exact-gaussian']},
                standard_prior_moments=reverse_moments(theta, terminal='standard').tolist(),
                sample_moments=[float(samples.mean()),float(samples.var())],
                terminal_kl_to_standard=float(.5*(abar[-1]*VAR+1-abar[-1]+abar[-1]*MU**2-1-np.log(abar[-1]*VAR+1-abar[-1]))))


if __name__ == '__main__': print(json.dumps(demo(), indent=2))

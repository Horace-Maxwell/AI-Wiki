"""Original linear world model with learned compression and imagined policy search.
NumPy only. This is not VAE/RSSM/Dreamer or a reproduction of a paper benchmark.
"""
import json
import numpy as np


def positive_int(n):
    if isinstance(n, bool) or not isinstance(n, (int, np.integer)) or n < 1:
        raise ValueError('Expected a positive integer')
    return int(n)


def observe(x):
    return np.asarray(x)[..., None] * np.array([1., 2., -1., .5]) + np.array([.2, -.3, .1, .4])


def history(state):
    """state=[previous position,current position]; only observations reach learning."""
    s = np.asarray(state, dtype=float)
    return np.concatenate((observe(s[..., 0]), observe(s[..., 1])), axis=-1)


def real_step(state, action):
    s = np.asarray(state, dtype=float); a = np.asarray(action, dtype=float)
    if s.shape[-1] != 2 or not np.isfinite(s).all() or not np.isfinite(a).all() or np.any(abs(a) > 1):
        raise ValueError('Finite two-position state and bounded action required')
    velocity = .8 * (s[..., 1] - s[..., 0]) + .2 * a
    x = s[..., 1] + velocity
    return np.stack((s[..., 1], x), axis=-1), -(x*x + .1*velocity*velocity + .01*a*a)


def collect(seed, n=256):
    rng = np.random.default_rng(seed); n = positive_int(n)
    x = rng.uniform(-1, 1, n); v = rng.uniform(-.5, .5, n)
    state = np.stack((x-v, x), axis=-1); action = rng.uniform(-1, 1, n)
    nxt, reward = real_step(state, action)
    return dict(observation=history(state), next_observation=history(nxt), action=action, reward=reward)


def design(z, action):
    u = np.concatenate((z, np.asarray(action)[..., None]), axis=-1)
    linear = [np.ones(u.shape[:-1])] + [u[..., i] for i in range(u.shape[-1])]
    quadratic = [u[..., i]*u[..., j] for i in range(u.shape[-1]) for j in range(i, u.shape[-1])]
    return np.stack(linear+quadratic, axis=-1)


def encode(model, observations):
    return (np.asarray(observations)-model['mean']) @ model['basis']


def fit(data, dimension):
    dimension = positive_int(dimension)
    obs = np.asarray(data['observation'], dtype=float)
    nxt = np.asarray(data['next_observation'], dtype=float)
    a = np.asarray(data['action'], dtype=float); r = np.asarray(data['reward'], dtype=float)
    if obs.ndim != 2 or obs.shape[1] != 8 or nxt.shape != obs.shape or a.shape != r.shape or a.shape != (len(obs),):
        raise ValueError('Inconsistent training arrays')
    if dimension > 2 or len(obs) < 16 or not all(np.isfinite(v).all() for v in (obs, nxt, a, r)):
        raise ValueError('Need at least16 finite transitions and dimension1 or2')
    mean = obs.mean(0); _, singular, vt = np.linalg.svd(obs-mean, full_matrices=False)
    if singular[dimension-1] < 1e-10:
        raise ValueError('Requested latent dimension is not identifiable')
    basis = vt[:dimension].T.copy()
    for j in range(dimension):
        if basis[np.argmax(abs(basis[:, j])), j] < 0: basis[:, j] *= -1
    model = dict(mean=mean, basis=basis)
    z = encode(model, obs); target = encode(model, nxt)
    inputs = np.column_stack((z, a, np.ones(len(z))))
    model['transition'] = np.linalg.lstsq(inputs, target, rcond=None)[0]
    model['reward'] = np.linalg.lstsq(design(z, a), r, rcond=None)[0]
    return model


def predict(model, z, action):
    inputs = np.concatenate((z, np.asarray(action)[..., None], np.ones(z.shape[:-1]+(1,))), axis=-1)
    return inputs @ model['transition'], design(z, action) @ model['reward']


def diagnostics(model, data):
    obs = data['observation']; z = encode(model, obs)
    nxt, reward = predict(model, z, data['action'])
    reconstructed = z @ model['basis'].T + model['mean']
    decoded = nxt @ model['basis'].T + model['mean']
    return dict(reconstruction_rmse=float(np.sqrt(np.mean((reconstructed-obs)**2))),
                next_observation_rmse=float(np.sqrt(np.mean((decoded-data['next_observation'])**2))),
                reward_rmse=float(np.sqrt(np.mean((reward-data['reward'])**2))))


def imagined_returns(model, weights, starts, horizon=20):
    """No access to real_step or new observations. Batch policies x initial states."""
    horizon = positive_int(horizon); w = np.atleast_2d(np.asarray(weights, dtype=float))
    starts = np.asarray(starts, dtype=float); d = model['basis'].shape[1]
    if w.shape[1] != d+1 or starts.ndim != 2 or starts.shape[1] != d or len(starts) == 0:
        raise ValueError('Invalid policy or latent start dimensions')
    if not np.isfinite(w).all() or not np.isfinite(starts).all(): raise ValueError('Finite inputs required')
    z = np.broadcast_to(starts, (len(w),)+starts.shape).copy(); total = np.zeros(z.shape[:2])
    for _ in range(horizon):
        action = np.tanh(np.einsum('pnd,pd->pn', z, w[:, :-1])+w[:, -1, None])
        z, reward = predict(model, z, action); total += reward
    return total


def optimize(model, starts, seed, rounds=12, population=48, elites=8, horizon=20):
    rounds, population, elites, horizon = map(positive_int, (rounds, population, elites, horizon))
    if elites > population: raise ValueError('Elites exceed population')
    rng = np.random.default_rng(seed); mean = np.zeros(model['basis'].shape[1]+1); std = np.ones_like(mean)
    best = mean.copy(); best_score = float(imagined_returns(model, best, starts, horizon).mean())
    for _ in range(rounds):
        candidates = rng.normal(mean, std, (population, len(mean)))
        scores = imagined_returns(model, candidates, starts, horizon).mean(1)
        selected = np.argsort(scores, kind='stable')[-elites:]
        if scores[selected[-1]] > best_score:
            best = candidates[selected[-1]].copy(); best_score = float(scores[selected[-1]])
        mean = candidates[selected].mean(0); std = np.maximum(candidates[selected].std(0), .05)
    return dict(weights=best, training_dream_return=best_score,
                model_transitions=(1+rounds*population)*len(starts)*horizon)


def evaluate_real(model, weights, initial, horizon=20):
    s = np.asarray(initial, dtype=float).copy(); total = np.zeros(len(s))
    for _ in range(positive_int(horizon)):
        z = encode(model, history(s)); action = np.tanh(z @ weights[:-1]+weights[-1])
        s, reward = real_step(s, action); total += reward
    return total


def experiment(seed=0):
    # Independent generative queries, not one long exploration trajectory.
    training = collect(seed, 256); heldout = collect(1000+seed, 128)
    rng = np.random.default_rng(2000+seed)
    x = rng.uniform(-1, 1, 32); v = rng.uniform(-.5, .5, 32)
    initial = np.column_stack((x-v, x)); rows=[]
    for dimension in (1, 2):
        model = fit(training, dimension)
        starts = encode(model, training['observation'][:16])
        result = optimize(model, starts, 3000+seed)
        w = result.pop('weights'); encoded_initial = encode(model, history(initial))
        dreamed = imagined_returns(model, w, encoded_initial)[0]
        actual = evaluate_real(model, w, initial)
        baseline = evaluate_real(model, np.zeros_like(w), initial)
        rows.append(dict(dimension=dimension, weights=w.tolist(), **result,
            train=diagnostics(model, training), heldout=diagnostics(model, heldout),
            evaluation_dream_mean=float(dreamed.mean()), evaluation_real_mean=float(actual.mean()),
            zero_action_real_mean=float(baseline.mean()), transfer_mae=float(np.mean(abs(dreamed-actual))),
            real_returns=actual.tolist(), dream_returns=dreamed.tolist()))
    return dict(seed=seed, training_queries=256, heldout_queries=128,
                evaluation_episodes=32, horizon=20, training_latent_starts=16, variants=rows)


if __name__ == '__main__':
    result = experiment()
    result['variants'] = [{k: v for k, v in row.items() if k not in ('real_returns', 'dream_returns')}
                          for row in result['variants']]
    print(json.dumps(result, indent=2))

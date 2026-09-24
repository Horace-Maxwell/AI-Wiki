"""Original finite-model teaching experiment; Python 3.12+, standard library."""
import json
import math
import random

GAMMA = 0.9
# Rows are (mean reward, next-state probabilities); state 2 is absorbing.
TRUE_MODEL = [
    [(0.05, [0.85, 0.15, 0.0]), (-0.02, [0.1, 0.9, 0.0])],
    [(0.7, [0.0, 0.2, 0.8]), (1.0, [0.0, 0.0, 1.0])],
    [(0.0, [0.0, 0.0, 1.0]), (0.0, [0.0, 0.0, 1.0])],
]


def validate(model, gamma):
    if not 0 <= gamma < 1 or not model:
        raise ValueError("Require a nonempty model and discount in [0, 1).")
    size = len(model)
    for actions in model:
        if not actions:
            raise ValueError("Each state needs an action.")
        for reward, probs in actions:
            if (not math.isfinite(reward) or len(probs) != size
                    or any(not math.isfinite(p) or p < 0 for p in probs)
                    or abs(sum(probs) - 1) > 1e-12):
                raise ValueError("Invalid reward or transition distribution.")


def backup(model, values, gamma):
    return [[reward + gamma * sum(p * v for p, v in zip(probs, values))
             for reward, probs in actions] for actions in model]


def plan(model, gamma=GAMMA, tolerance=1e-10, max_iterations=10000):
    validate(model, gamma)
    if tolerance <= 0 or not math.isfinite(tolerance) or max_iterations < 1:
        raise ValueError("Positive finite tolerance and iteration budget required.")
    values = [0.0] * len(model)
    for iteration in range(1, max_iterations + 1):
        values = [max(row) for row in backup(model, values, gamma)]
        q = backup(model, values, gamma)
        residual = max(abs(max(row) - v) for row, v in zip(q, values))
        if residual <= tolerance * (1 - gamma):
            policy = [max(range(len(row)), key=row.__getitem__) for row in q]
            return dict(values=values, policy=policy, residual=residual,
                        iterations=iteration, value_error_bound=residual / (1 - gamma))
    raise RuntimeError("Planning did not reach its residual tolerance.")


def fit_model(samples_per_pair, seed):
    """Generative queries to all four nonterminal pairs, not an online trajectory."""
    if not isinstance(samples_per_pair, int) or samples_per_pair < 1:
        raise ValueError("At least one query per pair is required.")
    rng = random.Random(seed)
    model = []
    counts = []
    for state in range(2):
        actions, state_counts = [], []
        for reward, probs in TRUE_MODEL[state]:
            hits = [0, 0, 0]
            reward_sum = 0.0
            for _ in range(samples_per_pair):
                u = rng.random()
                cumulative = 0.0
                for next_state, probability in enumerate(probs):
                    cumulative += probability
                    if u < cumulative:
                        hits[next_state] += 1
                        break
                reward_sum += reward  # deterministic rewards in this task
            actions.append((reward_sum / samples_per_pair,
                            [n / samples_per_pair for n in hits]))
            state_counts.append(hits)
        model.append(actions)
        counts.append(state_counts)
    # Termination and the zero-reward absorbing convention are supplied, not learned.
    model.append([(0.0, [0.0, 0.0, 1.0]), (0.0, [0.0, 0.0, 1.0])])
    return model, counts


def evaluate_two_state(policy, model=TRUE_MODEL, gamma=GAMMA):
    """Independent 2x2 linear solve; terminal value is zero."""
    validate(model, gamma)
    r0, p0 = model[0][policy[0]]
    r1, p1 = model[1][policy[1]]
    a, b = 1 - gamma * p0[0], -gamma * p0[1]
    c, d = -gamma * p1[0], 1 - gamma * p1[1]
    determinant = a * d - b * c
    return [(r0 * d - b * r1) / determinant,
            (a * r1 - c * r0) / determinant, 0.0]


def experiment():
    exact = plan(TRUE_MODEL)
    rows = []
    for n in (2, 10, 100):
        for seed in range(8):
            model, counts = fit_model(n, seed)
            learned = plan(model)
            actual = evaluate_two_state(learned['policy'])[0]
            l1 = max(sum(abs(x - y) for x, y in zip(p, phat))
                     for original, estimated in zip(TRUE_MODEL, model)
                     for (_, p), (_, phat) in zip(original, estimated))
            rows.append(dict(n=n, seed=seed, real_queries=4*n, counts=counts,
                             policy=learned['policy'], model_value=learned['values'][0],
                             true_policy_value=actual, regret=exact['values'][0]-actual,
                             max_transition_l1=l1, planning_iterations=learned['iterations'],
                             planning_residual=learned['residual']))
    return dict(exact=exact, rows=rows)


if __name__ == '__main__':
    print(json.dumps(experiment(), indent=2))

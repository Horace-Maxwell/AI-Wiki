"""Original synthetic agent-benchmark audit. No model, tool or website is called:
each task has a hidden success probability and trials are Bernoulli draws."""
import json
import math
import random

TASKS = 40
TRIALS = 8


def true_probabilities():
    steady = [0.7] * TASKS
    split = [1.0 if t < 22 else 0.2 for t in range(TASKS)]
    return {'steady': steady, 'split': split}


def run_trials(probabilities, seed):
    rng = random.Random(seed)
    return [sum(rng.random() < p for _ in range(TRIALS)) for p in probabilities]


def pass_hat(counts, n, k):
    """Unbiased estimate of P(all k trials succeed), averaged over tasks."""
    return sum(math.comb(c, k) / math.comb(n, k) for c in counts) / len(counts)


def pass_at(counts, n, k):
    """Unbiased estimate of P(at least one of k trials succeeds), averaged over tasks."""
    return sum(1 - math.comb(n - c, k) / math.comb(n, k) for c in counts) / len(counts)


def truth(probabilities, k):
    return dict(pass_hat=sum(p ** k for p in probabilities) / len(probabilities),
                pass_at=sum(1 - (1 - p) ** k for p in probabilities) / len(probabilities))


def percentile(values, q):
    values = sorted(values)
    index = (len(values) - 1) * q
    low = math.floor(index)
    high = min(low + 1, len(values) - 1)
    return values[low] + (values[high] - values[low]) * (index - low)


def paired_task_bootstrap(a, b, reps=2000, seed=7):
    """Resample task IDs once per replicate and keep both agents' counts paired."""
    rng = random.Random(seed)
    diffs = []
    for _ in range(reps):
        ids = [rng.randrange(len(a)) for _ in a]
        diffs.append(sum(a[i] - b[i] for i in ids) / (len(ids) * TRIALS))
    return [percentile(diffs, 0.025), percentile(diffs, 0.975)]


def checker_audit():
    """A substring checker rewards an agent that lists every candidate answer."""
    gold = ['42', 'Paris', 'blue']
    honest = ['42', 'Lyon', 'blue']
    shotgun = ['41 42 43', 'Paris Lyon Nice', 'red blue green']
    exact = lambda out: sum(o.strip() == g for o, g in zip(out, gold)) / len(gold)
    contains = lambda out: sum(g in o.split() for o, g in zip(out, gold)) / len(gold)
    unique = lambda out: sum(o.split() == [g] for o, g in zip(out, gold)) / len(gold)
    return {name: dict(exact=round(exact(out), 4), contains=round(contains(out), 4),
                       contains_single_answer=round(unique(out), 4))
            for name, out in (('honest', honest), ('shotgun', shotgun))}


if __name__ == '__main__':
    probs = true_probabilities()
    counts = {name: run_trials(p, seed) for seed, (name, p) in enumerate(probs.items())}
    table = {}
    for name in probs:
        table[name] = {f'k={k}': dict(
            est_pass_hat=round(pass_hat(counts[name], TRIALS, k), 4),
            est_pass_at=round(pass_at(counts[name], TRIALS, k), 4),
            true_pass_hat=round(truth(probs[name], k)['pass_hat'], 4),
            true_pass_at=round(truth(probs[name], k)['pass_at'], 4)) for k in (1, 4, 8)}
    single = []
    for rep in range(10):
        rates = {}
        for j, name in enumerate(probs):
            rng = random.Random(1000 + 10 * rep + j)
            rates[name] = sum(rng.random() < p for p in probs[name]) / TASKS
        single.append(rates)
    steady_wins = sum(r['steady'] > r['split'] for r in single)
    split_wins = sum(r['split'] > r['steady'] for r in single)
    print(json.dumps(dict(
        tasks=TASKS, trials_per_task=TRIALS,
        success_counts={name: ''.join(str(c) for c in v) for name, v in counts.items()},
        metrics=table,
        one_trial_runs=[[r['steady'], r['split']] for r in single],
        one_trial_wins=dict(steady=steady_wins, split=split_wins, ties=10 - steady_wins - split_wins),
        pass1_difference_steady_minus_split=round(
            (sum(counts['steady']) - sum(counts['split'])) / (TASKS * TRIALS), 4),
        paired_bootstrap_95=[round(x, 4) for x in paired_task_bootstrap(counts['steady'], counts['split'])],
        checker_audit=checker_audit(),
    ), indent=2))

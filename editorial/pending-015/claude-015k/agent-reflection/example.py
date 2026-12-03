"""Original synthetic reflection study. No language model or network is called.

Each task has six candidate programs, exactly one correct on eight hidden inputs.
A scripted actor picks candidates in prior order; reflections are stored lessons
of the form (input, expected output) that rule out inconsistent candidates.
"""
import random

CANDIDATES, INPUTS, TRIALS = 6, 8, 5


def make_task(rng):
    gold = [rng.randrange(10) for _ in range(INPUTS)]
    outputs = []
    for _ in range(CANDIDATES - 1):
        row = [g if rng.random() < 0.65 else (g + rng.randrange(1, 10)) % 10 for g in gold]
        if row == gold:
            j = rng.randrange(INPUTS)
            row[j] = (row[j] + 1) % 10
        outputs.append(row)
    correct = rng.randrange(CANDIDATES)
    outputs.insert(correct, gold)
    weights = [3.0 if c == correct else 1.0 for c in range(CANDIDATES)]
    prior = []
    pool = list(range(CANDIDATES))
    while pool:
        pick = rng.choices(pool, [weights[c] for c in pool])[0]
        prior.append(pick)
        pool.remove(pick)
    return dict(gold=gold, outputs=outputs, correct=correct, prior=prior)


def self_tests(task, rng, n=3, wrong_rate=0.2):
    tests = []
    for j in rng.sample(range(INPUTS), n):
        y = task['gold'][j]
        if rng.random() < wrong_rate:
            y = (y + rng.randrange(1, 10)) % 10
        tests.append((j, y))
    return tests


def first_failure(task, cand, tests):
    for j, y in tests:
        if task['outputs'][cand][j] != y:
            return (j, y)
    return None


def run(task, rng, evaluator, window, tests=None):
    """Return (submitted candidate, trials used)."""
    memory, cand = [], task['prior'][0]
    for t in range(1, TRIALS + 1):
        if evaluator == 'oracle':
            lesson = first_failure(task, cand, [(j, task['gold'][j]) for j in range(INPUTS)])
        elif evaluator == 'self-tests':
            lesson = first_failure(task, cand, tests)
        else:
            lesson = ('doubt',) if rng.random() < 0.5 else None
        if lesson is None or t == TRIALS:
            return cand, t
        if window == 0:
            cand = rng.choice([c for c in range(CANDIDATES) if c != cand])
            continue
        memory = (memory + [(cand, lesson)])[-window:]
        banned = {c for c, _ in memory}
        allowed = [c for c in task['prior'] if c not in banned and
                   all(len(les) == 1 or task['outputs'][c][les[0]] == les[1] for _, les in memory)]
        cand = allowed[0] if allowed else task['prior'][0]
    return cand, TRIALS


def main(seed=0, n=1000):
    rng = random.Random(seed)
    tasks = [make_task(rng) for _ in range(n)]
    suites = [self_tests(task, rng) for task in tasks]
    first = sum(t['prior'][0] == t['correct'] for t in tasks)
    print('tasks', n, 'candidates', CANDIDATES, 'hidden_inputs', INPUTS, 'max_trials', TRIALS, 'seed', seed)
    print('first_attempt_accuracy %.3f' % (first / n))
    rows = [('oracle', 0), ('oracle', 1), ('oracle', 3), ('self-tests', 0), ('self-tests', 1),
            ('self-tests', 3), ('intrinsic', 3)]
    for evaluator, window in rows:
        r = random.Random(seed + 1)
        right = trials = fp = wrong_to_right = right_to_wrong = 0
        for task, tests in zip(tasks, suites):
            cand, used = run(task, r, evaluator, window, tests)
            ok = cand == task['correct']
            first_ok = task['prior'][0] == task['correct']
            right += ok
            trials += used
            wrong_to_right += ok and not first_ok
            right_to_wrong += first_ok and not ok
            if evaluator == 'self-tests' and first_failure(task, cand, tests) is None and not ok:
                fp += 1
        print('%-10s window=%d accuracy %.3f mean_trials %.2f wrong->right %3d right->wrong %3d false_pass %3d'
              % (evaluator, window, right / n, trials / n, wrong_to_right, right_to_wrong, fp))
    passing = [first_failure(t, t['prior'][0], s) is None for t, s in zip(tasks, suites)]
    bad_pass = sum(p and t['prior'][0] != t['correct'] for p, t in zip(passing, tasks))
    print('first attempt: self-tests pass %d, of which hidden-wrong %d (P(wrong | pass) = %.3f)'
          % (sum(passing), bad_pass, bad_pass / sum(passing)))


if __name__ == '__main__':
    main()

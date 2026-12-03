"""Original synthetic workflow study. No language model or network is called.

Every 'model call' is a seeded random event with an assumed success rate, so the
program measures how workflow structure combines step reliabilities and call counts.
"""
import math
import random


def chain(rng, steps=4, p=0.95, gate_recall=0.0, retries=0):
    calls, ok = 0, True
    for _ in range(steps):
        for attempt in range(retries + 1):
            calls += 1
            good = rng.random() < p
            caught = (not good) and rng.random() < gate_recall
            if good or not caught or attempt == retries:
                break
        if not good:
            ok = False
            if caught:
                return False, calls, True
    return ok, calls, False


def route(rng, accuracy, routes=3, special=0.95, mismatch=0.5, unknown_rate=0.0, fallback=True):
    true = rng.randrange(routes)
    if rng.random() < unknown_rate:
        if not fallback:
            return None, 1
        return rng.random() < 0.80, 2
    label = true if rng.random() < accuracy else (true + rng.randrange(1, routes)) % routes
    return rng.random() < (special if label == true else mismatch), 2


def vote(rng, voters=5, p=0.7, shared=0.0):
    hard = rng.random() < shared
    yes = sum((rng.random() < p) and not hard for _ in range(voters))
    return yes > voters // 2


def evaluator_loop(rng, max_rounds, p_fix=0.4, false_pass=0.1, p0=0.3):
    good, calls = rng.random() < p0, 1
    for _ in range(max_rounds):
        calls += 1
        verdict = good or rng.random() < false_pass
        if verdict:
            return good, calls
        calls += 1
        good = rng.random() < p_fix
    return good, calls


def decompose(rng, mode, p=0.95, fixed=3, under=0.1, early_stop=0.05, max_iter=8):
    need = rng.randint(1, 6)
    if mode == 'fixed':
        planned, calls = fixed, fixed + 1
    elif mode == 'orchestrator':
        planned = need - 1 if rng.random() < under else need
        calls = planned + 2
    else:
        planned, calls = 0, 0
        while planned < max_iter:
            calls += 1
            planned += 1
            if planned >= need or rng.random() < early_stop:
                break
    done = min(planned, need) == need
    return done and all(rng.random() < p for _ in range(min(planned, need))), calls


def rate(results):
    return sum(results) / len(results)


def main(seed=0, n=20000):
    rng = random.Random(seed)
    print('items per experiment', n, 'seed', seed)
    for label, recall, retries in [('no gate', 0.0, 0), ('gate stops', 0.8, 0), ('gate + 1 retry', 0.8, 1)]:
        runs = [chain(rng, gate_recall=recall, retries=retries) for _ in range(n)]
        ok, flagged = rate([r[0] for r in runs]), rate([r[2] for r in runs])
        print('chain %-15s success %.4f  flagged %.4f  silent %.4f  calls/item %.3f' % (
            label, ok, flagged, 1 - ok - flagged, sum(r[1] for r in runs) / n))
    print('chain analytic: 0.95^4 = %.4f, silent with stop-gate 0.96^4-0.95^4 = %.4f, retry (0.95+0.05*0.8*0.95)^4 = %.4f'
          % (0.95 ** 4, 0.96 ** 4 - 0.95 ** 4, (0.95 + 0.05 * 0.8 * 0.95) ** 4))
    general = rate([rng.random() < 0.80 for _ in range(n)])
    print('single general prompt success %.4f' % general)
    for acc in (0.6, 0.7, 0.9):
        print('route accuracy %.1f success %.4f analytic %.4f' % (
            acc, rate([route(rng, acc)[0] for _ in range(n)]), acc * 0.95 + (1 - acc) * 0.5))
    print('route break-even accuracy (0.80-0.50)/(0.95-0.50) = %.4f' % ((0.80 - 0.50) / (0.95 - 0.50)))
    crashes = sum(route(rng, 0.9, unknown_rate=0.02, fallback=False)[0] is None for _ in range(n))
    print('route with 2%% unknown labels and no fallback: unhandled %d of %d' % (crashes, n))
    for shared in (0.0, 0.2):
        print('vote shared_hard=%.1f single %.4f majority-of-5 %.4f' % (
            shared, rate([vote(rng, voters=1, shared=shared) for _ in range(n)]),
            rate([vote(rng, shared=shared) for _ in range(n)])))
    print('vote analytic majority-of-5 at p=0.7: %.4f' % sum(
        math.comb(5, k) * 0.7 ** k * 0.3 ** (5 - k) for k in range(3, 6)))
    for mode in ('fixed', 'orchestrator', 'agent-loop'):
        runs = [decompose(rng, mode) for _ in range(n)]
        print('decompose %-12s success %.4f calls/item %.3f' % (
            mode, rate([r[0] for r in runs]), sum(r[1] for r in runs) / n))
    for rounds in (0, 1, 3, 10):
        runs = [evaluator_loop(rng, rounds) for _ in range(n)]
        print('evaluator-optimizer max_rounds=%2d quality %.4f calls/item %.3f' % (
            rounds, rate([r[0] for r in runs]), sum(r[1] for r in runs) / n))


if __name__ == '__main__':
    main()

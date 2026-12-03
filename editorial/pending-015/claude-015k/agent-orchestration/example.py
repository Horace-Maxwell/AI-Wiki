"""Original orchestration simulator with scripted workers; no LLM, tool or network is called.
Success probabilities are invented parameters, not measurements of any model."""
import random
import statistics

DURATION = {'plan': 1, 'search_a': 3, 'search_b': 2, 'search_c': 4, 'merge': 2, 'check': 1}
DEPENDS = {'plan': [], 'search_a': ['plan'], 'search_b': ['plan'], 'search_c': ['plan'],
           'merge': ['search_a', 'search_b', 'search_c'], 'check': ['merge']}
ORDER = ['plan', 'search_a', 'search_b', 'search_c', 'merge', 'check']


def makespan(time_of):
    finish = {}
    for task in ORDER:  # ORDER is a topological order of the DAG
        finish[task] = max((finish[d] for d in DEPENDS[task]), default=0) + time_of[task]
    return finish['check']


def run_step(rng, p, retries, detect, fallback_p=None):
    """Attempt one subtask; a checker catches a wrong result with probability detect.
    Returns (correct, worker attempts, checker calls)."""
    attempts = checks = 0
    for k in range(retries + 1):
        prob = fallback_p if (fallback_p is not None and k == retries) else p
        attempts += 1
        ok = rng.random() < prob
        if detect is None:
            return ok, attempts, checks
        checks += 1
        if ok or rng.random() >= detect:
            return ok, attempts, checks
    return False, attempts, checks


def simulate(trials, seed, p, retries, detect, hard=None, fallback_p=None):
    rng = random.Random(seed)
    wins, calls, spans = 0, [], []
    for _ in range(trials):
        good, used, time_of = True, 0, {}
        for task in ORDER:
            prob = 0.0 if task == hard else p
            ok, attempts, checks = run_step(rng, prob, retries, detect, fallback_p if task == hard else None)
            good &= ok
            used += attempts + checks
            time_of[task] = DURATION[task] * attempts
        wins += good
        calls.append(used)
        spans.append(makespan(time_of))
    return wins / trials, statistics.mean(calls), statistics.mean(spans)


def formula(p, retries, detect):
    if detect is None:
        return p ** len(ORDER)
    step = p * sum(((1 - p) * detect) ** j for j in range(retries + 1))
    return step ** len(ORDER)


def chat(max_turns, honour_stop_token):
    """Two scripted agents that keep thanking each other unless a stop token is honoured."""
    script = ['answer', 'TERMINATE', 'thanks', 'you are welcome']
    for turn in range(max_turns):
        message = script[min(turn, 1)] if honour_stop_token else script[2 + turn % 2]
        if honour_stop_token and message == 'TERMINATE':
            return turn + 1, 'stop_token'
    return max_turns, 'turn_cap'


if __name__ == '__main__':
    print('sequential time', sum(DURATION.values()), 'critical path', makespan(DURATION))
    settings = [('no check', 0.8, 0, None), ('perfect check, 2 retries', 0.8, 2, 1.0),
                ('90% check, 2 retries', 0.8, 2, 0.9)]
    for name, p, r, d in settings:
        rate, calls, span = simulate(20000, 11, p, r, d)
        print(f'{name}: formula {formula(p, r, d):.4f}, simulated {rate:.4f}, mean calls {calls:.3f}, '
              f'mean makespan {span:.3f}')
    for name, fb in (('same worker retries', None), ('fallback worker on last retry', 0.7)):
        rate, calls, span = simulate(20000, 12, 0.8, 2, 1.0, hard='search_c', fallback_p=fb)
        print(f'hard search_c, {name}: simulated {rate:.4f}, mean calls {calls:.3f}, mean makespan {span:.3f}')
    print('chat without stop token', chat(12, False), 'with stop token', chat(12, True))

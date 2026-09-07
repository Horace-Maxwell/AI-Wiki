from copy import deepcopy
from fractions import Fraction as F


def step(worker):
    state = worker['state']
    state['v'] = F(1, 2) * state['v'] + worker['rate'] * (1 - state['w'])
    state['w'] += state['v']
    state['age'] += 1
    worker['cost'] += 1


def loss(worker):
    return (worker['state']['w'] - 1) ** 2 / 2


def exploit(child, donor, factor=F(6, 5)):
    if not 0 < factor <= 2 or child is donor:
        raise ValueError('Choose a different donor and a factor in (0, 2].')
    child['state'] = deepcopy(donor['state'])
    child['rate'] = min(F(1, 2), donor['rate'] * factor)


def train(use_pbt=True):
    workers = [dict(id=i, rate=r, cost=0, state=dict(w=F(0), v=F(0), age=0))
               for i, r in enumerate((F(1, 20), F(1, 10), F(2, 5)))]
    for worker in workers:
        for _ in range(3):
            step(worker)
    first = deepcopy(workers)
    if use_pbt:
        best = min(workers, key=lambda w: (loss(w), w['id']))
        worst = max(workers, key=lambda w: (loss(w), -w['id']))
        exploit(worst, best)
    inherited = deepcopy(workers)
    for worker in workers:
        for _ in range(3):
            step(worker)
    return first, inherited, workers


if __name__ == '__main__':
    first, inherited, final = train()
    for worker in first:
        print('before', worker['id'], 'w', float(worker['state']['w']))
    print('copied velocity', float(inherited[0]['state']['v']), 'new rate', float(inherited[0]['rate']))
    for mode in (False, True):
        end = train(mode)[2]
        best = min(end, key=loss)
        print('pbt', mode, 'steps', sum(w['cost'] for w in end),
              'best w', float(best['state']['w']), 'loss', round(float(loss(best)), 12))

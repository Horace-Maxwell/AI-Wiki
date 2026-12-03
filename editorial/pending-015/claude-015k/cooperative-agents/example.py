"""Original contract-net toy: three cooperative scripted agents share six delivery tasks.
Agents and tasks lie on a line; no market data, learning model, network or LLM is used."""
import itertools
import random
import statistics

AGENTS, TASKS = 3, 6


def tour_cost(base, points):
    """Leave base, visit every point on a line and return: twice the covered span."""
    if not points:
        return 0
    return 2 * (max(base, *points) - min(base, *points))


def total_cost(bases, tasks, owner):
    return sum(tour_cost(bases[i], [tasks[t] for t in range(len(tasks)) if owner[t] == i]) for i in range(len(bases)))


def contract_net(bases, tasks):
    """Announce tasks in index order; every agent bids its marginal cost; lowest bid wins."""
    owner, messages = [None] * len(tasks), 0
    for t in range(len(tasks)):
        bids = []
        for i in range(len(bases)):
            mine = [tasks[s] for s in range(len(tasks)) if owner[s] == i]
            bids.append((tour_cost(bases[i], mine + [tasks[t]]) - tour_cost(bases[i], mine), i))
        owner[t] = min(bids)[1]
        messages += 1 + len(bases) + 1  # one broadcast announcement, all bids, one award
    return owner, messages


def improve(bases, tasks, owner, max_bundle):
    """Re-contract while moving one bundle of up to max_bundle tasks, all held by one agent,
    to another agent strictly lowers total cost. Returns the allocation and contracts signed."""
    owner, contracts = owner[:], 0
    while True:
        current, best = total_cost(bases, tasks, owner), None
        for size in range(1, max_bundle + 1):
            for bundle in itertools.combinations(range(len(tasks)), size):
                if best is None and len({owner[t] for t in bundle}) == 1:
                    for i in range(len(bases)):
                        trial = [i if t in bundle else owner[t] for t in range(len(tasks))]
                        if i != owner[bundle[0]] and total_cost(bases, tasks, trial) < current:
                            best = trial
                            break
        if best is None:
            return owner, contracts
        owner, contracts = best, contracts + 1


def optimum(bases, tasks):
    return min(total_cost(bases, tasks, list(o)) for o in itertools.product(range(len(bases)), repeat=len(tasks)))


def instance(seed):
    rng = random.Random(seed)
    return [rng.randint(0, 20) for _ in range(AGENTS)], [rng.randint(0, 20) for _ in range(TASKS)]


if __name__ == '__main__':
    bases, tasks = [8, 1, 16], [15, 11, 13, 1, 4, 5]
    owner, messages = contract_net(bases, tasks)
    print('worked instance bases', bases, 'tasks', tasks)
    print('contract net owner', owner, 'cost', total_cost(bases, tasks, owner), 'messages', messages)
    print('optimum cost', optimum(bases, tasks))
    for size in (1, 2):
        better, contracts = improve(bases, tasks, owner, size)
        print(f'bundle size <= {size}: owner {better}, cost {total_cost(bases, tasks, better)}, contracts {contracts}')
    print('move task 1 alone', total_cost(bases, tasks, [2, 2, 0, 1, 1, 1]),
          'move task 2 alone', total_cost(bases, tasks, [2, 0, 2, 1, 1, 1]),
          'then task 1', total_cost(bases, tasks, [2, 2, 2, 1, 1, 1]))
    stats = {'contract_net': [], 'single_transfers': [], 'bundles_up_to_two': []}
    optimal = {key: 0 for key in stats}
    extra = {'single_transfers': [], 'bundles_up_to_two': []}
    for seed in range(300):
        bases, tasks = instance(seed)
        best = optimum(bases, tasks)
        greedy, _ = contract_net(bases, tasks)
        results = {'contract_net': (greedy, 0)}
        results['single_transfers'] = improve(bases, tasks, greedy, 1)
        results['bundles_up_to_two'] = improve(bases, tasks, greedy, 2)
        for key, (owner, contracts) in results.items():
            cost = total_cost(bases, tasks, owner)
            stats[key].append(cost - best)
            optimal[key] += cost == best
            if key in extra:
                extra[key].append(contracts)
    for key in stats:
        print(f'{key}: optimal {optimal[key]}/300, mean excess {statistics.mean(stats[key]):.3f}, '
              f'max excess {max(stats[key])}')
    for key in extra:
        print(f'{key}: mean extra contracts {statistics.mean(extra[key]):.3f}, max {max(extra[key])}')
    print('messages per task with 3 agents', 1 + AGENTS + 1)

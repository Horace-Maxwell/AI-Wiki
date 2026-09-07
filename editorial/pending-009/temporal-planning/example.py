from dataclasses import dataclass
from itertools import product
from collections import Counter

@dataclass(frozen=True)
class Task:
    name: str
    duration: int
    resource: str
    after: tuple = ()

def validate(tasks, horizon, capacities):
    if type(horizon) is not int or not 0 <= horizon <= 12 or len(tasks) > 5:
        raise ValueError("teaching limits: at most 5 tasks and horizon 0..12")
    names = [t.name for t in tasks]
    if any(not isinstance(n, str) or not n for n in names) or len(set(names)) != len(names):
        raise ValueError("task names must be unique nonempty strings")
    if any(type(c) is not int or c < 1 for c in capacities.values()):
        raise ValueError("capacities must be positive integers")
    for t in tasks:
        if type(t.duration) is not int or t.duration < 1:
            raise ValueError("durations must be positive integers")
        if t.resource not in capacities or any(p not in names for p in t.after):
            raise ValueError("unknown resource or predecessor")

def feasible(tasks, starts, horizon, capacities):
    by_name = {t.name: t for t in tasks}
    if not isinstance(starts, dict) or set(starts) != set(by_name) or any(type(v) is not int for v in starts.values()):
        return False
    for t in tasks:
        s = starts[t.name]
        if type(s) is not int or s < 0 or s + t.duration > horizon:
            return False
        if any(s < starts[p] + by_name[p].duration for p in t.after):
            return False
    for tick in range(horizon):
        used = Counter(t.resource for t in tasks
                       if starts[t.name] <= tick < starts[t.name] + t.duration)
        if any(count > capacities[r] for r, count in used.items()):
            return False
    return True

def check_schedule(tasks, starts, horizon, capacities):
    validate(tasks, horizon, capacities)
    return feasible(tasks, starts, horizon, capacities)

def solve(tasks, horizon, capacities):
    validate(tasks, horizon, capacities)
    best = None
    domains = [range(horizon - t.duration + 1) for t in tasks]
    for values in product(*domains):
        starts = dict(zip((t.name for t in tasks), values))
        if not feasible(tasks, starts, horizon, capacities):
            continue
        finish = max((starts[t.name] + t.duration for t in tasks), default=0)
        if best is None or finish < best[0]:
            best = (finish, starts)
    return best

if __name__ == "__main__":
    tasks = [Task("A", 3, "machine"), Task("inspect-A", 2, "bench", ("A",)),
             Task("B", 4, "machine")]
    result = solve(tasks, 9, {"machine": 1, "bench": 1})
    print("makespan:", result[0])
    for task in tasks:
        start = result[1][task.name]
        print(task.name, start, start + task.duration)
    print("horizon 6:", solve(tasks, 6, {"machine": 1, "bench": 1}))

# Part 1: one synthetic intersection, three signal controllers (fixed-time,
# actuated, tabular Q-learning), scored on delay, throughput and queue length,
# then moved to a "real" intersection that discharges more slowly.
# Part 2: Braess's paradox on Roughgarden's four-node network, solved by
# letting drivers repeatedly switch to the currently fastest path.
import numpy as np

H_SIM, H_REAL = 2, 3  # seconds per departing car on green: simulator vs the field
LOST = 4  # yellow plus all-red seconds when the signal switches
MIN_G, MAX_G = 5, 40
T = 1800  # a half-hour episode, one-second steps


def demand(t, shift):  # arrival probability per second for (north-south, east-west)
    ns = 0.24 if t < T // 2 else 0.08
    return (ns, 0.32 - ns) if shift else (0.16, 0.16)


def run(policy, seed, headway=H_SIM, shift=True, learn=None):
    rng = np.random.default_rng(seed)
    q = [0, 0]
    phase, dur, lost, credit = 0, 0, 0, 0.0
    delay = served = qmax = 0
    waited, gap = 0, 0  # car-seconds and seconds since the last decision
    for t in range(T):
        p = demand(t, shift)
        for i in (0, 1):
            q[i] += rng.random() < p[i]
        if lost > 0:
            lost -= 1
            if lost == 0:
                phase, dur = 1 - phase, 0
        else:
            s = state(q, phase, dur)
            a = policy(q, phase, dur, t, s)
            if learn is not None:
                learn.step(s, a, -waited, gap)
                waited, gap = 0, 0
            if a == 1:
                lost, credit = LOST, 0.0
            else:
                dur += 1
                credit += 1 / headway
                if credit >= 1 and q[phase] > 0:
                    q[phase] -= 1
                    served += 1
                    credit -= 1
                credit = min(credit, 1.0)
        delay += q[0] + q[1]
        waited, gap = waited + q[0] + q[1], gap + 1
        qmax = max(qmax, q[0] + q[1])
    return delay / max(served, 1), served, delay / T, qmax


def state(q, phase, dur):  # (phase, green queue bin, red queue bin, green-time bin)
    b = lambda n: 0 if n == 0 else 1 if n <= 2 else 2 if n <= 6 else 3 if n <= 15 else 4
    return (phase, b(q[phase]), b(q[1 - phase]), min(dur // 10, 2))


def legal(dur, a):  # enforce minimum and maximum green
    if dur < MIN_G:
        return 0
    if dur >= MAX_G:
        return 1
    return a


# Webster-style fixed plan (Wei et al. 2020, Eq. 1-2) from the average demand,
# with peak-hour factor 1, target v/c 0.9 and 4 s lost per phase.
Vc = 0.32 * 3600  # sum of critical lane volumes, veh/h
cycle = 2 * LOST / (1 - Vc / (3600 / H_SIM * 0.9))
green = (cycle - 2 * LOST) / 2


def fixed(q, phase, dur, t, s):
    return legal(dur, int(dur >= round(green)))


def actuated(q, phase, dur, t, s):  # gap-out: switch when the green queue empties
    return legal(dur, int(q[phase] == 0 and q[1 - phase] > 0))


class QAgent:
    def __init__(self, seed):
        self.Q = {}
        self.rng = np.random.default_rng(seed)
        self.prev = None
        self.eps = 0.2

    def act(self, q, phase, dur, t, s):
        qs = self.Q.setdefault(s, [0.0, 0.0])
        a = int(self.rng.random() < 0.5) if self.rng.random() < self.eps else int(qs[1] > qs[0])
        return legal(dur, a)

    def step(self, s, a, r, gap):  # Q-learning; r = -(car-seconds waited since last action)
        if self.prev is not None:
            ps, pa = self.prev
            target = r + 0.95 ** gap * max(self.Q.setdefault(s, [0.0, 0.0]))
            self.Q[ps][pa] += 0.1 * (target - self.Q[ps][pa])
        self.prev = (s, a)


agents = []
for seed in (7, 8, 9):  # three training runs that differ only in exploration noise
    agent = QAgent(seed)
    for ep in range(120):
        agent.prev = None
        run(agent.act, seed=1000 + ep, learn=agent)
    agent.eps = 0.0
    agents.append(agent)

print("fixed plan from Webster's formula: cycle %.1f s, %.1f s green per phase" % (cycle, green))
g = round(green)
print("run with %d s greens: each direction can discharge at most %.2f cars/s (peak demand 0.24)"
      % (g, g / (2 * (g + LOST)) / H_SIM))
print("Q-table entries after 120 simulated half-hours: %s" % [len(a.Q) for a in agents])
for label, h in [("simulator, 2 s per car", H_SIM), ("field, 3 s per car", H_REAL)]:
    print()
    print(label + " (20 test half-hours, demand shifts from north-south to east-west):")
    print("  %-11s %10s %11s %10s %10s" % ("controller", "delay/car", "throughput", "mean queue", "max queue"))
    pols = [("fixed-time", fixed), ("actuated", actuated)]
    pols += [("Q-learn #%d" % (i + 1), a.act) for i, a in enumerate(agents)]
    for name, pol in pols:
        r = np.array([run(pol, seed=5000 + k, headway=h) for k in range(20)])
        print("  %-11s %9.1fs %11.0f %10.1f %10.0f" % (name, *r.mean(0)))

print()
print("steady demand (0.16 cars/s each way, the plan's assumption), simulator:")
for name, pol in [("fixed-time", fixed), ("actuated", actuated)]:
    r = np.array([run(pol, seed=5000 + k, shift=False) for k in range(20)])
    print("  %-11s %9.1fs %11.0f %10.1f %10.0f" % (name, *r.mean(0)))

# ---------------- Part 2: Braess's paradox ----------------
# Edges s-v and w-t take x hours when a fraction x of drivers use them;
# s-w and v-t take 1 hour. The new link v-w takes 0 hours.
paths = {"s-v-t": ["sv", "vt"], "s-w-t": ["sw", "wt"], "s-v-w-t": ["sv", "vw", "wt"]}
cost = {"sv": lambda x: x, "vt": lambda x: 1.0, "sw": lambda x: 1.0,
        "wt": lambda x: x, "vw": lambda x: 0.0}


def path_times(flow, names):
    load = {e: sum(flow[p] for p in names if e in paths[p]) for e in cost}
    return {p: sum(cost[e](load[e]) for e in paths[p]) for p in names}


for names in (["s-v-t", "s-w-t"], ["s-v-t", "s-w-t", "s-v-w-t"]):
    flow = {p: 1.0 / len(names) for p in names}
    for k in range(1, 5001):  # method of successive averages
        times = path_times(flow, names)
        best = min(times, key=times.get)
        for p in names:
            flow[p] = (1 - 1 / (k + 1)) * flow[p] + (1 / (k + 1)) * (p == best)
    times = path_times(flow, names)
    avg = sum(flow[p] * times[p] for p in names)
    grid = np.linspace(0, 1, 201)
    best_avg = min(sum(f[p] * path_times(f, names)[p] for p in names)
                   for a in grid for b in grid if a + b <= 1
                   for f in [dict(zip(names, [a, b, 1 - a - b][:len(names)] if len(names) == 3 else [a, 1 - a]))])
    print()
    print("network with %d paths: equilibrium flows %s" % (len(names), {p: round(flow[p], 3) for p in names}))
    print("  equilibrium travel time %.3f h; best possible average %.3f h; ratio %.3f"
          % (avg, best_avg, avg / best_avg))

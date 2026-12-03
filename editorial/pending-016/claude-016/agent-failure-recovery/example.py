"""Synthetic failure-recovery simulations: backoff schedules, retry amplification,
contention with and without jitter, and a five-step booking job under four recovery
policies. Original toy code: no model, no network, no real payment or booking."""
import heapq
import math
import random

# ---------------------------------------------------------------- 1. schedules
BASE, CAP, TRIES = 0.1, 2.0, 6
caps = [min(CAP, BASE * 2 ** k) for k in range(TRIES)]
print('== 1. Backoff schedule, base 0.1 s, cap 2.0 s, 6 waits ==')
print('capped exponential waits:', [round(c, 2) for c in caps], 'sum', round(sum(caps), 2))
print('expected sum, full jitter  U(0, c_k):      ', round(sum(c / 2 for c in caps), 3))
print('expected sum, equal jitter c_k/2+U(0,c_k/2):', round(sum(0.75 * c for c in caps), 3))
rng = random.Random(7)
full = [rng.uniform(0, c) for c in caps]
prev, deco = BASE, []
for _ in range(TRIES):
    prev = min(CAP, rng.uniform(BASE, prev * 3))
    deco.append(prev)
print('one full-jitter draw (seed 7):', [round(x, 3) for x in full], 'sum', round(sum(full), 3))
print('one decorrelated draw:        ', [round(x, 3) for x in deco], 'sum', round(sum(deco), 3))

# ---------------------------------------------------------------- 2. amplification
print('\n== 2. Retry amplification: 3 attempts at every layer ==')
for layers in range(1, 6):
    print(f'{layers} layer(s): up to {3 ** layers} calls reach the bottom service')

# ---------------------------------------------------------------- 3. contention
def contention(strategy, n=50, max_tries=15, seed=0):
    """Slotted shared resource: a slot succeeds only if exactly one client tries in it.
    After a failure a client waits per strategy, plus U(0,3) slots of network noise."""
    r = random.Random(seed)
    heap = [(0, c) for c in range(n)]
    tries = [0] * n
    last_sleep = [1.0] * n
    calls = done = gave_up = 0
    finish = 0
    while heap:
        slot = heap[0][0]
        group = []
        while heap and heap[0][0] == slot:
            group.append(heapq.heappop(heap)[1])
        calls += len(group)
        if len(group) == 1:
            done += 1
            finish = slot
            continue
        for c in group:
            tries[c] += 1
            if tries[c] >= max_tries:
                gave_up += 1
                finish = slot
                continue
            k = tries[c] - 1
            ceiling = min(64.0, 1.0 * 2 ** k)
            if strategy == 'immediate':
                wait = 0.0
            elif strategy == 'exponential':
                wait = ceiling
            elif strategy == 'full jitter':
                wait = r.uniform(0, ceiling)
            elif strategy == 'equal jitter':
                wait = ceiling / 2 + r.uniform(0, ceiling / 2)
            else:
                wait = min(64.0, r.uniform(1.0, last_sleep[c] * 3))
                last_sleep[c] = wait
            heapq.heappush(heap, (slot + 1 + int(wait + 3 * r.random()), c))
    return calls, done, gave_up, finish


print('\n== 3. 50 clients contend for one slot-shared resource (mean of 20 seeds) ==')
print(f'{"strategy":<14}{"calls":>8}{"succeeded":>11}{"gave up":>9}{"slots until all settled":>25}')
for s in ['immediate', 'exponential', 'full jitter', 'equal jitter', 'decorrelated']:
    runs = [contention(s, seed=i) for i in range(20)]
    m = [sum(x[j] for x in runs) / 20 for j in range(4)]
    print(f'{s:<14}{m[0]:>8.1f}{m[1]:>11.1f}{m[2]:>9.1f}{m[3]:>25.1f}')

# ---------------------------------------------------------------- 4. booking job
STEPS = ['search', 'hold_seat', 'hold_room', 'charge', 'confirm']
EFFECT = {'hold_seat', 'hold_room', 'charge', 'confirm'}
UNDO = {'hold_seat': 'release_seat', 'hold_room': 'release_room', 'charge': 'refund'}
P_TRANSIENT, P_LOST_REPLY, P_CRASH, P_SOLD_OUT, MAX_TRIES = 0.15, 0.05, 0.05, 0.05, 4


def draw(*key):
    """Common random numbers: the same (job, step, call index) gives the same draw in every policy."""
    return random.Random(repr(key)).random()


def run_job(job, keys, checkpoint, compensate):
    effects = {}                 # step -> number of real side effects applied
    store = {}                   # idempotency key -> stored result
    calls = {s: 0 for s in STEPS}
    reached = {s: 0 for s in STEPS}
    sold_out = draw(job, 'sold') < P_SOLD_OUT
    saved = 0                    # checkpoint: index of the next step to run
    restarts = 0
    total_calls = 0
    while True:
        start = saved if checkpoint else 0
        crashed = failed = False
        for i in range(start, len(STEPS)):
            step = STEPS[i]
            ok = False
            for _ in range(MAX_TRIES):
                calls[step] += 1
                total_calls += 1
                key = (job, step)
                if keys and key in store:
                    ok = True                     # replay stored result, no new effect
                    break
                if step == 'hold_room' and sold_out:
                    failed = True                 # permanent: do not retry
                    break
                u = draw(job, step, calls[step])
                if u < P_TRANSIENT:
                    continue                      # failed before any effect
                if step in EFFECT:
                    effects[step] = effects.get(step, 0) + 1
                if keys:
                    store[key] = 'done'
                if u < P_TRANSIENT + P_LOST_REPLY:
                    continue                      # effect happened, reply lost
                ok = True
                break
            if failed or not ok:
                failed = True
                break
            saved = i + 1
            reached[step] += 1
            if i < len(STEPS) - 1 and draw(job, 'crash', step, reached[step]) < P_CRASH:
                crashed = True
                break
        if crashed:
            restarts += 1
            continue
        break
    undone = 0
    if failed and compensate:
        for step in reversed(STEPS):
            if step in UNDO and effects.get(step, 0) > 0:
                total_calls += 1
                undone += effects[step]
                effects[step] = 0
    success = not failed
    duplicates = sum(max(0, n - 1) for n in effects.values())
    leaked = 0 if success else sum(effects.get(s, 0) for s in UNDO)
    return success, duplicates, leaked, total_calls, restarts, undone


POLICIES = [('A retry, restart from step 1', False, False, False),
            ('B + idempotency keys', True, False, False),
            ('C + checkpoint resume', True, True, False),
            ('D + saga compensation', True, True, True)]
JOBS = 5000
print(f'\n== 4. Five-step booking job, {JOBS} synthetic jobs, same fault draws for every policy ==')
print(f'faults: transient {P_TRANSIENT}, reply lost after effect {P_LOST_REPLY}, crash after a step '
      f'{P_CRASH}, room sold out {P_SOLD_OUT}; at most {MAX_TRIES} tries per step')
print(f'{"policy":<31}{"success":>8}{"dup effects":>12}{"leaked":>8}{"calls/job":>10}{"restarts":>9}{"undone":>8}')
for name, keys, ckpt, comp in POLICIES:
    res = [run_job(j, keys, ckpt, comp) for j in range(JOBS)]
    succ = sum(r[0] for r in res) / JOBS
    dup = sum(r[1] for r in res)
    leak = sum(r[2] for r in res)
    calls = sum(r[3] for r in res) / JOBS
    rest = sum(r[4] for r in res)
    undone = sum(r[5] for r in res)
    print(f'{name:<31}{succ:>8.3f}{dup:>12d}{leak:>8d}{calls:>10.3f}{rest:>9d}{undone:>8d}')

q_plain = (P_TRANSIENT + P_LOST_REPLY) ** MAX_TRIES
q_keyed = P_TRANSIENT ** MAX_TRIES + P_TRANSIENT ** (MAX_TRIES - 1) * P_LOST_REPLY
print('\nstep fails all tries, no keys  (0.20^4):            ', round(q_plain, 6))
print('step fails all tries, with keys (0.15^4+0.15^3*0.05):', round(q_keyed, 6))
print('predicted job success, no keys  0.95*(1-q)^5:', round((1 - P_SOLD_OUT) * (1 - q_plain) ** 5, 4))
print('predicted job success, with keys 0.95*(1-q)^5:', round((1 - P_SOLD_OUT) * (1 - q_keyed) ** 5, 4))
print(f'binomial standard error at p=0.946, n={JOBS}:', round(math.sqrt(0.946 * 0.054 / JOBS), 4))

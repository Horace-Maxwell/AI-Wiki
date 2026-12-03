"""Original synthetic memory study. No language model, embedding model or network is used.

Part A scores a memory stream with recency, importance and relevance.
Part B compares a bounded message queue with recall search and an editable working context.
A paraphrased fact is understood while it is in context but is invisible to exact-key recall search.
"""
import math
import random
import re
from collections import Counter

STOP = {'the', 'a', 'is', 'at', 'in', 'to', 'of', 'on', 'for', 'and', 'this', 'with', 'now', 'will', 'be'}


def words(text):
    return Counter(w for w in re.findall(r'[a-z]+', text.lower()) if w not in STOP)


def cosine(a, b):
    dot = sum(a[k] * b[k] for k in a)
    na, nb = math.sqrt(sum(v * v for v in a.values())), math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


def minmax(xs):
    lo, hi = min(xs), max(xs)
    return [0.0 if hi == lo else (x - lo) / (hi - lo) for x in xs]


STREAM = [
    (2, 3, 'Weekly team meeting is in Room Birch on Thursday'),
    (5, 2, 'Bought coffee beans for the office kitchen'),
    (9, 6, 'Dana prefers short written summaries before meetings'),
    (20, 2, 'Watered the plants near the window'),
    (31, 8, 'Release deadline for the billing service is Friday'),
    (44, 2, 'Printer on floor two is out of toner'),
    (58, 7, 'Team meeting moved from Room Birch to Room Cedar starting this week'),
    (63, 2, 'Lunch order arrived late'),
    (77, 3, 'Read an article about meeting room booking software'),
    (90, 2, 'Cleaned the whiteboard in Room Birch'),
    (96, 4, 'Dana asked for the billing release checklist'),
]


def retrieve(query, now, weights, k=3, decay=0.995):
    q = words(query)
    rec = minmax([decay ** (now - t) for t, _, _ in STREAM])
    imp = minmax([i for _, i, _ in STREAM])
    rel = minmax([cosine(q, words(text)) for _, _, text in STREAM])
    a, b, c = weights
    scores = [a * r + b * m + c * v for r, m, v in zip(rec, imp, rel)]
    order = sorted(range(len(STREAM)), key=lambda j: (-scores[j], j))[:k]
    return [(STREAM[j][0], round(scores[j], 3)) for j in order]


def conversation(rng, n=48, keys=8):
    msgs, truth = [], {}
    fact_slots = sorted(rng.sample(range(n), 16))
    for t in range(n):
        if t in fact_slots:
            key = 'k%d' % (fact_slots.index(t) % keys)
            value = 'v%d' % rng.randrange(100)
            truth[key] = value
            paraphrased = rng.random() < 0.25
            msgs.append((t, 'fact', key, value, paraphrased))
        else:
            msgs.append((t, 'chat', None, None, False))
    return msgs, truth


def run(msgs, policy, capacity=12, warn=0.7, flush=0.5, miss_every=0):
    queue, recall, working, writes, seen = [], [], {}, 0, set()
    for m in msgs:
        queue.append(m)
        recall.append(m)
        if policy == 'working' and len(queue) >= math.ceil(warn * capacity):
            for item in queue:
                if item[1] == 'fact' and item[0] not in seen:
                    seen.add(item[0])
                    writes += 1
                    if miss_every and writes % miss_every == 0:
                        continue
                    working[item[2]] = item[3]
        if len(queue) >= capacity:
            queue = queue[int(flush * capacity):]
    return queue, recall, working


def answer(key, queue, recall, working, policy):
    in_queue = [m for m in queue if m[2] == key]
    if in_queue:
        return in_queue[-1][3]
    if policy == 'fifo':
        return None
    if policy == 'working' and key in working:
        return working[key]
    hits = [m for m in recall if m[2] == key and not m[4]]
    if not hits:
        return None
    return hits[0][3] if policy == 'recall-first-hit' else hits[-1][3]


def main(seed=0, trials=200):
    query = 'where is the team meeting this week'
    print('A: query at hour 100 =', repr(query))
    for name, w in [('equal', (1, 1, 1)), ('relevance_only', (0, 0, 1)), ('recency_only', (1, 0, 0)),
                    ('importance_only', (0, 1, 0))]:
        print(' ', name, retrieve(query, 100, w))
    print('  equal_weights_top1_if_now_is_hour_1000', retrieve(query, 1000, (1, 1, 1), k=1))
    rng = random.Random(seed)
    policies = ['fifo', 'recall-first-hit', 'recall-latest', 'working', 'working-missed']
    correct = {p: 0 for p in policies}
    missing = {p: 0 for p in policies}
    total = 0
    for _ in range(trials):
        msgs, truth = conversation(rng)
        for p in policies:
            base = 'working' if p.startswith('working') else p
            queue, recall, working = run(msgs, base, miss_every=4 if p == 'working-missed' else 0)
            replies = {k: answer(k, queue, recall, working, base) for k in truth}
            correct[p] += sum(replies[k] == v for k, v in truth.items())
            missing[p] += sum(r is None for r in replies.values())
        total += len(truth)
    print('B: conversations', trials, 'questions', total, 'capacity 12, warn at 70%, flush 50%')
    for p in policies:
        wrong = total - correct[p]
        print('  %-17s accuracy %.3f  no_answer %4d  stale_answer %4d' % (p, correct[p] / total, missing[p], wrong - missing[p]))


if __name__ == '__main__':
    main()

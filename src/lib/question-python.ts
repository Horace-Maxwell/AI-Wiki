import type { ExperimentId } from '../data/experiments';

/** Small independent programs for readers to change. Only the numeric slider
 * value is interpolated. The result with untouched code is checked in tests. */
export function questionPython(id: ExperimentId, n: number) {
  const programs: Record<ExperimentId, string> = {
    loop: `items = [2, 3, 5, 4, 6]
total = 0
for x in items[:${n}]:
    total += x
    print(x, total)
print(total)`,
    matrix: `x, y = 1, 1
s = ${n}
print(x + s*y, y)`,
    slope: `x = ${n}
h = 0.0001
def f(x):
    return x*x
print((f(x+h) - f(x-h)) / (2*h))`,
    base: `base = ${n} / 100
tp = 1000 * base * 0.90
fp = 1000 * (1-base) * 0.10
print(tp, fp, tp/(tp+fp))`,
    network: `from math import exp
w = ${n}
x = [1, 0.5]
h = [max(0, a*x[0] + b*x[1]) for a, b in
     [(w, 0.2), (-0.4, 0.4), (0.3, 1.2)]]
score = 1.1*h[0] - 0.7*h[1] + 0.9*h[2]
p = 1 / (1 + exp(-score))
loss = (p - 1)**2 / 2
slope = (p-1)*p*(1-p)*1.1*(h[0] > 0)
print(p, loss, slope)`,
    overshoot: `w = -1
rate = ${n}
for i in range(3):
    w -= rate * 2*w
    print(i+1, w)`,
    fit: `import numpy as np
fit = np.polynomial.Polynomial.fit(
    [8,12,16,20,24,28,32],
    [30,33,54,57,79,80,99], ${n})
pred = fit(np.array([10,14,18,22,26,30]))
print(np.mean(abs(pred-[29,45,52,69,76,93])))`,
    tree: `temperature = ${n}
cups = 40 if temperature < 20 else 80
print(cups)`,
    attention: `from math import exp
weights = [exp(x) for x in [0, ${n}, 0.5, 1]]
print([w/sum(weights) for w in weights])`,
    memory: `signal = 1
for i in range(5):
    signal *= ${n}
    print(i+1, signal)`,
    sample: `from math import exp
temperature = ${n}
p = [exp(z/temperature) for z in [2, 1, 0.5, 0]]
print([w/sum(p) for w in p])`,
    retrieve: `relevant = [1, 0, 1, 0, 0, 1, 0]
k = ${n}
hits = sum(relevant[:k])
print(hits / k, hits / sum(relevant))`,
    edge: `row = [0, 0, 0, 1, 1, 1, 1]
left = ${n}
right = left + 2
print(3 * (row[right] - row[left]))`,
    'sample-wave': `from math import cos, pi
rate = ${n}
alias = abs(5 - round(5/rate) * rate)
for i in range(rate + 1):
    t = i / rate
    print(round(cos(10*pi*t), 4),
          round(cos(2*pi*alias*t), 4))
print(alias)`,
    noise: `from math import sqrt, log, cos, pi
power, seed = ${n}, 1327
def uniform():
    global seed
    seed = (1664525*seed + 1013904223) % 2**32
    return (seed + 0.5) / 2**32
def pixel(i):
    x = 1 if abs(i%9-4)+abs(i//9-4) <= 3 else -1
    z = sqrt(-2*log(uniform())) * cos(2*pi*uniform())
    return sqrt(1-power)*x + sqrt(power)*z
image = [pixel(i) for i in range(81)]
print(image[40])`,
    distance: `from math import cos, radians
scores = [cos(radians(a - ${n})) for a in (8,56,85)]
print(scores)
print('ABC'[scores.index(max(scores))])`,
    route: `upper = ${n} + 2
lower = 3 + 4
print(min(upper, lower))`,
    reward: `discount = ${n}
now = 4
later = 8 * discount**3
print(now, later)`,
    control: `position = 0
for _ in range(8):
    error = 1 - position
    position += ${n} * error
    print(position)`,
    gene: `a, b = "11110000", "00001111"
cut = ${n}
child = a[:cut] + b[cut:]
print(child, child.count("1"))`,
    cache: `tokens = 2**${n}
layers, width, item_bytes = 8, 64, 2
for kv_heads in [8, 2, 1]:
    print(2*tokens*layers*kv_heads*width*item_bytes)`,
    tool: `k = ${n}
success = 1 - 0.5**k
expected = sum(0.5**i for i in range(k))
print(success, expected)`,
    batch: `items = ${n}
duration_ms = 4 + items
print(duration_ms, items*1000/duration_ms)`,
    budget: `parameters = ${n} * 10**9
tokens = 128 * 10**18 / parameters
print(tokens / 10**9)`,
    momentum: `beta = ${n}
v = 0
for g in [3, 1, -1, -1, -2]:
    v = beta*v + g
    print(g, v)
# Weight change at learning rate 0.1
print(v, -0.1*v)`,
    boxes: `shift = ${n}
overlap = max(0, 12-shift) * 8
union = 2*12*8 - overlap
iou = overlap / union
print(overlap, union, iou, int(iou > 0.5))`,
    smooth: `k = ${n}
counts = [5, 3, 0]
total = sum(counts) + k*len(counts)
print(*[(c+k)/total for c in counts])`,
    cutoff: `truth = [1, 0, 1, 0, 1, 1, 0, 0, 1]
flagged = truth[${n}-1:]
tp = sum(flagged)
print(tp, len(flagged)-tp, sum(truth)-tp,
      tp/len(flagged), tp/sum(truth))`,
    logic: `threshold = ${n}
for a in [0, 1]:
    for b in [0, 1]:
        print(a, b, int(a+b >= threshold))`,
    forecast: `days = [12, 14, 19, 17, 23]
k = ${n}
forecast = sum(days[-k:]) / k
print(forecast, abs(20-forecast))`,
    confound: `hard = ${n} / 100
A = 0.9 * 0.6 + 0.5 * 0.4
B = 0.95 * (1-hard) + 0.55 * hard
print(A, B)`,
    fair: `a = [1,2,2,3,4,4,5,6,7,8]
b = [1,2,3,4,5,5,6,7,8,9]
for group in [a, b]:
    flagged = sum(score >= ${n} for score in group)
    print(flagged/len(group))`,
  };
  return programs[id];
}

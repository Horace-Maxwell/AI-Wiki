/** Independent, editable Python. Inputs are bounded numeric controls from readFrame. */
const rand = `def random01():
    global seed
    seed = (1664525 * seed + 1013904223) % 2**32
    return seed / 2**32`;
const gaussian = `from math import log, sqrt, cos, pi
${rand}

def normal():
    radius = sqrt(-2 * log(max(random01(), 1e-12)))
    return radius * cos(2 * pi * random01())`;
const cloud = `seed = 19
${gaussian}

points = []
for i in range(45):
    group = i % 3
    x = (group - 1) * 1.8 + normal() / 2
    y = (1.5 if group == 1 else -0.7) + normal() / 2
    points.append((x, y, group))

def distance2(p, q):
    return (p[0]-q[0])**2 + (p[1]-q[1])**2`;
const normalize = `from math import exp, log, sqrt

def softmax(scores, temperature):
    top = max(scores)
    weights = [exp((s - top) / temperature) for s in scores]
    return [v / sum(weights) for v in weights]`;
const snippets: Record<string, [string, string]> = {
  projection: [
    'angle, y',
    `from math import radians, sin, cos, hypot
u = (cos(radians(angle)), sin(radians(angle)))
v = (2, y)
length = sum(x*d for x, d in zip(v, u))
p = [length*d for d in u]
residual = hypot(v[0] - p[0], v[1] - p[1])
print(length, residual)`,
  ],
  bayes: [
    'prior, false_alarm',
    `true = prior * 0.9
false = (1 - prior) * false_alarm
alerts = true + false
posterior = true / alerts
print(posterior, alerts)`,
  ],
  'gradient-descent': [
    'rate, x',
    `for step in range(20):
    slope = 2*x
    x = x - rate*slope
print(x, x*x)`,
  ],
  overfitting: [
    'degree, noise',
    `from math import sin
seed = 11
${gaussian}

data = []
for i in range(14):
    x = -1 + 2*i/13
    data.append((x, sin(3*x) + noise * normal()))

# Stabilized normal equations, with the target in the last column
n = degree + 1
matrix = []
for i in range(n):
    row = [sum(x**(i+j) for x, y in data) for j in range(n)]
    row[i] += 1e-7
    row.append(sum(y * x**i for x, y in data))
    matrix.append(row)

for i in range(n):
    pivot = max(range(i, n), key=lambda j: abs(matrix[j][i]))
    matrix[i], matrix[pivot] = matrix[pivot], matrix[i]
    matrix[i] = [v/matrix[i][i] for v in matrix[i]]
    for j in range(n):
        if j != i:
            f = matrix[j][i]
            matrix[j] = [a - f*b for a,b in zip(matrix[j], matrix[i])]

weights = [row[-1] for row in matrix]
def mse(pairs):
    errors = []
    for x, y in pairs:
        fit = sum(c * x**i for i, c in enumerate(weights))
        errors.append((y-fit)**2)
    return sum(errors) / len(errors)

xs = [-1 + 2*i/100 for i in range(101)]
print(mse(data), mse([(x, sin(3*x)) for x in xs]))`,
  ],
  search: [
    'count, weight',
    `blocked = [7,13,19,25,9,10,16,22,28,4][:count]
cost = {0: 0}
queue = [0]
seen = set()
def priority(cell):
    row, col = divmod(cell, 6)
    return cost[cell] + weight*(10-row-col)

while queue:
    queue.sort(key=priority)
    i = queue.pop(0)
    seen.add(i)
    if i == 35:
        break
    for j in (i-1, i+1, i-6, i+6):
        if not 0 <= j < 36 or j in blocked:
            continue
        if abs(j-i) == 1 and j//6 != i//6:
            continue
        if cost[i] + 1 < cost.get(j, 1000):
            cost[j] = cost[i] + 1
            seen.discard(j)
            if j not in queue:
                queue.append(j)
print(cost.get(35, -1), len(seen))`,
  ],
  minimax: [
    'first, reverse',
    `leaves = [first, 5, 6, 9, 1, 2, 0, -1]
visited = []

def score(values, maximize, low, high):
    if len(values) == 1:
        visited.append(values[0])
        return values[0]
    mid = len(values) // 2
    children = [values[:mid], values[mid:]]
    if reverse:
        children.reverse()
    best = -100 if maximize else 100
    for child in children:
        v = score(child, not maximize, low, high)
        if maximize:
            best = max(best, v)
            low = max(low, best)
        else:
            best = min(best, v)
            high = min(high, best)
        if high <= low:
            break
    return best

root = score(leaves, True, -100, 100)
print(root, len(visited), 8 - len(visited))`,
  ],
  resolution: [
    'case, rounds',
    `cases = [
    [(-1, 2), (1,), (-2,)],
    [(1, 2), (-1, 2), (1, -2), (-1, -2)],
    [(-1, 2), (1,)]
]
clauses = cases[case-1]
def expand(rows):
    found = []
    for i, left in enumerate(rows):
        for right in rows[i+1:]:
            for lit in left:
                if -lit not in right:
                    continue
                out = (set(left) - {lit}) | (set(right) - {-lit})
                if any(-x in out for x in out):
                    continue
                key = tuple(sorted(out))
                if key not in rows and key not in found:
                    found.append(key)
                    if not key:
                        return found
    return found

for step in range(rounds):
    new = expand(clauses)
    clauses += new
    if () in clauses or not new:
        break
print(int(() in clauses), len(clauses))`,
  ],
  constraints: [
    'fixed, excluded',
    `domains = [{fixed}, {1,2,3}-{excluded}, {1,2,3}]
while True:
    previous = [s.copy() for s in domains]
    for i in range(3):
        for j in range(3):
            if i != j:
                domains[i] = {x for x in domains[i]
                              if any(x != y for y in domains[j])}
    if domains == previous:
        break
print(sum(map(len, domains)), int(any(not s for s in domains)))`,
  ],
  knn: [
    'x_query, k',
    `${cloud}

data = [p for p in points if p[2] != 1]
ranked = sorted(data, key=lambda p: distance2(p, (x_query, 0.7)))
zeros = sum(p[2] == 0 for p in ranked[:k])
twos = k - zeros
print(0 if zeros >= twos else 2, zeros, twos)`,
  ],
  kmeans: [
    'k, steps',
    `${cloud}

centres = [points[i*11][:2] for i in range(k)]
def nearest(p):
    return min(range(k), key=lambda i: distance2(p, centres[i]))

for step in range(steps):
    assignments = [nearest(p) for p in points]
    for i in range(k):
        group = [p for p, j in zip(points, assignments) if j == i]
        if group:
            centres[i] = [sum(p[c] for p in group)/len(group) for c in (0,1)]
loss = sum(distance2(p, centres[nearest(p)]) for p in points)
print(loss, steps)`,
  ],
  'decision-tree': [
    'cut, flip',
    `labels = [int(i > 4) for i in range(10)]
if flip >= 0:
    labels[flip] = 1 - labels[flip]
def gini(values):
    if not values:
        return 0
    p = sum(values)/len(values)
    return 2*p*(1-p)
left = labels[:int(cut)+1]
right = labels[len(left):]
after = sum(len(side)*gini(side) for side in (left, right))/10
print(gini(labels), after, gini(labels)-after)`,
  ],
  svm: [
    'w2, bias',
    `${cloud}

hinge = 0
for x,y,label in points:
    if label == 1:
        continue
    sign = 1 if label == 2 else -1
    score = x + w2*y + bias
    hinge += max(0, 1-sign*score)
norm = sqrt(1+w2**2)
print(2/norm, hinge, norm**2/2 + hinge)`,
  ],
  backprop: [
    'w, x',
    `from math import tanh
def loss(weight):
    return (tanh(weight*x)-1)**2 / 2
prediction = tanh(w*x)
grad = (prediction-1) * (1-prediction**2) * x
h = 1e-5
numerical = (loss(w+h)-loss(w-h))/(2*h)
print(loss(w), grad, abs(numerical-grad))`,
  ],
  convolution: [
    'choice, centre',
    `kernels = [
    [[1, 0, -1]] * 3,
    [[1/9] * 3] * 3,
    [[0,-1,0],[-1,5,-1],[0,-1,0]]
]
kernel = kernels[choice]
pixels = [[1,1,0,0,0] for _ in range(5)]
pixels[2][2] = centre

def slide(row, column):
    return sum(kernel[i][j] * pixels[row+i][column+j]
               for i in range(3) for j in range(3))
out = [[slide(i,j) for j in range(3)] for i in range(3)]
for row in out:
    print(*row)
print(len(out), len(out[0]), 3*3)`,
  ],
  rnn: [
    'a, b',
    `from math import tanh
state = 0
inputs = [1,0,-1,1,0,-1,0,1]
for x in inputs:
    state = tanh(b*x + a*state)
print(state, len(inputs))`,
  ],
  attention: [
    'temperature, query',
    `${normalize}

V = [(1, 0), (0, 1), (1, 1)]
Q = K = V
scores = [sum(x*y for x, y in zip(Q[query], key)) / sqrt(2)
          for key in K]
weights = softmax(scores, temperature)
out = [sum(w * v[d] for w, v in zip(weights, V)) for d in range(2)]
print(sum(weights), *out)`,
  ],
  bpe: [
    'limit, example',
    `from collections import Counter
corpora = ['low low low lower lowest',
           'play played player playing', 'cat cats cat catch']
words = [list(w) + ['</w>'] for w in corpora[example].split()]

def merge(word, pair):
    result = []
    i = 0
    while i < len(word):
        if tuple(word[i:i+2]) == pair:
            result.append(''.join(pair))
            i += 2
        else:
            result.append(word[i])
            i += 1
    return result

used = 0
for _ in range(limit):
    pairs = Counter(pair for w in words for pair in zip(w, w[1:]))
    if not pairs:
        break
    best = min(pairs, key=lambda pair: (-pairs[pair], pair))
    words = [merge(w, best) for w in words]
    used += 1
print(sum(map(len, words)), used)`,
  ],
  sampling: [
    'temperature, k',
    `${normalize}

scores = [4,3,1,0,-1,-2]
p = softmax(scores[:k], temperature)
entropy = -sum(v*log(v) for v in p)
print(entropy, p[0])`,
  ],
  diffusion: [
    'alpha, seed',
    `${gaussian}

variance = 0.2*alpha + 1-alpha
noise = sqrt(1-alpha)
a = sqrt(alpha)
for i in range(90):
    mu = -2 if i % 2 else 2
    x0, y0 = mu + sqrt(0.2)*normal(), sqrt(0.2)*normal()
    x, y = a*x0 + noise*normal(), a*y0 + noise*normal()
    # The conditional mean uses the two posterior component weights.
    from math import tanh
    mean_x = 2*tanh(2*a*x/variance)
    denoised_x = mean_x + 0.2*a*(x-a*mean_x)/variance
    denoised_y = 0.2*a*y/variance
    if i == 0:
        print(x, y, denoised_x, denoised_y)
print(alpha, noise)`,
  ],
  embeddings: [
    'angle, k',
    `from math import cos, radians
angles = [0,35,85,155,215,275]
scores = [cos(radians(a-angle)) for a in angles]
top = sorted(range(len(scores)), key=lambda i: -scores[i])[:k]
print(*top)
print(scores[top[0]])`,
  ],
  bandits: [
    'epsilon, steps',
    `seed = 42
${rand}

probabilities = [0.2, 0.4, 0.7]
count = [0,0,0]
estimate = [0,0,0]
reward, regret = 0, 0
for t in range(steps):
    if t < 3:
        arm = t
    elif random01() < epsilon:
        arm = int(random01()*3)
    else:
        arm = estimate.index(max(estimate))
    win = int(random01() < probabilities[arm])
    count[arm] += 1
    estimate[arm] += (win-estimate[arm])/count[arm]
    reward += win
    regret += max(probabilities)-probabilities[arm]
print(reward, regret)`,
  ],
  qlearning: [
    'episodes, epsilon',
    `seed = 27
${rand}

q = [[0.0]*4 for _ in range(16)]
success = 0
for _ in range(episodes):
    s = 0
    for step in range(100):
        action = (int(random01()*4) if random01() < epsilon
                  else q[s].index(max(q[s])))
        r,c = divmod(s,4)
        row = min(3, max(0, r+[-1,0,1,0][action]))
        col = min(3, max(0, c+[0,1,0,-1][action]))
        new = row*4 + col
        target = 1 if new == 15 else -0.01 + 0.95*max(q[new])
        q[s][action] += 0.3*(target - q[s][action])
        s = new
        if s == 15:
            success += 1
            break
print(success, max(q[0]))`,
  ],
  causal: [
    'a, b',
    `# Equal group sizes. Column 0 is untreated, column 1 treated.
mix = [[a, 1-a], [1-a, a]]
def outcome(c, t):
    return 2*t + b*c
def mean(t):
    return sum(outcome(c,t)*mix[c][t] for c in (0,1))
observed = mean(1) - mean(0)
adjusted = sum(outcome(c,1)-outcome(c,0) for c in (0,1))/2
print(observed, adjusted)`,
  ],
  retrieval: [
    'threshold, k',
    `scores = [0.95,0.9,0.8,0.7,0.65,0.5,0.4,0.3,0.2,0.1]
relevant = [1,0,1,1,0,0,1,0,1,0]
chosen = [i for i,s in enumerate(scores) if s >= threshold][:k]
hits = sum(relevant[i] for i in chosen)
p = hits/len(chosen) if chosen else 0
r = hits/sum(relevant)
f1 = 2*p*r/(p+r) if p+r else 0
print(p,r,f1)`,
  ],
};
export function labPython(id: string, a: number, b: number, zh = false) {
  const [names, code] = snippets[id]!;
  const source = `${names} = ${a}, ${b}\n${code}`;
  if (!zh) return source;
  return source
    .replace(
      'Stabilized normal equations, with the target in the last column',
      '加稳定项的正规方程，目标放在最后一列',
    )
    .replace(
      'The conditional mean uses the two posterior component weights.',
      '利用两个分量的后验权重计算条件均值。',
    )
    .replace(
      'Equal group sizes. Column 0 is untreated, column 1 treated.',
      '两组人数相同。第 0 列未处理，第 1 列已处理。',
    );
}

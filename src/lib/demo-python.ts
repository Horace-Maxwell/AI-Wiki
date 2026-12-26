/** These programs run without network access. The data and slider choices
 * are frozen at open time, and any later edits belong to the Python cell. */
import {
  catPrompt,
  catRate,
  dotTrial,
  movesForX,
  noteOrder,
  pixelRows,
  puzzle,
  stencil,
  voters,
  type CatTrace,
} from './demo-calculations';
import { pageVectors, questions } from './assistant-examples';
import { pythonSnapshot } from './tiny-snapshot';

export function demoPython(id: string, at: number, trace: CatTrace, base: string) {
  const asPython = JSON.stringify;
  switch (id) {
    case 'train-gpt':
      return pythonSnapshot(base, trace.data, catPrompt, Array<number>(at).fill(catRate));
    case 'kv-cache':
      return `# 2 tensors (K and V), 8 layers, 64 values per head, 2 bytes per value
# K 和 V 两个张量，8 层，每头 64 个数，每个数占 2 字节
kv_heads = 8 // (2 ** ${at})
groups = [q * kv_heads // 8 for q in range(8)]
payload = 2 * 2048 * kv_heads * 8 * 64 * 2
print("Groups (zero-based)", groups)
print(payload / 2**20, "MiB")`;
    case 'code-review': {
      const { a, b } = dotTrial(at);
      return `a, b = ${asPython(a)}, ${asPython(b)}

def checked_dot(x, y):
    if len(x) != len(y):
        raise ValueError("different lengths")
    return sum(u * v for u, v in zip(x, y))

print("Unchecked", sum(x * y for x, y in zip(a, b)))
try:
    print("Checked", checked_dot(a, b))
except ValueError as error:
    print(type(error).__name__, error)`;
    }
    case 'transformer':
      return `from math import exp, sqrt
query = [1, ${(at - 4) * 0.5}]
keys = [[1, 1], [1, 2]]
values = [[2, 0], [1, 3]]

def dot(x, y):
    return sum(a * b for a, b in zip(x, y))

scores = [dot(query, k) / sqrt(2) for k in keys]
raw = [exp(s - max(scores)) for s in scores]
weights = [r / sum(raw) for r in raw]
output = [dot(weights, col) for col in zip(*values)]
print("Weights", weights)
print("Output", output)`;
    case 'backpropagation':
      return `stage = ${at}
x, w, v, target = 2, 0.5, 1.5, 2
h = x * w
prediction = h * v
loss = (prediction - target) ** 2
d_prediction = 2 * (prediction - target)
d_w = d_prediction * v * x
new_w = w - 0.05 * d_w
new_loss = (x * new_w * v - target) ** 2
lines = [h, prediction, loss, d_prediction, d_w, new_loss]
print("Stage", stage + 1, lines[stage])
print("New weight", new_w)
print("Loss", loss, "->", new_loss)`;
    case 'convolution':
      return `pixels = ${asPython(pixelRows)}
kernel = ${asPython(stencil)}
r, c = divmod(${at}, 3)
cut = [row[c:c+3] for row in pixels[r:r+3]]
for row in cut:
    print(row)
value = sum(cut[y][x] * kernel[y][x]
            for y in range(3) for x in range(3))
print("Output", value)`;
    case 'memory':
      return `steps = ${at}
def remember(keep):
    state = 1.0
    # No more input after the first one.
    # 最初的信号之后，所有输入都为零。
    for t in range(steps):
        state = keep * state + 0
    return state

print("Keep 0.5", remember(0.5))
print("Keep 0.9", remember(0.9))`;
    case 'classic':
      return `# Each row is (x, y, blue). Gold is 0.
# 每行依次是 x、y、是否为蓝色。金色记为 0。
points = ${asPython(voters)}
k = ${2 * at + 1}
near = sorted(points, key=lambda p: p[0]**2 + p[1]**2)
blue = sum(label for x, y, label in near[:k])
print("Nearest", near[:k])
print("Blue", blue, "Gold", k - blue)`;
    case 'search':
      return `# X maximizes, O minimizes. Empty squares are dots.
# X 取最大值，O 取最小值。点号表示空格。
start = "${puzzle}"
move = ${movesForX[at]}
lines = ["012","345","678","036","147","258","048","246"]
def play(board, i, side):
    return board[:i] + side + board[i+1:]

def minimax(board):
    for line in lines:
        cells = "".join(board[int(i)] for i in line)
        if cells == "XXX": return 1
        if cells == "OOO": return -1
    if "." not in board: return 0
    x_turn = board.count("X") == board.count("O")
    side = "X" if x_turn else "O"
    children = [play(board, i, side)
                for i, cell in enumerate(board) if cell == "."]
    scores = [minimax(child) for child in children]
    return max(scores) if x_turn else min(scores)

board = play(start, move, "X")
score = minimax(board)
print(board, "score for X", score)`;
    case 'rewards':
      return `gamma = ${at}/10
def discounted(rewards):
    return sum(r * gamma**t for t, r in enumerate(rewards))

now = discounted([4, 0, 0])
later = discounted([0, 0, 10])
print("Now", now, "Later", later)`;
    case 'generate':
      return `from math import cos, sin, pi, log, sqrt
# Use the same noise draw for each point at every slider position.
# 改变噪声强度时，每个点始终使用原来的随机数。
seed = 13
def uniform():
    global seed
    seed = (1664525 * seed + 1013904223) % 2**32
    return seed / 2**32

keep = 1 - ${at} / 12
strength, noise = sqrt(keep), sqrt(1 - keep)
points = []
for i in range(96):
    a = 2 * pi * i / 96
    r = sqrt(-2 * log(1 - uniform()))
    b = 2 * pi * uniform()
    x = 1.6 * strength * cos(a) + noise * r * cos(b)
    y = 1.6 * strength * sin(a) + noise * r * sin(b)
    points.append([x, y])
print("First dot", points[0])
print("Signal, noise", strength, noise)`;
    case 'retrieval':
      return `pages = ${asPython(pageVectors)}
q = ${asPython(questions[noteOrder[at]!])}
scores = [sum(a * b for a, b in zip(v, q)) for v in pages]
best = scores.index(max(scores))
# Known answers in this exercise. The fourth question has no source.
# 课程事先标出了证据。第四问没有来源。
support = ${noteOrder[at] === 3 ? 'None' : noteOrder[at]}
print("Scores", scores)
print("Best page (from 0)", best)
print("Supported?", best == support)`;
    case 'chance':
      return `spam = ${(at + 1) * 20}
flagged_spam = 0.90 * spam
false_alarms = 0.05 * (1000 - spam)
after = flagged_spam / (flagged_spam + false_alarms)
print("Spam, normal in flagged set", flagged_spam, false_alarms)
print("P(spam | flag)", after)`;
    case 'optimizers':
      return `steps = ${at}
def descend(rate):
    x = 2.0
    for step in range(steps):
        gradient = 2 * x
        x -= rate * gradient
    return x, x**2

print("Rate 0.12 (x, loss)", descend(0.12))
print("Rate 1.02 (x, loss)", descend(1.02))`;
    default:
      throw new Error('Unknown explainer');
  }
}

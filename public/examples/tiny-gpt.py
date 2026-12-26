"""A one-block word model in Python 3 + NumPy. No data files, GPU or downloads.
单层词级模型。先装好 NumPy 即可运行，无需数据文件、显卡或联网。
"""
import numpy as np

# 1. Each line is a sentence. The two held-out lines never supply gradients.
# 每行一句。最后两句留作验证，不参与求梯度。
train = "red ball rolls away\nblue ball rolls back\nred wheel rolls away\nblue wheel rolls back\nred car rolls away\nblue bus rolls back"
held_out = "red bus rolls away\nblue car rolls back"
prompt = "red ball rolls"
rates = [0.03] * 40

# 2. One word per token. The same marker starts and ends a line.
# 一个词对应一个编号。句首和句尾共用一个标记。
vocab = ["↵"] + list(dict.fromkeys(train.split()))
V, D, H, T = len(vocab), 8, 2, 9
S = D // H

def encode(text):
    return [0] + [vocab.index(word) for word in text.split()]

def sentences(text):
    return [encode(line) + [0] for line in text.splitlines() if line.strip()]

# The integer generator makes the initial matrices identical to the browser's.
# 用同一串整数，让 Python 和网页从完全相同的参数起步。
def initial():
    seed = 17
    def weight(n, m):
        nonlocal seed
        vals = []
        for _ in range(n * m):
            seed = (1664525 * seed + 1013904223) % 2**32
            vals.append((seed / 2**32 - 0.5) * 0.5)
        return np.array(vals).reshape(n, m)
    return [weight(V, D), weight(T, D), weight(D, D), weight(D, D),
            weight(D, D), weight(D, D), weight(D, 2*D), weight(2*D, D),
            weight(D, V)]

def softmax(x):
    e = np.exp(x - x.max(axis=-1, keepdims=True))
    return e / e.sum(axis=-1, keepdims=True)

def rms(x):
    return x / np.sqrt((x*x).mean(axis=-1, keepdims=True) + 1e-5)

def rms_backward(x, g):
    y = rms(x)
    return (g - y * (y*g).mean(axis=-1, keepdims=True)) / np.sqrt(
        (x*x).mean(axis=-1, keepdims=True) + 1e-5)

def heads(x):
    return x.reshape(-1, H, S).transpose(1, 0, 2)

def join(x):
    return x.transpose(1, 0, 2).reshape(-1, D)

# 3. For row i, -inf removes everything to the right of i before softmax.
# 先把每个位置右边的分数设成负无穷，再算权重。
def run(w, ids, targets=None, grad=None):
    E, P, Q, K, W, O, A, B, U = w
    n = len(ids)
    x = E[ids] + P[:n]
    h = rms(x)
    q, k, v = heads(h @ Q), heads(h @ K), heads(h @ W)
    scores = (q @ k.transpose(0, 2, 1)) / np.sqrt(S)
    weights = softmax(np.where(np.tri(n), scores, -np.inf))
    read = join(weights @ v)
    y = x + read @ O
    hidden = np.tanh(rms(y) @ A)
    state = y + hidden @ B
    logits = rms(state) @ U
    prob = softmax(logits)
    if targets is None:
        return prob[-1]

    # 4. Add the surprise of each observed next word, in nats.
    # 对每个实际出现的下一个词取负自然对数，再求和。
    rows = np.arange(n)
    loss = -np.log(prob[rows, targets]).sum()
    if grad is None:
        return loss

    # 5. Walk the same operations backwards. Add both residual paths.
    # 逆向走一遍计算。两条路径汇合处的梯度要相加。
    g = prob.copy()
    g[rows, targets] -= 1
    grad[8] += rms(state).T @ g
    gs = rms_backward(state, g @ U.T)
    grad[7] += hidden.T @ gs
    ga = (gs @ B.T) * (1 - hidden**2)
    grad[6] += rms(y).T @ ga
    gy = gs + rms_backward(y, ga @ A.T)
    grad[5] += read.T @ gy
    gr = heads(gy @ O.T)
    gv = weights.transpose(0, 2, 1) @ gr
    gw = gr @ v.transpose(0, 2, 1)
    gz = weights * (gw - (weights*gw).sum(axis=-1, keepdims=True))
    gq = gz @ k / np.sqrt(S)
    gk = gz.transpose(0, 2, 1) @ q / np.sqrt(S)
    gh = np.zeros_like(h)
    for i, a in enumerate([gq, gk, gv], 2):
        grad[i] += h.T @ join(a)
        gh += join(a) @ w[i].T
    gx = gy + rms_backward(x, gh)
    np.add.at(grad[0], ids, gx)
    grad[1][:n] += gx
    return loss

def batch(w, lines, grad=None):
    total = sum(run(w, line[:-1], line[1:], grad) for line in lines)
    count = sum(len(line)-1 for line in lines)
    if grad is not None:
        for g in grad:
            g /= count
    return total / count

# 6. One update per pass through the whole training set.
# 每读完全部训练句子，Adam 更新一次参数。
def fit(w, schedule, verbose=True):
    def zeros():
        return [np.zeros_like(x) for x in w]
    first, second = zeros(), zeros()
    examples, checks = sentences(train), sentences(held_out)
    for step in range(len(schedule)+1):
        grad = zeros()
        loss = batch(w, examples, grad)
        if verbose and (step % 10 == 0 or step == len(schedule)):
            val = batch(w, checks)
            print(f"step {step:3}   train {loss:.6f}   held-out {val:.6f}")
        if step == len(schedule):
            break
        for x, g, m, v in zip(w, grad, first, second):
            m[:] = 0.9*m + 0.1*g
            v[:] = 0.999*v + 0.001*g*g
            mu = m / (1 - 0.9**(step+1))
            nu = v / (1 - 0.999**(step+1))
            x -= schedule[step] * mu / (np.sqrt(nu) + 1e-8)
    return w

# 7. Read the probability of each continuation before choosing one.
# 先看下一个词的概率，再做选择。
def main():
    w = fit(initial(), rates)
    ids = encode(prompt)
    p = run(w, ids)
    print(prompt, "…")
    for i in np.argsort(-p)[:5]:
        print(f"{vocab[i]}  {p[i]:.4%}")
    while len(ids) <= T:
        choice = int(run(w, ids).argmax())
        if choice == 0:
            break
        ids.append(choice)
    print(" ".join(vocab[i] for i in ids[1:]))

main()

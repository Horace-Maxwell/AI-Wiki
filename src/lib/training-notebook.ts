import type { Locale } from './types';

/**
 * Split the tested NumPy program at complete Python definitions. The public
 * version and a learner's snapshot use exactly the same cells. The snapshot
 * only changes the four literal assignments produced by pythonSnapshot.
 */
export function trainingNotebook(program: string, locale: Locale) {
  const zh = locale === 'zh';
  const t = (en: string, cn: string) => (zh ? cn : en);
  const cells: {
    cell_type: 'markdown' | 'code';
    id: string;
    source: string;
    metadata: Record<string, never>;
    outputs?: never[];
    execution_count?: null;
  }[] = [];
  const md = (id: string, en: string, cn: string) =>
    cells.push({ id, cell_type: 'markdown', metadata: {}, source: t(en, cn).trim() });
  const py = (id: string, source: string) =>
    cells.push({
      id,
      cell_type: 'code',
      execution_count: null,
      outputs: [],
      metadata: {},
      source: source.trim(),
    });
  function part(start: string, end?: string) {
    const a = program.indexOf('\n' + start) + 1;
    const b = end ? program.indexOf('\n' + end, a) : program.length;
    if (a === 0 || b < a) throw Error('tiny-gpt.py section missing: ' + start);
    return program.slice(a, b);
  }
  const raw = String.raw;
  md(
    'intro',
    raw`# What will the next word be?

Can you change **one word** in a prompt and make a trained model choose a different ending? In the starter data, compare “red ball rolls” with “blue ball rolls”. Both end in “rolls”. A model that only looks one word back must give both prompts the same answer distribution.

You will train a one-block decoder on a CPU, in seven experiments. Use a Python 3 kernel with NumPy. The cells run without downloads. Start at the top, then run one cell at a time with **Shift + Enter**. Each check reports a number or stops at the first mismatch.

This file contains the sentences, prompt and update schedule. If you share it, those are shared too. The initial weights come from seed 17. An empty schedule means zero updates. To practice training from that point, set ` +
      '`rates = [0.03] * 40`' +
      raw` below and rerun everything.
`,
    raw`# 下一个词会是什么？

只换开头的**一个词**，能不能让模型改口？用默认语料时，比较 “red ball rolls” 和 “blue ball rolls”。两句都以 “rolls” 结尾。只看上一个词的模型，给出的下一个词的概率分布一定相同。

用 CPU 做七个小实验，亲手训练一个只有一层的解码器。选择装有 NumPy 的 Python 3 内核，从上往下按 **Shift + Enter**，每次运行一格。程序不需要联网。每次验算都会给出读数，发现不一致就停下。

这份文件含有语料、提示词和每一步的学习率。分享文件时，这些数据会一同发出。初始权重由种子 17 决定。学习率列表为空就表示还没更新过。想从这里开始训练，把下方代码改为 ` +
      '`rates = [0.03] * 40`' +
      raw`，再从头运行。`,
  );
  md(
    'data',
    raw`## 1. Hide a sentence, keep its words

The vocabulary comes only from the training lines. Validation lines reuse known words in new combinations. They measure transfer to these particular sentences. If you pick a stopping point by watching them, you need fresh data for a final test.

Read the four assignments. Each newline marks a sentence boundary. Each learning rate controls one update over all training sentences. Before running the cell, count the **different** training words. The printed vocabulary has one extra entry.`,
    raw`## 1. 留出整句话，保留其中的词

只用训练句建词表。验证句把模型见过的词重新组合，测的是它在这几句话上的表现。如果你根据验证结果来决定哪一步停，还需要一份没看过的数据做最后的测试。

先看四行赋值。换行表示一句结束。列表里的每个学习率对应一次更新，每次都用上全部训练句。运行前数一数训练数据里有多少个**不同的词**。打印出的词表会多一项。`,
  );
  py(
    'corpus',
    part('import numpy', '# 2.') +
      '\n' +
      part('# 2.', '# The integer') +
      raw`
examples, checks = sentences(train), sentences(held_out)
assert examples and checks
assert all(1 <= len(line)-1 <= T for line in examples + checks)
assert not set(map(tuple, examples)).intersection(map(tuple, checks))
print("V =", V, dict(enumerate(vocab)))
print("train / validation / updates", len(examples), len(checks), len(rates))
`,
  );
  md(
    'shift',
    raw`## 2. Make the answer key

A single marker ↵ serves as both start and end. For a sentence of $m$ words, the model makes $m+1$ predictions, including the final marker. The word “red” in the first row of the default target becomes the second input.

The hidden width is $D=8$. Each of $H=2$ heads handles $S=D/H=4$ coordinates. The position table has $T=9$ rows. $E$ and $U$ are separate input and output matrices. $Q,K,W,O$ project queries, keys, values and the joined heads. $A,B$ expand and contract the hidden width. With no biases or learnable normalization gains, the parameter count is

$$VD+TD+4D^2+2D^2+2D^2+DV=2VD+TD+8D^2.$$

With ten vocabulary entries, expect $744$. A new word adds one row to $E$ and one column to $U$. How many extra weights is that?`,
    raw`## 2. 让答案向左移一格

同一个标记 ↵ 既表示句首，也表示句尾。含 $m$ 个词的句子要预测 $m+1$ 次，最后还要猜句尾。默认数据里，第一行的答案 “red” 会成为第二行的输入。

隐藏宽度 $D=8$。一共 $H=2$ 个头，每个头管 $S=D/H=4$ 个坐标。位置表有 $T=9$ 行。输入矩阵 $E$ 和输出矩阵 $U$ 各有一套权重。$Q,K,W,O$ 分别负责查询、键、值和合并后的投影。$A,B$ 先把隐藏宽度翻倍，再把它缩回去。这里没有偏置，也没有可学习的归一化增益，所以参数个数是

$$VD+TD+4D^2+2D^2+2D^2+DV=2VD+TD+8D^2.$$

词表有十项时，结果应为 $744$。多一个词，$E$ 多一行，$U$ 多一列。总共多几个数？`,
  );
  py(
    'pairs',
    part('# The integer', 'def softmax') +
      raw`
line = examples[0]
ids, target = line[:-1], line[1:]
for i, (a, b) in enumerate(zip(ids, target)):
    print(i, vocab[a], "→", vocab[b])
w0 = initial()
for name, table in zip("EPQKWOABU", w0):
    print(name, table.shape, table.size)
N = sum(x.size for x in w0)
print("parameters", N, "     +1 word", 2*D)
assert N == 2*V*D + T*D + 8*D**2
`,
  );
  md(
    'causal',
    raw`## 3. Which earlier words get a vote?

Row $i$ must predict word $i+1$ using only positions through $i$. Start with $X=E[\mathrm{ids}]+P$. Scale each row by its root mean square, with a small stabilizer. The $j$th key receives score $s_{ij}$ and weight $a_{ij}$ in one head.

$$r(x)=\frac{x}{\sqrt{\mathrm{mean}(x^2)+10^{-5}}},\qquad s_{ij}=\frac{q_i k_j^\top}{\sqrt S}.$$

$$a_{ij}=\frac{\exp s_{ij}}{\sum_{k\leq i}\exp s_{ik}}\ (j\leq i),\qquad a_{ij}=0\ (j>i).$$

Setting forbidden scores to zero would leave $\exp(0)=1$. We use $-\infty$ before softmax. Check the triangular table. The row sums should equal one. Each printed table belongs to a different head. The last row can read the whole input. The first row has one choice.`,
    raw`## 3. 前面哪些词能投票？

第 $i$ 行要猜第 $i+1$ 个词，只能读到位置 $i$。从 $X=E[\mathrm{ids}]+P$ 开始。把每行除以加了稳定项的均方根。在一个头里，第 $j$ 个键得到分数 $s_{ij}$ 和权重 $a_{ij}$。

$$r(x)=\frac{x}{\sqrt{\mathrm{mean}(x^2)+10^{-5}}},\qquad s_{ij}=\frac{q_i k_j^\top}{\sqrt S}.$$

$$a_{ij}=\frac{\exp s_{ij}}{\sum_{k\leq i}\exp s_{ik}}\ (j\leq i),\qquad a_{ij}=0\ (j>i).$$

如果把禁止访问的分数设成零，$\exp(0)=1$ 仍会占一份。代码在 softmax 之前填入 $-\infty$。看两张三角表，每张对应一个头。每行加起来应为一。最后一行能看到全部输入，第一行只有一个选择。`,
  );
  py(
    'mask',
    part('def softmax', '# 3.') +
      raw`
E, P, Q, K, W, O, A, B, U = w0
n = len(ids)
x = E[ids] + P[:n]
h = rms(x)
q, k, v = heads(h @ Q), heads(h @ K), heads(h @ W)
scores = q @ k.transpose(0, 2, 1) / np.sqrt(S)
allowed = np.tri(n, dtype=bool)
alpha = softmax(np.where(allowed, scores, -np.inf))
assert np.all(alpha[:, ~allowed] == 0)
np.testing.assert_allclose(alpha.sum(axis=-1), 1)
for head in range(H):
    print("head", head + 1)
    for row in alpha[head]:
        print(" ".join("  ·  " if p == 0 else f"{p:5.3f}" for p in row))
print("row 0 if we set future scores to 0")
print(softmax(np.where(allowed, scores[0], 0))[0].round(3))
`,
  );
  md(
    'loss',
    raw`## 4. How expensive was the next word?

Each row reads a weighted sum of value vectors. Join the heads. Two residual additions preserve the incoming signal. The output is a vector of scores $z$, one per vocabulary entry.

$$Y=X+\mathrm{join}(\alpha v)O,\quad F=Y+\tanh(r(Y)A)B,\quad z=r(F)U.$$

If the right word has probability $p$, its cost is $-\ln p$ nats. Halve $p$ and the cost rises by $\ln 2$. For a mean cost $L$, perplexity is $\exp(L)$. A uniform guess over $V$ entries costs $\ln V$ nats. Check whether the **untrained** model beats that baseline. A lucky first line can hide a poor batch average. Compare both to the same baseline. Each prediction counts once, so long sentences contribute more terms.`,
    raw`## 4. 猜下一个词花了多少代价？

每行读出值向量的加权和，再把两个头拼起来。两次残差相加都保留一条直通路径。最后得到向量 $z$，词表每一项对应一个分数。

$$Y=X+\mathrm{join}(\alpha v)O,\quad F=Y+\tanh(r(Y)A)B,\quad z=r(F)U.$$

正确词的概率为 $p$，代价就是 $-\ln p$ 纳特。把 $p$ 减半，代价增加 $\ln 2$。平均代价为 $L$ 时，困惑度为 $\exp(L)$。在 $V$ 项里均匀猜一次，代价是 $\ln V$。对比一下，**还没训练**的模型能赢吗？第一句猜得准，整批平均下来可能还不如均匀猜。把两个结果都跟同一基线比较。求平均时按预测次数计数，长句贡献的项更多。`,
  );
  py(
    'surprise',
    raw`read = join(alpha @ v)
y = x + read @ O
hidden = np.tanh(rms(y) @ A)
state = y + hidden @ B
logits = rms(state) @ U
prob = softmax(logits)
p_right = prob[np.arange(n), target]
cost = -np.log(p_right)
for token, p, c in zip(target, p_right, cost):
    print(f"{vocab[token]:>12}    p={p:.6f}    −ln p={c:.6f}")
print("first line / uniform", cost.mean(), np.log(V))
print("perplexity", np.exp(cost.mean()))
`,
  );

  md(
    'backward',
    raw`## 5. Give one weight a nudge

Here is the whole forward pass again, this time with its reverse pass. The first cell checks the result against step 4 and then removes every future word in turn. Each prefix must give the same probabilities for its last row as the full sentence does at that position.

For one row, the loss is $\ln\sum_j e^{z_j}-z_t$, where $t$ is the right word. Its derivative is the probability minus an indicator. In the full batch, divide by the number $N_t$ of predictions.

$$\frac{\partial L}{\partial z_{ij}}=\frac{p_{ij}-\mathbf{1}[j=t_i]}{N_t}.$$

In the code, ` +
      '`g`' +
      raw` is the derivative before division. Follow it from the output $U$ into both residual paths. For attention, if $b_j$ is the derivative with respect to $a_j$ in a single row, the score derivative is $a_j(b_j-\sum_k a_k b_k)$. A masked entry has zero weight and zero score derivative. At the input, repeated words need every contribution added to the same embedding row. Look for ` +
      '`np.add.at`' +
      raw`.

Pick the largest absolute entry in each gradient table and verify it by changing one weight at a time. Both losses must use the **same original weights** apart from the signed nudge.

$$g_{\rm check}=\frac{L(w+\epsilon)-L(w-\epsilon)}{2\epsilon}.$$

A tiny $\epsilon$ can lose precision through subtraction. A large one measures a wider interval. Try three sizes. This checks nine coordinates. Other entries could still be wrong.`,
    raw`## 5. 轻轻拨动一个权重

下面再写一次完整的前向计算，这次接上反向传播。第一格先跟第 4 步核对，然后逐个截短句子。每段前缀最后一行的概率，必须与整句中相同位置的概率一致。

一行的损失为 $\ln\sum_j e^{z_j}-z_t$，其中 $t$ 是正确词。求导得到预测概率减去指示量。对整批取平均时，还要除以预测总数 $N_t$。

$$\frac{\partial L}{\partial z_{ij}}=\frac{p_{ij}-\mathbf{1}[j=t_i]}{N_t}.$$

代码里的 ` +
      '`g`' +
      raw` 还没做最后的除法。从输出矩阵 $U$ 沿着两条残差路径往回找。对一行注意力，若 $b_j$ 是对权重 $a_j$ 的导数，那么对分数的导数是 $a_j(b_j-\sum_k a_k b_k)$。遮住的位置权重为零，分数的导数也为零。回到输入端，同一个词出现多次，各次贡献都要加到同一行。找找 ` +
      '`np.add.at`' +
      raw` 在哪里。

每张梯度表选绝对值最大的那一项，试着一次只拨动一个权重。除了正负方向不同的微小变化，两次损失都要用**同一组原始权重**。

$$g_{\rm check}=\frac{L(w+\epsilon)-L(w-\epsilon)}{2\epsilon}.$$

$\epsilon$ 太小，两次相减会损失精度。太大，量到的就是较宽区间上的变化。试试三种步长。这里只抽查九个坐标，不能证明每个权重的梯度都对。`,
  );
  py(
    'reverse',
    part('# 3.', '# 6.') +
      raw`
np.testing.assert_allclose(run(w0, ids, target), cost.sum())
for j in range(n):
    np.testing.assert_allclose(run(w0, ids[:j+1]), prob[j], atol=1e-12)
grads = [np.zeros_like(w) for w in w0]
initial_loss = batch(w0, examples, grads)
token_count = sum(len(s)-1 for s in examples)
print("predictions", token_count, "  batch loss", initial_loss, "  uniform", np.log(V))
`,
  );
  py(
    'nudge',
    raw`def nudge(table, index, eps):
    old = table[index]
    try:
        table[index] = old + eps
        plus = batch(w0, examples)
        table[index] = old - eps
        minus = batch(w0, examples)
        return (plus - minus) / (2 * eps)
    finally:
        table[index] = old

print("absolute errors at 1e-2, 1e-5 and 1e-9")
for name, w, g in zip("EPQKWOABU", w0, grads):
    ij = np.unravel_index(np.argmax(abs(g)), g.shape)
    numeric = [nudge(w, ij, eps) for eps in (1e-2, 1e-5, 1e-9)]
    print(f"{name} {tuple(map(int, ij))} {g[ij]: .7f}",
          " ".join(f"{abs(a - g[ij]):.2e}" for a in numeric))
    np.testing.assert_allclose(numeric[1], g[ij], atol=2e-8, rtol=2e-5)
np.testing.assert_allclose(batch(w0, examples), initial_loss)
`,
  );
  md(
    'update',
    raw`## 6. When should we stop?

Adam averages each gradient and its square with different decay rates. Both moving averages start at zero. On the first step, dividing by $1-\beta$ cancels that initial shrinkage. For learning rate $\eta_1$, the first change of a single weight is therefore

$$\Delta w_1=-\eta_1\frac{g_1}{\sqrt{g_1^2}+10^{-8}}.$$

Check that change in the output matrix. Then compare training and validation loss across the actual schedule. Every call to ` +
      '`fit`' +
      raw` starts fresh moment estimates. To reproduce an earlier checkpoint, replay the schedule from the seed. Restarting Adam at each step would change the result.

With the starter data and 40 updates, training loss falls from about 0.488 to 0.381 between steps 20 and 40, while validation loss rises from about 0.748 to 0.963. Two validation sentences are a weak basis for a general rule. Run a different split before deciding how long to train.`,
    raw`## 6. 哪一步该停？

Adam 用两种衰减速度，分别平滑梯度和梯度的平方。两组平均值都从零开始。第一步时，除以 $1-\beta$ 恰好抵消起始时的缩小。若第一步的学习率是 $\eta_1$，单个权重的变化就是

$$\Delta w_1=-\eta_1\frac{g_1}{\sqrt{g_1^2}+10^{-8}}.$$

先核对输出矩阵中一个权重的变化。再按实际学习率列表，比较训练和验证损失。每次调用 ` +
      '`fit`' +
      raw` 都把动量统计重新归零。想回到以前的某一步，要从相同种子开始重放之前的更新。如果每一步都重启 Adam，结果就会变。

用默认数据训练 40 步。第 20 到 40 步之间，训练损失从约 0.488 下降到 0.381，验证损失却从约 0.748 升到 0.963。验证集只有两句话，难以据此推断一般规律。换一种划分，再决定训练多久。`,
  );
  py(
    'adam',
    part('# 6.', '# 7.') +
      raw`
if rates:
    index = np.unravel_index(np.argmax(abs(grads[-1])), U.shape)
    g1 = grads[-1][index]
    predicted = -rates[0] * g1 / (np.sqrt(g1**2) + 1e-8)
    measured = fit(initial(), rates[:1], verbose=False)[-1][index] - U[index]
    print("first update", tuple(map(int, index)), predicted, measured)
    np.testing.assert_allclose(predicted, measured, atol=1e-12)
trained = fit(initial(), rates)
print("final perplexity", np.exp(batch(trained, checks)))
`,
  );
  md(
    'output',
    raw`## 7. Change one clue

Look at the top five choices **before** taking the largest one. Greedy decoding always takes that largest entry. Sampling can give different words from the same distribution. Both stop on the sentence marker or when the context runs out.

The next cell replaces only the first word with another vocabulary entry. For the starter data it swaps red and blue. The total variation distance $d$ measures the size of the change across the entire distribution.

$$d(p,q)=\tfrac12\sum_j |p_j-q_j|.$$

A nonzero distance establishes sensitivity to that change. It cannot tell us which head carried the clue. To test the training effect, compare the distance before and after the updates. If the prompt is empty, type two or three words from the vocabulary into ` +
      '`prompt`' +
      raw` and run this cell again.`,
    raw`## 7. 只换一个线索

先看概率最高的五个候选，再取最大值。贪心解码每次都选概率最大的词。按概率抽样，即使分布不变也可能抽到别的词。两种做法遇到句尾标记或上下文用尽时都会停下。

下一格只把第一个词换成词表里另一个词。默认例子里用蓝色和红色互换。总变差距离 $d$ 衡量整个概率分布变了多少。

$$d(p,q)=\tfrac12\sum_j |p_j-q_j|.$$

距离非零表明模型对这次修改敏感。单凭这个结果看不出哪个头传递了线索。想知道训练起了什么作用，比较训练前后的距离。若提示词为空，给 ` +
      '`prompt`' +
      raw` 赋值，填入词表里的两三个词，再运行这一格。`,
  );
  py(
    'decode',
    raw`def top_words(model, prefix):
    p = run(model, encode(prefix))
    for i in np.argsort(-p)[:5]:
        print(f"{vocab[i]:>12} {p[i]:8.3%}  " + "▰" * round(28*p[i]))
    return p

def finish(model, prefix, sample=False):
    rng = np.random.default_rng(17)
    tokens = encode(prefix)
    while len(tokens) <= T:
        p = run(model, tokens)
        nxt = int(rng.choice(V, p=p) if sample else p.argmax())
        if nxt == 0:
            break
        tokens.append(nxt)
    return " ".join(vocab[i] for i in tokens[1:])

p_final = top_words(trained, prompt)
print("greedy", finish(trained, prompt))
print("sample", finish(trained, prompt, sample=True))
parts = prompt.split()
if parts and V > 2:
    a = parts[0]
    default_swap = {"red": "blue", "blue": "red"}
    other = default_swap.get(a)
    if other not in vocab:
        other = next(w for w in vocab[1:] if w != a)
    changed = " ".join([other] + parts[1:])
    print(prompt, "→", changed)
    for label, model in [("before", w0), ("after", trained)]:
        p = run(model, encode(prompt))
        q = run(model, encode(changed))
        print(label, "distance", 0.5*np.abs(p-q).sum(),
              "top words", vocab[p.argmax()], vocab[q.argmax()])
`,
  );
  md(
    'turn',
    raw`## Investigate the turning point

With the starter schedule, validation loss goes up between steps 20 and 40, even as the endings get easier. Which of the ten guesses got more expensive? Write down your prediction, then read one column at a time.

For a known target, the change in cost is

$$\Delta \ell_i=-\ln p_{\rm late}(t_i)+\ln p_{\rm early}(t_i)=\ln\frac{p_{\rm early}(t_i)}{p_{\rm late}(t_i)}.$$

A positive value means the model now puts **less** probability on the correct word. For another schedule this cell uses the halfway point and the final step.`,
    raw`## 找出曲线拐弯的原因

在默认设置下，从第 20 步到第 40 步，模型更会猜结尾，验证损失却上升了。十次预测里，究竟哪几次变贵了？先写下猜想，再一列一列看。

知道正确词后，代价的变化量是

$$\Delta \ell_i=-\ln p_{\rm late}(t_i)+\ln p_{\rm early}(t_i)=\ln\frac{p_{\rm early}(t_i)}{p_{\rm late}(t_i)}.$$

变化量为正，表示模型现在给正确词的概率**更低**。若换了学习率列表，下面的代码会比较中点和最后一步。`,
  );
  py(
    'breakdown',
    raw`early_step = len(rates) // 2
early_model = fit(initial(), rates[:early_step], verbose=False)
deltas = []
print("steps", early_step, "→", len(rates))
print("prefix                  target     p(early)   p(late)    Δ cost")
for sentence in checks:
    for pos in range(1, len(sentence)):
        prefix = sentence[:pos]
        target_id = sentence[pos]
        before = run(early_model, prefix)[target_id]
        after = run(trained, prefix)[target_id]
        delta = np.log(before) - np.log(after)
        deltas.append(delta)
        context = " ".join(vocab[i] for i in prefix)
        print(f"{context:23} {vocab[target_id]:10} {before:8.4f} {after:9.4f} {delta:+9.4f}")
difference = batch(trained, checks) - batch(early_model, checks)
print("mean change", round(float(np.mean(deltas)), 6))
np.testing.assert_allclose(np.mean(deltas), difference, atol=1e-12)`,
  );
  md(
    'diagnosis',
    raw`## Why the average rises

In the default run, **bus** after **red** falls from 7.85% to 1.73%. **Car** after **blue** falls from 7.77% to 1.80%. Training only paired bus with blue and car with red. The endings still improve. Across all ten guesses, the mean cost increases by about $0.214$ nats.

Now make a new split. Exchange the colours on the car and bus lines in **both** sets, keep the endings consistent with the colours, and run from the top. Which two combinations should get harder? Use the new measurements to check.

The tiny dataset was designed to make this conflict easy to see. These two sentences cannot establish a useful stopping rule for another dataset.`,
    raw`## 为什么平均损失上升了

默认实验中，**red** 后面接 **bus** 的概率从 7.85% 降到 1.73%，**blue** 后面接 **car** 从 7.77% 降到 1.80%。训练时，bus 只搭配过 blue，car 只搭配过 red。虽然结尾猜得更准，十次预测的平均代价仍增加了约 $0.214$ 纳特。

换一种划分。把训练集和验证集里 car 和 bus 所在句子的颜色**都**对调，结尾也跟着颜色改，再从头运行。你预计哪两个组合会变难？用新的测量结果检验。

这组小数据刻意放大了这个矛盾。仅凭这两句话，无法替其他数据集决定训练何时停止。`,
  );
  md(
    'practice',
    raw`## A final check

1. A new word increases the parameter count by 16. Can you explain why the position table stays the same?
2. In the reverse-pass cell, replace $-\infty$ with $0$ in the mask and run the prefix check. Which row breaks first?
3. Why can a choice depend on the first word even before training?

**Check your reasoning.** Each extra word gets eight input and eight output weights. Maximum length stays nine. With a zero future score, row zero typically already changes because extra keys take probability mass. A random initial attention head can mix in a different embedding. Only the before-and-after comparison addresses training.

This single-block exercise uses word IDs, a small context and full batches. It does not model instruction tuning, long-context efficiency or performance on an independent corpus.`,
    raw`## 最后自测

1. 词表多一项会增加 16 个参数。为什么位置表大小不变？
2. 在反向传播那一格，把遮蔽位置的 $-\infty$ 改成 $0$，再跑前缀检查。最早哪一行会出错？
3. 为什么还没训练，改第一个词就可能改变预测？

**核对思路。** 每个新词有八个输入权重和八个输出权重，最大长度仍是九。未来分数若填零，多出来的键会分走一部分概率，通常第零行就会改变。即使是随机初始化的注意力头，也可能混入不同的词向量。要判断训练的影响，还得比较前后两次结果。

这个单层实验使用词级编号、短上下文和整批更新。它不能说明指令微调、长上下文效率或模型在独立语料上的表现。`,
  );
  md('sources', '## Compare the originals', '## 对照原始资料');
  cells[cells.length - 1]!.source +=
    '\n\n' +
    [
      [
        'Vaswani et al. (2017), §3.2',
        'https://arxiv.org/pdf/1706.03762v5#page=4',
        t('Attention and masking', '注意力和遮蔽'),
      ],
      [
        'Zhang & Sennrich (2019), §3',
        'https://arxiv.org/pdf/1910.07467#page=3',
        t('RMS scaling, here without a learned gain', '均方根缩放，本例省略可学习增益'),
      ],
      [
        'Kingma & Ba (2014), Algorithm 1',
        'https://arxiv.org/pdf/1412.6980#page=2',
        t('Adam moment corrections', 'Adam 的偏差修正'),
      ],
      [
        'Karpathy (2026), microgpt',
        'https://karpathy.github.io/2026/02/12/microgpt/',
        t(
          'Compare character tokens and scalar automatic differentiation',
          '对比字符级分词和标量自动微分',
        ),
      ],
    ]
      .map(([name, url, why]) => '- [' + name + '](' + url + ') · ' + why)
      .join('\n');
  return {
    nbformat: 4,
    nbformat_minor: 5,
    metadata: {
      kernelspec: { name: 'python3', display_name: 'Python 3', language: 'python' },
      language_info: { name: 'python' },
    },
    cells,
  };
}

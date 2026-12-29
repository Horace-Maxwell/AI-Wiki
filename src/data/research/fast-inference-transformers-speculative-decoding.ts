import { t, type Review } from './review';

export default {
  id: 'fast-inference-transformers-speculative-decoding',
  edition: 'ICML 2023 · PMLR 202',
  question: t(
    'If a fast writer makes mistakes, why do we ever keep its words?',
    '快手写的草稿会出错，为什么还能直接采用？',
  ),
  baseline: t(
    'A large model usually writes one token, appends it, then starts the next pass. Suppose a cheap model guesses seven tokens first. Now the large model knows the seven proposed prefixes and can score all of them in parallel. The hard part is deciding when to keep a guess without changing the odds.',
    '大模型通常写一个词元，接到末尾，再开始下一趟。如果小模型先猜出七个词元，大模型就知道了七段候选前缀，可以一起打分。难点在于哪些猜测可以留下，又不会改变抽样的概率。',
  ),
  mechanism: t(
    'At the same prefix, let p be the target distribution and q the draft. Accept a proposed token x with probability a(x). At the first rejection throw away the rest of the draft and sample a correction from the positive shortfall of q, normalized to sum to one. If all guesses pass, draw one bonus token from the target.',
    '对同一前缀，用 p 表示目标分布，q 表示草稿分布。以概率 a(x) 接受草稿给出的 x。第一次拒绝时，丢弃后续猜测，只保留 q 比 p 少给的概率，把这些缺口归一化后抽一个替代词元。全部通过就从目标分布多抽一个词元。',
  ),
  formula: String.raw`a(x)=\min\{1,p(x)/q(x)\},\quad p_{\rm fix}(x)\propto [p(x)-q(x)]_+`,
  walk: t(
    'For tea and coffee let q = (0.8, 0.2), p = (0.5, 0.5). Keep tea with probability 0.5/0.8 and always keep coffee. Accepted mass is (0.5, 0.2). The remaining 0.3 must all go to coffee. Drawing from p again would add 0.15 to tea and make it too frequent.',
    '假设候选只有茶和咖啡，q = (0.8, 0.2)，p = (0.5, 0.5)。茶以 0.5/0.8 的概率通过，咖啡总能通过。保留下来的概率质量为 (0.5, 0.2)。余下的 0.3 必须全给咖啡。若直接从 p 重抽，茶又分到 0.15，出现得就太多了。',
  ),
  experiment: t(
    'The authors timed T5-XXL (11 billion parameters) against its usual T5X decoding on one TPU v4, one request at a time. For WMT English-to-German translation the three greedy runs below each draft seven tokens. Switching T5-small from greedy to temperature 1 changes the sampling rule, with draft length still seven.',
    '作者用单块 TPU v4，每次处理一条请求，拿 110 亿参数的 T5-XXL 跟常规 T5X 解码计时对比。下面三行贪心解码都做 WMT 英译德，每次起草七个词元。把 T5-small 从贪心改成温度 1 的随机采样，草稿仍是七个词元。',
  ),
  comparison: {
    kind: 'reported',
    title: t('The best guesser can lose the race', '猜得更准，怎么反而慢了？'),
    metric: t('Wall-clock speedup', '实测加速比'),
    unit: '×',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Small, greedy', '小，贪心'), 3.4],
      [t('Base, greedy', '中，贪心'), 2.8],
      [t('Large, greedy', '大，贪心'), 1.7],
      [t('Small, T = 1', '小，温度 1'), 2.6],
    ],
    pair: [2, 0],
    at: t(
      'Table 2, EnDe. Each speedup is relative to standard decoding under its matching sampling rule. A difference of factors is not itself a speedup ratio.',
      '表 2，EnDe。每项都相对同一采样规则下的常规解码。两项加速倍数相减，得到的差不能当作倍数比。',
    ),
  },
  interpretation: t(
    'With greedy decoding, T5-large gets 0.82 acceptance against 0.75 for T5-small. Yet its own passes take time. Divide the speedups, 3.4/1.7 = 2. In this setting the smaller helper finishes in about half the time of the larger one.',
    '贪心解码时，T5-large 的草稿接受率为 0.82，T5-small 为 0.75。起草本身也要花时间。把两种方案的加速比相除，3.4/1.7 = 2。在这组条件下，用 T5-small 起草的总耗时约为用 T5-large 的一半。',
  ),
  caveat: t(
    'Exactness is about the output distribution for the chosen sampler. Different random draws can still produce different sentences. Extra arithmetic can help when memory traffic limits the run. On a busy device with little spare compute, checking tokens you then discard can hurt.',
    '精确性针对选定采样规则下的输出分布。换一组随机数，句子仍可能不同。若速度受内存搬运限制，多做些运算或许划算。设备算力已经吃紧时，验证一批最终丢弃的词元反而可能拖慢服务。',
  ),
  next: {
    title:
      'Unlocking Efficiency in Large Language Model Inference: A Comprehensive Survey of Speculative Decoding',
    url: 'https://arxiv.org/pdf/2401.07851v1',
    where: t('Xia et al., 2024, §§5.1–5.2', 'Xia 等，2024 年，第 5.1–5.2 节'),
    lesson: t(
      'Compare a separate helper with a model that drafts using parts of itself. In both cases ask how much time it spends drafting each token the verifier accepts.',
      '对照独立助手与复用模型自身部件起草的做法。两种都要问，为了让验证器收下一个词元，起草花了多少时间？',
    ),
  },
  checks: [
    [
      t('What if q never proposes a token that p wants?', '如果 q 从不提出 p 想要的某个词元呢？'),
      t(
        'That token can enter through the correction. The acceptance ratio is evaluated only for proposed tokens, where q(x) is positive.',
        '纠正时仍能抽中它。只有实际提出的词元才需要计算接受比，此时 q(x) 大于零。',
      ),
    ],
    [
      t(
        'Three guesses all pass. How many tokens can you append before the next round?',
        '三个猜测全部通过，下一轮之前能接上几个词元？',
      ),
      t(
        'Four if there is no stop condition. The verifier has also scored what follows the third guess. When p = q, rejection never occurs and the empty correction needs no normalization.',
        '若未触发停止条件，就是四个。验证器已经算出了第三个猜测之后的分布。若 p = q，永远不会拒绝，也无需把空缺口归一化。',
      ),
    ],
  ],
  locations: t(
    '§2 and Algorithm 1 for the correction. §3 for cost assumptions. §4.1 and Table 2 for the single-request measurements.',
    '纠正机制见第 2 节与算法 1。成本假设见第 3 节。单请求计时见第 4.1 节与表 2。',
  ),
} satisfies Review;

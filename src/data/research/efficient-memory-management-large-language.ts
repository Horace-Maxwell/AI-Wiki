import { t, type Review } from './review';

export default {
  id: 'efficient-memory-management-large-language',
  edition: 'SOSP 2023 · arXiv 2309.06180v1',
  question: t(
    'How does a slower attention kernel let a server finish more requests?',
    '注意力算得慢了一点，整台服务器怎么反而能接更多请求？',
  ),
  baseline: t(
    'Suppose a reply might reach 2,048 tokens, but stops after 90. Reserving a single long strip of memory leaves most of it idle. Even an oracle that knows the final length still has to find a big enough gap. The authors built several versions of Orca to separate the cost of guessing length from the cost of finding contiguous space.',
    '一条回复上限是 2,048 个词元，写到 90 个就停了。事先划出一整条连续空间，大半就会闲着。即使事先知道最终长度，还得找出足够长的空隙。作者实现了几种 Orca，把估错长度和寻找连续空间这两笔开销分开看。',
  ),
  mechanism: t(
    'A request owns a list of logical blocks. Its table maps them to physical blocks anywhere in the cache. The attention kernel follows those addresses in sequence order. Two candidate replies can point to the same prefix. If one writes into a shared, partly filled block, the system first gives it a private copy.',
    '每条请求有一串逻辑块。查它的块表，就能找到分散在缓存各处的物理块。注意力算子按序列顺序读这些地址。两个候选回答可以指向同一段前缀。要往两者共享且还没写满的块里续写时，系统先给写入方单独复制一块。',
  ),
  formula: String.raw`N=\left\lceil L/B\right\rceil,\qquad W=NB-L,\qquad 0\leq W<B`,
  walk: t(
    'For one sequence with L live tokens and B slots per block, N counts blocks and W counts empty slots. Let B = 4 and L = 9. We need three blocks, with three slots to spare. Token 10 uses one of those slots. Token 13 needs another block. This bound covers only the last block of a single unshared sequence.',
    '单条序列存了 L 个词元，每块有 B 个位置。N 是块数，W 是空位数。取 B = 4、L = 9，三块里还剩三个位置。第 10 个词元用掉一个空位，到第 13 个才要加块。这个上界只计算单条序列独占存储时末块的空位。',
  ),
  experiment: t(
    'The paper pairs OPT-13B, 66B and 175B with 1, 4 and 8 A100 GPUs respectively. It synthesizes Poisson arrivals from ShareGPT and Alpaca length distributions. For each request divide its end-to-end time by its output length, then average. At similar normalized latency, vLLM sustained 1.7–2.7 times the request rate of Orca (Oracle) on ShareGPT.',
    '论文分别用 1、4、8 张 A100 跑 OPT-13B、66B 和 175B。请求长度取自 ShareGPT 和 Alpaca 的分布，到达过程按泊松模型合成。先把每条请求的端到端时延除以它的输出长度，再取平均。在 ShareGPT 负载下，归一化时延相近时，vLLM 能维持的请求速率是 Orca（Oracle）的 1.7–2.7 倍。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How much of the cache holds live tokens?', '缓存里有多少空间存着有效词元？'),
    metric: t('KV cache occupancy by live tokens', '有效词元占 KV 缓存的比例'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Orca · Max', 'Orca · 预留上限'), 20.4],
      [t('Orca · Pow2', 'Orca · 二次幂'), 26.8],
      [t('Orca · Oracle', 'Orca · 已知长度'), 38.2],
      [t('vLLM', 'vLLM'), 96.3],
    ],
    pair: [2, 3],
    at: t(
      'Figure 2, PDF p. 2. Profiling from §6.2. The denominator is cache capacity, excluding model weights.',
      '图 2，PDF 第 2 页，取自第 6.2 节的测量。分母是缓存容量，模型权重不计入。',
    ),
  },
  interpretation: t(
    'Compared with Oracle the gain is 58.1 percentage points. More active requests can fit in the same cache and share the cost of reading model weights in a batch. The attention kernel itself took 20–26% longer than FasterTransformer in §7.1. This is a different comparison, timed at a different level.',
    '与 Oracle 相比多了 58.1 个百分点。同一块缓存容得下更多活跃请求，同批请求还能分摊读取模型权重的成本。在第 7.1 节，单看注意力算子，耗时比 FasterTransformer 多 20–26%。这里换了对照系统，也换了计时范围。',
  ),
  caveat: t(
    'Short sequences leave fewer opportunities to reclaim memory. A smaller block can shrink the unused tail but add table lookups. Neither occupancy nor request rate measures how fast a single user sees the first token. Recheck that latency under your own arrival pattern.',
    '序列很短时，可回收的空间较少。小块能减少尾部浪费，却可能增加查表次数。缓存占用和请求速率都不能回答一位用户要等多久才看到首个词元。需要按自己的到达模式另测。',
  ),
  next: {
    title: 'GQA · Ainslie et al. (2023)',
    url: 'https://aclanthology.org/2023.emnlp-main.298.pdf',
    where: t('Section 2, Figure 2. A parallel line of work.', '第 2 节图 2，同期的另一条思路。'),
    lesson: t(
      'GQA shares key and value heads across queries. That changes bytes per token. Paging changes where those bytes live. A serving system can use both.',
      'GQA 让多组查询共用键和值，改变每个词元要存多少字节。分页改变这些字节放在哪里。服务系统可以同时用两者。',
    ),
  },
  checks: [
    [
      t(
        'At B = 4, how many slots are empty for lengths 8 and 9?',
        'B = 4 时，长度 8 和 9 各空几个位置？',
      ),
      t(
        'Eight fills two blocks. Nine opens a third and leaves three slots. Step 9 costs a whole block even though it adds just one token.',
        '8 恰好填满两块。9 开了第三块，空三个位置。第 9 步只增加一个词元，却要分配一整块。',
      ),
    ],
    [
      t(
        'Can we multiply 96.3/38.2 by our current tokens per second?',
        '能把现在每秒生成的词元数直接乘以 96.3/38.2 吗？',
      ),
      t(
        'The ratio describes occupancy. Throughput also depends on batch size, kernel time, arrivals and where the system saturates. It needs a load test.',
        '这个比值描述空间利用率。吞吐量还取决于批大小、算子耗时、请求到达过程和系统在哪一步饱和，需要压测。',
      ),
    ],
  ],
  locations: t(
    'Figure 2 and §1, §§4.1–4.3, Table 1, §§6.1–6.3 and §§7.1–7.2. PDF pp. 2, 5–7 and 9–13.',
    '图 2 和第 1 节、第 4.1–4.3 节、表 1、第 6.1–6.3、7.1–7.2 节。PDF 第 2、5–7、9–13 页。',
  ),
} satisfies Review;

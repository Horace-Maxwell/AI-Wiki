import { t, type Review } from './review';

export default {
  id: 'flashattention',
  edition: 'NeurIPS 2022 · arXiv 2205.14135v1',
  question: t(
    'How can a GPU finish sooner by doing more arithmetic?',
    '多算一些，GPU 为什么反倒能提前完成？',
  ),
  baseline: t(
    'One implementation writes every query–key score to GPU memory, reads the scores for softmax, then writes the probabilities for another kernel to multiply by values. A long sequence makes each of those intermediate tables expensive to move. Can a small piece of fast memory replace those round trips?',
    '一种实现先把所有查询和键的分数写入 GPU 显存，再读出做 softmax，把概率写回，交给下一个内核去乘值向量。序列越长，中间表的搬运越贵。一小块片上高速存储能省掉哪些往返？',
  ),
  mechanism: t(
    'For one row keep its largest score m, a sum of exponentials ℓ and a weighted sum of values u. For a tile of scores s set the new maximum m′ to the larger of m and the tile maximum. Rescale old sums by r = exp(m − m′) before adding the tile. The output is u/ℓ. The paper stores a normalized output with equivalent rescaling. Backpropagation recomputes small tiles from the saved statistics.',
    '看一行，保留最大分数 m、指数和 ℓ、值向量的加权和 u。读到一块新分数 s 时，取 m 和块内最大值中较大的一个为 m′。先把旧和乘上 r = exp(m − m′)，再加新块。最后输出 u/ℓ。论文保存的是归一化后的输出，换算等价。反向传播时，用保存的统计量重算小块。',
  ),
  formula: String.raw`\ell'=r\ell+\sum_j e^{s_j-m'},\qquad u'=ru+\sum_j e^{s_j-m'}v_j`,
  walk: t(
    'Use scores [0, ln 2, ln 4] and values [1, 3, 8]. The first two terms give m = ln 2, ℓ = 1.5 and u = 3.5. The final score raises m, so halve both sums. Now ℓ = 1.75 and u = 9.75. Their ratio is 39/7, also the result of applying weights [1, 2, 4]/7 all at once.',
    '取分数 [0, ln 2, ln 4]，值为 [1, 3, 8]。前两项给出 m = ln 2、ℓ = 1.5、u = 3.5。最后一项抬高最大值，所以两个旧和都要减半。更新后 ℓ = 1.75、u = 9.75。相除得到 39/7，等于一次套用 [1, 2, 4]/7 的结果。',
  ),
  experiment: t(
    'Figure 2 isolates GPT-2 medium attention on an A100 with 64 sequences of length 1,024, 16 heads and width 64 per head. Forward plus backward used 75.2 instead of 66.6 GFLOPs. Reads and writes to high-bandwidth memory fell from 40.3 to 4.4 GB. Time fell from 41.7 to 7.3 ms. The block-size sweep times only the forward pass. For the whole-model chart, the authors ran mixed-precision GPT-2 small for 400,000 AdamW steps, effective batch 512, on eight 40 GB A100s. All three runs reached validation perplexity 18.2.',
    '图 2 在一张 A100 上单测 GPT-2 medium 的注意力。每批 64 条、每条长 1,024，16 个头，每头 64 维。前向加反向从 66.6 增至 75.2 GFLOPs，高带宽显存的读写量从 40.3 降至 4.4 GB，用时从 41.7 降至 7.3 毫秒。改变分块大小的实验只计前向。旁图比较完整的 GPT-2 small 训练，使用 8 张 40 GB A100、混合精度、AdamW、400,000 步和 512 的有效批大小。三种实现的验证困惑度都是 18.2。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How long did training take?', '整次训练要几天？'),
    metric: t('Elapsed days', '训练天数'),
    unit: '',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('Hugging Face', 'Hugging Face'), 9.5],
      [t('Megatron-LM', 'Megatron-LM'), 4.7],
      [t('FlashAttention', 'FlashAttention'), 2.7],
    ],
    pair: [1, 2],
    at: t(
      'Tables 2 and 4, Appendix E.2. GPT-2 small at 1K context. One random 0.5% of OpenWebText was held out across all runs.',
      '表 2、4 与附录 E.2。GPT-2 small，上下文 1K。同一次随机抽取 OpenWebText 的 0.5% 留作验证，各次共用。',
    ),
  },
  interpretation: t(
    'The isolated test ran about 5.71 times as fast. The training comparison against Megatron-LM gives 4.7/2.7 ≈ 1.74. The denominator now includes work outside attention. Even the model sizes differ between these tests. Neither ratio predicts the latency of a single generated token.',
    '单测约快到原来的 5.71 倍。整次训练与 Megatron-LM 相比是 4.7/2.7 ≈ 1.74 倍，分母里还包括注意力以外的工作。两项实验连模型大小都不同。两个倍数都不能用来预言生成一个词元的延迟。',
  ),
  caveat: t(
    'Dense attention still compares every allowed pair. “Exact” means the mathematical operation is preserved. Different summation orders can change the low bits. A block-sparse mask changes the set of pairs and needs a separate accuracy check.',
    '稠密注意力仍要比较每一对允许的位置。“精确”指保留了数学运算，求和顺序不同仍会改变浮点数的低位。若改用块稀疏掩码，参与的配对会变，准确率需另测。',
  ),
  next: {
    title: 'FlashAttention-2 · Dao (2023)',
    url: 'https://arxiv.org/pdf/2307.08691v1',
    where: t(
      'Sections 3.2–3.3, especially the forward-pass partition',
      '第 3.2–3.3 节，尤其是前向计算的分工',
    ),
    lesson: t(
      'Once traffic falls, ask who waits for whom. The second version parallelizes along sequence length and assigns different query rows to different warps so the forward pass avoids combining partial answers across warps.',
      '搬运量降下来后，再问谁在等谁。第二版沿序列长度并行，并把不同查询行分给不同线程束，前向时免去跨线程束合并部分答案。',
    ),
  },
  checks: [
    [
      t('What breaks if you rescale ℓ but forget u?', '只缩放 ℓ，忘了 u，哪里会错？'),
      t(
        'The numerator becomes 3.5 + 8 = 11.5. The ratio is 11.5/1.75. The old values have twice their intended weight because the two sums use different origins.',
        '分子变成 3.5 + 8 = 11.5，相除是 11.5/1.75。两边的基准不同，旧值的权重翻倍了。',
      ),
    ],
    [
      t('Would you always choose the largest tile that fits?', '只要装得下，就该选最大的块吗？'),
      t(
        'Larger tiles can cut memory traffic but leave less space for concurrent blocks. The middle panel of Figure 2 shows why it pays to time the intended shape on the target device.',
        '块越大，搬运量可能越少，但留给并行块的空间也越少。图 2 中图说明应在目标设备上用实际形状计时。',
      ),
    ],
  ],
  locations: t(
    'Section 3, Algorithm 1 and Figure 2, Tables 2 and 4, Appendix E.2 (PDF pp. 4–6, 8 and 26).',
    '第 3 节、算法 1、图 2、表 2 与 4、附录 E.2（PDF 第 4–6、8、26 页）。',
  ),
} satisfies Review;

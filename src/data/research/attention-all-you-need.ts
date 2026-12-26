import { t, type Review } from './review';

export default {
  id: 'attention-all-you-need',
  edition: 'arXiv 1706.03762v5 · NeurIPS 2017',
  fullText: 'https://arxiv.org/pdf/1706.03762v5',
  question: t('If eight heads help, why stop at eight?', '8 个头有用，为什么不再多加几个？'),
  baseline: t(
    'A recurrent translator passes a state along the sentence. A convolution can update many words together but needs repeated layers to connect distant words. Here a word can reach any permitted word in a single attention layer. The price is a score for every permitted pair.',
    '循环网络把状态沿着句子往后传。卷积能同时处理很多词，但相隔很远的词要经过多层才能碰面。注意力让一个词在一层内就能找到所有允许看的词，代价是每一对都要打分。',
  ),
  mechanism: t(
    'Each head projects the input into queries Q, keys K and values V. A query scores keys, then takes a weighted average of their values. The mask M adds zero where reading is allowed and negative infinity where it is forbidden. The decoder sees the full source and a shifted translation prefix. Only the latter needs the causal mask.',
    '每个头把输入投影成查询 Q、键 K 和值 V。查询给键打分，再按分数分配的权重对值求平均。掩码 M 在允许看的地方加零，禁止的地方加负无穷。解码器能看完整原文和错开一位的译文前缀。只有后者需要因果掩码。',
  ),
  formula: String.raw`\operatorname{softmax}_{\rm row}\!\left(\frac{QK^\top}{\sqrt{d_k}}+M\right)V`,
  walk: t(
    'Why the square root? Assume independent, centered coordinates with variance 1 in both vectors. The dot product sums dₖ independent products of variance 1. With 64 coordinates its standard deviation is 8. Dividing by 8 brings the scale back to 1 so a few large scores are less likely to swallow the probability mass. Learned features need not satisfy that assumption.',
    '为什么要开方？设两个向量的各个分量相互独立，均值为零，方差为 1。点积累加 dₖ 个相互独立、方差为 1 的乘积。若有 64 维，点积的标准差就是 8。除以 8 后，标准差回到 1，几个高分就不容易独占全部概率。实际学到的特征未必满足这个假设。',
  ),
  experiment: t(
    'The English-to-German run used about 4.5 million WMT 2014 sentence pairs. A batch held roughly 25,000 tokens per language. On 8 P100 GPUs the base model ran 100,000 updates in about 12 hours. The large run took 300,000 updates, about 3.5 days. Both decoded with beam width 4 and length penalty 0.6. The chart varies the heads in the base model on the development split. BLEU rewards overlap with human translations.',
    '英译德实验用了 WMT 2014 的约 450 万对句子。每批两种语言各约 25,000 个词元。在 8 张 P100 上，基础模型更新 100,000 步，约用 12 小时。大模型更新 300,000 步，约用 3.5 天。解码都用宽度为 4 的束搜索，长度惩罚系数为 0.6。图中只看基础模型在开发集上改变头数的结果。BLEU 衡量译文与人工参考译文的重合程度。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Same width, different ways to divide it', '总宽度不变，换个分法'),
    metric: t('Development BLEU', '开发集 BLEU'),
    unit: '',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('1 × 512', '1 × 512'), 24.9],
      [t('4 × 128', '4 × 128'), 25.5],
      [t('8 × 64', '8 × 64'), 25.8],
      [t('16 × 32', '16 × 32'), 25.8],
      [t('32 × 16', '32 × 16'), 25.4],
    ],
    pair: [0, 2],
    at: t(
      'Table 3, base and group A. Heads × key width on newstest2013, without averaging checkpoints.',
      '表 3 的基础行和 A 组。横杠旁是头数 × 每头键的维度。使用 newstest2013，未对检查点取平均。',
    ),
  },
  interpretation: t(
    'Moving from 1 to 8 heads adds 0.9 BLEU. Doubling to 16 leaves the printed score unchanged. The total width stays 512, so each extra head also narrows the representation inside a head. This experiment cannot tell us what would happen if each head kept all 64 dimensions.',
    '从 1 个头增至 8 个头，BLEU 增加 0.9。再翻倍至 16 个头，报告的分数没变。总宽度固定在 512，头越多，每个头能用的维度越少。这组实验回答不了每个头都保留 64 维时会怎样。',
  ),
  caveat: t(
    'Table 2 switches to the newstest2014 test set and averages the final 5 or 20 checkpoints for base and large respectively. The large model scored 28.4 against 26.36 for a convolutional ensemble. Subtracting the chart’s 25.8 from 28.4 would mix splits, model sizes and evaluation procedures. The French result even differs between table and prose in v5.',
    '表 2 换用 newstest2014 测试集，基础模型和大模型分别对最后 5 个和 20 个检查点取平均。大模型得 28.4，卷积集成得 26.36。若拿 28.4 减图里的 25.8，就混入了数据划分、模型大小和评测流程的变化。v5 的法语结果在表格和正文里甚至不一致。',
  ),
  next: {
    title: 'FlashAttention · Dao et al. (2022)',
    url: 'https://arxiv.org/pdf/2205.14135v1',
    where: t('Section 3, Algorithm 1', '第 3 节，算法 1'),
    guide: 'flashattention',
    lesson: t(
      'The equation specifies a result. It does not require storing a giant square of scores. FlashAttention visits blocks of keys and maintains a running normalization for each row. Ask which memory transfers disappear even though the same pairs are scored.',
      '公式规定结果，没要求把整张方形分数表存下来。FlashAttention 分块读取键，随时更新每一行的归一化量。每对词依然要打分，省下来的是哪些内存读写？',
    ),
  },
  checks: [
    [
      t(
        'A row scores 0, 0 and 9. The final position is hidden. What weights reach V?',
        '一行分数是 0、0、9，最后一格被遮住。V 得到哪些权重？',
      ),
      t(
        'The masked score becomes negative infinity before normalization. The two visible exponentials are both 1, so the weights are 0.5, 0.5 and 0. Zeroing the final weight after softmax without renormalizing would leave almost nothing.',
        '归一化前，最后的分数变成负无穷。两个可见项的指数都为 1，权重就是 0.5、0.5、0。若先做 softmax，再把末项清零却不重新归一化，前两项几乎分不到权重。',
      ),
    ],
    [
      t(
        'Can the decoder look at the final source word to predict its first output?',
        '预测第一个译文词时，能看原文的最后一个词吗？',
      ),
      t(
        'Yes. The encoder has already seen the source. The restriction protects future target words in decoder self-attention. For a live audio stream an unavailable source word would require a different constraint.',
        '能。编码器已经读完原文。限制的是解码器自注意力里的未来译文。如果改成实时语音，尚未说出的原文还得另加限制。',
      ),
    ],
  ],
  locations: t(
    'Sections 3.1–3.2 and footnote 4, Sections 5.1–5.2, 6.1–6.2 and Tables 2–3 (PDF pp. 3–5 and 7–9).',
    '第 3.1–3.2 节和脚注 4，第 5.1–5.2、6.1–6.2 节及表 2–3（PDF 第 3–5、7–9 页）。',
  ),
} satisfies Review;

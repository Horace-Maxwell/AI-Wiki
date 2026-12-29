import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'mathematics-statistical-machine-translation',
  edition: 'Computational Linguistics, 1993',
  question: t(
    'How does one English word turn into two French words?',
    '一个英语词怎么变成两个法语词？',
  ),
  baseline: t(
    'A bilingual transcript tells us which sentences translate each other. It rarely says which words correspond. If the French sentence contains ne and pas, both might come from a single English not. Counting only one-to-one matches loses that possibility.',
    '双语记录告诉我们哪两句话互为译文，却很少标明词与词的对应关系。法语句里的 ne 和 pas 可能都来自英语里的一个 not。只数一一对应的词会漏掉这种可能。',
  ),
  mechanism: t(
    'In Model 1 each French position j chooses an English position i uniformly, including a special empty source at i = 0. With English length l and fixed French length m, sum the lexical probabilities t over possible parents. Conditional independence turns a sum over whole alignments into a product of short sums. Normalize each row to get fractional counts for the next parameter update.',
    '模型 1 中，每个法语位置 j 均匀选择一个英语位置 i，也可以选 i = 0 的空源。英语长度为 l，固定法语长度 m，对可能的来源词求词汇概率 t 的和。条件独立性把枚举整句对齐的求和化成若干短和式的乘积。将各行归一化，就得到下轮参数更新用的分数计数。',
  ),
  formula: String.raw`\begin{aligned}P(f\mid e,m)&=\prod_{j=1}^m\frac{\sum_{i=0}^l t(f_j\mid e_i)}{l+1}\\P(a_j=i\mid f,e)&=\frac{t(f_j\mid e_i)}{\sum_{k=0}^l t(f_j\mid e_k)}\end{aligned}`,
  walk: t(
    'For one target word suppose the empty source and two source words assign it probabilities 0.1, 0.2 and 0.7. The last word receives 0.7 of a count. The probability of emitting this target before observing it was only 1/3. These answer different questions.',
    '假设空源和两个源词给某目标词的概率是 0.1、0.2 和 0.7。末词分得 0.7 次计数。观察之前生成这个目标词的概率却只有 1/3。它们回答的问题不同。',
  ),
  experiment: t(
    'The authors trained on 1,778,620 translation pairs from Canadian parliamentary records. Their later models introduce fertility, the number of target words attached to one source. Figure 15 assigns fertility two probability 0.735 for not. The adjacent column asks which French word might be produced.',
    '作者使用加拿大议会记录中的 1,778,620 对译文训练。后续模型引入繁衍率，即一个源词对应的目标词数。图 15 中 not 的繁衍率为二的概率是 0.735。旁边一列问的是可能生成哪个法语词。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'Which French words does the lexical table favor for “not”?',
      '词汇表中 not 更容易生成哪些法语词？',
    ),
    metric: t('Lexical probability', '词汇概率'),
    unit: '',
    precision: 3,
    direction: 'neutral',
    rows: [
      [t('rien', 'rien'), 0.011],
      [t('non', 'non'), 0.029],
      [t('pas', 'pas'), 0.442],
      [t('ne', 'ne'), 0.497],
    ],
    pair: [0, 3],
    at: t(
      'Figure 15, selected t(f given not) estimates, separate from fertility',
      '图 15，给定 not 的部分词汇概率估计，另列繁衍率',
    ),
  },
  interpretation: t(
    'The entries for ne and pas sum to 0.939. This concerns one lexical choice. Multiplying them by the fertility score alone would leave out the rest of a sentence alignment, including placement.',
    'ne 与 pas 合计 0.939，描述一次词汇选择。只将两者与繁衍率概率相乘会漏掉整句对齐中的其他因素，包括词序安排。',
  ),
  caveat: t(
    'Model 1 ignores order. Later distortion models address placement but still struggle with idioms and sparse inflections. An alignment example cannot establish translation quality for new speakers or languages.',
    '模型 1 忽略词序。后来的调序模型处理位置，但习语和罕见屈折变化仍棘手。一个对齐例子无法证明对新说话者或新语言的翻译质量。',
  ),
  next: {
    title: 'Neural Machine Translation by Jointly Learning to Align and Translate',
    url: 'https://arxiv.org/pdf/1409.0473v7',
    guide: 'neural-machine-translation-jointly-learning',
    where: t(
      'Neural machine translation with attention, Section 3.1',
      '注意力神经机器翻译，第 3.1 节',
    ),
    lesson: t(
      'Compare a posterior over hidden links with the attention weights used to build a context vector. Both distribute weight across positions. Their training objectives give those weights different meanings.',
      '把隐含连线的后验与构造上下文向量的注意力权重对照。两者都把权重分给各位置，但训练目标赋予它们不同含义。',
    ),
  },
  checks: [
    [
      t(
        'How many Model 1 alignments exist with two English words and three French words?',
        '两个英语词、三个法语词有多少种模型 1 的对齐？',
      ),
      t(
        'Each target has three choices including the empty source. Three independent choices give 27 assignments.',
        '每个目标有三个选项，包括空源。独立选择三次得到 27 种分配。',
      ),
    ],
    [
      t(
        'Is fertility two the probability that the pair is exactly ne and pas?',
        '繁衍率为二的概率等于恰好生成 ne 和 pas 的概率吗？',
      ),
      t(
        'It specifies only the number of children. Lexical choice and placement still have to be accounted for.',
        '它只规定子词数量。还要考虑词汇选择和位置安排。',
      ),
    ],
  ],
  locations: t(
    'Model 1 on pp. 8–11 of the PDF, Section 5 and Figure 15 on PDF p. 27.',
    'PDF 第 8–11 页模型 1、第 5 节与 PDF 第 27 页图 15。',
  ),
  model: trace(
    'experiment',
    t('Which source earns the fractional count?', '哪个来源能分到多少计数？'),
    t('Third likelihood', '第三项似然'),
    t(
      'One target and three candidate parents with uniform prior. The other two lexical probabilities stay at 0.1 and 0.2. Change the third. Each is from a separate conditional distribution.',
      '一个目标、三个候选来源，先验均匀。前两项词汇概率固定在 0.1 和 0.2，调第三项。三者来自不同的条件分布。',
    ),
    7,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    { label: t('Joint mass', '联合概率'), tex: String.raw`@x/3`, compute: (x) => x / 3 },
    {
      label: t('Target mass', '目标概率'),
      tex: String.raw`@a+0.3/3`,
      compute: (_x, a) => a + 0.3 / 3,
    },
    {
      label: t('Posterior share', '后验份额'),
      tex: String.raw`\frac{@a}{@b}`,
      compute: (_x, a, b) => a / b,
    },
  ),
} satisfies Review;

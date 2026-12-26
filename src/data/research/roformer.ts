import { t, type Review } from './review';

export default {
  id: 'roformer',
  edition: 'arXiv 2104.09864v5',
  fullText: 'https://arxiv.org/pdf/2104.09864v5',
  question: t(
    'How can two clock hands tell you the gap between two words?',
    '看两根指针，怎么知道两个词隔了多远？',
  ),
  baseline: t(
    'Imagine moving a sentence ten places to the right. The gap between “cat” and “sat” stays the same. A separate position vector added to every word changes both inputs. Could the matching operation itself remember their gap?',
    '把一句话整体往右挪十格。“小猫”和“坐下”之间的距离没变。若给每个词加上各自的位置向量，两边的输入都会变。能不能让匹配这一步直接用到它们的间距？',
  ),
  mechanism: t(
    'Take a query q and key k before encoding positions. Split their coordinates into pairs. In each plane rotate the query by m steps and the key by n, using the same angle per step in that plane. In the dot product the first rotation runs backwards. Only n − m steps survive. Other planes use other speeds.',
    '取还没加入位置信息的查询 q 和键 k，把坐标两两配对。在每个平面里，让查询转 m 步，键转 n 步。同一平面里每步角度相同。做点积时，第一个旋转要倒着走，最后只剩 n − m 步。换到另一个平面，转速也会变。',
  ),
  formula: String.raw`(R_mq)^\top(R_nk)=q^\top R_{n-m}k`,
  walk: t(
    'Use one plane, q = k = (1, 0) and a made-up rate of 60° per step. Positions 2 and 3 give a dot product of cos 60° = 0.5. Move to 12 and 13 and it stays 0.5. At positions 2 and 5 it becomes −1. Wait six steps and the hand returns to its start. One frequency alone confuses different gaps.',
    '只看一个平面，q = k = (1, 0)，为方便计算假设每步转 60°。位置 2 和 3 的点积是 cos 60° = 0.5。挪到 12 和 13 仍是 0.5。换成 2 和 5 就成了 −1。转六步指针会回到起点，光靠一个频率分不清某些间距。',
  ),
  experiment: t(
    'In CAIL2019-SCM the input is a triplet of case descriptions. Which of the last two is more similar to the first? Many descriptions run past 512 characters. The staged Chinese pretraining schedule had already included sequences up to length 1,536. Table 5 gives a validation and a test column. Here we use the test column and keep the input cutoffs visible.',
    'CAIL2019-SCM 每道题有三份案情描述，问后两份中哪份与第一份更相似。许多描述超过 512 字。中文分阶段预训练已包含最长 1,536 的序列。表 5 把验证集和测试集分列。这里选测试集一列，把截断长度留在行名里。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Who gets to read more of the case?', '谁能多看一段案情？'),
    metric: t('Test accuracy', '测试准确率'),
    unit: '%',
    precision: 2,
    direction: 'higher',
    rows: [
      [t('BERT 512', 'BERT 512'), 67.77],
      [t('WoBERT 512', 'WoBERT 512'), 68.1],
      [t('RoFormer 512', 'RoFormer 512'), 68.29],
      [t('RoFormer 1024', 'RoFormer 1024'), 69.79],
    ],
    pair: [2, 3],
    at: t(
      'Table 5, CAIL2019-SCM. The suffix gives the maximum input length, so two rows can expose different amounts of text.',
      '表 5，CAIL2019-SCM。行末数字为最大输入长度，两行读到的文字可能不同。',
    ),
  },
  interpretation: t(
    'At a cutoff of 512, RoFormer leads WoBERT by 0.19 points. Raising the cutoff within RoFormer gives a 1.50-point difference. Compare WoBERT 512 with RoFormer 1024 and both the model and the reading allowance change.',
    '统一截到 512，RoFormer 比 WoBERT 高 0.19 个百分点。只看 RoFormer，放宽截断长度后相差 1.50 个百分点。若拿 WoBERT 512 和 RoFormer 1024 比，模型和能读到的篇幅都变了。',
  ),
  caveat: t(
    'The identity holds for fixed q and k. Moving real words can change those vectors through context and masking. Rotations preserve length, but a dot product can rise again at a larger distance, as our clock showed. A relative phase gives no guarantee of useful attention at an unseen length.',
    '等式的前提是 q 和 k 固定。移动真实的词会改变上下文和遮罩，也可能改变这两个向量。旋转保长度，可指针转回来时，距离更远的点积也会回升。有相对相位，仍得实测模型在陌生长度上能否找到有用信息。',
  ),
  next: {
    title: 'Extending Context Window of Large Language Models via Positional Interpolation',
    url: 'https://arxiv.org/pdf/2306.15595v1',
    where: t('Chen et al., 2023, Figure 1 and §2', 'Chen 等，2023 年，图 1 和第 2 节'),
    lesson: t(
      'Fit twice as many positions into the original range by halving the index fed to each rotation. Adjacent positions now turn half as far. Read why the authors fine-tune after making this change.',
      '把传给旋转的下标减半，就能在原范围里塞下两倍的位置。现在相邻位置只转过原来一半的角度。看看作者改完之后为什么还做微调。',
    ),
  },
  checks: [
    [
      t('Swap m and n. Does the score always stay the same?', '交换 m 和 n，分数一定不变吗？'),
      t(
        'No. For q = (1, 0), k = (0, 1), rotating k by +90° gives −1, while −90° gives +1. Equal vectors in the clock example hid this asymmetry.',
        '不一定。取 q = (1, 0)、k = (0, 1)，将 k 转 +90° 得分 −1，转 −90° 得分 +1。指针例子用了相同向量，恰好看不出这种不对称。',
      ),
    ],
    [
      t(
        'Can doubling a context window be free in dense attention?',
        '稠密注意力的窗口翻倍，计算量会保持不变吗？',
      ),
      t(
        'No. With a full attention matrix, twice as many queries each see twice as many keys, giving four times the scores. RoPE changes the scores, not how many pairs there are.',
        '不会。对完整注意力矩阵，查询数翻倍，每个查询对应的键数也翻倍，分数总数变成四倍。RoPE 改变得分，配对数照旧。',
      ),
    ],
  ],
  locations: t(
    '§3.2, Eqs. 12–16 for rotations. §3.3 for properties. §4.5 and Tables 4–5 for pretraining and case matching. This is the 2023 revision of a 2021 preprint.',
    '第 3.2 节式 12–16 给出旋转，第 3.3 节讨论性质。预训练和案情匹配见第 4.5 节及表 4–5。这里读的是 2021 年预印本的 2023 年修订版。',
  ),
} satisfies Review;

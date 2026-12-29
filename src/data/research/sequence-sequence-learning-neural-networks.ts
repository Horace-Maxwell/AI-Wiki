import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'sequence-sequence-learning-neural-networks',
  edition: 'arXiv 1409.3215v3',
  fullText: 'https://arxiv.org/pdf/1409.3215v3',
  question: t(
    'Why read a sentence backwards before translating it forwards?',
    '为什么先倒着读，再正着翻译？',
  ),
  baseline: t(
    'Feed a sentence into a recurrent encoder and ask a second network for the translation one word at a time. The decoder starts only when the encoder finishes. In languages with similar word order, the first clue it needs may be the oldest thing the encoder read.',
    '把一句话送进循环编码器，再让另一个网络逐词翻译。编码器读完，解码器才开始。两种语言词序相近时，最先要用的线索可能恰好是编码器最早读到的内容。',
  ),
  mechanism: t(
    'An LSTM compresses the source into a fixed vector v. A second LSTM predicts the next token from v and the prefix, ending with a stop symbol. Train by maximizing the sum of log probabilities. During decoding a beam keeps several high-scoring partial strings. Reversing only the source shortens the path to early target words.',
    '一个长短期记忆网络（LSTM）将原句压成定长向量 v。第二个 LSTM 根据 v 和已有前缀预测下一词元，直到停止符。训练时最大化对数概率之和。解码时束搜索保留多个高分前缀。只倒转源句，通往早期目标词的路径就缩短了。',
  ),
  formula: String.raw`\begin{aligned}v&=\operatorname{LSTM}_{\rm enc}(x_n,\ldots,x_1)\\\log p(y\mid x)&=\sum_{t=1}^{m+1}\log p(y_t\mid v,y_{<t}),\quad y_{m+1}={\rm EOS}\\d_i^{\rm fwd}&=n,\qquad d_i^{\rm rev}=2i-1\end{aligned}`,
  walk: t(
    'Line up four input positions with four outputs, leaving out special symbols. Count steps from input i to output i. In forward order every gap is 4. After reversal the gaps are 1, 3, 5 and 7. The mean is unchanged, but the decoder gets a short first link.',
    '让四个输入位置与四个输出位置依次对应，忽略特殊符号。数输入 i 到输出 i 的步数。正序时距离都为 4。反序后是 1、3、5、7。平均值不变，但解码器得到了很短的第一条连线。',
  ),
  experiment: t(
    'In WMT 2014 English-to-French translation, reversing a single model’s source with beam width 12 raises BLEU from 26.17 to 30.59. The phrase-based baseline scores 33.30. The ensemble comparison below holds reversal and the five networks fixed.',
    '在 WMT 2014 英译法任务上，单模型束宽为 12 时，倒转源句让 BLEU 从 26.17 升至 30.59。短语基线为 33.30。下图固定倒序输入与五个网络的集成。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How much does a wider beam buy the same five models?',
      '同样五个模型，拓宽搜索束能多得多少？',
    ),
    metric: t('Translation BLEU', '翻译 BLEU'),
    unit: '',
    precision: 2,
    direction: 'higher',
    rows: [
      [t('Beam 1', '束宽 1'), 33.0],
      [t('Beam 2', '束宽 2'), 34.5],
      [t('Beam 12', '束宽 12'), 34.81],
    ],
    pair: [0, 2],
    at: t(
      'Table 1, ensemble of five reversed LSTMs, direct decoding',
      '表 1，五个倒序 LSTM 集成，直接解码',
    ),
  },
  interpretation: t(
    'The first extra slot buys 1.50 BLEU. Ten more add 0.31. Table 2 reaches 36.5 by rescoring a different system’s 1,000 candidates, a distinct search setup.',
    '多一个位置提升 1.50 BLEU。再多十个提升 0.31。表 2 的 36.5 来自重排另一系统的 1,000 个候选，搜索设置不同。',
  ),
  caveat: t(
    'The short-link argument is a possible explanation. Real alignments can cross, and reversal leaves the fixed-vector bottleneck in place. An 80,000-word target vocabulary also limits what the model can write.',
    '短连线是一种可能解释。真实对齐可能交叉，倒序也仍有定长向量瓶颈。80,000 词的目标词表还限制了模型能写出的内容。',
  ),
  next: {
    title: 'Neural Machine Translation by Jointly Learning to Align and Translate',
    url: 'https://arxiv.org/pdf/1409.0473v7',
    guide: 'neural-machine-translation-jointly-learning',
    where: t(
      'Attention-based translation, Section 3.1 and Figure 2',
      '注意力翻译，第 3.1 节与图 2',
    ),
    lesson: t(
      'Keep a separate annotation for each input location and let the decoder query them at each step. Compare this direct access with relying on the final encoder state for every output.',
      '每个输入位置保留独立注释，让解码器每步查询。将这种直接访问与所有输出都依赖编码器末状态的做法比较。',
    ),
  },
  checks: [
    [
      t(
        'Which input is farther from its output after reversal in the four-word example?',
        '四词例子中哪些输入倒序后离对应输出更远？',
      ),
      t(
        'The third and fourth now have gaps 5 and 7. Reversal redistributes distance across the sequence.',
        '第三、第四个词的距离变成 5 和 7。倒序重新分配了序列里的距离。',
      ),
    ],
    [
      t(
        'Can reranking recover a sentence absent from the candidate list?',
        '重排能找回候选表里没有的句子吗？',
      ),
      t(
        'A pure reranker only changes the order of the supplied strings. Its best possible translation is limited by that list.',
        '纯重排器只改变已有字符串的次序。最佳可选译文受限于候选表。',
      ),
    ],
  ],
  locations: t(
    'Section 3.3 on p. 4, Table 1 for direct decoding and Table 2 for rescoring on p. 6.',
    '第 4 页第 3.3 节与第 6 页直接解码的表 1、重排的表 2。',
  ),
  model: trace(
    'experiment',
    t('Whose path gets shorter when the source flips?', '源句倒转后谁的路径缩短了？'),
    t('Original position i', '原始位置 i'),
    t(
      'Place eight inputs and eight outputs in sequence. Match equal original positions and omit stop symbols. The forward gap is always 8.',
      '八个输入后接八个输出。按原始序号一一对应，忽略停止符。正序距离恒为 8。',
    ),
    1,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0],
    { label: t('Reversed slot', '倒序输入位置'), tex: String.raw`9-@x`, compute: (x) => 9 - x },
    { label: t('Output slot', '输出位置'), tex: String.raw`8+@x`, compute: (x, _a) => 8 + x },
    { label: t('Reversed gap', '倒序距离'), tex: String.raw`@b-@a`, compute: (_x, a, b) => b - a },
  ),
} satisfies Review;

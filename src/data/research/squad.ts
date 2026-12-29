import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'squad',
  edition: 'EMNLP, 2016',
  question: t('How wrong is an answer that includes one extra word?', '答案多写一个词，算错多少？'),
  baseline: t(
    'A system reads a paragraph and answers with a contiguous span from it. If the annotated answer is “Lake Victoria” and the prediction is “near Lake Victoria”, an exact string test rejects it. Token overlap gives partial credit. SQuAD reports both views.',
    '系统阅读一段话，从中摘出一段连续文字作答。若标注答案是“Lake Victoria”，预测为“near Lake Victoria”，完全匹配会判错，词元重合则给部分分数。SQuAD 同时报告这两种结果。',
  ),
  mechanism: t(
    'Normalize the English text, ignoring case, punctuation and articles. Count common tokens with multiplicity capped by the smaller count in the prediction and reference. Call that overlap m. For nonempty answers of lengths p and r, F1 reduces to twice the overlap divided by the total length. Take the best reference per question before averaging.',
    '规范化英文，忽略大小写、标点和冠词。重复词的重合数取预测和参考中较小的计数，再加总为 m。非空预测和参考长度为 p、r，F1 可化为两倍重合数除以总长。每题先取最匹配的参考，再跨题平均。',
  ),
  formula: String.raw`\begin{aligned}m&=\sum_v\min(C_{\rm pred}(v),C_{\rm ref}(v))\\P&=m/p,\quad R=m/r,\quad F_1=\frac{2m}{p+r}\\{\rm score}&=\frac1N\sum_{i=1}^{N}\max_j F_1(\hat a_i,a_{ij})\end{aligned}`,
  walk: t(
    'With two matched tokens out of a three-token prediction and a two-token reference, precision is 2/3, recall is 1 and F1 is 0.8. A second reference of “near Lake Victoria” would make the best match 1.',
    '预测三个词元，参考两个，重合两个。精确率为 2/3，召回率为 1，F1 为 0.8。若第二份参考恰是“near Lake Victoria”，最佳匹配就为 1。',
  ),
  experiment: t(
    'The first dataset contains 107,785 question–answer pairs on 536 Wikipedia articles. Table 5 compares systems with human agreement. Test exact match is 40.4% for logistic regression and 77.0% for humans. The corresponding token F1 scores are higher.',
    '初版数据包含 536 篇维基百科文章上的 107,785 组问答。表 5 将系统表现与人类一致性比较。测试集完全匹配率，逻辑回归为 40.4%，人类为 77.0%。对应的词元 F1 更高。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How far did a learned span selector get?', '学出来的片段选择器能做到哪一步？'),
    metric: t('Test token F1', '测试词元 F1'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Window + distance', '窗口加距离'), 20.0],
      [t('Logistic regression', '逻辑回归'), 51.0],
      [t('Human agreement', '人工一致性'), 86.8],
    ],
    pair: [0, 2],
    at: t(
      'Table 5, original SQuAD test F1, rightmost test column',
      '表 5，初版 SQuAD 最右测试 F1 列',
    ),
  },
  interpretation: t(
    'The learned selector improves on the window baseline by 31 points and trails human agreement by 35.8. The human number compares an answer with other annotators’ choices. It is sensitive to acceptable span boundaries.',
    '学习式选择器比窗口基线高 31 个点，距人类一致性还有 35.8 个点。人工分数是将一份答案与其他标注者的选择比较，因此会受可接受边界影响。',
  ),
  caveat: t(
    'The original questions were written to have answers in their passages. A high overlap score can hide a wrong relation or number. Refusing an unsupported question needs a different test.',
    '初版问题按段内有答案的方式编写。重合度很高也可能弄错关系或数字。拒答缺乏依据的问题需要另一种测试。',
  ),
  next: {
    title: 'BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding',
    url: 'https://aclanthology.org/N19-1423.pdf',
    guide: 'bert-pre-training-deep-bidirectional',
    where: t('BERT, Tables 2 and 3 on SQuAD 1.1 and 2.0', 'BERT 表 2 和表 3，SQuAD 1.1 与 2.0'),
    lesson: t(
      'A contextual encoder can score span starts and ends. In the later task it also needs a decision about whether any span is supported. Keep version labels when comparing results.',
      '上下文编码器可以为片段起止位置打分。后来的任务还要决定是否存在有依据的片段。比较结果时要保留版本号。',
    ),
  },
  checks: [
    [
      t(
        'Can two different normalized strings have F1 of one?',
        '规范化后的字符串不同，F1 能到一吗？',
      ),
      t(
        'Yes. Rearranging the same tokens preserves their counts. Exact match still tests order.',
        '可以。同一批词元重新排序不会改变计数。完全匹配仍会检查顺序。',
      ),
    ],
    [
      t('Why take the maximum before averaging?', '为什么先取最大值再平均？'),
      t(
        'Different annotators may give valid alternatives for one question. A prediction only needs to agree with one of them to earn full overlap credit.',
        '同一题的不同标注者可能给出多种合理答案。预测只需与其中一个一致就能得到全部重合分。',
      ),
    ],
  ],
  locations: t(
    'Section 1, Table 3, the metric definitions on p. 7 and Table 5 on p. 8.',
    '第 1 节、表 3、第 7 页指标定义与第 8 页表 5。',
  ),
  model: trace(
    'experiment',
    t('How much do extra tokens cost?', '多余词元会扣多少分？'),
    t('Extra tokens', '多余词元'),
    t(
      'Include both correct tokens and add unrelated tokens. No normalization removes them. Recall stays at 1 with this single reference.',
      '保留两个正确词元，再加无关词元。规范化不移除它们。只有一份参考，召回率始终为 1。',
    ),
    1,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0],
    { label: t('Prediction length', '预测长度'), tex: String.raw`2+@x`, compute: (x) => 2 + x },
    { label: t('Precision', '精确率'), tex: String.raw`2/@a`, compute: (_x, a) => 2 / a },
    {
      label: t('Token F1', '词元 F1'),
      tex: String.raw`\frac{2\cdot @b}{1+@b}`,
      compute: (_x, _a, b) => (2 * b) / (1 + b),
    },
  ),
} satisfies Review;

import { t, type Review } from './review';

export default {
  id: 'bert-pre-training-deep-bidirectional',
  edition: 'NAACL 2019 · ACL Anthology N19-1423',
  question: t(
    'How can a model read both directions without seeing the answer?',
    '左右都能看，模型怎么才不会偷看答案？',
  ),
  baseline: t(
    'Read “She left the bank …”. A word on the right, such as “river”, can change how you interpret “bank”. A reader that moves only left to right cannot use that clue at the position of “bank”. If we simply expose every word and ask for each word back, copying would do.',
    '读到“她离开了 bank …”，后面的 river 可能让你把 bank 理解为河岸。只从左往右读，读到 bank 的位置还用不上那条线索。如果把每个词都摆出来，要求模型原样填回去，它又可以靠抄写过关。',
  ),
  mechanism: t(
    'BERT selects positions and trains an encoder to recover the original WordPiece units from a corrupted sequence x̃. M is the set selected for prediction. Average the negative log probabilities at those positions. The original pretraining loss adds a second question, whether the second segment follows the first in the corpus (NSP).',
    'BERT 选出若干位置，让编码器根据改动过的序列 x̃ 猜回原来的 WordPiece 子词。M 表示被选中预测的位置，只对这些位置的负对数概率取平均。原版预训练还加了一道题，判断第二段是否在语料中紧跟第一段，简称 NSP。',
  ),
  formula: String.raw`L_{\mathrm{MLM}}=-\frac{1}{|M|}\sum_{i\in M}\log p_\theta(x_i\mid\tilde{x})`,
  walk: t(
    'Out of 1,000 eligible positions, expect about 150 targets. Roughly 120 get [MASK], 15 receive a random token and 15 keep the original. An unchanged target can indeed see its answer. The network receives no flag identifying that branch. All three branches count toward the loss. The other 850 positions still provide context.',
    '1,000 个候选位置里，预计约 150 个要预测。其中约 120 个换成 [MASK]，15 个换成随机词元，15 个保持原样。保持原样的目标确实看得到答案，不过网络没有收到标明这一分支的标签。三类都要算损失。其余 850 个位置仍提供上下文。',
  ),
  experiment: t(
    'The base encoder has 12 layers, width 768 and 12 heads. The authors used BooksCorpus and English Wikipedia. Appendix A.2 describes one million pretraining updates, batches of 256 sequences and 16 TPU chips for base. Most steps use length 128, the last 10% use 512. Table 5 fine-tunes the base variants for SQuAD 1.1, where the model marks an answer span in a passage.',
    '基础版编码器有 12 层，宽 768，12 个头。作者用了 BooksCorpus 和英文维基百科。附录 A.2 记载，基础版用 16 块 TPU 芯片，预训练 100 万步，每批 256 条序列。大部分步骤用长度 128，最后 10% 用 512。表 5 在 SQuAD 1.1 上微调基础版的不同变体，任务是从段落中标出答案范围。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Which context reaches the answer span?', '答案位置能用上哪边的线索？'),
    metric: t('SQuAD 1.1 development F1', 'SQuAD 1.1 开发集 F1'),
    unit: '',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Left only', '只读左侧'), 77.8],
      [t('Left + BiLSTM', '左侧 + 双向 LSTM'), 84.9],
      [t('Both · no NSP', '双向 · 无 NSP'), 87.9],
      [t('BERT base', '基础版 BERT'), 88.5],
    ],
    pair: [0, 2],
    at: t(
      'Table 5, final column. The first two rows here also omit NSP. “Left + BiLSTM” adds a bidirectional layer during fine-tuning.',
      '表 5 最后一列。图中前两行也都删去 NSP。第二行在微调时加一层双向 LSTM。',
    ),
  },
  interpretation: t(
    'With NSP removed, switching from left-to-right language modeling to masked bidirectional pretraining adds 10.1 F1 points. A fresh bidirectional LSTM on top of the left-only model recovers 7.1. Direction of context, the objective and when the extra capacity arrives are intertwined.',
    '同样去掉 NSP，从左到右的语言建模换成双向掩码预训练后，F1 多了 10.1 分。在单向模型顶部新加双向 LSTM 能追回 7.1 分。可见的方向、训练目标和增加容量的时机都会影响结果。',
  ),
  caveat: t(
    'Comparing the last two rows gives a much smaller 0.6-point difference for NSP on this task. The often quoted 93.2 F1 belongs to Table 2, an ensemble on the test set with extra QA data. The split and training setup both changed.',
    '只比最后两行，这项任务上 NSP 对应的差距仅 0.6 分。常被引用的 93.2 F1 来自表 2，用的是测试集、模型集成和额外问答数据。数据划分和训练设置都变了。',
  ),
  next: {
    title: 'RoBERTa · Liu et al. (2019)',
    url: 'https://arxiv.org/pdf/1907.11692v1',
    where: t('Section 4.2, Table 2, PDF pp. 4–5', '第 4.2 节表 2，PDF 第 4–5 页'),
    lesson: t(
      'RoBERTa varies how segments are packed, alongside changes to NSP. Its full-sentence runs show why a claim about NSP should specify which input construction it accompanies.',
      'RoBERTa 同时考察怎样拼接文本和是否使用 NSP。完整句子的实验提醒我们，讨论 NSP 的作用时要交代输入是怎么构造的。',
    ),
  },
  checks: [
    [
      t(
        'A selected position was left unchanged. Should its loss be zero?',
        '被抽中的位置保留原词，它的损失应该为零吗？',
      ),
      t(
        'It still contributes −ln p. If the model assigns the original token probability 0.5, the contribution before averaging is about 0.693.',
        '仍然要算 −ln p。如果给原词的概率是 0.5，平均前这一项约为 0.693。',
      ),
    ],
    [
      t(
        'Can one masked pass supply a left-to-right next-word score for every position?',
        '一次双向掩码前向计算，能给出每个位置从左往右预测的分数吗？',
      ),
      t(
        'Later context is available to the encoder. A next-word test must prevent the target and its future from entering that prediction. The conditioning information differs.',
        '编码器能看到后文。从左往右测下一个词时，必须防止目标和未来信息进入预测。两种预测的条件不同。',
      ),
    ],
  ],
  locations: t(
    '§§3–3.1, Table 2, §5.1 and Table 5, Appendix A.2, PDF pp. 3–5, 7–8 and 13.',
    '第 3–3.1 节、表 2、第 5.1 节与表 5、附录 A.2，PDF 第 3–5、7–8、13 页。',
  ),
} satisfies Review;

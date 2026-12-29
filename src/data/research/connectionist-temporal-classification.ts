import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'connectionist-temporal-classification',
  edition: 'ICML 2006',
  question: t(
    'If you hear one long sound, how many letters should you write?',
    '听到一个拖长的音，应该写几个字母？',
  ),
  baseline: t(
    'A recording has many more acoustic frames than transcript symbols. A trainer may know the correct sequence of sounds but have no timestamp for any sound. Connectionist temporal classification (CTC) adds the probabilities of all frame-level paths that spell the transcript.',
    '录音的声学帧远多于转写符号。训练者可能知道正确的音序，却没有每个音的时间戳。连接时序分类（CTC）把所有能拼出目标转写的逐帧路径概率相加。',
  ),
  mechanism: t(
    'At each frame the network predicts a distribution over labels plus a blank. Multiply frame probabilities for a path π conditioned on the input x. Collapse consecutive repeats, then remove blanks with map B. A forward–backward recursion over transcript positions and intervening blanks sums valid paths without listing them all. Training minimizes negative log transcript probability.',
    '每帧网络预测标签和空白符上的分布。给定输入 x，将路径 π 各帧概率相乘。映射 B 先合并连续重复，再移除空白。沿转写位置与间隔空白的前向后向递推可汇总合法路径，无须全部枚举。训练最小化转写概率的负对数。',
  ),
  formula: String.raw`\begin{aligned}p(\pi\mid x)&=\prod_{t=1}^T p_t(\pi_t\mid x)\\p(y\mid x)&=\sum_{\pi:B(\pi)=y}p(\pi\mid x)\\L&=-\log p(y\mid x)\end{aligned}`,
  walk: t(
    'With two frames, a single label A and blank, let A have probability 0.4 in both frames. The most probable path is two blanks at 0.36. Yet the three paths spelling A together have probability 0.16 + 0.24 + 0.24 = 0.64. The best path loses to the best transcript.',
    '两帧中只有标签 A 和空白，两帧 A 的概率均为 0.4。最可能路径是两个空白，概率 0.36。但拼出 A 的三条路径总概率为 0.16 + 0.24 + 0.24 = 0.64。最佳路径对应的转写输给了最佳转写。',
  ),
  experiment: t(
    'Table 1 compares phoneme labeling on TIMIT. The CTC models score label error by edit distance relative to reference length. Prefix search aggregates evidence for competing label prefixes. Best-path decoding chooses the largest per-frame outputs before collapsing them. The recurrent network’s inputs can still incorporate surrounding context.',
    '表 1 比较 TIMIT 的音素标注。CTC 模型用编辑距离相对参考长度计算标签错误率。前缀搜索汇总不同标签前缀的证据。最佳路径解码先逐帧取最大输出再折叠。循环网络的输入仍可融入周围语境。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What difference does decoding make?', '解码方式能影响多少？'),
    metric: t('TIMIT label error rate', 'TIMIT 标签错误率'),
    unit: '%',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('Context HMM', '上下文 HMM'), 35.21],
      [t('Weighted BLSTM/HMM', '加权 BLSTM/HMM'), 31.57],
      [t('CTC · best path', 'CTC · 最佳路径'), 31.47],
      [t('CTC · prefix', 'CTC · 前缀搜索'), 30.51],
    ],
    pair: [0, 3],
    at: t(
      'Table 1, TIMIT, selected systems, reported central values',
      '表 1，TIMIT，部分系统，取报告中心值',
    ),
  },
  interpretation: t(
    'The CTC decoding rows differ by 0.96 percentage points. The 0.10 point gap between best path and the weighted hybrid is much smaller. The table reports spreads of ±0.21 and ±0.06 for that second comparison.',
    '两种 CTC 解码相差 0.96 个百分点。最佳路径与加权混合系统只差 0.10 个点。表中后一对的波动分别为 ±0.21 和 ±0.06。',
  ),
  caveat: t(
    'The alignment must be monotone. Nearby repeated labels need enough frames to separate them. The path factorization lacks an explicit dependence on previous output symbols. Word-level decoding may benefit from a language model.',
    '对齐必须单调。相邻重复标签需要足够帧数来隔开。路径分解没有显式依赖先前的输出符号。词级解码可能受益于语言模型。',
  ),
  next: {
    title: 'A Tutorial on Hidden Markov Models and Selected Applications in Speech Recognition',
    url: 'https://www.fceia.unr.edu.ar/prodivoz/Rabiner_1989.pdf',
    guide: 'tutorial-hidden-markov-models-selected',
    where: t(
      'Rabiner’s HMM tutorial, forward evaluation and Viterbi decoding',
      'Rabiner 的 HMM 教程，前向求值与维特比解码',
    ),
    lesson: t(
      'Compare summing all latent paths with maximizing over paths. The same distinction reappears when a CTC transcript collects many individually unlikely alignments.',
      '比较所有隐路径求和与路径取最大。当 CTC 转写汇集许多各自概率较低的对齐时，会再遇到这种区别。',
    ),
  },
  checks: [
    [
      t('How do we spell AA using three frames?', '三帧怎样拼出 AA？'),
      t(
        'Emit A, blank, A. Removing blanks only after merging adjacent equal labels keeps the two As separate.',
        '输出 A、空白、A。先合并相邻同标签，再删除空白，两个 A 就能分开。',
      ),
    ],
    [
      t('Can two frames produce AA in this alphabet?', '在这个字母表中，两帧能拼出 AA 吗？'),
      t(
        'No. A followed immediately by A collapses to one A. A third frame is needed for the separating blank.',
        '不能。两个连续 A 会合并成一个。中间空白需要第三帧。',
      ),
    ],
  ],
  locations: t(
    'Path probabilities and Figure 1 on pp. 2–3, the forward algorithm, Table 1 on p. 7 and Section 6.',
    '第 2–3 页路径概率与图 1、前向算法、第 7 页表 1 与第 6 节。',
  ),
  model: trace(
    'experiment',
    t('When do several paths beat two blanks?', '多条路径加起来何时能胜过两个空白？'),
    t('A probability p', 'A 的概率 p'),
    t(
      'Both frames have the same probability p of A. All other mass goes to blank. Add the two one-A paths and the repeated-A path.',
      '两帧中 A 的概率都是 p，其余质量给空白。将只有一个 A 的两条路径与连续 A 的路径相加。',
    ),
    7,
    [0.0, 0.1, 0.2, 0.25, 0.29, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    { label: t('AA path', '连续 A 路径'), tex: String.raw`@x^2`, compute: (x) => x ** 2 },
    {
      label: t('Single A paths', '单个 A 的路径'),
      tex: String.raw`2\cdot @x(1-@x)`,
      compute: (x, _a) => 2 * x * (1 - x),
    },
    { label: t('Transcript A', '转写为 A'), tex: String.raw`@a+@b`, compute: (_x, a, b) => a + b },
  ),
} satisfies Review;

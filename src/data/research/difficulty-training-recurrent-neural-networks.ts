import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'difficulty-training-recurrent-neural-networks',
  edition: 'ICML 2013',
  question: t(
    'Why can one update undo days of steady progress?',
    '为什么一次更新可能毁掉好几天的进展？',
  ),
  baseline: t(
    'A recurrent weight affects every future state that inherits its output. During backpropagation a long path can repeatedly magnify the same direction. The gradient may suddenly become huge. On other paths it can fade until distant evidence contributes almost nothing.',
    '循环权重影响所有继承其输出的未来状态。反传时，一条长路径可能反复放大同一方向，梯度会突然变得很大。另一些路径则会衰减，远处的证据几乎没有贡献。',
  ),
  mechanism: t(
    'Let Jₜ be the derivative of the new hidden state with respect to the previous one. The chain rule multiplies these matrices in order. To control an oversized update, compare the Euclidean norm of gradient g with a positive cap τ and rescale the whole vector. A separate soft constraint encourages local preservation of backpropagated length along relevant directions.',
    '令 Jₜ 为新隐状态对前一个隐状态的导数。链式法则按顺序将这些矩阵相乘。为控制过大更新，比较梯度 g 的欧氏范数与正上限 τ，整体缩放向量。另一个软约束鼓励局部沿相关方向保持反传向量的长度。',
  ),
  formula: String.raw`\begin{aligned}\frac{\partial h_T}{\partial h_t}&=J_TJ_{T-1}\cdots J_{t+1}\\g_{\rm clip}&=\begin{cases}g&\|g\|_2\le\tau\\\tau g/\|g\|_2&\|g\|_2>\tau\end{cases}\end{aligned}`,
  walk: t(
    'A gradient (3,4) has length 5. A cap of 2 gives (1.2,1.6). Both coordinates shrink by the same factor 0.4. Clipping each coordinate individually to 2 would give (2,2), a different direction with length above the intended cap.',
    '梯度 (3,4) 长度为 5。上限取 2，得到 (1.2,1.6)。两维都乘相同的 0.4。若逐坐标截到 2，会得到 (2,2)，方向不同，长度还高于预期上限。',
  ),
  experiment: t(
    'Table 1 reports Penn Treebank next-character performance in bits per character. It distinguishes minibatch stochastic gradient descent (MSGD), adding clipping (C), and adding both clipping and the regularizer (CR). A separate Nottingham test row reports negative log likelihood per time step, 3.80, 3.48 and 3.36.',
    '表 1 对 Penn Treebank 的下一字符预测用每字符比特数评测。分别比较小批量随机梯度下降（MSGD）、加裁剪（C）、加裁剪与正则项（CR）。另一个 Nottingham 测试行用每个时间步的负对数似然，依次为 3.80、3.48、3.36。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How much does the second intervention add on text?',
      '文本任务上第二项干预又改善多少？',
    ),
    metric: t('Penn Treebank bits per character', 'Penn Treebank 每字符比特数'),
    unit: '',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('MSGD', 'MSGD'), 1.5],
      [t('MSGD + C', 'MSGD + C'), 1.42],
      [t('MSGD + CR', 'MSGD + CR'), 1.41],
    ],
    pair: [0, 2],
    at: t('Table 1, one-step character prediction, test row', '表 1，单步字符预测，测试行'),
  },
  interpretation: t(
    'Clipping accounts for a 0.08 reduction in this ordered comparison. The extra constraint reduces the score by 0.01 more. The table’s overall reference reaches 1.37. A rounded difference of 0.01 needs repeated runs to establish reliability.',
    '按这组次序比较，裁剪使分数降 0.08，额外约束再降 0.01。表中总体参照达到 1.37。取整后只差 0.01，需要多轮试验确认可靠性。',
  ),
  caveat: t(
    'A cap leaves a tiny gradient tiny. It cannot recover a lost dependency. Matrix products can also rotate and mix directions, so multiplying one scalar gain repeatedly is only a diagnostic example.',
    '上限会让微小梯度继续微小，无法找回丢失的依赖。矩阵连乘还会旋转和混合方向，因此反复乘标量增益只是诊断例子。',
  ),
  next: {
    title: 'Long Short-Term Memory',
    url: 'https://deeplearning.cs.cmu.edu/S23/document/readings/LSTM.pdf',
    guide: 'long-short-term-memory',
    where: t(
      'Long Short-Term Memory, Sections 3–4 on constant error flow',
      '长短期记忆，第 3–4 节的恒定误差流',
    ),
    lesson: t(
      'A cell with a direct state path changes the derivative product itself. Clipping intervenes after the gradient is available. Both can be useful for different failures.',
      '具有直连状态通路的单元改变导数乘积本身。裁剪在得到梯度之后介入。两者可以处理不同故障。',
    ),
  },
  checks: [
    [
      t('What happens at zero norm?', '范数为零时怎样处理？'),
      t(
        'Keep the zero vector. The unscaled branch avoids dividing by zero.',
        '保持零向量。无需缩放的分支避免了除以零。',
      ),
    ],
    [
      t(
        'Does norm clipping change the angle of a nonzero gradient?',
        '范数裁剪改变非零梯度的角度吗？',
      ),
      t(
        'With a positive cap it multiplies every component by the same positive factor. The direction stays fixed before any optimizer-specific transformation.',
        '上限为正时，各分量都乘同一个正数。在优化器进一步变换之前，方向保持不变。',
      ),
    ],
  ],
  locations: t(
    'Temporal derivative analysis, Algorithm 1 on p. 6, Section 4.1.1 and Table 1 on p. 8.',
    '时间导数分析、第 6 页算法 1、第 4.1.1 节和第 8 页表 1。',
  ),
  model: trace(
    'experiment',
    t('Which updates hit the ceiling?', '哪些更新会碰到上限？'),
    t('Gradient multiplier', '梯度倍数'),
    t(
      'Change the size of g = (3x,4x) for nonnegative x and cap its length at 2. At zero keep the scale factor at 1.',
      '对非负 x，调节 g = (3x,4x) 的大小，长度上限为 2。零向量的缩放因子取 1。',
    ),
    7,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.75, 1.0, 1.5, 2.0],
    { label: t('Raw norm', '原范数'), tex: String.raw`5\cdot @x`, compute: (x) => 5 * x },
    {
      label: t('Scale factor', '缩放因子'),
      tex: String.raw`\frac{2}{\max(2,@a)}`,
      compute: (_x, a) => 2 / Math.max(2, a),
    },
    {
      label: t('Clipped norm', '裁剪后范数'),
      tex: String.raw`@a\cdot @b`,
      compute: (_x, a, b) => a * b,
    },
  ),
} satisfies Review;

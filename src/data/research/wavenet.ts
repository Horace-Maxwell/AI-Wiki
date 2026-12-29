import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'wavenet',
  edition: 'arXiv 1609.03499v2',
  question: t(
    'How can a short filter hear a much longer stretch of speech?',
    '一个很短的滤波器怎么听见更长的语音？',
  ),
  baseline: t(
    'One second of speech can contain thousands of amplitude samples. A model predicting the next one needs recent waveform detail and a longer context. WaveNet builds that context by spacing out the inputs to successive filters, leaving the sample grid intact.',
    '一秒语音可以有成千上万个振幅采样点。预测下一个点既需要近处波形细节，也需要更长的上下文。WaveNet 逐层拉开滤波器读取位置的间距，同时保持采样网格不变。',
  ),
  mechanism: t(
    'Factor the waveform probability into next-sample predictions conditioned on the past and optional information h. A causal convolution cannot read future samples. With stride one, dilation d places d sample intervals between filter taps. For kernel width k the receptive span grows by (k − 1)d per layer. Gated units combine a tanh signal with a sigmoid gate, with residual and skip connections.',
    '将波形概率分解为给定过去和可选信息 h 的逐点预测。因果卷积不能读取未来采样。步长为一时，膨胀率 d 让滤波器相邻采样位置相隔 d 个采样间隔。核宽为 k，每层感受野跨度增加 (k − 1)d。门控单元将 tanh 信号与 sigmoid 门相乘，并配合残差与跳连。',
  ),
  formula: String.raw`\begin{aligned}p(x\mid h)&=\prod_t p(x_t\mid x_{<t},h)\\z&=\tanh(W_f*x)\odot\sigma(W_g*x)\\R&=1+(k-1)\sum_{\ell=0}^{L-1}d_\ell\end{aligned}`,
  walk: t(
    'Take four width-two layers with dilations 1, 2, 4 and 8. Their receptive span is 1 + 1 + 2 + 4 + 8 = 16 input samples. With all dilations equal to one the span would be 5. At 16,000 samples per second, 16 samples cover just one millisecond of signal.',
    '四层核宽为二，膨胀率依次为 1、2、4、8。感受野跨度是 1 + 1 + 2 + 4 + 8 = 16 个输入采样。膨胀率全为一时跨度只有 5。采样率为每秒 16,000 点时，16 个点只对应一毫秒信号。',
  ),
  experiment: t(
    'The multispeaker demonstration uses 44 hours from 109 speakers. For text-to-speech, Table 1 instead reports listeners’ five-point mean opinion scores. The L+F system conditions on linguistic and fundamental-frequency features. Its Mandarin mean is 4.08 against 4.21 for natural 16-bit PCM speech.',
    '多说话人演示使用 109 位说话人的 44 小时数据。文转语音的表 1 则报告听众五分制平均意见分。L+F 系统以语言特征和基频为条件。普通话均分 4.08，自然的 16 位 PCM 语音为 4.21。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How natural did the US English samples sound?', '听众觉得美式英语样本有多自然？'),
    metric: t('Mean opinion score out of five', '五分制平均意见分'),
    unit: '',
    precision: 2,
    direction: 'higher',
    rows: [
      [t('LSTM-RNN', 'LSTM-RNN'), 3.67],
      [t('HMM concatenative', 'HMM 拼接'), 3.86],
      [t('WaveNet L+F', 'WaveNet L+F'), 4.21],
      [t('Natural 8-bit μ-law', '自然语音 8 位 μ 律'), 4.46],
      [t('Natural 16-bit PCM', '自然语音 16 位 PCM'), 4.55],
    ],
    pair: [0, 4],
    at: t('Table 1, US English column, mean scores only', '表 1，美式英语列，只取均分'),
  },
  interpretation: t(
    'The gap from the strongest listed conventional synthetic system to 16-bit natural speech is 0.69. WaveNet leaves 0.34. That closes about 51% of the gap on this rating scale, without equating ratings to a probability of being human.',
    '所列传统合成系统中最强者与 16 位自然语音相差 0.69。WaveNet 还差 0.34。按这个评分尺度，差距缩小约 51%，不能将评分理解为真人概率。',
  ),
  caveat: t(
    'Training can compute many positions at once when earlier samples are known. Generating a fresh waveform still depends on preceding generated samples. Naturalness also depends on the supplied linguistic timing and pitch predictions.',
    '训练时已知前面采样，可以同时计算多个位置。新生成波形仍依赖先前已经生成的采样。自然程度也取决于输入的语言时长与音高预测。',
  ),
  next: {
    title: 'wav2vec 2.0: A Framework for Self-Supervised Learning of Speech Representations',
    url: 'https://papers.nips.cc/paper_files/paper/2020/file/92d1e1eb1cd6f9fba3227870bb6d7f07-Paper.pdf',
    guide: 'wav2vec-2-0',
    where: t('wav2vec 2.0, the masked latent prediction task', 'wav2vec 2.0，掩码潜表示预测任务'),
    lesson: t(
      'WaveNet models the next raw sample. A speech encoder can instead learn by identifying a missing latent representation from context. Compare the prediction target and what context is allowed.',
      'WaveNet 建模下一个原始采样。语音编码器也可以通过上下文辨认缺失的潜表示来学习。可比较预测目标和允许读取的上下文。',
    ),
  },
  checks: [
    [
      t(
        'If the dilation doubles, do we discard half the output positions?',
        '膨胀率翻倍就会丢掉一半输出位置吗？',
      ),
      t(
        'No. Dilation changes tap spacing. A stride of one still produces an output at every aligned position with appropriate padding.',
        '不会。膨胀率改变取样间距。合适填充下步长为一仍能在每个对齐位置产生输出。',
      ),
    ],
    [
      t(
        'Can a wide receptive field guarantee meaningful speech?',
        '感受野足够宽就能保证语音有意义吗？',
      ),
      t(
        'Access to longer context is only capacity. The model also needs informative conditioning and learned dependencies across those samples.',
        '能读取更长上下文只是容量。模型还需要有效的条件信息和学到的跨采样依赖。',
      ),
    ],
  ],
  locations: t(
    'Equation 1, dilated convolutions in Section 2, Section 3.1 and Table 1 on p. 6.',
    '公式 1、第 2 节膨胀卷积、第 3.1 节与第 6 页表 1。',
  ),
  model: trace(
    'experiment',
    t('How many milliseconds fit in the receptive span?', '感受野能容纳几毫秒？'),
    t('Layer count L', '层数 L'),
    t(
      'Stack width-two causal filters. Double dilation at each new layer starting at one. Assume 16,000 samples per second and a single dilation cycle.',
      '堆叠核宽为二的因果滤波器。膨胀率从一开始，每层翻倍。每秒 16,000 个采样，只用一个膨胀周期。',
    ),
    3,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0],
    {
      label: t('Dilation sum', '膨胀率之和'),
      tex: String.raw`2^{@x}-1`,
      compute: (x) => 2 ** x - 1,
    },
    { label: t('Samples in span', '覆盖采样数'), tex: String.raw`1+@a`, compute: (_x, a) => 1 + a },
    { label: t('Milliseconds', '毫秒'), tex: String.raw`@b/16`, compute: (_x, _a, b) => b / 16 },
  ),
} satisfies Review;

import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'classifier-free-diffusion-guidance',
  edition: 'arXiv 2207.12598v1',
  fullText: 'https://arxiv.org/pdf/2207.12598v1',
  question: t(
    'When does turning up the prompt start to hurt?',
    '提示词的作用调得越强，什么时候反而有害？',
  ),
  baseline: t(
    'Take the same noisy image twice. First ask what noise the network sees with the class label hidden. Then show the label. Their difference gives a direction that depends on the label. This replaces the separate noisy-image classifier used by classifier guidance.',
    '同一张带噪图问两次。先藏起类别标签，让网络估计噪声。再把标签给它看。两份估计之差给出一条依赖标签的方向。这样就能省掉分类器引导需要的独立带噪图分类器。',
  ),
  mechanism: t(
    'During training randomly replace some labels with a null condition. At sampling time use two predictions from this one network, conditional εc and unconditional εu. Start at the conditional prediction and extrapolate by w times the difference. Software that starts from εu instead uses a scale s shifted by one.',
    '训练时随机将部分标签换成空条件。采样时同一个网络给出有条件预测 εc 和无条件预测 εu。从有条件预测出发，沿两者之差再走 w 倍。若软件从 εu 出发，引导强度 s 就相差一。',
  ),
  formula: String.raw`\begin{aligned}\tilde\epsilon&=(1+w)\epsilon_c-w\epsilon_u\\&=\epsilon_u+s(\epsilon_c-\epsilon_u),\qquad s=1+w\end{aligned}`,
  walk: t(
    'Suppose εu = 0.2 and εc = 0.6 for one coordinate. With w = 0.3 the extra push is 0.12, giving 0.72. Entering s = 0.3 in the second convention instead gives 0.32.',
    '某维的 εu = 0.2、εc = 0.6。取 w = 0.3，额外推动 0.12，得到 0.72。如果按第二种约定填 s = 0.3，得到的却是 0.32。',
  ),
  experiment: t(
    'Table 2 lists three sampler lengths per cell on class-conditional ImageNet at 128 × 128. Read the middle entry, 256 steps. From w = 0 to 0.3, Inception Score climbs from 82.45 to 158.47. At w = 4 it reaches 421.03 even as Fréchet Inception Distance (FID) gets much worse.',
    '表 2 在 128 × 128 的 ImageNet 类别条件生成中，每格列三种采样长度。取中间的 256 步。从 w = 0 到 0.3，Inception 分数由 82.45 升到 158.47。w = 4 时高达 421.03，此时弗雷歇 Inception 距离（FID）却差了很多。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Where does FID turn around?', 'FID 在哪里开始回升？'),
    metric: t('ImageNet 128 FID', 'ImageNet 128 的 FID'),
    unit: '',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('w = 0', 'w = 0'), 7.27],
      [t('w = 0.1', 'w = 0.1'), 4.53],
      [t('w = 0.2', 'w = 0.2'), 3.03],
      [t('w = 0.3', 'w = 0.3'), 2.43],
      [t('w = 0.4', 'w = 0.4'), 2.49],
      [t('w = 4', 'w = 4'), 21.53],
    ],
    pair: [0, 5],
    at: t(
      'Table 2, ImageNet 128, 256 steps, selected guidance settings',
      '表 2，ImageNet 128，256 步，选取部分引导强度',
    ),
  },
  interpretation: t(
    'Among these settings 0.3 gives the lowest FID. The difference from 0.4 is just 0.06. A single table cannot tell us whether that small lead would survive another run.',
    '在这些设置中，0.3 的 FID 最低，与 0.4 只差 0.06。单张表无法判断这点优势再跑一次能否保留。',
  ),
  caveat: t(
    'Strong guidance can favor easily recognized prototypes and lose variety. Check class coverage and within-class variety. Counting sampler steps hides the cost of evaluating both conditions.',
    '强引导可能偏向易辨认的典型样本，损失多样性。还要检查类别覆盖与类内变化。只数采样步数会漏掉两种条件的计算成本。',
  ),
  next: {
    title: 'Scalable Diffusion Models with Transformers',
    url: 'https://arxiv.org/pdf/2212.09748v2',
    guide: 'scalable-diffusion-models-transformers',
    where: t(
      'DiT, Table 2, precision and recall at 256 × 256',
      'DiT 表 2，256 × 256 下的精确率与召回率',
    ),
    lesson: t(
      'DiT reports a rise in precision alongside falling recall with stronger guidance. Look at both columns before interpreting the lower FID as a gain in coverage.',
      'DiT 的引导变强时精确率上升，召回率却下降。要判断 FID 下降是否提升覆盖，先看这两列。',
    ),
  },
  checks: [
    [
      t('Does w = 0 remove conditioning?', 'w = 0 会取消条件吗？'),
      t(
        'It leaves εc intact. The equivalent scale in the unconditional-start convention is s = 1.',
        '它完整保留 εc。以无条件预测为起点时，等价强度是 s = 1。',
      ),
    ],
    [
      t(
        'If both outputs agree in one coordinate, can guidance shift that coordinate at this step?',
        '某维两份输出相等，引导能在这一步改变它吗？',
      ),
      t(
        'The difference there is zero. Other coordinates can change and influence that coordinate on a later step.',
        '该维之差为零。其他维仍可变化，并在后续步骤影响它。',
      ),
    ],
  ],
  locations: t(
    'Training and sampling algorithms, Section 4.3 and the three entries per cell in Table 2 on p. 8.',
    '训练与采样算法、第 4.3 节与第 8 页表 2 每格的三个数。',
  ),
  model: trace(
    'experiment',
    t('How far beyond the conditional estimate do we go?', '比有条件估计再多走多远？'),
    t('Extra guidance w', '额外引导 w'),
    t(
      'Hold the two predictions at 0.2 and 0.6. Move the paper’s w and read the software scale s before comparing outputs.',
      '两份预测固定为 0.2 和 0.6。调论文的 w，先读软件里的 s，再比较输出。',
    ),
    3,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 1.0, 2.0, 3.0, 4.0],
    { label: t('Scale s', '强度 s'), tex: String.raw`1+@x`, compute: (x) => 1 + x },
    {
      label: t('Weighted gap', '加权差'),
      tex: String.raw`@a(0.6-0.2)`,
      compute: (_x, a) => a * (0.6 - 0.2),
    },
    {
      label: t('Guided estimate', '引导结果'),
      tex: String.raw`0.2+@b`,
      compute: (_x, _a, b) => 0.2 + b,
    },
  ),
} satisfies Review;

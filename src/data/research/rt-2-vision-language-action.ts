import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'rt-2-vision-language-action',
  edition: 'arXiv 2307.15818v1',
  fullText: 'https://arxiv.org/pdf/2307.15818v1',
  question: t(
    'How can a model that finishes sentences tell a robot to move?',
    '会续写句子的模型怎么让机器人动起来？',
  ),
  baseline: t(
    'Ask for the object that could hold water. Choosing the cup requires visual and linguistic knowledge. Reaching it requires a command the controller can execute. RT-2 makes these tasks share an output interface by writing each component of a motion as a token.',
    '请找一个能盛水的物体。选中杯子需要视觉和语言知识，伸手去拿需要控制器能执行的指令。RT-2 把动作的每个分量写成一个词元，让两种任务共用输出接口。',
  ),
  mechanism: t(
    'For the physical robot, six displacement components describe translation and rotation. Gripper extension adds a seventh continuous coordinate. A separate discrete command indicates termination. Each continuous coordinate gets 256 uniform bins. The decoder conditions each token on the image I, instruction w and earlier tokens. During action requests it restricts the allowed vocabulary. Below is one explicit bin convention for a normalized coordinate u.',
    '实机用六个位移分量表示平移和旋转，夹爪开合是第七个连续坐标。另有一个离散指令表示终止。每个连续坐标均匀分成 256 档。解码器依据图像 I、指令 w 和前面的词元预测下一个词元。动作任务会限制可选词表。下式给出归一化坐标 u 的一种具体分档约定。',
  ),
  formula: String.raw`\begin{aligned}p(a\mid I,w)&=\prod_{j=1}^m p(a_j\mid I,w,a_{<j})\\q(u)&=\min(255,\lfloor256u\rfloor),\quad 0\le u\le1\\\hat u&=(q(u)+1/2)/256\end{aligned}`,
  walk: t(
    'At u = 0.5, the index is 128 and the bin center is 0.501953125. Even a perfectly predicted token can give a small rounding error. At u = 1 clipping keeps the index at 255. Without it, index 256 would lie outside the vocabulary.',
    'u = 0.5 时，档号为 128，档中心是 0.501953125。词元完全预测正确也有微小舍入误差。u = 1 时，截断把档号保持在 255。否则会出现词表之外的 256。',
  ),
  experiment: t(
    'Table 1 uses a different interface. In the simulated Language-Table task the 3B PaLI variant predicts two planar increments from −10 through 10. That gives 21 choices per coordinate and 441 ordered pairs. The larger physical PaLI-X model runs remotely at 1–3 Hz for the 55B version.',
    '表 1 采用另一种接口。在 Language-Table 仿真里，3B 的 PaLI 版本预测两个平面增量，各从 −10 到 10。每个坐标 21 种选择，共 441 个有序对。用于实机的较大 PaLI-X 模型中，55B 版本远程运行的频率为 1–3 赫兹。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How often did the simulated tabletop tasks succeed?', '仿真桌面任务有多少次成功？'),
    metric: t('Language-Table success', 'Language-Table 成功率'),
    unit: '%',
    precision: 0,
    direction: 'higher',
    rows: [
      [t('BC-Zero', 'BC-Zero'), 72.0],
      [t('RT-1', 'RT-1'), 74.0],
      [t('LAVA', 'LAVA'), 77.0],
      [t('RT-2-PaLI-3B', 'RT-2-PaLI-3B'), 90.0],
    ],
    pair: [0, 3],
    at: t('Table 1, central values for the simulated benchmark', '表 1，仿真基准中的中心值'),
  },
  interpretation: t(
    'The gap to LAVA is 13 percentage points. In chart order the paper prints spreads of ±3, ±13, ±4 and ±10. These numbers alone cannot establish a precise advantage in a different robot or room.',
    '相比 LAVA 高 13 个百分点。按图中顺序，原文同时给出 ±3、±13、±4 和 ±10 的波动。单凭这些数值不能断言换一台机器人或一个房间还能领先多少。',
  ),
  caveat: t(
    'Knowing what an instruction refers to helps reuse a practiced motion. A valid token sequence can still specify the wrong movement. The paper reports no new motor repertoire learned solely from web examples.',
    '听懂指令所指有助于复用练过的动作。一串合法词元仍可能指定错误动作。论文没有观察到仅凭网页样例就学会全新运动技能。',
  ),
  next: {
    title: 'Diffusion Policy: Visuomotor Policy Learning via Action Diffusion',
    url: 'https://arxiv.org/pdf/2303.04137v5',
    guide: 'diffusion-policy',
    where: t('Diffusion Policy, Figure 2 and Section 2', '《扩散策略》图 2 与第 2 节'),
    lesson: t(
      'Compare predicting discrete components in sequence with denoising a block of continuous actions together. Both condition on observations, but they organize dependence among actions differently.',
      '比较逐个预测离散分量和一起去噪一段连续动作。两者都以观测为条件，组织动作依赖的方式不同。',
    ),
  },
  checks: [
    [
      t(
        'Do we need a separate token for each of the 441 pairs?',
        '441 个有序对需要各自独立的词元吗？',
      ),
      t(
        'No. Emit one coordinate and then the other. The second prediction can depend on the first, allowing correlated movements.',
        '不用。先输出一个坐标，再输出另一个。第二次预测可以依赖第一次，因而能表示相关的运动。',
      ),
    ],
    [
      t('What if we double the bins at fixed range?', '量程不变，档数加倍会怎样？'),
      t(
        'The bin width and the worst center-rounding error halve for in-range values. Model mistakes and observation errors can remain unchanged.',
        '对量程内的值，档宽和取中心时的最大舍入误差都减半。模型预测错误和观测误差仍可能不变。',
      ),
    ],
  ],
  locations: t(
    'Action encoding and inference on pp. 5–6, Section 4.1 on p. 8, Table 1 on p. 9 and Section 5 on limitations.',
    '第 5–6 页动作编码与推理、第 8 页第 4.1 节、第 9 页表 1 和第 5 节局限。',
  ),
  model: trace(
    'system',
    t('Where do the rounding errors appear?', '舍入误差在哪出现？'),
    t('Normalized request', '归一化请求'),
    t(
      'Try values near the middle boundary and both ends of a normalized axis. Decode to bin centers. The last value is absolute error in thousandths of the whole range.',
      '试试归一化轴的中间边界和两个端点附近。解码取档中心。末项以整个量程的千分之一为单位给出绝对误差。',
    ),
    6,
    [0.0, 0.1, 0.25, 0.49, 0.498, 0.499, 0.5, 0.501, 0.502, 0.51, 0.9, 1.0],
    {
      label: t('Token index', '词元编号'),
      tex: String.raw`\min(255,\lfloor256\cdot @x\rfloor)`,
      compute: (x) => Math.min(255, Math.floor(256 * x)),
    },
    {
      label: t('Bin center', '档位中心'),
      tex: String.raw`\frac{@a+0.5}{256}`,
      compute: (_x, a) => (a + 0.5) / 256,
    },
    {
      label: t('Error in thousandths', '误差（千分位）'),
      tex: String.raw`1000\lvert @b-@x\rvert`,
      compute: (x, _a, b) => 1000 * Math.abs(b - x),
    },
  ),
} satisfies Review;

import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'alvinn',
  edition: 'NeurIPS 1988',
  question: t(
    'Why give nine different steering commands credit for one bend?',
    '过一个弯，为什么给九个转向指令都打分？',
  ),
  baseline: t(
    'An image of a lane gives no direct steering command. A hand-built controller can first locate the edges and estimate the road geometry. ALVINN learned the mapping from sensors to steering on simulated scenes. A sharp one-hot label would treat the next bin much like the opposite turn.',
    '车道图像不会直接给出转向指令。手写控制程序可以先找路沿，再估计道路几何形状。ALVINN 在模拟场景里学习从传感器到转向的映射。若只给正确档位记一分，紧邻的一档和反向急转就几乎同样受罚。',
  ),
  mechanism: t(
    'The 1,217 inputs include camera and range readings and feedback about road brightness. A hidden layer with 29 units feeds 45 steering scores and one brightness output. The desired steering profile peaks at the curvature that would bring the vehicle to the road center 7 meters ahead. At test time the largest score wins. The formula below approximates the printed profile with a truncated bell of width 2 bins.',
    '1,217 个输入包含相机和测距读数，以及路面亮暗的反馈。29 个隐藏单元连接 45 个转向分数和一个亮度输出。训练目标的峰值对应一条曲率，沿它前进可在前方 7 米回到路中央。测试时选最高分。下式用宽度参数为 2 档的截断钟形曲线近似文中的目标。',
  ),
  formula: String.raw`\begin{aligned}d&=j-j^\star,\quad j\in\{1,\ldots,45\}\\y_j&\approx\mathbf1\{|d|\le4\}\exp(-d^2/8)\\\hat j&\in\arg\max_j s_j,\quad E=|\hat j-j^\star|\end{aligned}`,
  walk: t(
    'For a target at 23 and a prediction at 25 the bin error is 2. The paper assigns the target component at 25 a value of 0.61. That number describes the supervision for this image. It says nothing about a 61% chance of safe driving.',
    '目标在第 23 档、预测在第 25 档，误差就是 2 档。论文给第 25 档的训练目标为 0.61。这个数描述该图像的监督信号，不能解释成安全行驶的概率为 61%。',
  ),
  experiment: t(
    'After training on 1,200 simulated views, about 90% of new synthetic cases were within two bins. The physical test covered a 400 m wooded campus path at 0.5 m/s in sunny autumn conditions. The authors describe comparable accuracy for a separate vision system at 1 m/s with different hardware.',
    '用 1,200 幅模拟画面训练后，新模拟样例约 90% 的误差在两档内。实车测试在晴朗的秋日以每秒 0.5 米驶过校园林间 400 米小路。作者说另一套视觉系统使用不同硬件，以每秒 1 米取得相近的准确度。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How quickly does target activation fall away from the best bin?',
      '偏离最佳档位后，目标激活值降得多快？',
    ),
    metric: t('Target activation', '目标激活值'),
    unit: '',
    precision: 2,
    direction: 'neutral',
    rows: [
      [t('Center', '中心'), 1.0],
      [t('1 bin', '偏 1 档'), 0.89],
      [t('2 bins', '偏 2 档'), 0.61],
      [t('3 bins', '偏 3 档'), 0.32],
      [t('4 bins', '偏 4 档'), 0.1],
    ],
    pair: [0, 4],
    at: t(
      'Page 3, one side of the symmetric target vector, printed values',
      '第 3 页，对称目标向量的一侧，取原文数值',
    ),
  },
  interpretation: t(
    'The printed targets at the center and one adjacent bin already sum to 1.89. These are overlapping hints about nearby curvatures. The example curve in the calculator gives 0.8825 at one bin, close to the printed 0.89.',
    '中心和一侧相邻档位的原文数值加起来已有 1.89。相近曲率可以同时获得较强提示。计算器里的示意曲线在偏一档时给出 0.8825，接近原文的 0.89。',
  ),
  caveat: t(
    'A fork produced competing directions and sometimes oscillation. Picking the tallest peak does not choose a destination. The limited road trial supplies no evidence for handling traffic or other seasons.',
    '遇到岔路可能冒出两个竞争方向，车有时左右摇摆。最高峰无法替人决定目的地。这段有限的实车测试也没有验证车流或其他季节里的表现。',
  ),
  next: {
    title:
      'Domain Randomization for Transferring Deep Neural Networks from Simulation to the Real World',
    url: 'https://arxiv.org/pdf/1703.06907v1',
    guide: 'domain-randomization-transferring-deep-neural',
    where: t('Domain Randomization, Table II', '《域随机化》表 II'),
    lesson: t(
      'A later study removed distractors from simulated training and measured localization on cluttered real images. Try asking which variation a simulated road set would need before testing at a fork.',
      '后来的研究从模拟训练中拿掉干扰物，再到杂乱的实拍图像上测定位。换成模拟道路，在测试岔路之前，训练集需要加入哪些变化？',
    ),
  },
  checks: [
    [
      t(
        'Can two predictions pass the tolerance yet steer in different directions?',
        '两个预测都通过容差，转向还能相反吗？',
      ),
      t(
        'Yes. With straight ahead at 23, predictions 21 and 25 each miss by two bins and lie on opposite sides.',
        '可以。直行在第 23 档时，21 和 25 各差两档，恰好分居两侧。',
      ),
    ],
    [
      t('Would averaging two equal peaks fix a fork?', '把两座同高的峰取平均能解决岔路问题吗？'),
      t(
        'Their midpoint can point between the two roads. A route instruction can disambiguate the branches before steering.',
        '中点可能指向两条路之间。先给路线指令，才能分清要走哪一支。',
      ),
    ],
  ],
  locations: t(
    'Figure 1, pp. 2–3 on target activations, Training and Performance on pp. 4–5, and forks on p. 8.',
    '图 1、第 2–3 页目标激活、第 4–5 页训练与表现、第 8 页岔路。',
  ),
  model: trace(
    'system',
    t('How much credit survives a near miss?', '差一点还能得多少分？'),
    t('Signed bin offset', '带符号的档位偏差'),
    t(
      'Move relative to a central steering bin. Compare the smooth approximation with the rounded values above and watch the cutoff beyond four bins.',
      '从中央档位向左右移动。比较平滑近似与上面给出的数值，留意偏离四档以外时的截断。',
    ),
    7,
    [-5.0, -4.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0],
    { label: t('Squared offset', '偏差平方'), tex: String.raw`@x^2`, compute: (x) => x ** 2 },
    {
      label: t('Bell value', '钟形曲线值'),
      tex: String.raw`e^{-@a/8}`,
      compute: (_x, a) => Math.exp(-a / 8),
    },
    {
      label: t('Target after cutoff', '截断后的目标'),
      tex: String.raw`@b\cdot\mathbf1[@a\le16]`,
      compute: (_x, a, b) => (a <= 16 ? b : 0),
    },
  ),
} satisfies Review;

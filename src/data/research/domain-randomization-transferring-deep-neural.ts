import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'domain-randomization-transferring-deep-neural',
  edition: 'arXiv 1703.06907v1',
  question: t(
    'Which details of a simulated scene are worth getting wrong on purpose?',
    '模拟画面的哪些细节值得故意换来换去？',
  ),
  baseline: t(
    'Suppose every training cube is red and every table is gray. A detector can find red pixels without learning much about shape. Domain randomization renders the same localization task under many appearances. A shortcut that worked in one room can fail on the next synthetic frame.',
    '假如训练时方块总是红的，桌面总是灰的，检测器只找红色像素也能应付，未必懂形状。域随机化用多种外观渲染同一个定位任务。在一个房间里管用的捷径，下一张模拟图里可能就失灵。',
  ),
  mechanism: t(
    'Draw scene parameters z, render a camera image I and read the true object position p from the simulator. Fit a detector d to reduce position error across these draws. The expectation below expresses that idea with a generic training loss. To anticipate use in two scene types, average the measured errors e with the expected fraction q of cluttered views.',
    '抽取场景参数 z，渲染相机图像 I，从模拟器读取物体真实位置 p。训练检测器 d，让各种场景上的定位误差变小。下式用一般损失表达这一思路。若部署环境有两类画面，就按杂乱画面的预计占比 q 对实测误差 e 加权。',
  ),
  formula: String.raw`\begin{aligned}I&=\operatorname{render}(z),\quad z\sim P_{\rm sim}\\L(\theta)&=\mathbb E_z[\ell(d_\theta(I),p(z))]\\\bar e(q)&=(1-q)e_{\rm alone}+q e_{\rm clutter}\end{aligned}`,
  walk: t(
    'With half the scenes cluttered, the full method averages (1.3 + 1.8)/2 = 1.55 cm. Training without distractors gives (1.5 + 7.2)/2 = 4.35 cm. These projections hold each conditional error fixed and omit the separate occlusion category.',
    '若一半画面杂乱，完整方法平均误差为 (1.3 + 1.8)/2 = 1.55 厘米。训练时去掉干扰物则是 (1.5 + 7.2)/2 = 4.35 厘米。这里假设各类条件下的误差固定，单独的遮挡类别没有计入。',
  ),
  experiment: t(
    'The study varied appearance, illumination, camera settings and surrounding objects, then evaluated geometric shapes in real images. In a separate physical test using two selected detectors and a prescribed grasp, the robot picked up the target in 38 of 40 trials. That trial count measures the whole grasp sequence.',
    '研究改变外观、照明、相机设置和周围物体，再用实拍图像里的几何形状评测。另一次实机测试选用两个检测器和预定抓取动作，机器人在 40 次中成功抓到 38 次。这个计数衡量整段抓取流程。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'What happened when other objects appeared in real images?',
      '实拍图中出现其他物体会怎样？',
    ),
    metric: t('Mean detection error with distractors', '有干扰物时的平均检测误差'),
    unit: ' cm',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('No training distractors', '训练无干扰物'), 7.2],
      [t('Fixed camera', '固定相机'), 2.4],
      [t('No added noise', '不加噪声'), 1.9],
      [t('Full method', '完整方法'), 1.8],
    ],
    pair: [0, 3],
    at: t(
      'Table II, distractors column only, one training change per ablation',
      '表 II，只看干扰物列，每项消融改变一个训练条件',
    ),
  },
  interpretation: t(
    'Removing training distractors costs 5.4 cm here and only 0.2 cm when the object appears alone. The respective spreads for the cluttered test are ±4.5 and ±1.7 cm for the ablated and full methods. A single average hides that variability.',
    '去掉训练干扰物在这里多出 5.4 厘米误差，只有目标物体时却只多出 0.2 厘米。杂乱测试中，消融方法与完整方法的波动分别为 ±4.5 和 ±1.7 厘米。单看均值会漏掉这种差异。',
  ),
  caveat: t(
    'The size and shape families were constrained, and the camera was roughly placed to match the setup. Random textures cannot cover unmodeled object geometry, lighting or manipulation dynamics. A held-out real test still matters.',
    '物体尺寸和形状范围受限，模拟相机也大致对准实景。随机纹理无法覆盖未建模的几何、照明和操作动力学。仍要留出实景测试。',
  ),
  next: {
    title: 'ALVINN: An Autonomous Land Vehicle in a Neural Network',
    url: 'https://proceedings.neurips.cc/paper_files/paper/1988/file/812b4ba287f5ee0bc9d43bbf5bbe87fb-Paper.pdf',
    guide: 'alvinn',
    where: t('ALVINN, Training and Performance on pp. 4–5', 'ALVINN 第 4–5 页训练与表现'),
    lesson: t(
      'ALVINN also crossed from rendered images to physical observations. Compare its narrow road trial with a study that changes one source of simulated variation and remeasures the same real-image error.',
      'ALVINN 也从渲染图跨到真实观测。可以把它条件有限的道路试验与这里逐项改变仿真因素、重复测量同一实拍误差的做法比较。',
    ),
  },
  checks: [
    [
      t(
        'Can a small error on isolated objects certify performance in clutter?',
        '单物体误差小说明杂乱场景也准确吗？',
      ),
      t(
        'No. The detector trained without distractors scored 1.5 cm alone and 7.2 cm with distractors. The background changes which visual cues are reliable.',
        '不能。训练不含干扰物的检测器单独看物体时误差 1.5 厘米，遇干扰物变成 7.2 厘米。背景改变了哪些视觉线索可信。',
      ),
    ],
    [
      t(
        'Does 38 out of 40 measure the accuracy of every detector?',
        '40 次里成功 38 次衡量所有检测器的精度吗？',
      ),
      t(
        'Only two selected detectors entered that grasp experiment. The outcome also depends on the grasp procedure and object geometry.',
        '抓取实验只用了两个选定的检测器，结果还取决于抓取过程和物体形状。',
      ),
    ],
  ],
  locations: t(
    'Simulation setup on pp. 3–4, Sections IV-B and IV-D and Table II on pp. 5–6.',
    '第 3–4 页仿真设置、第 5–6 页第 IV-B、IV-D 节和表 II。',
  ),
  model: trace(
    'experiment',
    t('How often will the table be cluttered?', '桌面有多常出现干扰物？'),
    t('Cluttered fraction', '杂乱画面占比'),
    t(
      'Mix the object-only and distractor columns. Estimate how many centimeters of mean error are saved by training with distractors, assuming the reported conditional means transfer.',
      '混合单物体列和干扰物列。假设各类均值能够沿用，估算训练加入干扰物后平均误差减少几厘米。',
    ),
    5,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    {
      label: t('Full method (cm)', '完整方法（厘米）'),
      tex: String.raw`1.3+0.5\cdot @x`,
      compute: (x) => 1.3 + 0.5 * x,
    },
    {
      label: t('Without distractors (cm)', '不加干扰物（厘米）'),
      tex: String.raw`1.5+5.7\cdot @x`,
      compute: (x, _a) => 1.5 + 5.7 * x,
    },
    {
      label: t('Error saved (cm)', '减少误差（厘米）'),
      tex: String.raw`@b-@a`,
      compute: (_x, a, b) => b - a,
    },
  ),
} satisfies Review;

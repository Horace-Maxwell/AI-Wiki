import type { EquationNotes } from './types';
export default {
  alvinn: {
    en: [
      'Set the desired steering bin as the origin. The signed offset distinguishes undershooting from overshooting on this 45-bin scale.',
      'The exponential gives nearby bins a smoothly falling target. The indicator truncates it beyond four bins. These are approximate training targets.',
      'Select the largest predicted score. Report the absolute distance in bins from that choice to the desired bin. Direction is discarded for this error measure.',
    ],
    zh: [
      '以目标转向档为原点。有符号的偏移可以区分在 45 档刻度上偏小和偏大。',
      '指数项让近邻档位的目标值平滑下降，指示量在偏移超过四档时将其截断。这里近似的是训练目标。',
      '选出预测得分最高的档，再量它到目标档的绝对距离。这个误差指标不保留偏移方向。',
    ],
  },
  'flocks-herds-schools': {
    en: [
      'Start with the acceleration budget A. Each request in priority order can consume only the smaller of its requested size and the remaining budget.',
      'Subtract the accepted magnitude before considering the next request. Opposing directions still consume budget.',
      'Restore the directions of the accepted contributions and add their vectors. Ignore zero requests so no division by zero is needed.',
    ],
    zh: [
      '总加速度预算为 A。按优先级处理每个请求，在请求大小与剩余额度之间取较小者。',
      '处理下一个请求前，先扣除已接纳的大小。即使两个请求方向相反，也都要消耗额度。',
      '把已接纳的各项恢复为原请求的方向，再做向量加法。跳过零请求，避免除以零。',
    ],
  },
  'rapidly-exploring-random-trees': {
    en: [
      'Draw a point z in the sampling region. Compare its distance to every tree vertex under the chosen metric and take a nearest one.',
      'Approximate a short feasible motion using the local velocity at v under control u. The sampled point supplies a direction of interest, with no guarantee of arrival.',
      'Under uniform sampling the chance of selecting v is its nearest-point region’s share of the sampling volume. Ignore ties of zero volume.',
    ],
    zh: [
      '在采样区域抽一个点 z。按选定距离逐一比较树中的顶点，选一个最近点。',
      '用控制 u 下顶点 v 处的局部速度，近似一小段可行运动。采样点提供探索方向，并不保证能够抵达。',
      '在均匀采样下，选中 v 的概率等于它所占最近点区域与整个采样域的体积比，忽略体积为零的平局边界。',
    ],
  },
  'highly-accurate-protein-structure-prediction': {
    en: [
      'After alignment, a rotation and translation place the predicted and reference points in the same frame. Measure each remaining distance in that frame.',
      'On the retained set S, square the distances, take their mean and then take the square root. The result has the same units as a distance.',
      'Compute a value separately for each evaluation unit, then take the median of those values. Pooling all points first would weight larger units more heavily.',
    ],
    zh: [
      '叠合后，旋转和平移把预测点与参照点置于同一坐标系。逐个量出其中的剩余距离。',
      '在保留集合 S 上，将距离平方、求平均、再开方。结果的单位与原距离相同。',
      '先逐个评测单元算出数值，再对这些数取中位数。若把所有点先合并，大单元就会占更大权重。',
    ],
  },
  graphcast: {
    en: [
      'Provide two weather states six hours apart to predict the next one. Feeding predictions back into the inputs extends the forecast in six-hour steps.',
      'Square each error before taking a weighted average. The weights sum to one, and the square root returns the error to the variable’s units.',
      'Subtract the reference error from GraphCast’s error and divide by the positive reference error. A negative value means GraphCast made the smaller error on this comparison.',
    ],
    zh: [
      '输入间隔六小时的两帧天气状态，预测下一帧。把预测结果再送回输入，就能按六小时间隔继续预报。',
      '先逐项平方误差，再做加权平均。权重和为一，开平方后回到该变量的单位。',
      '用 GraphCast 的误差减参照误差，再除以正的参照误差。结果为负表示这次比较中 GraphCast 的误差较小。',
    ],
  },
  'physics-informed-deep-learning-part': {
    en: [
      'At one point, combine time change, transport and diffusion. A field satisfying this differential equation has zero residual there.',
      'At observed positions, compare the proposed field with measured values. Average their squared differences.',
      'At a separate set of check points, square the equation residual and average it. Add that term to data loss. Finite checks leave the rest of the domain open.',
    ],
    zh: [
      '在一个位置把时间变化、输运和扩散项合在一起。满足该微分方程的场在这里残差为零。',
      '在有观测的位置，把模型给出的场值与实测值比较。对误差平方求平均。',
      '另取一组检查点，把方程残差平方后平均，再加到数据损失上。有限检查仍未覆盖整个定义域。',
    ],
  },
  'rt-2-vision-language-action': {
    en: [
      'Express the action as ordered symbols. Predict each one given the image, instruction and earlier action symbols, then multiply the conditional probabilities.',
      'For the illustrative normalized coordinate, multiply by 256 and round down. Cap the result at 255 so the endpoint one still has a valid index.',
      'Decode at the midpoint by adding half a bin before rescaling. This leaves a bounded rounding error even for a correct token prediction.',
    ],
    zh: [
      '把动作写成有序符号。预测每一项时给定图像、指令和先前动作符号，再把条件概率相乘。',
      '对示例中的归一化坐标，先乘 256 再向下取整。上限设成 255，保证端点 1 也得到合法编号。',
      '编号加上半档再缩放回来，就解码到区间中点。即使词元预测正确，也可能留下有界的舍入误差。',
    ],
  },
  'domain-randomization-transferring-deep-neural': {
    en: [
      'Draw a scene description from the simulator’s distribution. Render it to make the image supplied to the model.',
      'Compare the model’s estimate with the true position supplied by the simulator. Average this loss over the sampled scenes.',
      'The assumed share q of cluttered scenes weights two conditional mean errors. Changing q changes the overall estimate even if the detector stays fixed.',
    ],
    zh: [
      '按模拟器的分布抽取场景描述，再渲染为输入模型的图像。',
      '把模型估计与模拟器给出的真实位置比较，再对抽取的各个场景求损失均值。',
      '用假设的杂乱场景占比 q 给两类条件平均误差加权。即使检测器不动，改变 q 也会改变总体估计。',
    ],
  },
  'diffusion-policy': {
    en: [
      'This additive notation bundles the perturbation at level k into one term. The superscript labels the noise level.',
      'Given the observation, perturbed actions and noise level, predict the perturbation. The squared error compares the prediction with the known training draw.',
      'Each plan executes its chosen prefix until the last group, which can be shorter but still needs a plan. Round the ratio up. The prefix cannot exceed the prediction horizon.',
    ],
    zh: [
      '这个加法记号把第 k 级的扰动合在一项里。上标表示噪声等级。',
      '给定观测、受扰动作和噪声等级，预测所加的扰动。平方误差比较预测与训练时已知的噪声样本。',
      '每份计划执行选定的前缀，最后不足一个前缀也要规划，所以比值向上取整。执行长度不能超过预测长度。',
    ],
  },
} satisfies EquationNotes;

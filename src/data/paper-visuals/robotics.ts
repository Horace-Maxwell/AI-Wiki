import { lesson } from '../../lib/paper-picture';

export default {
  alvinn: lesson(
    'steering',
    [
      'Count bins from the center. Squaring gives the same penalty for a miss to the left or right.',
      'Gold dots trace the smooth target. Two bins away the value is about 0.607, which rounds to 0.61.',
      'The bars stop after four bins on either side. The supervision then drops to zero even though the smooth curve still has a tail.',
    ],
    [
      '从中心数偏了几档。平方以后，向左或向右偏同样的档数，惩罚相同。',
      '金点描出平滑目标。偏两档时数值约为 0.607，四舍五入得到 0.61。',
      '柱子在左右各四档后截止。此时平滑曲线还有尾部，监督信号却已经降到零。',
    ],
  ),
  'flocks-herds-schools': lesson(
    'flock',
    [
      'Blue spends the first part of a five-unit budget on avoidance. Any request above five is capped.',
      'Gold asks for three units of velocity matching. It can use only what blue leaves.',
      'Green spends the remainder on centering. Both gold and green turn against blue, so the turn switches sign at 2.5.',
    ],
    [
      '蓝色避让请求优先占用五个单位的预算。即使请求超过五个单位，也只能拿到五个。',
      '金色的速度匹配请求要三个单位，只能用蓝色留下的余额。',
      '绿色用余额向中心靠拢。金色和绿色都与蓝色反向，因此转向量在 2.5 处变号。',
    ],
  ),
  'rapidly-exploring-random-trees': lesson(
    'voronoi',
    [
      'The dashed boundary is halfway between the middle dot and the fixed vertex at 9.',
      'Blue extends from that boundary all the way to 10. Even samples beyond the last vertex belong to its cell.',
      'Uniform sampling gives the right vertex a chance equal to the blue fraction. No tree growth is simulated here.',
    ],
    [
      '虚线分界位于中间点和固定顶点 9 的正中间。',
      '蓝段从这条边界延伸到 10。即使样本在最后一个顶点右边，也属于它的区域。',
      '均匀采样时，选中右侧顶点的概率就是蓝段占比。这里没有模拟树的生长过程。',
    ],
  ),
  'highly-accurate-protein-structure-prediction': lesson(
    'rmsfour',
    [
      'The last distance is the side of the gold square. Doubling the side makes the area four times larger.',
      'Each blue square has unit area. Add the four areas and divide by four to get @b.',
      'A square with the mean area has side @c. That length is the RMS error in the original distance units.',
    ],
    [
      '最后一个距离是金色正方形的边长。边长翻倍，面积增至四倍。',
      '三个蓝色方块的面积各为 1。四块面积相加再除以 4，得到 @b。',
      '面积等于平均面积的正方形边长为 @c。这就是均方根误差，单位与原距离相同。',
    ],
  ),
  graphcast: lesson(
    'weather',
    [
      'The two locations count equally. Square the errors 1 and @x before averaging them.',
      'The square root restores the original units. The blue bar reaches the gold mark when the second error is 7.',
      'A negative relative difference means a smaller error than the reference. Each unit of RMSE here changes the result by twenty percentage points.',
    ],
    [
      '两处位置权重相同。先把误差 1 和 @x 各自平方，再求平均。',
      '开方后回到原来的单位。第二处误差为 7 时，蓝条刚好达到金色刻度。',
      '相对差为负表示误差小于参照值。这里均方根误差每变化 1 个单位，相对差就变动二十个百分点。',
    ],
  ),
  'physics-informed-deep-learning-part': lesson(
    'residualfield',
    [
      'Changing the speed moves the time derivative at both positions by the same amount.',
      'The transport terms have opposite signs. The blue residual can vanish while the gold one stays far from zero.',
      'Only the blue residual enters this square. Try speed 0.5 to see how a single passing point hides a unit error elsewhere.',
    ],
    [
      '改变速度，两处的时间导数会跟着改变相同的量。',
      '两处输运项的符号相反。蓝色残差可以为零，此时金色残差却可能离零很远。',
      '这里仅将蓝色残差平方。把速度设成 0.5，就能看到一处通过检查，另一处却差了整整 1。',
    ],
  ),
  'rt-2-vision-language-action': lesson(
    'bincenter',
    [
      'Zoom into the selected bin. At a boundary the request goes to the next bin, except that 1 stays in the last bin.',
      'The blue mark stays at the center of the bin. Compare the decoded centers on either side of 0.5.',
      'The horizontal distance measures rounding alone. It stays within half a bin, about 1.953 thousandths of the range.',
    ],
    [
      '放大选中区间。请求值恰落在分界时归入右边一档，只有最右端的 1 留在末档。',
      '蓝线固定在区间中点。对比一下 0.5 两侧解码得到的中点。',
      '横向间隔只衡量舍入误差，最多半档，约为整个范围的千分之 1.953。',
    ],
  ),
  'domain-randomization-transferring-deep-neural': lesson(
    'randomization',
    [
      'Gold shows the assumed share of cluttered scenes. The full method averages 1.3 cm on clear scenes and 1.8 cm with clutter.',
      'Use the same mix for the second model. Its cluttered-scene mean of 7.2 cm makes its bar grow much faster.',
      'The gap is @c cm for this mix. It changes with the deployment environment even when both conditional means stay fixed for each model.',
    ],
    [
      '金色表示假定的杂乱场景占比。完整方法在干净和杂乱场景上的平均误差分别为 1.3 和 1.8 厘米。',
      '第二个模型沿用同一场景比例。它在杂乱场景中的平均误差为 7.2 厘米，所以条长增长更快。',
      '按这种比例，差距为 @c 厘米。各模型在两类场景中的均值都不变，实际环境的构成仍会改变差距。',
    ],
  ),
  'diffusion-policy': lesson(
    'replan',
    [
      'Each dot starts a new plan. Count the dots across 24 actions, including any short final group.',
      'Each plan takes ten network evaluations, including a plan whose last few moves are discarded.',
      'At 10 ms per evaluation, planning alone takes @c seconds. Movement and observation would add time.',
    ],
    [
      '每个点代表一次新规划。数完 24 个动作上方的点，末尾不足一组也要算一次。',
      '每次规划都要做十次网络求值，即使计划末尾的几个动作最终没有执行。',
      '每次求值按 10 毫秒算，仅规划就需要 @c 秒。执行动作和观察环境还要另计时间。',
    ],
  ),
};

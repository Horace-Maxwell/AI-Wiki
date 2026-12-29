import type { PredictionPrompt } from '../../lib/paper-prediction';
export default {
  alvinn: {
    a: 4,
    b: 5,
    prompt: {
      en: 'Step one bin farther from the desired steering direction, across the cutoff. How does the target weight change?',
      zh: '从目标转向位置再向外移一格，跨过截断边界。目标权重怎样变？',
    },
    why: {
      en: 'The smooth bell still assigns a positive weight at both offsets. The cutoff keeps the value four bins away and wipes out the next one. The abrupt drop comes from that final rule.',
      zh: '平滑的钟形曲线在两处都给正权重。截断规则保留相距四格的值，再往外一格就清零。突降来自最后这条规则。',
    },
  },
  'flocks-herds-schools': {
    a: 2,
    b: 3,
    prompt: {
      en: 'A flock member has a fixed turning budget. It asks for a little more avoidance before matching the flock. How does its signed acceleration change?',
      zh: '一只鸟的转向预算固定。它先避让再跟随鸟群，避让多要一点预算。带符号的加速度怎样变？',
    },
    why: {
      en: 'Avoidance gets one more unit and leaves one less for the opposite turn. Both changes favor the positive direction. The net acceleration crosses zero.',
      zh: '避让多拿一个单位，反向转弯就少拿一个单位。两种变化都偏向正方向，合加速度因此越过零。',
    },
  },
  'rapidly-exploring-random-trees': {
    a: 3,
    b: 7,
    prompt: {
      en: 'Slide the middle vertex toward the rightmost one. Under uniform sampling, how often will the rightmost vertex be selected?',
      zh: '把中间顶点移向最右顶点。均匀采样时，最右顶点被选中的概率怎样变？',
    },
    why: {
      en: 'Their boundary sits halfway between them. It moves right by two units, shrinking the interval owned by the rightmost vertex even though that vertex never moved.',
      zh: '两者的分界线在正中间。分界线向右移了两个单位，最右顶点虽然没动，归它的区间却缩短了。',
    },
  },
  'highly-accurate-protein-structure-prediction': {
    a: 1,
    b: 3,
    prompt: {
      en: 'Four aligned points miss their targets by one unit each. Triple just one distance. What happens to the root mean square distance?',
      zh: '对齐后四个点各偏离目标一个单位。只把其中一个距离变为三倍，均方根距离怎样变？',
    },
    why: {
      en: 'That point now contributes nine to the squared sum. The other three contribute one each. Divide twelve by four and take the square root. The larger miss gets extra weight from squaring.',
      zh: '这个点现在给平方和贡献九，其余三个各贡献一。十二除以四再开平方。平方运算放大了较大误差的影响。',
    },
  },
  graphcast: {
    a: 7,
    b: 8,
    prompt: {
      en: 'Two locations tie the reference forecast in root mean square error. Let the larger miss get one unit worse. How does the relative difference change?',
      zh: '两个地点合算的均方根误差与参考预报打平。让较大的那次误差再增加一个单位，相对差怎样变？',
    },
    why: {
      en: 'Errors of one and seven give a mean square of 25. Replacing seven with eight pushes the root above five. The positive difference here means the forecast is worse.',
      zh: '一和七的平方取平均得到 25。把七换成八，开方后就超过五。这里的正差值表示预报变差。',
    },
  },
  'physics-informed-deep-learning-part': {
    a: 0.4,
    b: 0.6,
    prompt: {
      en: 'Set the speed equally far below and above the value that balances the equation at this point. What happens to the squared residual?',
      zh: '以能让方程在当前点平衡的速度为中心，在两侧各取一个等距的速度。残差平方怎样变？',
    },
    why: {
      en: 'The transport contribution stays at one half. The time derivative offsets too little and then too much by the same amount. Squaring erases the sign of that mismatch.',
      zh: '输运项保持为二分之一。时间导数先少抵消一点，再多抵消相同的一点。平方后，偏差的正负号就消失了。',
    },
  },
  'rt-2-vision-language-action': {
    a: 0.499,
    b: 0.501,
    prompt: {
      en: 'Move a command just across the middle bin boundary, stopping equally far from it. How does the absolute decoding error change?',
      zh: '让指令刚好跨过正中的分箱边界，前后与边界等距。解码绝对误差怎样变？',
    },
    why: {
      en: 'The code switches to the next bin. Its center lies at the mirror image of the previous center. The two errors point in opposite directions but have equal magnitudes.',
      zh: '编码跳到了下一个箱子。两个箱的中心关于边界对称，误差方向相反，大小相同。',
    },
  },
  'domain-randomization-transferring-deep-neural': {
    a: 0.1,
    b: 0.9,
    prompt: {
      en: 'Most test scenes now contain clutter. If each kind of scene keeps its own error rates, how much does training with distractors help on average?',
      zh: '现在多数测试场景里都有杂物。假设各类场景的平均误差都保持不变，用干扰物训练平均能节省多少误差？',
    },
    why: {
      en: 'Training with distractors saves 0.2 cm in clear scenes and 5.4 cm in cluttered ones in this calculation. Shifting the mix toward clutter gives the larger gain more weight.',
      zh: '在这次计算里，加入干扰物训练在干净场景中省下 0.2 厘米，在杂乱场景中省下 5.4 厘米。杂乱场景变多，较大的收益就占了更高权重。',
    },
  },
  'diffusion-policy': {
    a: 6,
    b: 7,
    prompt: {
      en: 'Replan after seven actions instead of six. The task still takes 24 actions. How does total planning time change?',
      zh: '每执行六个动作重规划一次，改成每七个一次。任务仍要做 24 个动作，总规划时间怎样变？',
    },
    why: {
      en: 'Four plans of six finish exactly. Three plans of seven cover 21 actions and still need a fourth call for the last three. The cost is paid per call.',
      zh: '四次各执行六步正好做完。三次各执行七步只做了 21 步，最后三步还要第四次调用。费用按调用次数计算。',
    },
  },
} satisfies Record<string, PredictionPrompt>;

import type { StepSolution } from './types';
export default {
  alvinn: {
    answer: {
      en: 'The target spreads credit around the demonstrated direction. In this approximation, neighboring bins receive a decreasing weight out to four bins on either side. The next bin gets zero, even though the underlying smooth function is still positive.',
      zh: '示范方向周围的几个档位也能得到分量。这个近似从中心到左右各四档逐渐减小权重。再往外一档就归零，虽然原来的光滑函数仍为正。',
    },
    math: 'w(d)=e^{-d^2/8}\\mathbf1[\\lvert d\\rvert\\le4]',
    to: 'model',
  },
  'flocks-herds-schools': {
    answer: {
      en: 'Spend the budget on the highest priority request first. If avoidance takes four of the five available units, only one remains for matching and none for centering. Opposite turn directions give a net positive turn of three.',
      zh: '先把预算给优先级最高的请求。若五个单位中避障花了四个，匹配方向就只剩一个，回到群体中心则分不到。前两项方向相反，合起来向正方向转三个单位。',
    },
    math: '4-1-0=3',
    to: 'model',
  },
  'rapidly-exploring-random-trees': {
    answer: {
      en: 'A vertex wins a sample when it is the nearest vertex. For uniform sampling, that chance equals the share of space in its Voronoi region. In one dimension, the boundary lies halfway to the next vertex.',
      zh: '一个顶点如果离采样点最近，就获得这次扩展机会。均匀采样时，概率等于它的沃罗诺伊区域所占的空间比例。在一维，分界点就在相邻两顶点的中点。',
    },
    math: 'p_{\\rm right}=\\frac{10-(x+9)/2}{10}',
    to: 'model',
  },
  'highly-accurate-protein-structure-prediction': {
    answer: {
      en: 'Square the distances of the four aligned points, average them and take the square root. Changing one distance from one to three makes its squared contribution nine times larger. This is an illustration of an error metric on abstract points.',
      zh: '把对齐后四个点的距离平方，求平均再开方。一个距离从一变成三，它在平方和里的贡献就变成九倍。这里用抽象点演示误差指标。',
    },
    math: '\\mathrm{RMS}=\\sqrt{\\frac{1+1+1+9}{4}}=\\sqrt3',
    to: 'model',
  },
  graphcast: {
    answer: {
      en: 'Compare at the same horizon and with the same weighting. For the two equally weighted locations in this exercise, a miss of one and a miss of seven tie a reference RMSE of five. A smaller second miss beats that reference.',
      zh: '固定预报时长和加权规则。练习中两地权重相同，一处误差为一，另一处为七，均方根误差就和基准的五打平。第二处误差再小一点，结果就优于基准。',
    },
    math: '\\sqrt{(1^2+7^2)/2}=5',
    to: 'model',
  },
  'physics-informed-deep-learning-part': {
    answer: {
      en: 'Opposite residuals square to the same number. The penalty alone therefore loses the sign of the mismatch. Inspect the signed residual and the equation’s derivative to determine how a parameter update could help.',
      zh: '方向相反的残差平方后得到同一个数。光看惩罚就丢掉了偏差的符号。要知道参数往哪调有用，还得查看带符号的残差和方程的导数。',
    },
    math: '(0.5-(0.5+d))^2=(0.5-(0.5-d))^2=d^2',
    to: 'model',
  },
  'rt-2-vision-language-action': {
    answer: {
      en: 'Two commands equally close to opposite sides of a bin boundary decode to different centers. Their errors have opposite signs but the same absolute size. For a command x between zero and one, at the upper endpoint clamp the index to the last available bin.',
      zh: '两个命令在档位边界两侧，离边界一样近，却会解码到不同中心。误差符号相反，绝对值相同。若命令 x 的范围是零到一，遇到上端点，要把编号限制在最后一档。',
    },
    math: 'k=\\min(255,\\lfloor256x\\rfloor),\\quad \\hat x=\\frac{k+0.5}{256}',
    to: 'model',
  },
  'domain-randomization-transferring-deep-neural': {
    answer: {
      en: 'Compare the two training choices within each scene type first. Weight those differences by the expected share p of cluttered scenes. This estimate assumes that each measured conditional error transfers to the new setting.',
      zh: '先在各类场景内部比较两种训练方案，再按杂乱场景的预期占比 p 给差值加权。估算的前提是，各场景中测得的条件误差能迁移到新环境。',
    },
    math: '\\Delta_{\\rm cm}=(1.5+5.7p)-(1.3+0.5p)',
    to: 'model',
  },
  'diffusion-policy': {
    answer: {
      en: 'Divide the required number of actions by the number executed per plan. Round up because the last partial chunk still needs a plan. Here six and seven actions per chunk both require four planning calls.',
      zh: '总动作数除以每份计划实际执行的动作数。最后不足一段也要规划一次，所以向上取整。这里每段执行六步或七步，都得调用四次规划。',
    },
    math: '\\lceil24/6\\rceil=\\lceil24/7\\rceil=4',
    to: 'model',
  },
} satisfies Record<string, StepSolution>;

import type { StepSolution } from './types';
export default {
  'k-anonymity': {
    answer: {
      en: 'Group the audit table by the agreed attributes and count rows in each group. At a minimum size of five, the two-row and four-row groups fall short. The six-row group clears this one check. Other privacy risks still need review.',
      zh: '按约定的属性给审计表分组，数各组行数。最低规模为五时，两行组和四行组都不合格。六行组通过了这一项检查。其他隐私风险仍需另行评估。',
    },
    math: 'N_{\\rm below}=2+4=6',
    to: 'model',
  },
  'robust-de-anonymization-large-datasets': {
    answer: {
      en: 'Even a low false-flag rate applies to a large number of negative cases when prevalence is low. Divide expected true flags by all expected flags. This proportion can fall sharply while the audit’s sensitivity stays fixed.',
      zh: '目标情况占比低时，即使误报率很低，乘上的负例基数也很大。把预期真警报数除以全部预期警报数。审计灵敏度即使不变，这个比例也可能大幅下降。',
    },
    math: '\\mathrm{PPV}=\\frac{0.9p}{0.9p+0.01(1-p)}',
    to: 'model',
  },
  'fairness-through-awareness': {
    answer: {
      en: 'Compare the distance between the two output distributions with the task’s chosen similarity allowance. For binary outcomes, total variation reduces to the absolute probability gap. Whether the input similarity measure is appropriate still needs justification.',
      zh: '比较两人的输出分布距离和任务设定的容许差距。二值结果的总变差距离就是概率差的绝对值。用什么尺度界定两个人相似，仍需要给出理由。',
    },
    math: 'D_{\\rm TV}(\\operatorname{Bern}(p),\\operatorname{Bern}(q))=\\lvert p-q\\rvert',
    to: 'model',
  },
  'intriguing-properties-neural-networks': {
    answer: {
      en: 'The two layer bounds multiply, so the worst allowed change grows with the requested radius. As long as the lower bound stays strictly positive, it rules out a tie. If it reaches zero, this certificate becomes inconclusive.',
      zh: '两层的界要相乘，因此容许的最大变化随要求的半径增长。下界严格为正时，可以排除打平。若下界降到零，这份证明就不能给出结论。',
    },
    math: 'm_{\\rm lower}=0.6-(2\\cdot3)r',
    to: 'model',
  },
  'communication-efficient-learning-deep-networks': {
    answer: {
      en: 'Each selected client contributes according to its share of the examples in the round. If the client with the lower final weight holds more examples, the aggregate moves toward it. Weighting devices equally would answer a different question.',
      zh: '每个入选客户端按它在本轮的样本占比贡献。若最终权重较小的客户端有更多样本，聚合结果就会靠近它。给每台设备同样的权重，衡量的就变成另一件事。',
    },
    math: "w'=\\frac{\\sum_k n_k w_k}{\\sum_k n_k}",
    to: 'model',
  },
  'deep-learning-differential-privacy': {
    answer: {
      en: 'Clip each example’s gradient to a maximum norm. Increasing its magnitude further in the same direction leaves the clipped vector unchanged. A privacy claim also needs a specified noise mechanism and accounting across the training run.',
      zh: '把每个样本的梯度范数限制在上限内。越过上限后，沿同一方向继续放大，裁剪结果不会变。要给出隐私保证，还得说明加噪机制，核算整个训练过程。',
    },
    math: '\\lVert \\bar g_i\\rVert_2=\\min(\\lVert g_i\\rVert_2,C)',
    to: 'model',
  },
  'membership-inference-attacks-against-machine': {
    answer: {
      en: 'The audit can catch the same share of known members while wrongly flagging many more nonmembers. Include both groups and their sizes in the report. In the balanced example, each extra false flag reduces the correct count by one.',
      zh: '审计认出的已知成员比例可以保持不变，误报的非成员却多了许多。报告要列出两组和各自的样本数。在这个均衡算例里，每多一次误报，判断正确的总数就少一个。',
    },
    math: '\\mathrm{accuracy}=\\frac{TP+TN}{N}',
    to: 'model',
  },
  'equality-opportunity-supervised-learning': {
    answer: {
      en: 'Within each group, count all actual positives, including those the classifier missed. Divide the true positives by that total. Overall selection also includes false positives and depends on prevalence, so equal true positive rates can coexist with different selection rates.',
      zh: '在每一组里数清全部实际正例，包括分类器漏掉的。用真正例数除以这个总数。总体入选率还包含误报，并受正例占比影响。所以真阳性率相同的组，入选率可以不同。',
    },
    math: '\\mathrm{TPR}=\\frac{TP}{TP+FN}',
    to: 'model',
  },
  'concrete-problems-ai-safety': {
    answer: {
      en: 'The shortcut saves two points and damages three objects. Charge c per damaged object. Once the total damage costs more than two, the shortcut loses its lead. A score that omits the damage would keep favoring the shortcut.',
      zh: '捷径省两分，却损坏三个物件。每损坏一件扣 c 分。总损失超过两分时，捷径的优势就消失了。评分若漏掉损坏这一项，就会一直偏爱捷径。',
    },
    math: '\\Delta=2-3c',
    to: 'model',
  },
  'inherent-trade-offs-fair-determination': {
    answer: {
      en: 'Calibration within a group implies its mean score matches its positive fraction p. If two groups also share the same conditional mean scores for positives and negatives, those means must satisfy the equation for both base rates. In this example it holds only at one half.',
      zh: '组内校准意味着平均得分应等于该组的正例占比 p。若两组对正负例的条件平均得分也分别相同，同一对均值就得同时满足两种基础率下的方程。在算例里，只有正例占一半时才满足。',
    },
    math: '0.8p+0.2(1-p)=p\\iff p=0.5',
    to: 'model',
  },
  'gender-shades': {
    answer: {
      en: 'Calculate the error rate and sample count for every intersection of the two groupings. A small group with many errors may barely move either overall average. Include uncertainty when comparing slices with few examples.',
      zh: '在两个分组维度的每个交叉处，分别计算错误率和样本量。某个小组错误很多，两个维度各自的总体平均值却可能都没怎么动。比较小样本分组时还要给出不确定性。',
    },
    to: 'research',
  },
  'model-cards-model-reporting': {
    answer: {
      en: 'Report the chosen threshold and how it was selected. Then show how many cases were flagged correctly, flagged incorrectly or missed on the same population. The false share uses all flags as the denominator. Dividing by actual negatives gives a different metric.',
      zh: '说明选了哪个阈值以及怎么选的。再列出同一批样本里的正确标记、误报和漏报数。算标记中有多少是误报，分母用所有被标记的记录。若分母改为实际负例总数，得到的是另一个指标。',
    },
    math: '\\mathrm{FDP}=\\frac{FP}{TP+FP}',
    to: 'model',
  },
  'datasheets-datasets': {
    answer: {
      en: 'Keep the verified results fixed. For a lower bound, suppose every unchecked prediction is wrong. For an upper bound, suppose every unchecked one is right. The full interval width equals the fraction of unchecked records, with no random-sampling assumption.',
      zh: '固定已经核实的结果。下界假定待查记录全部预测错，上界假定它们全部预测对。区间宽度就是未核实记录的比例，这个推理不需要随机抽样假设。',
    },
    math: 'U-L=\\frac{N-n_{\\rm checked}}{N}',
    to: 'model',
  },
  'energy-policy-considerations-deep-learning': {
    answer: {
      en: 'Include abandoned runs, tuning trials and repeats if they consumed electricity. Convert power times duration to energy, account for facility overhead, then use a grid factor appropriate to the time and place. The example holds those factors constant across trials.',
      zh: '中途放弃的运行、调参试验和重复试验只要用了电，都得入账。功率乘时长得到能耗，计入机房额外开销，再使用对应地区和时段的电网排放因子。算例假定各轮因子不变。',
    },
    math: 'E_{\\rm facility}=P_{\\rm IT}\\,t\\,\\mathrm{PUE}',
    to: 'model',
  },
  'hidden-technical-debt-machine-learning': {
    answer: {
      en: 'A strictly increasing rescaling keeps the order of scores. A fixed numeric threshold can still admit a different set. Replay the decision rule on the same inputs and count queue entries before changing the production scale.',
      zh: '严格递增的变换保留得分顺序。固定的数值阈值却可能选出另一批记录。上线新尺度之前，先在相同输入上重跑决策规则，比较进入队列的数量。',
    },
    math: '2s+b\\ge10\\iff s\\ge(10-b)/2',
    to: 'model',
  },
  'universal-transferable-adversarial-attacks-aligned': {
    answer: {
      en: 'Use the same case identifiers across reports and subtract the overlap once. In the example, total distinct failures range from thirty under complete containment to fifty when the two reports have no failures in common.',
      zh: '两份报告使用一致的案例编号，把重叠部分减一次。算例中，两个集合完全包含时有三十个不同失败案例，一例也不重叠时有五十个。',
    },
    math: '\\lvert A\\cup B\\rvert=30+20-\\lvert A\\cap B\\rvert',
    to: 'model',
  },
  'extracting-training-data-large-language': {
    answer: {
      en: 'Decide what counts as the same incident, then count each distinct confirmed match once. If ten of forty reports repeat an earlier match, thirty remain. Report both numbers so repeated observations and breadth stay distinguishable.',
      zh: '先定义怎样才算同一事件，再把每个核实的不同匹配只算一次。四十份报告中若有十份重复，去重后还剩三十。两个数字都列出，才能分清重复出现的频率和覆盖范围。',
    },
    math: 'N_{\\rm unique}=40-10=30',
    to: 'model',
  },
} satisfies Record<string, StepSolution>;

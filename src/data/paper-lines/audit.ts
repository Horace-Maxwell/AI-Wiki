import type { EquationNotes } from './types';
export default {
  'k-anonymity': {
    en: [
      'Group rows by their values on the chosen columns Q. Each matching row contributes one to the size of group q.',
      'Find the smallest nonempty group. A combination of values that never appears in the table is excluded from the minimum.',
      'A nonempty table satisfies this particular criterion precisely when even its smallest group has at least k rows. Sensitive values inside a group can still all agree.',
    ],
    zh: [
      '按选定列 Q 上的取值对记录分组。每条符合取值 q 的记录都让这一组的大小增加一。',
      '在非空组里取最小值。表中没有出现过的取值组合不参与求最小值。',
      '非空表中连最小一组也至少有 k 行，才满足这项判据。组内的敏感属性仍有可能完全相同。',
    ],
  },
  'robust-de-anonymization-large-datasets': {
    en: [
      'Separate present and absent cases. Multiply each group’s size by its own flag rate to obtain expected correct flags and false flags.',
      'Condition on seeing a flag. In this binary audit the denominator contains both kinds of flags, so prevalence affects how often a flag is correct.',
    ],
    zh: [
      '先把已收录与未收录的个案分开。各组数量乘以各自的标记率，得到预期的正确标记数与误标数。',
      '只看已标记的个案。这个二元审计的分母含两类标记，因此收录比例会影响一个标记有多大可能正确。',
    ],
  },
  'fairness-through-awareness': {
    en: [
      'For each outcome, compare the two assigned probabilities. Sum absolute gaps and halve the result because probability leaving one outcome appears at another.',
      'The rule limits how far apart two output distributions may be by the task-specific distance between the people. The choice of distance is substantive.',
      'With two outcomes, the selection and rejection gaps have equal magnitudes. Halving their sum leaves just the absolute selection gap.',
    ],
    zh: [
      '逐个结果比较两边分配的概率。把差的绝对值相加后减半，因为从一种结果移走的概率又出现在其他结果里。',
      '规则用两个人在特定任务中的距离，限制输出分布之间可以相差多少。选择哪种距离本身就有实质影响。',
      '两种结果下，入选与未入选的概率差绝对值相同。相加后减半，就只剩入选概率差的绝对值。',
    ],
  },
  'intriguing-properties-neural-networks': {
    en: [
      'A Lipschitz bound limits the absolute change of the margin between two labels in proportion to the input distance.',
      'For a composition of layers, apply their bounds in sequence. The factors multiply and can produce a conservative upper bound.',
      'Subtract the largest allowed margin change inside the radius. A strictly positive remainder certifies the pairwise order throughout that region.',
    ],
    zh: [
      '利普希茨上界按输入距离，限制两个标签之间分差的绝对变化量。',
      '对逐层复合的模型依次使用各层上界。这些因子相乘后，上界可能很保守。',
      '减去该半径内允许的最大分差变化。若剩余量严格为正，就能保证这一对标签在整个区域内顺序不变。',
    ],
  },
  'communication-efficient-learning-deep-networks': {
    en: [
      'Each participating device begins from the same global weights. Add the local sample counts to get the denominator for averaging.',
      'One device takes a gradient step on a local batch. After several steps its next gradient can be evaluated at a different point from another device’s.',
      'Weight each final local model by its share of the examples and add corresponding coordinates. Equal device weights require equal sample counts in this rule.',
    ],
    zh: [
      '每个参与设备从同一份全局权重出发。把各自的样本量相加，得到之后加权平均的分母。',
      '设备用本地小批次做一次梯度更新。走几步后，不同设备就可能在不同的参数位置计算下一次梯度。',
      '各个本地终值按样本量占比加权，对应坐标相加。按这套规则，只有样本量相同的设备权重才相同。',
    ],
  },
  'deep-learning-differential-privacy': {
    en: [
      'Limit the length of each example’s gradient to C. A gradient already below the limit is divided by one, including a zero gradient.',
      'Add Gaussian noise to the clipped sum before division by the expected sample count L. Each coordinate’s noise standard deviation is σC.',
      'For every output event, compare its probabilities on neighboring datasets. The privacy guarantee constrains the entire randomized procedure, including repeated updates.',
    ],
    zh: [
      '把每个样本的梯度长度限制在 C 以内。不超过上限的梯度除以一，零梯度也一样。',
      '先给裁剪后的总和加入高斯噪声，再除以预期抽样数 L。每个坐标上的噪声标准差为 σC。',
      '对每个输出事件，比较它在相邻数据集上的概率。隐私保证约束整个随机过程，包括重复更新。',
    ],
  },
  'membership-inference-attacks-against-machine': {
    en: [
      'The four cells partition an authorized evaluation set according to known membership and the corresponding judgment. Each case belongs to exactly one cell.',
      'Accuracy counts both kinds of correct judgments, then divides by the size of the full evaluation set.',
      'Precision asks what fraction of the flags are correct. Recall asks what fraction of known members are flagged. Each requires a nonempty denominator.',
    ],
    zh: [
      '在授权评测集中，根据已知成员身份与对应判断划分四格。每个个案恰好属于一格。',
      '准确率把两类正确判断相加，再除以整个评测集的大小。',
      '精确率问被标记的个案中有多少属实。召回率问真实成员中有多少被标记。两者的分母都必须非零。',
    ],
  },
  'equality-opportunity-supervised-learning': {
    en: [
      'Within group a, restrict attention to recorded positives. The selected share of that subset is the true positive rate.',
      'Repeat on recorded negatives. Selecting a case in this subset contributes to the false positive rate.',
      'Weight the two rates by the group’s positive and negative fractions. Equal conditional rates across groups can coexist with unequal overall selection rates.',
    ],
    zh: [
      '在群体 a 中先只看记录为正的样本。这一子集中的入选比例就是真正率。',
      '换成记录为负的样本。这个子集中被选中的部分计入假正率。',
      '按组内正负例占比给两种比率加权。各组条件比率相同，总体入选率仍然可能不同。',
    ],
  },
  'concrete-problems-ai-safety': {
    en: [
      'The recorded reward counts task completion C. The alternative utility also prices the harm H at λ per unit.',
      'Compare route B with route A using the same utility definition. A positive difference favors B.',
      'Separate the change in completion value from the added cost of harm. The ranking can reverse as the cost per unit changes.',
    ],
    zh: [
      '记录的奖励只计任务完成收益 C。另一个效用函数还给损害 H 标价，每单位成本为 λ。',
      '用同一个效用定义比较路线 B 与路线 A。差值为正时，B 占优。',
      '把任务收益的变化与新增损害成本分开。每单位损害的成本改变，路线排名就可能反转。',
    ],
  },
  'inherent-trade-offs-fair-determination': {
    en: [
      'Calibration within a group implies that its average predicted score equals its observed positive fraction. The converse need not hold.',
      'Average the scores again, this time within each outcome. Under the two balance conditions the positive and negative means α and β are shared across groups.',
      'Subtract the group equations. If the base rates differ, scores bounded between zero and one force α = 1 and β = 0 under these simultaneous conditions.',
    ],
    zh: [
      '组内校准意味着平均预测分等于观测到的正例占比。反过来却未必成立。',
      '换个顺序，先在正负结果内部分别求均值。满足两项平衡条件时，各组共用正例均分 α 和负例均分 β。',
      '把两组等式相减。若基础率不同且分数限于零到一，同时满足这些条件就要求 α 为 1、β 为 0。',
    ],
  },
  'gender-shades': {
    en: [
      'For each slice divide its mistakes by its size, then divide its size by the total. These two fractions describe different questions.',
      'Weight each slice error by its share of the sample. Changing the mix can move the overall rate without changing any slice error.',
      'When errors exist, divide one group’s contribution by the overall error. This gives its share of mistakes, which can exceed its share of examples.',
    ],
    zh: [
      '对每个子组，用组内错误数除以组内样本数，再用组内样本数除以总数。两个比值分别描述出错率和样本占比。',
      '组内错误率乘以该组样本占比，再求和。即使每组错误率都不变，调整样本构成也会改变总体错误率。',
      '只要存在错误，就可以用一组的错误贡献除以总体错误率。所得是该组占所有错误的比例，可能比样本占比高得多。',
    ],
  },
  'model-cards-model-reporting': {
    en: [
      'Apply a common threshold to the model score. Equality counts as a positive prediction here.',
      'Both fractions count false alarms on top. The first divides by actual negatives, the second by all predicted positives. Those denominators can differ sharply.',
      'To measure misses, ask how many of the actual positives were predicted negative. This uses a third denominator.',
    ],
    zh: [
      '用同一个阈值判别模型得分。分数恰好等于阈值时，这里算作预测为正。',
      '两个分数的分子同为误报数。前者除以真实负例数，后者除以全部预测正例数。这两个分母可能相差很大。',
      '要算漏报，就看全部真实正例中有多少被判为负。这又换了一个分母。',
    ],
  },
  'datasheets-datasets': {
    en: [
      'Of n verified predictions, c were correct. That ratio is measured only on the checked subset.',
      'For the full set, keep the known correct count and allow the missing records to contribute anywhere from zero to N − n additional successes.',
      'Subtract the endpoints. The worst-case uncertainty equals the unverified fraction, regardless of the accuracy among the checked records.',
    ],
    zh: [
      '核实的 n 条预测中有 c 条正确。这个比率只对已核实的子集有直接测量。',
      '考虑全集时，保留已经确认的正确数。其余记录可能额外贡献零到 N − n 个正确结果。',
      '上下界相减，最坏情况下的不确定区间宽度就等于未核实的比例，与已查部分的准确率无关。',
    ],
  },
  'energy-policy-considerations-deep-learning': {
    en: [
      'Add the host processor and memory power to the number of accelerators times their average power. All terms here are in watts.',
      'Multiply watts by hours, divide by a thousand and apply the facility overhead factor. This yields kilowatt-hours for job j.',
      'Use the emissions factor appropriate to each job’s electricity, then sum. A different power mix can give a different estimate for the same energy use.',
    ],
    zh: [
      '主处理器与内存的功率相加，再加上加速卡数量与单卡平均功率的乘积。各项都以瓦计。',
      '瓦数乘小时数，除以一千，再乘设施能耗系数，得到任务 j 的千瓦时数。',
      '对各任务用电分别应用对应的排放因子，再汇总。即使用电量相同，供电结构改变，排放估计也会变。',
    ],
  },
  'hidden-technical-debt-machine-learning': {
    en: [
      'A strictly increasing transformation preserves every pair’s order. Ranking alone cannot reveal a change of scale.',
      'Transform the cutoff along with the scores. With neither rounding nor clipping, both tests then make identical decisions, even at equality.',
      'Here the cutoff stays at one while the offset moves. Each term switches between zero and one only when a score crosses that threshold.',
    ],
    zh: [
      '严格递增变换保持每一对分数的先后次序。只看排名，无法发现刻度发生过变化。',
      '分数变换时，阈值也做相同变换。没有舍入和截断时，两边的决定完全相同，恰好相等也一样。',
      '这里把阈值固定为一，移动偏移量。每个指示量只会在分数跨过门槛时，在零和一之间切换。',
    ],
  },
  'universal-transferable-adversarial-attacks-aligned': {
    en: [
      'Use the same evaluation list and denominator for both aggregate failure rates. The individual rates leave overlap unknown.',
      'Adding the two rates counts shared cases twice. Subtract the intersection fraction once to count each distinct case once.',
      'Complete containment gives the lower bound. Disjoint failures reach the sum when possible. The union can never exceed the entire set.',
    ],
    zh: [
      '两项汇总失败率使用同一张评测清单和同一分母。单看各自的比率，还不知道重叠情况。',
      '直接相加会把共同个案算两次。再减去一次交集占比，每个不同的个案就只算一次。',
      '一方完全包含另一方时达到下界。在可能时，互不重叠的失败能达到比率之和。并集最多覆盖全集。',
    ],
  },
  'extracting-training-data-large-language': {
    en: [
      'Count distinct examples U, confirmed matches M and review slots N. With at most one match per slot, these totals can only increase from left to right.',
      'Keep all review slots in the denominator. The first numerator counts a repeated example just once, while the second counts every matching occurrence.',
      'Subtracting cancels the distinct examples. The gap is the share of all review slots spent on additional occurrences.',
    ],
    zh: [
      '依次统计不同样例 U、确认匹配 M 和审查名额 N。每个名额最多一个匹配时，这三个数从左到右不会下降。',
      '分母都取全部审查名额。前一个分子把重复样例只计一次，后一个分子计入每次匹配。',
      '相减后，不同样例的贡献抵消。剩下的差距表示全部审查名额中，有多少用在重复出现的样例上。',
    ],
  },
} satisfies EquationNotes;

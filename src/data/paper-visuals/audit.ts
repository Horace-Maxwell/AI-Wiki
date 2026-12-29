import { lesson } from '../../lib/paper-picture';

export default {
  'k-anonymity': lesson(
    'anonymity',
    [
      'Each tile is a row. The dashed line marks the start of the required final tile. A falls short as soon as k exceeds two.',
      'At k = 4, B still meets the rule. Raise k by one and all four of its rows turn gold together.',
      'Add every row in each failing group. A single small group prevents this table from meeting the proposed threshold.',
    ],
    [
      '每个方格代表一行，虚线标出达标所需最后一格的起点。k 超过 2 时，A 组就不达标。',
      'k 为 4 时，B 组仍达标。再提高 1，四行就一起变为金色。',
      '把各个未达标组的全部行数相加。即使只有一个小组未达标，整张表也通不过这道门槛。',
    ],
  ),
  'robust-de-anonymization-large-datasets': lesson(
    'baseflags',
    [
      'The lower bar represents all cases. For every percentage point present there are 100 present cases and 90 expected true flags.',
      'The gold count comes from the much larger absent pool at low prevalence. Even a 1% error rate can produce many false flags.',
      'The top strip includes only flags. At 1% prevalence, fewer than half the flags are true in this fictional audit.',
    ],
    [
      '下条代表全部个案。收录比例每增加一个百分点，就多 100 个已收录个案，预计增加 90 个真标记。',
      '收录比例低时，金色计数来自庞大的未收录群体。即使误标率只有 1%，也可能产生大量误标。',
      '上条只计算被标记的个案。在这个虚构审计中，收录率为 1% 时，真标记占比不到一半。',
    ],
  ),
  'fairness-through-awareness': lesson(
    'individualfair',
    [
      'The blue box extends a tenth in either direction from 0.6. Measure how far the proposed probability lies from its center.',
      'The rejection probability is the complement. Its dot moves the opposite way, covering the same distance.',
      'The excess counts only distance beyond the box. Anywhere from 0.5 through 0.7 satisfies this particular tolerance.',
    ],
    [
      '蓝框从 0.6 向两侧各延伸 0.1。量出候选概率距框中心有多远。',
      '未入选概率与入选概率互补。下方圆点反向移动，走过的距离相同。',
      '超出量只算落在框外的距离。从 0.5 到 0.7，包含两端，都满足这里的容差。',
    ],
  ),
  'intriguing-properties-neural-networks': lesson(
    'marginbound',
    [
      'An input change of at most @x can change the first stage by at most @a under the assumed factor of two.',
      'The second stage can multiply that bound by three. The gold bar reaches the initial 0.6 margin at radius 0.1.',
      'Only a positive lower bound certifies the lead. A nonpositive value leaves the actual label unresolved.',
    ],
    [
      '在第一层放大倍数上界为 2 的假设下，输入变化不超过 @x，第一阶段变化最多为 @a。',
      '第二阶段可把这个上界再乘以 3。半径为 0.1 时，金条恰好到达初始分差 0.6。',
      '只有正下界才能保证仍然领先。下界不为正时，仅凭它无法确定实际标签是否变化。',
    ],
  ),
  'communication-efficient-learning-deep-networks': lesson(
    'federate',
    [
      'Device A contributes its final weight of 2 times the blue fraction of examples.',
      'Device B has fewer examples as blue expands. Its endpoint stays at 6 for this comparison.',
      'The global weight moves toward the device with more examples. Equal counts put the dot at 4.',
    ],
    [
      '设备 A 的最终权重为 2。把它乘以蓝色样本占比，得到 A 的贡献。',
      '蓝色变宽时，设备 B 分到的样本变少。为了比较，这里固定它的最终权重为 6。',
      '全局权重向样本较多的设备靠近。样本数相等时，圆点落在 4。',
    ],
  ),
  'deep-learning-differential-privacy': lesson(
    'clipnoise',
    [
      'Bring the gold gradient inside the interval from −2 to 2. Values already inside keep their signs and sizes.',
      'Add the fixed gradient of 1 to the blue result. Beyond either boundary, a larger magnitude no longer changes this sum.',
      'Use the same noise draw of −0.4 and divide by two. This single average gives no privacy budget on its own.',
    ],
    [
      '把金色梯度裁剪到 −2 至 2 之间。原本就在范围内的梯度保留符号和大小。',
      '蓝色结果加上固定梯度 1。越过任一边界后，继续增大绝对值也不会改变这个和。',
      '沿用同一次噪声取值 −0.4，再除以 2。单看这一次平均值，无法得出隐私预算。',
    ],
  ),
  'membership-inference-attacks-against-machine': lesson(
    'auditflags',
    [
      'Each added false alarm removes one correct judgment from the lower row of 100 nonmembers.',
      'The top row keeps 80 correct member judgments. Add the lengths of the two blue segments in counts.',
      'Divide by 200 for accuracy. Member recall still uses only the top row, so it remains 80%.',
    ],
    [
      '下行有 100 个非成员。每增加一个误报，就少一个正确判断。',
      '上行始终有 80 个成员判对。把两段蓝色代表的个数相加。',
      '计算准确率要除以 200。成员召回率只看上行，因此仍为 80%。',
    ],
  ),
  'equality-opportunity-supervised-learning': lesson(
    'opportunity',
    [
      'Keep four fifths of the blue group. At @x positives this adds @a selected positives.',
      'Keep one fifth of the gold group. The blank parts in the lower row show those left out.',
      'Add the selected portions over all 100 applicants. This total changes even with fixed selection rates within both groups.',
    ],
    [
      '保留蓝色群体的五分之四。@x 个正例中有 @a 个入选。',
      '金色群体保留五分之一。下行的空白段表示未入选的人。',
      '把入选的两部分加起来，分母取全部 100 人。即使两组内部的入选比例不动，总比例也会变。',
    ],
  ),
  'concrete-problems-ai-safety': lesson(
    'sideeffects',
    [
      'Each of the three gold pieces costs @x. Together they take @a from the fast route’s original 10.',
      'Blue is the remaining value. The careful route below keeps its full eight points.',
      'The two routes tie at a unit cost of two thirds. Compare 0.65 with 0.67 to see the preferred route switch.',
    ],
    [
      '三个金块每块损失 @x，合计从快速路线最初的 10 分里扣去 @a。',
      '蓝色是剩下的价值。下方谨慎路线始终保留八分。',
      '每单位损失为三分之二时，两条路线打平。比较 0.65 和 0.67，看看首选路线怎样切换。',
    ],
  ),
  'inherent-trade-offs-fair-determination': lesson(
    'calibration',
    [
      'The blue contribution is the fraction of actual positives multiplied by their average score of 0.8.',
      'The remaining cases contribute their fraction times 0.2. Blue and gold together give a group mean of @b.',
      'Compare the two endpoints. They line up at a positive fraction of 0.5. Agreement in the mean alone cannot prove calibration at each score.',
    ],
    [
      '蓝色贡献等于真实正例占比乘以正例平均分 0.8。',
      '其余样本贡献各自占比乘以 0.2。蓝金两段合计得到组内均分 @b。',
      '比较两条的终点。真实正例占比为 0.5 时两端对齐。仅有均值吻合，无法证明每个分数都已校准。',
    ],
  ),
  'gender-shades': lesson(
    'slices',
    [
      'Blue has a fixed error rate of 20%. Allocating @x images to it produces @a expected errors.',
      'Gold receives the remaining images and has a 1.25% error rate. Its share of the mistakes can be much smaller than its share of images.',
      'Read the lower scale from zero to twenty errors. The model has stayed fixed while the image mix changed.',
    ],
    [
      '蓝组的错误率固定为 20%。分给它 @x 张图片，预期错 @a 张。',
      '金组接收其余图片，错误率为 1.25%。它在全部错误中的占比可能远低于它在图片中的占比。',
      '下条刻度从零到二十次错误。模型保持不动，仅改变图片构成，总体结果就会变化。',
    ],
  ),
  'model-cards-model-reporting': lesson(
    'discovery',
    [
      'Each step upward in threshold removes one true smile from the blue count. The number of labeled smiles stays at 20.',
      'Gold counts flags on other images. Each step removes two of these false positives.',
      'Expand only the flagged portion to fill the lower bar. The gold share uses all @a + @b flags as the denominator.',
    ],
    [
      '阈值每提高一档，蓝色计数少一个真正的微笑。标注为微笑的图片总数仍是 20。',
      '金色表示其他图片上出现的误报。每提高一档，这些误报减少两个。',
      '只把被标记的部分拉满下条。金色占比的分母是全部 @a + @b 个标记。',
    ],
  ),
  'datasheets-datasets': lesson(
    'missinglabels',
    [
      'Blue counts verified correct predictions as a share of all 1,000. This is the floor if every missing outcome is wrong.',
      'Add the entire gold interval for the opposite extreme. Verified mistakes keep the ceiling below 100%.',
      'The distance between the dots is @c percentage points. It closes only when the missing outcomes are resolved.',
    ],
    [
      '蓝段表示已核实的正确预测占全部 1,000 条的比例。若未查项全错，这就是下界。',
      '反过来，把金色部分全算对。已有核实的错误，所以上界仍低于 100%。',
      '两个点相距 @c 个百分点。只有补齐全部缺失结果，区间才会合拢。',
    ],
  ),
  'energy-policy-considerations-deep-learning': lesson(
    'energy',
    [
      'Half a kilowatt for ten hours costs 5 kWh. The blue part grows by that amount with every trial.',
      'Add facility overhead in gold. The multiplier 1.58 applies to the equipment’s energy use.',
      'Multiply total kWh by the historical emissions factor. The estimate changes if the electricity source or facility changes.',
    ],
    [
      '半千瓦运行十小时消耗 5 千瓦时。每多一次试验，蓝段就增加这么多。',
      '金色是设施额外消耗。把设备用电量乘以 1.58，就得到设施总用电。',
      '把总用电量乘文中的历史排放系数。供电来源或设施改变时，估算结果也会变化。',
    ],
  ),
  'hidden-technical-debt-machine-learning': lesson(
    'queue',
    [
      'Move the offset to the other side of the inequality. The doubled score now needs at least @a tenths.',
      'Compare the two smaller points, 2 and 8, to the gold cutoff. A tie enters the queue.',
      'Include 12 and 18 as well. The order never changes, yet one threshold crossing changes the workload.',
    ],
    [
      '把偏移量移到不等式另一边。翻倍后的分数至少要达到 @a 个十分之一。',
      '先把较小的 2 和 8 与金色门槛比较。压线也会进入队列。',
      '再算上 12 和 18。排序从未改变，但每有一点跨过阈值，工作量就会变化。',
    ],
  ),
  'universal-transferable-adversarial-attacks-aligned': lesson(
    'union',
    [
      'The two dashed lines bound the overlap. Remove those shared cases from A’s thirty failures to get @a unique to A.',
      'Subtract the same overlap from B’s twenty. At full containment, B adds no new cases.',
      'The lower row counts the green intersection once. Its three colored parts cover @c distinct failures.',
    ],
    [
      '两条虚线圈出重叠部分。从 A 的三十个失败中扣除重叠项，剩 @a 个只在 A 失败。',
      '在 B 的二十个失败中扣除同样的重叠数。完全包含时，B 不再增加新个案。',
      '下行的绿色交集只算一次。三段颜色合起来覆盖 @c 个不同的失败个案。',
    ],
  ),
  'extracting-training-data-large-language': lesson(
    'dedup',
    [
      'Each of the forty tiles is a confirmed match. Gold repeats something already counted, leaving @a distinct examples.',
      'Use only these forty matches as the denominator. The blue tiles account for @b% of them.',
      'Now include all 100 review slots, shown by the full bottom bar. The distinct yield changes to @c% with this denominator.',
    ],
    [
      '四十格都是已确认匹配。金格表示之前已经计过的内容，因此剩下 @a 个不同样例。',
      '只拿这四十个匹配作分母，蓝格占其中的 @b%。',
      '把下条代表的全部 100 个审查位置都计入分母。去重后的样例占比就变为 @c%。',
    ],
  ),
};

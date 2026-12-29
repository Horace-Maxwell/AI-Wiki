import { lesson } from '../../lib/paper-picture';

export default {
  'tutorial-hidden-markov-models-selected': lesson(
    'hmm',
    [
      'Multiply the 0.3 mass at A by the chance of moving to B. That gives the blue flow of @a.',
      'B can also remain at B. Its gold contribution is 0.2 times 0.8, so both routes bring in @b.',
      'Only half the arriving mass explains this observation. The green line carries @c onward.',
    ],
    [
      'A 处的前向概率为 0.3。乘转到 B 的概率，就得到 @a 的蓝色流量。',
      'B 也可能留在原地。金色部分贡献 0.2 乘 0.8，两条路径相加得到 @b。',
      '到达的概率质量中，只有一半对应这次观测。绿线向后传递 @c。',
    ],
  ),
  'connectionist-temporal-classification': lesson(
    'ctc',
    [
      'Repeated adjacent letters merge before blanks are removed. The AA path therefore contributes @a to a single A.',
      'A followed by blank and blank followed by A are separate paths. Add both gold bars.',
      'Compare blue plus gold with gray. Try 0.29 and 0.30 to see the winning transcript change even though each frame still favors blank.',
    ],
    [
      '先合并相邻的重复字母，再删空白。于是 AA 路径给单个 A 贡献 @a。',
      'A 后跟空白和空白后跟 A 是两条路径。两根金柱都要算。',
      '比较蓝金两段之和与灰段。试试 0.29 和 0.30，虽然每一帧都更偏向空白，获胜的转写结果却会改变。',
    ],
  ),
  wavenet: lesson(
    'dilation',
    [
      'Each new layer reaches twice as far back. Follow the diagonal links to add the delays, starting with one sample.',
      'Include the current sample as well. The span is @b samples. Above five layers the drawing shows only the last five branching levels.',
      'At 16 kHz there are sixteen samples per millisecond. Dividing the count by sixteen gives @c ms of audio.',
    ],
    [
      '新一层回看的距离是前一层的两倍。沿斜线累加各层延迟，从一个采样点开始。',
      '别漏掉当前采样点。总跨度为 @b 个采样点。超过五层时，图中只画最后五层的分支。',
      '采样率为 16 kHz 时，每毫秒有 16 个采样点。把总数除以 16，得到 @c 毫秒的音频。',
    ],
  ),
  'wav2vec-2-0': lesson(
    'distractors',
    [
      'Each gold distractor has relative weight exp(−2). More candidates increase their total weight even with fixed scores.',
      'The single blue target has relative weight one. Normalize it against all the gold candidates together.',
      'Take the negative log of the blue share. Many weaker distractors can still make identification costly.',
    ],
    [
      '每个金色干扰项的相对权重都是 exp(−2)。分数不变，增加候选数也会增大它们的总权重。',
      '唯一的蓝色目标相对权重为 1。把它和所有金色候选一起归一化。',
      '对蓝色占比取负对数。即使每个干扰项得分较低，数量多了也会让辨别目标的损失升高。',
    ],
  ),
  'robust-speech-recognition-large-scale': lesson(
    'wer',
    [
      'The lower row starts with one substitution and one deletion. Each blue tile adds an insertion.',
      'Divide by the ten reference words in the top row. Insertions increase only the numerator.',
      'At eight insertions the rows match in length. The ninth pushes the edit count past the tick, taking WER over 100%.',
    ],
    [
      '下行已有一次替换、一次删除。每个蓝格再增加一次插入。',
      '分母取上行的十个参照词。插入操作只增加分子。',
      '插入八次时两行一样长。第九次插入让编辑次数越过刻度，词错误率超过 100%。',
    ],
  ),
  'matrix-factorization-techniques-recommender-systems': lesson(
    'factors',
    [
      'Start at 3.8, the overall mean plus the movie offset. The viewer’s offset sets the blue move.',
      'The feature products contribute 0.6 and −0.1. Their sum fixes the gold move at +0.5.',
      'The final dot moves one for one with the viewer offset. This example leaves the prediction unrounded.',
    ],
    [
      '从总体均值加电影偏置所得的 3.8 出发。蓝色位移由观众偏置决定。',
      '两组特征相乘分别贡献 0.6 和 −0.1，所以金色位移固定为 +0.5。',
      '观众偏置变多少，终点就跟着变多少。这里保留预测原值，不取整。',
    ],
  ),
  'item-based-collaborative-filtering-recommendation': lesson(
    'films',
    [
      'Each rating multiplies its similarity. The two-star film always contributes 0.4 to the numerator.',
      'The colored width tracks the sum of similarities. Gold contributes 0.2 even when blue disappears.',
      'Normalize by that width. Equal similarities give 3.5 stars, exactly between the two ratings.',
    ],
    [
      '每个评分乘对应相似度。两星电影始终给分子贡献 0.4。',
      '彩条总宽度表示相似度之和。即使蓝段消失，金段仍贡献 0.2。',
      '用相似度总和归一化。相似度相等时，预测是 3.5 星，恰好位于两个评分中间。',
    ],
  ),
  'probabilistic-relevance-framework': lesson(
    'normalizer',
    [
      'Stretch the document past the gold average-length tick. The three mentions spread out but their raw count stays fixed.',
      'Divide three by the length factor. At average length the adjusted count is exactly three.',
      'The score saturates as the adjusted count grows. Even a very short document cannot earn more than the unit term weight here.',
    ],
    [
      '把文档拉到超过金色的平均长度刻度。三处出现位置变得分散，原始词频仍是三次。',
      '用 3 除以长度因子。文档长度等于平均值时，调整后词频正好是 3。',
      '随着调整后词频增加，得分逐渐饱和。这里词项权重为 1，文档再短，得分也不会超过 1。',
    ],
  ),
  'translating-embeddings-modeling-multi-relational': lesson(
    'translating',
    [
      'Move the head three units right. The blue landing point at 5 misses the recorded green tail by 0.5.',
      'The movable black point is the comparison tail. Measure its distance to 5 in either direction.',
      'The alternative must be at least 1.5 away. Reaching either edge of the gold band is enough for zero loss.',
    ],
    [
      '把头实体向右移动三个单位。蓝色落点为 5，与绿色的已知尾实体相距 0.5。',
      '黑色动点是用来比较的尾实体。无论在左还是在右，都量它到 5 的距离。',
      '比较对象与落点的距离至少要有 1.5。到达金色区间的任一边界，损失就降到零。',
    ],
  ),
  'graph-attention-networks': lesson(
    'graphmix',
    [
      'Only the blue neighbor’s score changes. Exponentiation makes its weight positive even at a negative score.',
      'Both other neighbors have weight one before normalization. Increasing blue narrows both of their shares.',
      'Combine values 1, 4 and 7 using the three widths. At equal scores their mean is 4, before any final activation.',
    ],
    [
      '只有蓝色邻居的分数变化。即使分数为负，取指数后权重仍为正。',
      '其余两个邻居的未归一化权重都是 1。蓝色变宽时，另外两段的占比一起变小。',
      '按三段宽度组合数值 1、4 和 7。分数相等时，最后激活之前的均值为 4。',
    ],
  ),
  'neural-message-passing-quantum-chemistry': lesson(
    'messages',
    [
      'Read downward in rounds. A adds its own 1 and B’s old 2. It cannot yet see the blue value at C.',
      'At the same time, B receives both neighbors and keeps its old value. Its new total is @b.',
      'In round two, B can pass C’s influence to A. Follow the two blue arrows. Each short bar points left for a negative value and right for a positive one.',
    ],
    [
      '从上往下逐轮读。A 把自己的 1 和 B 原先的 2 相加，此时还看不到 C 处的蓝色数值。',
      '同一轮里，B 收到两侧邻居的值，再加上自身旧值，共得 @b。',
      '到第二轮，B 才能把 C 的影响传到 A。顺着两条蓝色箭头看。格内短条向左表示负数，向右表示正数。',
    ],
  ),
  'efficient-robust-approximate-nearest-neighbor': lesson(
    'hierarchy',
    [
      'Start with a factor of one at layer zero. Each step up the stack multiplies the denominator by sixteen. Equal additions to the bar length encode equal ratios.',
      'For a single node the probability of reaching layer @x is @b. Nodes that reach higher layers count here too.',
      'Multiply by 65,536. A fractional expectation describes an average over indexes, even though each actual node count is an integer.',
    ],
    [
      '第零层的因子为 1。每上一层，分母就乘 16。条长增加同样多，表示分母乘上相同的倍数。',
      '单个节点到达第 @x 层的概率为 @b。升到更高层的节点也计在这一层。',
      '再乘以 65,536。期望可以是小数，它是多个索引的平均值，每个实际索引的节点数仍为整数。',
    ],
  ),
};

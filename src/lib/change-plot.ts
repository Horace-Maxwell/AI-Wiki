import type { ExperimentKind, PaperDemo } from '../data/paper-experiments';
import * as m from './paper-lab';
import { sampleScores, sampleValues } from './paper-equations';
import { noisy } from './question-math';

type Words = readonly [en: string, zh: string];
type Metric = {
  axis: Words;
  read: (n: number, mode: number, focus: number) => number;
  compare: [number, number];
  prompt: Words;
  why: Words;
  unit?: 'probability' | 'count';
  marks?: 'dots' | 'steps';
};

// Each chart evaluates the real teaching calculation on the slider's discrete
// grid. Endpoints for comparison use the existing slider units, including
// log₂(side) for ViT. No observations from an article are plotted here.
export const metrics: Record<ExperimentKind, Metric> = {
  attention: {
    axis: ['Output for word 2', '第 2 个词的输出'],
    read: (n, mode) => m.attentionRow(1, !!mode, n).output,
    compare: [-4, 6],
    prompt: ['Can the fourth word reach the second?', '第 4 个词能影响第 2 个词吗？'],
    why: [
      'Compare the two ends. A causal mask excludes word 4. Allow all words below and repeat. Its value of 8 can now pull up the result.',
      '对比两端。因果掩码挡住了第 4 个词。切换下方的模式，让所有词都可见，再试一次。现在它的值 8 就能拉高结果。',
    ],
  },
  gradient: {
    axis: ['Slope with respect to w', '损失对 w 的导数'],
    read: (n) => 2 * (2 * (2 * n) + 3),
    compare: [-1, 0],
    prompt: ['Where do the two paths cancel?', '两条路径在哪里抵消？'],
    why: [
      'The square contributes 4w at the fork, the other path contributes 3. At w = −0.75 they cancel. The slider steps by 0.1, so the sign flips between −0.8 and −0.7.',
      '分叉处，平方这一路贡献 4w，另一路贡献 3。两者在 w = −0.75 时抵消。滑块步长为 0.1，所以能看到导数在 −0.8 与 −0.7 之间变号。',
    ],
  },
  adam: {
    axis: ['Weight after one update', '更新一次后的权重'],
    read: (n) => m.adamFirst(n).next,
    compare: [0.05, 1],
    prompt: [
      'Does a 20× gradient mean a 20× first step?',
      '梯度放大 20 倍，第一步也会放大 20 倍吗？',
    ],
    why: [
      'The first bias-corrected step divides by approximately the gradient magnitude. For the positive examples shown the weight lands near 0.97. Try zero next.',
      '经偏差修正后，第一步的分母接近梯度的绝对值。这里两个正梯度都让权重落在 0.97 附近。再试试 0。',
    ],
  },
  residual: {
    axis: ['Sum before activation', '激活前的和'],
    read: (n) => 2 + n,
    compare: [0, -2],
    prompt: ['What survives when the branch is silent?', '分支不出声时，还剩什么？'],
    why: [
      'The shortcut carries 2 even when the residual is zero. A residual of −2 cancels it before the activation.',
      '残差为 0 时，捷径仍把 2 送到终点。残差为 −2 时，两项在激活前恰好抵消。',
    ],
  },
  patch: {
    axis: ['Scores in one attention matrix', '单个注意力矩阵的分数个数'],
    unit: 'count',
    marks: 'dots',
    read: (n) => m.patches(2 ** n).scores,
    compare: [4, 3],
    prompt: ['How much does halving the patch side cost?', '图块边长减半，要多算多少分数？'],
    why: [
      'Halving the side makes four times as many patches. Every token scores every token, so the score count grows nearly sixteenfold. The extra class token explains the small difference.',
      '边长减半，图块数翻四倍。每个词元都要跟所有词元打分，分数个数接近原来的十六倍。额外的分类词元带来一点偏差。',
    ],
  },
  contrast: {
    axis: ['Probability of the selected label', '所选标签的概率'],
    unit: 'probability',
    read: (n, _, i) => m.rankLabels(n).probs[i]!,
    compare: [0, 60],
    prompt: ['Which label wins at 30°?', '转到 30°，谁领先？'],
    why: [
      'At 30° the image is equally close to A and B. They tie even after softmax. Pick C below to see why the other two each get a little less than half.',
      '在 30°，图像与 A、B 的夹角相等。softmax 之后两者依然并列。点下方的 C，看看为什么前两项各自不到一半。',
    ],
  },
  bert: {
    axis: ['Extra right-context words', '额外可见的右侧词数'],
    unit: 'count',
    marks: 'dots',
    read: (n) => 4 - n,
    compare: [1, 4],
    prompt: ['Where does seeing both sides help most?', '空缺在哪儿时，右侧线索最多？'],
    why: [
      'Mask the first word and the three words to its right are visible. Mask the last one and there are no extra words on that side. Extra context alone does not measure accuracy.',
      '遮住第一个词，右边还能看到三个词。遮住最后一个，右边就没有额外线索了。线索个数本身不能衡量准确率。',
    ],
  },
  rag: {
    axis: ['Probability of this answer token', '这个答案词元的概率'],
    unit: 'probability',
    read: (n) => (0.9 * n + 0.2 * (100 - n)) / 100,
    compare: [0, 100],
    prompt: ['What can the retriever change on its own?', '只改检索权重，能影响什么？'],
    why: [
      'The two passages give probabilities of 0.9 and 0.2. Reweighting alone moves the mixture between them. A high probability here gives no guarantee of factual accuracy.',
      '两段材料给出的概率分别是 0.9 和 0.2。只改检索权重，混合概率就在两者之间移动。概率高也不能保证事实正确。',
    ],
  },
  lora: {
    axis: ['Trainable adapter parameters', '适配器可训练参数'],
    unit: 'count',
    read: (n) => m.lowRank(n).adapter,
    compare: [409, 410],
    prompt: ['When does the adapter outgrow the full matrix?', '适配器什么时候反比原矩阵还大？'],
    why: [
      'Every extra rank adds 512 + 2,048 parameters. At rank 410 the two factors together exceed the full 1,048,576 entries. This counts parameters only.',
      '秩每增加 1，参数就多 512 + 2,048 个。到 410 时，两块矩阵合起来超过整块的 1,048,576 个参数。这里只数参数。',
    ],
  },
  rope: {
    axis: ['Rotated dot product', '旋转后的点积'],
    read: (n, mode) => m.rope(n, mode).dot,
    compare: [-3, 3],
    prompt: ['Does moving both arrows change the curve?', '两支箭头一起转，曲线会变吗？'],
    why: [
      'Use the shared shift below. The arrows turn together and their angle stays fixed. Changing the gap rotates just one relative to the other.',
      '切换下方的共同位移。两支箭头一起转，夹角不变。改相对距离时，两者的夹角才会变。',
    ],
  },
  budget: {
    axis: ['Training tokens in billions', '训练词元数（十亿）'],
    read: (n) => m.trainingBudget(n).tokens,
    compare: [4, 8],
    prompt: [
      'Double the parameters at the same budget. What gives?',
      '算力预算不变，参数翻倍会牺牲什么？',
    ],
    why: [
      'With the 6ND estimate, doubling N halves D. This curve shows feasible allocations. It cannot tell you which one has the lowest loss.',
      '按 6ND 估算，N 翻倍，D 就减半。曲线列出了预算允许的搭配。哪种搭配损失最低，还要做实验。',
    ],
  },
  flash: {
    axis: ['Final output after all blocks', '处理所有块后的输出'],
    read: (n) => m.blockRead(sampleScores, sampleValues, n).output,
    compare: [1, 8],
    prompt: [
      'Can a different block size change the final answer?',
      '换个分块大小，最终答案会变吗？',
    ],
    why: [
      'Each update rescales earlier sums to the new maximum. The intermediate numbers change. The final value agrees with the full row up to rounding.',
      '每次都按新的最大分数调整之前的和。中间数值会变，最后的值在舍入精度内与整行计算一致。',
    ],
  },
  draft: {
    axis: ['Overall chance of acceptance', '总体接受率'],
    unit: 'probability',
    read: (n) => m.draftAcceptance(n).accept,
    compare: [50, 80],
    prompt: ['Why does matching A still allow rejections?', 'A 的概率一样，为什么还有草稿被拒绝？'],
    why: [
      'The overlap is the sum of three smaller probabilities, one per token. At 50% the draft still splits the rest equally, while the target assigns 30% and 20%.',
      '把每个词元两边较小的概率加起来就是重叠量。A 占 50% 时，草稿仍把剩余份额平分，目标分布却分成 30% 和 20%。',
    ],
  },
  dpo: {
    axis: ['Loss on this pair', '这一对样本的损失'],
    read: (n) => m.dpoLoss(n),
    compare: [-4, 4],
    prompt: ['What happens when the preferred answer pulls ahead?', '偏好答案领先时会怎样？'],
    why: [
      'Positive change favors the preferred answer relative to the reference. With β fixed at 0.2 the loss falls. One pair cannot establish that the model is generally better.',
      '正的变化量表示相对参考模型更倾向偏好答案。固定 β 为 0.2，损失随之下降。一对样本无法证明模型整体更好。',
    ],
  },
  paging: {
    axis: ['Unused allocated slots', '已分配的空位'],
    unit: 'count',
    marks: 'steps',
    read: (n) => 8 * Math.ceil(n / 8) - n,
    compare: [8, 9],
    prompt: ['Why can a single token cost a whole page?', '为什么只多一个词元，就得多开一页？'],
    why: [
      'Eight tokens fill the first page. The ninth opens a page of eight and leaves seven slots empty. Those slots can absorb the next seven tokens.',
      '八个词元刚好填满第一页。第九个打开一页八个空位，用掉一个，还剩七个。接下来七个词元就有地方放了。',
    ],
  },
  group: {
    axis: ['Largest absolute advantage', '优势绝对值的最大值'],
    read: (n) => Math.max(...m.advantage(n).map(Math.abs)),
    compare: [7, 8],
    prompt: [
      'Why can eight correct answers give no ranking signal?',
      '八个答案都对，为什么反而排不出高低？',
    ],
    why: [
      'One miss stands out in a group of seven successes. All identical binary rewards have zero spread. This example returns zero for every advantage in that case.',
      '七对一错时，错的那一个很突出。二值奖励全相同时，离散程度为零。这个例子约定此时所有优势都取 0。',
    ],
  },
  pass: {
    axis: ['Chance of at least one pass', '至少通过一次的概率'],
    unit: 'probability',
    read: (n) => m.scorePass(n),
    compare: [1, 9],
    prompt: [
      'How many samples guarantee a pass in this pool?',
      '从这一池子里抽几份才能保证有一份通过？',
    ],
    why: [
      'There are only eight failures among ten candidates. Nine draws without replacement must include a pass. A fresh set of ten could have a different success rate.',
      '十个候选里只有八个失败。不放回抽九份，总有一份通过。换一批候选，成功率就可能不同。',
    ],
  },
  q: {
    axis: ['Updated action value', '更新后的动作价值'],
    read: (n) => m.valueUpdate(n).next,
    compare: [0, 1],
    prompt: ['How far does one experience move the estimate?', '一次经历能把估计推多远？'],
    why: [
      'Rate 0 holds the estimate at 2. Rate 1 replaces it with the current target of 4.6. Halfway gives 3.3. The target can change on the next update.',
      '学习率 0 保留原来的 2。学习率 1 直接采用这一步的目标 4.6。取一半就得到 3.3。下一步的目标还可能变。',
    ],
  },
  ppo: {
    axis: ['Clipped surrogate objective', '裁剪后的代理目标'],
    read: (n, mode) => m.pairClip(n, mode ? -1 : 1).min,
    compare: [0.6, 1.4],
    prompt: ['Which side of the curve flattens?', '曲线哪一边变平？'],
    why: [
      'A positive advantage stops rewarding ratios above 1.2. Flip the sign below. Now ratios below 0.8 bring no further improvement.',
      '优势为正时，比值超过 1.2 就不再多给奖励。把下方优势改成负数，比值小于 0.8 就不会再改善目标。',
    ],
  },
  graph: {
    axis: ['Updated feature of the selected node', '所选节点更新后的特征'],
    read: (n, _, i) => m.graphStep(n).updated[i]!,
    compare: [0, 3],
    prompt: ['Where does a change at the center travel?', '中间节点的变化传到了哪里？'],
    why: [
      'Each endpoint receives the center feature divided by √6. The center keeps a third of its own feature. Pick the three nodes below and compare the slopes.',
      '两端各自收到中心特征除以 √6 的结果。中间节点保留自身特征的三分之一。点下方三个节点比较斜率。',
    ],
  },
  diffuse: {
    axis: ['Selected noisy pixel', '所选像素加噪后的值'],
    read: (n, _, i) => noisy(n)[i]!,
    compare: [0, 1],
    prompt: ['What remains when noise power reaches one?', '噪声功率到 1 时还剩什么？'],
    why: [
      'At one, the original pixel has coefficient zero. The endpoint shows the fixed noise sample. Move back along this same draw to separate the two contributions.',
      '到 1 时，原像素的系数为零。终点显示固定的那次噪声取样。沿同一次取样往回拖，看两部分的贡献如何变化。',
    ],
  },
};

export function makePlot(e: PaperDemo, mode: number, focus: number) {
  const metric = metrics[e.kind];
  const x = (n: number) => (e.kind === 'patch' ? 2 ** n : n);
  const count = Math.round((e.max - e.min) / e.step);
  const vars = Array.from({ length: count + 1 }, (_, i) => Number((e.min + e.step * i).toFixed(9)));
  const points = vars.map((n) => ({ n, x: x(n), y: metric.read(n, mode, focus) }));
  const ys = points.map((p) => p.y);
  const [lo, hi] =
    metric.unit === 'probability' ? [0, 1] : [Math.min(0, ...ys), Math.max(0, ...ys)];
  const span = hi - lo || 1;
  const valueAt = (n: number) => points[Math.round((n - e.min) / e.step)]!;
  return { metric, points, lo, hi: lo + span, valueAt };
}

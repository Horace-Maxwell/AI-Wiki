import { lesson } from '../../lib/paper-picture';

export default {
  'outrageously-large-neural-networks': lesson(
    'router',
    [
      'Both experts are in. Subtract B’s score from both scores. Exponentiating gives A @a units for every one unit on B.',
      'Divide each mass by their sum. A now gets @b of the weight. B gets the rest, so the two colors fill one bar.',
      'A returns 6 and B returns 2. Give A a share p. Their contributions add up to 6p + 2(1 − p) = 2 + 4p. At a 50–50 split, A contributes 3 and B contributes 1.',
    ],
    [
      '两位专家都已入选。两人的分数同时减去 B 的分数，再取指数。B 得 1 份，A 得 @a 份。',
      '两人各自的份数除以总份数。A 占 @b，剩下的归 B。两种颜色恰好填满一条。',
      'A 输出 6，B 输出 2。设 A 的权重为 p，两份贡献相加得到 6p + 2(1 − p) = 2 + 4p。权重各占一半时，A 贡献 3，B 贡献 1。',
    ],
  ),
  'zero-memory-optimizations-toward-training': lesson(
    'zeropart',
    [
      'Only the green optimizer state is shared across devices here. Blue weights and gold gradients still cost 30 GB together.',
      'The second row also splits gradients. The full blue copy of the weights still takes 15 GB on each device.',
      'Now all three colors shrink together. Each device holds @c GB of model state before activations and temporary buffers.',
    ],
    [
      '第一行只把绿色的优化器状态分摊给各设备。蓝色权重和金色梯度加起来仍占 30 GB。',
      '第二行把梯度也分片，每台设备上完整的蓝色权重仍占 15 GB。',
      '最后三种颜色一起缩短。每台设备承担 @c GB 模型状态，尚未计入激活和临时缓冲。',
    ],
  ),
  'scaling-laws-neural-language-models': lesson(
    'scalingbudget',
    [
      'Read the rectangle’s width as a parameter multiplier. The fitted exponent 0.73 makes it grow more slowly than the budget.',
      'Height tracks tokens. With exponent 0.27 the height grows more slowly than the width.',
      'The rectangle’s area grows by @c times. Adding the exponents recovers one, so the product recovers the budget ratio.',
    ],
    [
      '矩形的宽度代表参数量的增长倍数。拟合指数为 0.73，因此参数量增长慢于预算增长。',
      '高度代表词元数。因为指数只有 0.27，高度增加得比宽度慢。',
      '矩形面积变为原来的 @c 倍。两个指数相加为 1，所以相乘后恰好还原预算倍数。',
    ],
  ),
  'language-models-are-few-shot': lesson(
    'twopaths',
    [
      'A must also take its second step. Only four tenths of the probability at its first step survive.',
      'B begins with 0.3 but keeps eight tenths of it. Its gold bar stays at @b.',
      'Try 0.6 for A’s opening. The two paths tie there, even though A starts twice as high.',
    ],
    [
      'A 还得走完第二步，第一步的概率乘以 0.4 才是整条路径的概率。',
      'B 从 0.3 起步，第二步保留八成，所以金条一直是 @b。',
      '把 A 的起点调到 0.6。虽然起步时是 B 的两倍，两条路径走完全程恰好打平。',
    ],
  ),
  'dense-passage-retrieval-open-domain': lesson(
    'retrievalgap',
    [
      'Measure both passages against the positive one. The rival has @a units of mass for each unit on the relevant passage.',
      'Normalize the two masses. Blue crosses the halfway mark only when the relevant passage scores higher.',
      'A small blue fraction makes its negative logarithm large. A tie costs about 0.693 nats.',
    ],
    [
      '把相关段落的权重定为 1，对手的相对权重就是 @a。',
      '把两个权重归一化。只有相关段落得分更高，蓝色占比才会过半。',
      '蓝色占比越小，负对数越大。打平时损失约为 0.693 纳特。',
    ],
  ),
  'measuring-massive-multitask-language-understanding': lesson(
    'mmlu',
    [
      'Each tile is one question. Exactly half the gold questions are filled, giving @a correct answers in subject B.',
      'Every blue question is correct. Add those to B’s filled tiles for a total of @b.',
      'The pooled score moves with the mix of subjects even though neither subject’s accuracy changes.',
    ],
    [
      '每格代表一道题。金色格子恰好填满一半，B 科答对 @a 道。',
      '蓝色题全部做对，再加上 B 科的实心格，共答对 @b 道。',
      '两科的正确率都没变。只要改变两科的题量占比，总正确率就会变化。',
    ],
  ),
  'switch-transformers': lesson(
    'capacity',
    [
      'The dashed line is the eight-slot limit. A can process @a tokens. Requests beyond that line turn gold.',
      'B has a separate limit of eight. Its empty slots cannot absorb A’s overflow under this routing rule.',
      'Count gold tiles across both rows. Those @c tokens skip the expert branch but can continue along the residual path.',
    ],
    [
      '虚线标出八个名额的上限。A 能处理 @a 个词元，越过虚线的请求标成金色。',
      'B 也有自己的八个名额。按这里的路由规则，B 的空位不能接手 A 溢出的请求。',
      '数一数两行的金色格子。这 @c 个词元跳过专家分支，仍可沿残差路径继续。',
    ],
  ),
  'finetuned-language-models-are-zero': lesson(
    'template',
    [
      'Place the two test scores on the same axis. Their midpoint gives each template equal weight.',
      'B won on development data. Its blue dot stays at 78 even when A scores higher on the test set.',
      'Subtract the midpoint from B. A negative gap means the preselected template fell below the average.',
    ],
    [
      '把两个测试分数标在同一条轴上。中点就是两种模板等权时的平均分。',
      'B 在开发集上胜出。即使 A 在测试集上更高，选中的蓝点仍停在 78。',
      '用 B 减去中点。如果差值为负，事先选中的模板这次低于平均分。',
    ],
  ),
  truthfulqa: lesson(
    'abstain',
    [
      'Replace a useful true answer with an abstention. A blue tick becomes a gold dash, while the single false answer stays put.',
      'Only ticks pass both tests. Divide the @a ticks by all ten answers, counting abstentions in the denominator.',
      'The gold segment is the gap. Under this convention abstaining counts toward truth but adds no useful answer.',
    ],
    [
      '把一条有用的真回答换成弃答。一个蓝勾变成金色横杠，唯一的误答保持不变。',
      '只有打勾的回答同时过两关。用 @a 个勾除以全部十次回答，弃答也计入分母。',
      '金色段就是差距。按这里的口径，弃答计入真实回答，却没有提供有用答案。',
    ],
  ),
  'chain-thought-prompting-elicits-reasoning': lesson(
    'units',
    [
      'Every outlined crate holds eight boxes. Multiply before subtracting so the units agree.',
      'Remove the five gold boxes from the delivery. The @b blue ones stay.',
      'Replace each blue box by its mass of 2 kg. The box count cancels, leaving @c kg.',
    ],
    [
      '每个大框是一只筐，里面有八盒。先乘再减，确保相减的数量都按盒计算。',
      '从送来的盒子里退回五个金色格，留下 @b 个蓝色格。',
      '每个蓝格对应 2 千克。盒数和每盒的质量相乘，单位中的“盒”约掉，得到 @c 千克。',
    ],
  ),
  'training-language-models-follow-instructions': lesson(
    'rewardcost',
    [
      'The sequence is four times as probable under the policy as under the reference. Its natural log ratio stays at @a.',
      'Multiply by β to set the backward arrow’s length. At zero there is no deduction.',
      'Start at 1 and subtract the penalty. The sampled reward can cross zero. One sample does not give the full KL divergence.',
    ],
    [
      '这条序列在策略下的概率是参考模型下的四倍，自然对数比固定为 @a。',
      '乘以 β 得到向左箭头的长度。β 为零时不扣分。',
      '从 1 出发扣掉惩罚，采样奖励可能降到零以下。单个样本不能给出完整的 KL 散度。',
    ],
  ),
  'self-consistency-improves-chain-thought': lesson(
    'voters',
    [
      'Read each box as three votes. There are three different places for the single error, hence the factor of three.',
      'The fourth box is a unanimous success. Independence lets us multiply the same accuracy three times.',
      'Compare the end of the winning mass to the gold single-vote mark. Below half, a majority amplifies errors.',
    ],
    [
      '每框三票。唯一的一张错票可能出现在三个位置，所以概率要乘以三。',
      '第四框表示三票全对。独立假设让我们可以把同一正确率连乘三次。',
      '把获胜部分的右端与金色单票刻度比较。单票正确率低于一半时，多数表决反而放大错误。',
    ],
  ),
  'constitutional-ai': lesson(
    'judgeclip',
    [
      'The blue dot is the target and the black tick is the prediction. Their signed difference gives the logit gradient.',
      'The lower row brings any outside target to the nearer end of the gold interval from 0.4 to 0.6.',
      'Try a target of 0.95. The arrow reverses because clipping brings the target to the other side of the fixed prediction.',
    ],
    [
      '蓝点是目标值，黑线是预测值。用预测减目标，得到损失对 logit 的梯度。',
      '下行把区间外的目标移到金色区间 [0.4, 0.6] 较近的一端。',
      '试试目标值 0.95。截断把目标移到固定预测值的另一侧，箭头随之反向。',
    ],
  ),
  react: lesson(
    'mandatory',
    [
      'Each tick earns one quarter of the partial score. Three ticks already look convincing.',
      'The lower bar requires all four ticks. One missing condition keeps the completion score at zero.',
      'The gap peaks at three matches. Meet the last condition and both scores jump to the same value.',
    ],
    [
      '每个勾能拿四分之一的分。勾上三项，部分得分就很可观。',
      '下条要求四项全中。即使只缺一项，完成分仍是零。',
      '匹配三项时，两种评分相差最大。最后一项达标，两种评分就都变成 1。',
    ],
  ),
  toolformer: lesson(
    'toolgate',
    [
      'The gold points are losses of 6 without a call and 4 with the call alone. Use the lower one as the hurdle.',
      'Measure from 4 to the blue point. Moving left means the returned content lowered the loss further.',
      'The gain must reach 1.5. A loss of 2.5 lands exactly on the green boundary and passes.',
    ],
    [
      '两个金点分别是不调用时的损失 6 和只写调用时的损失 4。选更低的 4 作比较基准。',
      '从 4 量到蓝点。向左说明返回的内容让损失进一步下降。',
      '收益至少要有 1.5。损失为 2.5 时恰好压在绿色边界上，算通过。',
    ],
  ),
  'lost-middle': lesson(
    'middle',
    [
      'Count gaps from the blue column to the closer end. Both ends have distance zero.',
      'This invented rule subtracts five percentage points per gap. The middle loses twenty points.',
      'The example is symmetric. Swap position 2 for 8 to see why this shape alone cannot establish a model’s real accuracy.',
    ],
    [
      '从蓝柱往较近的一端数间隔。两端的距离都是零。',
      '这条示例规则每隔一格扣五个百分点，正中间扣二十个百分点。',
      '示例左右对称。把第 2 位换成第 8 位，想一想为什么仅凭这个形状无法确定模型的实际准确率。',
    ],
  ),
  qlora: lesson(
    'doublequant',
    [
      'One 32-bit scale is shared across @x weights. The gold bar shows the share charged to each weight.',
      'Blue includes the 8-bit scale plus a share of a second 32-bit scale spread across 256 blocks.',
      'Green shows the saved fraction of the original scale cost. It excludes the bits that store the quantized weights themselves.',
    ],
    [
      '一个 32 比特的比例因子由 @x 个权重分摊。金条是每个权重负担的比特数。',
      '蓝条包括 8 比特的比例因子，还有 256 个块分摊的第二层 32 比特比例因子。',
      '绿色显示原比例因子开销中省下的部分，计算时没有计入量化权重本身所占的比特。',
    ],
  ),
  'tree-thoughts': lesson(
    'treewidth',
    [
      'The root proposes six children in one group. Changing the search width leaves this first group unchanged.',
      'Keep @x parents. Each adds a group of six dots at the next level, for @b proposals.',
      'Count proposals before pruning. The last two levels cost the same because each keeps the same number of parents.',
    ],
    [
      '根节点一次提出一组六个子节点。改变搜索宽度不会改变第一组。',
      '留下 @x 个父节点。每个父节点在下一层提出一组六个点，共 @b 个候选。',
      '在剪枝前统计提出的候选。后两层保留的父节点数相同，所以各自的开销也相同。',
    ],
  ),
  'let-s-verify-step-step': lesson(
    'verify',
    [
      'Each blue bar is the running product through that step. A weak middle factor shrinks every later bar.',
      'The green path repeats 0.8 three times. Its final product stays at @b.',
      'Compare the rightmost bars. The blue path needs a middle score just above 0.632 to win this product comparison.',
    ],
    [
      '每根蓝条都表示乘到这一步的累积结果。中间一项偏小，后面的条都会缩短。',
      '绿色路径连续乘三次 0.8，最终乘积固定为 @b。',
      '比较最右边两根条。按乘积比较，蓝色路径的中间分数要超过约 0.632 才能胜出。',
    ],
  ),
  mamba: lesson(
    'ssm',
    [
      'As the time interval grows, the blue fraction of the previous state decays exponentially.',
      'Start with the old value of 8. The blue length is what survives, @b units out of eight.',
      'Give the remaining weight to an input of 2. The state tends toward the tick at 2 as the interval increases.',
    ],
    [
      '时间间隔越长，蓝色标出的旧状态保留比例就按指数规律衰减。',
      '从旧值 8 出发。蓝条表示其中保留下来的 @b 个单位。',
      '把剩余权重分给数值为 2 的输入。间隔增大时，状态逐渐靠近刻度 2。',
    ],
  ),
  'swe-bench': lesson(
    'issuegate',
    [
      'Each square is one issue. The @a gray squares stop before the patch can be tested.',
      'Gold squares did apply but failed the tests. They account for four fifths of the applicable patches in this example.',
      'Only @c green squares pass both gates. Divide by all 100 issues when reporting the resolution rate.',
    ],
    [
      '每格代表一个问题。灰色的 @a 个补丁没能应用，还没到运行测试这一步。',
      '金色补丁应用成功，却没通过测试。例子中它们占所有能应用补丁的五分之四。',
      '只有 @c 个绿色格子过了两关。计算解决率时，分母仍是全部 100 个问题。',
    ],
  ),
  'generative-agents': lesson(
    'memoryrank',
    [
      'The old promise starts with little recency in gray but high importance in gold. Blue adds relevance to the question.',
      'Breakfast has a longer gray segment. Its three terms always reach the dashed mark at 1.3.',
      'Give the promise relevance 0.2 for a tie. A larger value brings the older memory to the front of this pair.',
    ],
    [
      '旧承诺的灰段较短，表示时间较久，金色重要性很高。蓝段再加上它与问题的相关性。',
      '早餐的灰段较长，三项总分始终到达 1.3 的虚线。',
      '把承诺的相关性设为 0.2，两者恰好打平。继续调高，较早的这条记忆就会排在早餐前面。',
    ],
  ),
};

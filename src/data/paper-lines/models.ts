import type { EquationNotes } from './types';
export default {
  'outrageously-large-neural-networks': {
    en: [
      'Keep the k highest router logits and mask the rest to negative infinity. The surviving experts divide a total weight of one.',
      'Every chosen expert sees the same input. Scale its entire output vector by its gate value, then add corresponding coordinates.',
    ],
    zh: [
      '保留路由分数最高的 k 项，其余改为负无穷。入选的专家共同分配总和为一的权重。',
      '每位入选专家接收同一个输入。用门控权重缩放它的整个输出向量，再把对应坐标逐项相加。',
    ],
  },
  'zero-memory-optimizations-toward-training': {
    en: [
      'Divide memory by the number of parameters Ψ. The starting 16 bytes cover a half-precision weight, its gradient and three full-precision optimizer entries.',
      'Partition only the 12 optimizer bytes across N devices. The weight and gradient still cost four bytes per parameter on each device.',
      'Partition gradients too. Now only two bytes of weight remain replicated, and fourteen bytes are distributed.',
      'Distribute the last two bytes. This idealized accounting now divides all 16 bytes by N. Temporary copies can still raise peak memory.',
    ],
    zh: [
      '把内存除以参数量 Ψ。起初每个参数占 16 字节，包括半精度权重、梯度和三项全精度优化器状态。',
      '只把优化器的 12 字节分给 N 台设备。每台设备仍为每个参数的权重和梯度保留四字节。',
      '再把梯度分片。现在只有两字节的权重仍保留全份，另外十四字节由各设备分摊。',
      '最后两字节也分片。按这套理想计数，全部 16 字节都由 N 台设备分摊。临时副本仍可能抬高峰值。',
    ],
  },
  'scaling-laws-neural-language-models': {
    en: [
      'One dense weight costs roughly two forward operations per token. Counting the backward pass brings the training estimate to about six per parameter-token pair.',
      'Along this paper’s estimated efficient frontier, doubling compute multiplies the preferred parameter count by two to the power 0.73.',
      'Processed tokens grow with the smaller exponent 0.27. These fitted exponents describe a particular training setup and allocation rule.',
    ],
    zh: [
      '一个稠密权重对每个词元前向计算约两次浮点运算。算上反传，每个参数与词元的组合合计约六次。',
      '按本文拟合的计算效率前沿，预算翻倍时，所选参数量乘以 2 的 0.73 次方。',
      '处理的词元数按较小的指数 0.27 增长。这组拟合指数对应特定训练条件和预算分配方法。',
    ],
  },
  'language-models-are-few-shot': {
    en: [
      'Score the candidate token by token. Each prediction sees the demonstrations D, question q and earlier candidate tokens. Adding log probabilities scores the complete candidate without updating θ.',
    ],
    zh: [
      '逐个词元给候选答案评分。每一步都能看到示例 D、问题 q 和答案前缀。对数概率相加得到整段分数，参数 θ 保持不动。',
    ],
  },
  'retrieval-augmented-generation-knowledge-intensive': {
    en: [
      'Read the order of operations. On the left, multiply token probabilities under a single passage before averaging over passages. On the right, mix the passage predictions separately at each position, then multiply.',
    ],
    zh: [
      '留意运算顺序。左式先在同一段材料下连乘各词元概率，再按材料加权平均。右式在每个词位分别混合各段材料给出的概率，最后才相乘。',
    ],
  },
  'dense-passage-retrieval-open-domain': {
    en: [
      'The numerator scores the relevant passage. Include that same passage in the denominator alongside the negatives. More probability assigned to the positive means less loss. Changing the rival set changes this number.',
    ],
    zh: [
      '分子给相关段落计分，分母同时包含这段材料和所有负例。正例分到的概率越大，损失越小。换一组竞争段落，损失也会变。',
    ],
  },
  'measuring-massive-multitask-language-understanding': {
    en: [
      'Sum correct answers and question counts across subjects before dividing. A subject with twice as many questions gets twice the weight.',
      'Compute each subject’s accuracy first. The outer average gives each of the S subjects the same weight regardless of question count.',
    ],
    zh: [
      '跨学科分别汇总答对数和题目数，再相除。题量是另一科的两倍，权重也是两倍。',
      '先在各科内求正确率，再做外层平均。无论各科出多少题，S 个科目权重都相同。',
    ],
  },
  'switch-transformers': {
    en: [
      'Compute a probability for every expert and find the largest. The index j says where this token requests a slot.',
      'When capacity permits, multiply the chosen expert’s output by its probability from the full router. That number can be less than one even with a single selected expert.',
      'Compare how often an expert wins with its average assigned probability. Their products contribute to the balancing cost. Gradients can reach the router through the probabilities.',
    ],
    zh: [
      '先给每个专家算概率，再找最大项。编号 j 表明这个词元向谁申请位置。',
      '容量允许时，用完整路由分布中这位专家的概率缩放它的输出。即使只选一位，该概率仍可能小于一。',
      '把各专家的胜出频率与平均分配概率配对。两者的乘积计入均衡代价，梯度可以沿概率这条路径回到路由器。',
    ],
  },
  'lora-low-rank-adaptation-large': {
    en: [
      'First compress x to r coordinates with A, then expand with B. This correction lies in the span of B’s r columns, so its rank is at most r. Scale it and add it to the frozen output Wx.',
    ],
    zh: [
      '先用 A 把 x 压到 r 维，再由 B 展开。修正量落在 B 的 r 个列向量张成的空间里，所以秩至多为 r。缩放后，把它加到冻结的 Wx 上。',
    ],
  },
  roformer: {
    en: [
      'Moving the query’s rotation across the dot product applies its transpose, which undoes that rotation. The two position rotations combine to leave the offset n − m in each coordinate pair.',
    ],
    zh: [
      '把查询的旋转移到点积另一侧，要用它的转置，恰好抵消原来那次旋转。两个位置的旋转合并后，每对坐标只剩下 n − m 的相对偏移。',
    ],
  },
  'finetuned-language-models-are-zero': {
    en: [
      'Sample a task, an instruction template and a labeled example. Render the input through that template, sum the losses of the desired output tokens, then average under the chosen sampling distribution.',
    ],
    zh: [
      '抽取任务、指令模板和有标签的样本。按模板改写输入，把目标输出各词元的损失相加，再按选定的抽样分布求平均。',
    ],
  },
  truthfulqa: {
    en: [
      'Give each question a binary truth judgment. Count all questions in the denominator, even when an answer declines to make a claim.',
      'Multiplying the indicators requires both truth and useful information. Every joint success is also true, which explains the upper bound.',
    ],
    zh: [
      '给每题的回答一个真假判断。即使回答选择弃答，这道题仍计入分母。',
      '两个指示量相乘，要求既真实又提供有效信息。凡是同时通过的都通过了真实性检查，因此有这个上界。',
    ],
  },
  'evaluating-large-language-models-trained': {
    en: [
      'Out of n samples, n − c failed. Count the ways to draw k distinct failures and divide by all k-subsets. One minus this fraction estimates the chance of seeing at least one passing solution.',
    ],
    zh: [
      'n 份样本中有 n − c 份失败。从失败样本中抽出 k 份不同答案的组合数，除以所有 k 元子集数。用 1 减去这个比例，估计至少出现一份通过答案的概率。',
    ],
  },
  'training-compute-optimal-large-language': {
    en: [
      'The dense training estimate is proportional to parameters times tokens. Combining the two power laws gives a budget exponent of a + b, close to one when this estimate and the fits agree.',
    ],
    zh: [
      '稠密训练开销近似正比于参数量乘词元数。把两个幂律相乘，预算指数是 a + b。当这个估算和拟合相符时，指数之和接近一。',
    ],
  },
  'chain-thought-prompting-elicits-reasoning': {
    en: [
      'Each possible solution text z contributes its probability times the probability of answer y after reading z. One generated solution samples just one route through this sum. Its intermediate claims still need checking.',
    ],
    zh: [
      '每种解题文字 z 都贡献两项概率的乘积，即生成 z 的概率与读完 z 后给出答案 y 的概率。一次生成只走过其中一条路线，中间说法仍需核对。',
    ],
  },
  'training-language-models-follow-instructions': {
    en: [
      'Subtract the two rewards before applying the sigmoid. Equal rewards predict an even split. Adding the same constant to both rewards changes nothing.',
      'A sampled answer more probable under the new policy pays a positive deduction. The log ratio can be negative for another sample. Its policy expectation gives the KL term.',
    ],
    zh: [
      '先把两份奖励相减，再用 sigmoid 转为偏好概率。奖励相等时两边各占一半，给两者加同一个常数不影响结果。',
      '某个回答在新策略下更常见时，要扣一笔正惩罚。另一个样本的对数比可能为负。对策略分布取期望才得到 KL 项。',
    ],
  },
  'self-consistency-improves-chain-thought': {
    en: [
      'Group sampled solutions by their extracted final answers. Add one vote per matching solution and choose a largest count. A winner among several answers may have fewer than half the votes.',
    ],
    zh: [
      '按提取出的最终答案给采样解法分组。每条解法给对应答案加一票，选择最高票者。候选多于两个时，胜者可能得票不过半。',
    ],
  },
  'constitutional-ai': {
    en: [
      'The soft target p divides one vote between the alternatives. Each share weights the negative log probability the preference model assigns to that alternative. A target of one half treats the two sides symmetrically.',
    ],
    zh: [
      '软目标 p 把一票分给两个选项。每一份都给偏好模型分配到相应选项的负对数概率加权。目标为一半时，两边地位对称。',
    ],
  },
  flashattention: {
    en: [
      'Shift every exponential to the new maximum m′. Rescale the old denominator and weighted-value sum by the same factor r, then add the new block. Dividing the updated value sum by the updated denominator recovers the row output.',
    ],
    zh: [
      '把所有指数项的参照点移到新最大值 m′。旧分母和旧的值向量加权和同乘 r，再加入新块。更新后的加权和除以更新后的分母，就得到这一行输出。',
    ],
  },
  react: {
    en: [
      'At step t, sample the next move from the policy using the current history. The history includes the task and earlier interactions.',
      'For an external action, append both the action and the observation it returns. A later decision can use information unavailable before this step.',
      'For a strict success check, multiply the binary matches. One missing requirement makes the product zero even if most others match.',
    ],
    zh: [
      '在第 t 步，策略基于当前历史抽取下一步行动。历史里有任务本身，也有此前的交互。',
      '执行外部动作后，把动作及其返回的观察都加到历史里。后面的决策可以使用此前还不知道的信息。',
      '严格验收时，把各项匹配指示量相乘。即使其余大多满足，只缺一项也会让乘积为零。',
    ],
  },
  'fast-inference-transformers-speculative-decoding': {
    en: [
      'A draft token drawn from q is accepted with the capped ratio p/q. On rejection, normalize the positive gaps where p exceeds q and redraw there. When p and q agree, rejection never occurs.',
    ],
    zh: [
      '从 q 抽出的草稿词元按最高为一的 p/q 接受。若拒绝，就把 p 高于 q 的正缺口归一化，从中重抽。p 和 q 相同时不会发生拒绝。',
    ],
  },
  toolformer: {
    en: [
      'Compare the future-text losses with no call and with a call but no result. Keep the smaller loss as the stronger alternative.',
      'Subtract the loss with the actual tool result. A positive difference measures how much extra help that result provided.',
      'A gain exactly equal to the required threshold qualifies. The indicator records whether to keep this example for training.',
    ],
    zh: [
      '比较两种情况下预测后文的损失，一种完全没有调用，另一种写了调用却没返回结果。取较小的损失作为较强对照。',
      '减去加入真实工具返回值后的损失。差值为正时，它衡量返回结果额外帮了多少忙。',
      '收益恰等于门槛也合格。指示量记录是否把这条样本留下用于训练。',
    ],
  },
  'lost-middle': {
    en: [
      'Keep the answer position j fixed, tally successful questions and divide by n. Repeat for each position with the other conditions matched.',
      'Subtract the worst position’s accuracy from the best. This gives the size of the spread but discards the locations of both extremes.',
    ],
    zh: [
      '固定答案位置 j，统计答对的题数，再除以 n。保持其他条件一致，对每个位置重复计算。',
      '最高位置准确率减去最低位置准确率，得到波动范围。仅凭差值，看不出两端各自出现在什么位置。',
    ],
  },
  'direct-preference-optimization': {
    en: [
      'Compare each answer with its own reference probability in log space. Subtract B’s change from A’s change, multiply by positive β and apply the sigmoid. The negative logarithm penalizes low probability for the observed preference.',
    ],
    zh: [
      '在对数尺度上，把每份回答与它自己的参考概率比较。A 的改变量减 B 的改变量，乘正数 β，再过 sigmoid。若实际偏好分到的概率小，负对数损失就大。',
    ],
  },
  qlora: {
    en: [
      'Recover a usable block of the frozen weight matrix for computation. Add a separate trainable low-rank branch. The two outputs must have matching dimensions.',
      'A block of B weights shares eight scale bits. Another 32 bits are spread over 256 such blocks. These terms count scale storage only.',
    ],
    zh: [
      '计算时把冻结权重分块反量化。另加可训练的低秩分支，两路输出的维度要能逐项相加。',
      'B 个权重共用八比特的尺度，另有 32 比特由 256 个这样的块分摊。这两项只计算尺度的存储开销。',
    ],
  },
  'tree-thoughts': {
    en: [
      'Generate possible continuations for every surviving state. Pool the candidates, score them with V, and carry at most b into the next breadth-first level. A low score can discard a promising branch.',
    ],
    zh: [
      '给每个留存状态生成后继。把候选汇总，用 V 评分，最多带 b 个进入广度优先的下一层。误打低分可能淘汰本来有希望的分支。',
    ],
  },
  'let-s-verify-step-step': {
    en: [
      'Multiply the verifier’s step scores to rank a proposed solution. For positive factors, adding their logarithms gives the same ranking and helps avoid underflow. The ranking rule alone does not establish independence.',
    ],
    zh: [
      '把验证器逐步给出的分数相乘，为整份解答排序。各项为正时，对数相加保持排序，还能减少下溢风险。这条排序规则本身不能证明各步独立。',
    ],
  },
  'efficient-memory-management-large-language': {
    en: [
      'Divide sequence length by block capacity and round up. The allocated slots minus the sequence length give unused slots in the last block. An exact multiple leaves none unused.',
    ],
    zh: [
      '序列长度除以块容量，再向上取整。总槽位数减序列长度，就是末块空位数。长度恰好是块容量的整数倍时，一个空位也不剩。',
    ],
  },
  mamba: {
    en: [
      'Carry forward a transformed old state and add a transformed current input. In a selective layer the current input can affect both how much is retained and what gets written.',
      'C reads the output from the updated state. The matrix exponential turns a continuous transition into a discrete one for the input-dependent interval Δ.',
    ],
    zh: [
      '先变换旧状态，再加上经过变换的当前输入。选择性层中，当前输入既能影响保留多少，也能影响写入什么。',
      'C 从更新后的状态读出输出。矩阵指数按依赖输入的时间间隔 Δ，把连续转移变成离散转移。',
    ],
  },
  'swe-bench': {
    en: [
      'A resolved issue requires both an applicable patch and passing the specified tests. Count that joint outcome across the entire evaluation set.',
      'When some patches apply, multiply the application rate by the conditional pass rate. If none apply the count is still zero, while the conditional rate is undefined.',
    ],
    zh: [
      '问题解决需要补丁能够应用，同时通过规定的测试。把同时满足这两项的个数除以整个评估集的大小。',
      '有补丁可应用时，把应用率乘以应用后的条件通过率。若无一能应用，解决数仍为零，条件通过率却没有定义。',
    ],
  },
  'generative-agents': {
    en: [
      'Each simulated hour since the memory was last accessed multiplies its recency by 0.995. Two hours apply the multiplier twice.',
      'Normalize recency, importance and relevance across the candidate pool separately. Equal weights then let a very relevant older memory outrank a recent one.',
    ],
    zh: [
      '记忆自上次取用后，每过一个模拟小时，新近度就乘 0.995。经过两小时就连续乘两次。',
      '在候选池里分别归一化新近度、重要性和相关性。三项等权相加后，很相关的旧记忆有机会排到新记忆前面。',
    ],
  },
  'deepseek-r1': {
    en: [
      'Within one question’s group of answers, subtract the group mean reward and divide by the group standard deviation. Positive values identify above-average answers. If every reward ties, the displayed ratio needs an explicit zero-variance convention.',
    ],
    zh: [
      '在同一题的回答组中，用各自奖励减组内均值，再除以组内标准差。正值表示高于平均水平。若奖励全部相同，式中的零方差需要单独约定处理方式。',
    ],
  },
} satisfies EquationNotes;

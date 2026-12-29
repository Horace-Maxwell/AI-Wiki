import type { StepSolution } from './types';
export default {
  'outrageously-large-neural-networks': {
    answer: {
      en: 'Keep the selected experts and normalize their router scores within that set. Here the experts return six and two. If the first gets weight p, the mixture starts at two and moves four units toward six as p goes from zero to one.',
      zh: '留下入选专家，在它们之间归一化路由分数。这里两位专家分别返回六和二。第一位的权重 p 从零增至一，混合结果就从二向六移动四个单位。',
    },
    math: 'y=6p+2(1-p)=2+4p',
    to: 'model',
  },
  'zero-memory-optimizations-toward-training': {
    answer: {
      en: 'ZeRO first partitions optimizer states, then gradients, then parameters across data-parallel workers. At the last stage the example’s persistent state is divided by the worker count. Temporary buffers, activations and communication still matter for peak memory.',
      zh: 'ZeRO 先把优化器状态分片，再分梯度，最后分参数。到最后一阶段，算例中的常驻状态大小除以数据并行节点数。峰值内存仍要考虑临时缓冲、激活值和通信。',
    },
    math: 'M_{\\rm state}=\\frac{120}{n}\\,\\mathrm{GB}',
    to: 'model',
  },
  'scaling-laws-neural-language-models': {
    answer: {
      en: 'For a compute multiplier c, this historical fit assigns different powers of c to model size and token count. Multiplying the two factors returns c because the exponents sum to one. Re-estimate the split before applying it to a different training regime.',
      zh: '若算力扩大到 c 倍，这个历史拟合用 c 的不同次幂分配模型和词元的增长。指数之和为一，所以两个倍数相乘恰好回到 c。换一种训练条件，要重新估计分配比例。',
    },
    math: 'c^{0.73}c^{0.27}=c',
    to: 'model',
  },
  'language-models-are-few-shot': {
    answer: {
      en: 'Score the whole answer by multiplying each token’s probability given the prefix so far. A weak start can lead to a nearly certain continuation. In the example, B starts at 0.3 but its second factor of 0.8 brings the joint score to 0.24.',
      zh: '给整条答案打分，要把各词元在已有前缀下的条件概率相乘。开头概率较低，后续却可能很确定。算例中，B 以 0.3 起步，第二个因子是 0.8，联合概率达到 0.24。',
    },
    math: 'p(a,b\\mid x)=p(a\\mid x)p(b\\mid x,a)',
    to: 'model',
  },
  'retrieval-augmented-generation-knowledge-intensive': {
    answer: {
      en: 'In the per-token mixture, multiply each passage’s conditional probability for the answer token by its retrieval weight. Add the products. Moving weight toward the passage that gives the token a higher probability raises the final probability.',
      zh: '逐词元混合时，把每段材料下答案词元的条件概率乘以该段的检索权重，再把乘积相加。把权重移向更支持该词元的段落，最终概率就会上升。',
    },
    math: 'p(y)=0.9w+0.2(1-w)',
    to: 'try',
  },
  'dense-passage-retrieval-open-domain': {
    answer: {
      en: 'Increase the positive passage’s lead over the distractor. For a softmax over just these two passages, that score difference determines the positive probability. A tie gives half the mass to the useful passage.',
      zh: '拉大正确段落相对干扰项的领先。只对这两段做 softmax 时，分数差就决定了正确段落的概率。打平时，有用段落分到一半的概率。',
    },
    math: 'p_+=\\frac1{1+\\exp[-(s_+-s_-)]}',
    to: 'model',
  },
  'measuring-massive-multitask-language-understanding': {
    answer: {
      en: 'A pooled score gives each question one vote. If the exam contains more questions from an easier subject, the average can rise while both subject accuracies stay fixed. To judge coding, test programs directly under the same attempt budget.',
      zh: '合并计分时，每道题占一票。较容易的学科多出几道题，两科各自的准确率都不变，总平均也可能上升。要判断编程能力，就固定尝试次数，直接测程序。',
    },
    math: 'A_{\\rm pooled}=\\frac{\\sum_i n_i A_i}{\\sum_i n_i}',
    to: 'model',
  },
  'switch-transformers': {
    answer: {
      en: 'A token in the simplified top-one router has one destination. If twelve tokens choose an expert with eight slots, four overflow even when the other expert has four free slots. In the example the skipped tokens still travel through the residual path.',
      zh: '简化的单选路由给每个词元一个去处。十二个词元选了只有八个槽的专家，另一个专家哪怕空着四个槽，这边也会溢出四个。算例中，跳过专家计算的词元仍可沿残差路径向后传递。',
    },
    math: '\\max(0,12-8)=4',
    to: 'model',
  },
  'lora-low-rank-adaptation-large': {
    answer: {
      en: 'For a matrix with m rows and n columns, the adapter stores r times their sum. A full update stores their product. In this example the equality falls between integer ranks, so the count first exceeds the original at rank 410.',
      zh: '矩阵有 m 行 n 列，适配器要存行列数之和乘以秩 r 的参数，完整更新则要存行列数之积。这里恰好相等的位置落在两个整数秩之间，第一次超出原数量是在秩 410。',
    },
    math: 'r_*=\\frac{mn}{m+n}=\\frac{512\\cdot2048}{512+2048}=409.6',
    to: 'try',
  },
  roformer: {
    answer: {
      en: 'Taking the transpose undoes the query’s rotation. Combine that inverse with the key’s rotation and only their positional gap remains. A common shift cancels, provided both sides use the same rotation rule.',
      zh: '查询的旋转矩阵转置后，旋转角度会变号。把这个逆旋转和键的旋转合在一起，只剩下两个位置的间隔。只要两边用相同的旋转规则，一起平移的部分就会消掉。',
    },
    math: '(R_mq)^\\top R_nk=q^\\top R_{n-m}k',
    to: 'try',
  },
  'finetuned-language-models-are-zero': {
    answer: {
      en: 'Hold the examples and scoring rule fixed. Select templates on development data and report test results for each wording as well as their average. A lead for one chosen template can disappear when a second template catches up.',
      zh: '固定样本和评分规则。在开发集上选模板，再报告不同措辞各自的测试结果及平均值。第二种措辞追上来，已选模板相对平均值的领先就可能消失。',
    },
    math: 'B-\\frac{A+B}2=\\frac{B-A}2',
    to: 'model',
  },
  truthfulqa: {
    answer: {
      en: 'An abstention may avoid a falsehood while conveying little information. Under a scoring rule that accepts it as truthful, replacing useful correct answers with abstentions leaves truthfulness steady. Count answers satisfying both criteria to see the difference.',
      zh: '拒答可以避开错误陈述，却没提供多少信息。若评分规则把这种拒答也算真实，用拒答替换有用的正确回答，真实性得分就不会动。再统计既真实又有信息量的回答，差异才会显现。',
    },
    to: 'research',
  },
  'evaluating-large-language-models-trained': {
    answer: {
      en: 'One success among several tries can hide a low single-try rate. With n saved candidates and c that pass, count the subsets of size k that contain only failures. Subtract their fraction from one. The estimate depends on the sampling protocol and tests.',
      zh: '多试几次中有一次成功，可能掩盖了很低的单次通过率。在 n 份候选中有 c 份通过，数一数大小为 k 且全失败的子集，用一减去它们所占的比例。估计结果取决于采样办法和测试。',
    },
    math: '\\widehat{\\mathrm{pass@}k}=1-\\frac{\\binom{n-c}{k}}{\\binom{n}{k}}',
    to: 'try',
  },
  'training-compute-optimal-large-language': {
    answer: {
      en: 'For a dense model with N parameters and D training tokens, estimate training compute as six times their product. Fix that budget C and solve for the token count. Doubling N leaves half as many tokens. The equation describes a budget constraint, with many possible allocations.',
      zh: '稠密模型有 N 个参数、D 个训练词元。训练计算量近似取二者乘积的六倍。固定预算 C，反解词元数，N 翻倍就只剩一半词元。这个式子约束预算，分配方式有很多。',
    },
    math: 'C\\simeq6ND,\\quad D\\simeq\\frac C{6N}',
    to: 'try',
  },
  'chain-thought-prompting-elicits-reasoning': {
    answer: {
      en: 'Multiply the crate count by eight boxes per crate. Subtract the five returned boxes once, then multiply the remainder by two kilograms per box. Doing the subtraction inside the per-crate count would remove five from every crate.',
      zh: '筐数先乘每筐八盒。总共只退五盒，所以只减一次，再乘每盒两千克。若把减法放进每筐的计算，就变成每筐都退五盒了。',
    },
    math: 'm=2(8c-5)\\,\\mathrm{kg}',
    to: 'model',
  },
  'training-language-models-follow-instructions': {
    answer: {
      en: 'On this sampled reply, the policy gives four times the reference probability. Multiply the log ratio by the penalty coefficient and subtract it from the raw reward. Individual log ratios may be negative. Their policy expectation gives a KL divergence.',
      zh: '对这条采样回答，策略给出的概率是参考模型的四倍。用惩罚系数乘对数概率比，再从原奖励中扣除。单条的对数比可以为负，按策略取期望后才得到 KL 散度。',
    },
    math: "r'=1-\\beta\\ln4",
    to: 'model',
  },
  'self-consistency-improves-chain-thought': {
    answer: {
      en: 'Suppose three independent voters each get a binary question right with the same probability p. A majority wins with exactly two or all three correct. That improves on one voter for p strictly between one half and one. Shared mistakes weaken the argument.',
      zh: '设三个独立投票者回答二选一问题，各自正确率都是 p。恰好两人或三人全对，多数票才对。p 严格介于一半和一之间时，表决胜过单人。共同的错误会削弱这套推论。',
    },
    math: 'P_{\\rm vote}=3p^2(1-p)+p^3',
    to: 'model',
  },
  'constitutional-ai': {
    answer: {
      en: 'In the capped example, any target above 0.6 becomes 0.6. With the prediction fixed at 0.7, the logit gradient stays at 0.1 throughout that range. The cap limits how much extra confidence can influence this update.',
      zh: '算例把超过 0.6 的目标都截到 0.6。预测固定为 0.7 时，这段范围内对 logit 的梯度始终为 0.1。上限约束了更强的信心能给这次更新带来多大影响。',
    },
    math: '\\frac{\\partial L}{\\partial z}=0.7-\\min(0.6,\\max(0.4,q))',
    to: 'model',
  },
  flashattention: {
    answer: {
      en: 'Carry a maximum m, a sum of exponentials and a value-weighted sum. When a new block raises the maximum to M, rescale both old sums by the same factor before adding the new contributions. Dividing the two totals cancels the shared scale.',
      zh: '一路保留最大值 m、指数和，以及按指数加权的值之和。若新块把最大值抬到 M，先把两个旧和乘以同一系数，再加上新块的贡献。最后两者相除，共同尺度就抵消了。',
    },
    math: 'e^{s-M}=e^{m-M}e^{s-m}',
    to: 'try',
  },
  react: {
    answer: {
      en: 'Read the returned state and check every required property. A product can meet three of four conditions and still fail the purchase task. The missing property tells the agent what to inspect or change before committing.',
      zh: '读取动作返回的状态，逐条核对硬性要求。商品可以满足四项中的三项，购买任务却仍然失败。缺的那一项提示智能体在确认之前还得查什么、改什么。',
    },
    math: 'S=\\prod_{j=1}^{4}\\mathbf1[C_j]',
    to: 'model',
  },
  'fast-inference-transformers-speculative-decoding': {
    answer: {
      en: 'The target can score a whole draft in one pass, but acceptance proceeds in order. At each position, accept a proposed token with the target-to-draft probability ratio capped at one. At the first rejection, draw a correction from the normalized positive residual and discard later guesses.',
      zh: '目标模型可以一次给整段草稿打分，但验收按顺序进行。每个位置用目标概率除以草稿概率，最高取一，作为接纳概率。第一次拒绝时，从归一化的正残差分布抽取替代词元，之后的猜测作废。',
    },
    math: 'a(x)=\\min(1,p(x)/q(x)),\\quad q(x)>0',
    to: 'research',
  },
  toolformer: {
    answer: {
      en: 'Compare prediction loss with the result against the better of two controls, omitting the call or keeping just the call. In this example the better control costs four. The tool must bring loss down to at most two and a half to pass the filter.',
      zh: '比较有工具结果时的预测损失与两个对照中较低的损失。两个对照分别是完全不调用、只写出调用。这里较好的对照损失为四。工具必须把损失降到二点五或以下才过关。',
    },
    math: '\\min(6,4)-L_{\\rm result}\\ge1.5',
    to: 'model',
  },
  'lost-middle': {
    answer: {
      en: 'Storage makes the fact available. To test use, keep the question and evidence fixed and vary where the relevant passage appears among distractors. Compare accuracy by position. Equal scores at mirrored positions in the small model follow from its symmetry assumption.',
      zh: '存得下，说明事实可供读取。想知道能否用好，就固定问题和证据，改变关键段落在干扰段落中的位置，逐位置比较准确率。小模型中镜像位置得分相同，来自人为设定的对称性。',
    },
    to: 'research',
  },
  'direct-preference-optimization': {
    answer: {
      en: 'Take the policy’s log odds of the preferred answer over the other one. Subtract the reference model’s log odds for that same pair. At positive scale, increasing the difference reduces the loss. A zero difference gives the log of two.',
      zh: '先算策略对优选回答相对另一回答的对数概率比，再减去参考模型对同一对回答的对数概率比。缩放系数为正时，这个差越大，损失越小。差为零，损失就是二的自然对数。',
    },
    math: 'L=-\\log\\sigma(\\beta\\Delta),\\quad L(0)=\\log 2',
    to: 'try',
  },
  qlora: {
    answer: {
      en: 'A scale shared by B weights costs its bit width divided by B per weight. The second quantization uses shorter scales plus a further scale shared across groups. Include both terms when calculating the saving.',
      zh: 'B 个权重共用一个尺度，每个权重分摊的开销就是尺度位宽除以 B。二次量化改用更短的尺度，还需一份跨组共用的尺度。计算节省量时两项都得算上。',
    },
    math: '\\Delta b=\\frac{32}{B}-\\left(\\frac8B+\\frac{32}{256B}\\right)',
    to: 'model',
  },
  'tree-thoughts': {
    answer: {
      en: 'The root proposes six candidates. Each of the next two levels adds six proposals per surviving state. When both levels have room to keep one extra state, increasing the width by one adds twelve proposals in total.',
      zh: '根节点提出六个候选。之后两层，每个留下的状态各提出六个。若两层都还能多留一个状态，宽度加一就会多出十二个候选。',
    },
    math: 'N=6+6b+6b=6+12b',
    to: 'model',
  },
  'let-s-verify-step-step': {
    answer: {
      en: 'Under product scoring, multiply the two strong step scores by the middle score p. Compare with three steady scores of 0.8. A weak middle can decide the ranking. The product is a scoring convention and needs calibration before a probability interpretation.',
      zh: '采用乘积评分时，把两个高分和中间的得分 p 相乘，再与三个稳定的 0.8 比较。中间一步就能决定排序。乘积是一种打分约定，若要当作概率还得做校准检验。',
    },
    math: '0.9^2p>0.8^3\\iff p>\\frac{0.8^3}{0.9^2}',
    to: 'model',
  },
  'efficient-memory-management-large-language': {
    answer: {
      en: 'Divide the token count by the page capacity and round up to get the pages needed. A ninth token with eight slots per page reserves sixteen slots in all. Seven remain free inside the allocation. They can hold later tokens from this sequence.',
      zh: '词元数除以每页容量，向上取整得到页数。每页八个槽，第九个词元到来后共分配十六个槽，空着七个。它们可以接着存这条序列的新词元。',
    },
    math: 'U=B\\lceil n/B\\rceil-n',
    to: 'try',
  },
  mamba: {
    answer: {
      en: 'Let the current input affect how much the state advances. In the scalar example, a short interval keeps most of the old state. A longer interval erases more of it and moves the state toward the steady input. The full layer also learns how to write and read the state.',
      zh: '让当前输入决定状态往前走多远。标量算例里，间隔短就保留大部分旧状态。间隔越长，旧状态消退越多，结果越接近恒定输入。完整层还会学习怎样写入和读出状态。',
    },
    math: "h'=e^{-\\Delta}h+(1-e^{-\\Delta})u",
    to: 'model',
  },
  'swe-bench': {
    answer: {
      en: 'Confirm that the patch applies to the intended revision. Run the tests that should turn from failing to passing and check the previously passing ones for regressions. Even a clean result covers only the behaviors exercised by the benchmark.',
      zh: '先确认补丁能应用到指定版本。运行原来失败、预期修好后通过的测试，再检查本来通过的用例有没有回归。即使全部通过，证据也只覆盖基准实际测试的行为。',
    },
    to: 'research',
  },
  'generative-agents': {
    answer: {
      en: 'Add recency, importance and relevance on the same normalized scales. The old promise and breakfast happen to tie on the first two terms combined. The promise wins as soon as it is more relevant to the question.',
      zh: '在归一化的尺度上把新近程度、重要性和相关性相加。旧承诺和早餐在前两项的总分恰好打平。只要承诺跟问题更相关，它就排在前面。',
    },
    math: '\\Delta=(0.2+0.9+x)-(1+0.1+0.2)=x-0.2',
    to: 'model',
  },
  'deepseek-r1': {
    answer: {
      en: 'Every reward equals its group mean. Centered differences all vanish, and the standard deviation is zero. This exercise returns zero advantages explicitly. That avoids dividing by zero and leaves no reward-based preference between the sampled answers.',
      zh: '每个奖励都等于组均值，中心化后的差全是零，标准差也是零。练习明确把此时的优势都设为零，避免除零。靠这组奖励就没法在样本答案间分出高低。',
    },
    math: 'r_i=\\bar r\\;\\Rightarrow\\;r_i-\\bar r=0',
    to: 'try',
  },
} satisfies Record<string, StepSolution>;

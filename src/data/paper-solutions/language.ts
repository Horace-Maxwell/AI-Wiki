import type { StepSolution } from './types';
export default {
  'mathematics-statistical-machine-translation': {
    answer: {
      en: 'Weight each possible alignment by its prior probability and the likelihood of the translated word. Divide by the sum across alternatives. With equal priors, the largest lexical likelihood wins, yet several alignments can remain plausible.',
      zh: '每个对齐方案的先验概率乘上译词在该方案下的似然，再除以所有方案的总和。先验相等时，词汇似然最大的方案排第一，其他对齐也可能说得通。',
    },
    math: 'p(a\\mid w)=\\frac{p(a)p(w\\mid a)}{\\sum_b p(b)p(w\\mid b)}',
    to: 'model',
  },
  'bleu-method-automatic-evaluation-machine': {
    answer: {
      en: 'A short translation can have high precision by omitting difficult material. When candidate length c is shorter than the effective reference length r, multiply the geometric mean of precisions by a factor below one. It reaches one at equal lengths.',
      zh: '短译文只要略过难译内容，也可能有较高的精确率。候选长度 c 短于有效参考长度 r 时，给精确率的几何平均数乘上小于一的因子。两者一样长时，因子达到一。',
    },
    math: '\\mathrm{BP}=\\exp(\\min(0,1-r/c)),\\quad c>0',
    to: 'model',
  },
  'neural-probabilistic-language-model': {
    answer: {
      en: 'Perplexity is the reciprocal geometric mean of the probabilities of the observed tokens. For two positions, multiplying one probability by four multiplies that mean by two, so perplexity halves.',
      zh: '困惑度是实际出现的词元概率的几何平均数的倒数。若只有两个位置，其中一个概率乘四，几何平均数就乘二，困惑度随之减半。',
    },
    math: '\\mathrm{PPL}=(p_1p_2)^{-1/2}',
    to: 'model',
  },
  'efficient-estimation-word-representations-vector': {
    answer: {
      en: 'In the continuous bag-of-words example, average the two context features. A positive output weight then turns a larger average into a higher score for the candidate. The averaging step discards which neighbor was on the left.',
      zh: '在连续词袋算例中，先平均两个上下文特征。候选词的输出权重为正，平均值越大，得分就越高。取平均这一步也丢掉了哪个邻居在左边的信息。',
    },
    math: 'h=\\frac{x_L+x_R}{2},\\quad s=wh',
    to: 'model',
  },
  'distributed-representations-words-phrases-their': {
    answer: {
      en: 'For a sampled negative, ascent on the log objective pushes the score down. The higher its current score, the larger the magnitude of this correction. Writing the objective as a loss to minimize reverses the gradient sign.',
      zh: '对抽到的负例，沿对数目标做梯度上升会压低得分。得分越高，修正幅度越大。若把目标改写成要最小化的损失，梯度符号就会反过来。',
    },
    math: '\\frac{d}{ds}\\log\\sigma(-s)=-\\sigma(s)',
    to: 'model',
  },
  glove: {
    answer: {
      en: 'The fitted dot product plus bias terms tracks the logarithm of a positive co-occurrence count. Doubling the count adds a constant to that target. Once the weighting function saturates, the residual still changes.',
      zh: '拟合的点积加上偏置项，目标是正共现次数的对数。次数翻倍，目标就增加一个常数。权重函数即使已经饱和，残差仍会变化。',
    },
    math: '\\ln(2X)-\\ln X=\\ln 2',
    to: 'model',
  },
  'enriching-word-vectors-subword-information': {
    answer: {
      en: 'Add a boundary symbol at each end. A span of length k can start at every position where k symbols still fit. Sum over the allowed lengths to count possible spans, then compare their contents to find which ones are shared.',
      zh: '首尾各加一个边界符。长度为 k 的片段可以从任何还放得下 k 个符号的位置开始。把各长度的片段数相加，再比较片段内容，才能确定哪些相同。',
    },
    math: 'N=\\sum_{k=3}^6\\max(0,L+2-k+1)',
    to: 'model',
  },
  'sequence-sequence-learning-neural-networks': {
    answer: {
      en: 'Match input and output positions in their original order. Reversal puts the first input right beside the first output. It also pushes the last input to the far end. With eight of each and no stop symbols, the gaps run from one to fifteen.',
      zh: '按原顺序把输入和输出逐一配对。输入倒序后，原来第一个输入挨着第一个输出，原来最后一个输入却被推到最远端。输入和输出各八项、忽略停止符时，间距从一到十五。',
    },
    math: 'd_i=(8+i)-(9-i)=2i-1',
    to: 'model',
  },
  'neural-machine-translation-jointly-learning': {
    answer: {
      en: 'At every output step, score the source annotations against the decoder state. Normalize those scores and form a new weighted context. With just two values, the context slides between them as the weight changes.',
      zh: '每次输出前，用解码器状态给各个源端表示打分。分数归一化之后，加权得到新的上下文。只有两个值时，上下文会随权重在两者之间移动。',
    },
    math: 'c=(1-\\alpha)\\,2+\\alpha\\,8=2+6\\alpha',
    to: 'model',
  },
  'neural-machine-translation-rare-words': {
    answer: {
      en: 'Each nonoverlapping merge replaces two symbols by one. In the example both “map” and “mat” begin with the same pair, so one symbol disappears from every copy. Recount adjacent pairs before choosing the next merge.',
      zh: '每合并一对互不重叠的符号，就从两个变成一个。算例里的 “map” 和 “mat” 以同一对符号开头，每出现一次就能少用一个符号。下一轮要重新统计相邻符号对。',
    },
    math: 'N_{\\rm after}=N_{\\rm before}-N_{\\rm merges}',
    to: 'model',
  },
  'attention-all-you-need': {
    answer: {
      en: 'A query asks what to retrieve. Its dot products with the keys determine weights after scaling, masking and normalization. The values carry the information that gets mixed. In the causal example the fourth value gets zero weight at the second position, however high its raw score.',
      zh: '查询说明要找什么。它和各键的点积经过缩放、掩码和归一化，决定权重。真正拿来混合的信息由值携带。在因果算例中，第四项的原始分数再高，在第二个位置的权重也是零。',
    },
    math: 'o_i=\\sum_{j\\le i}\\frac{\\exp(q_i^\\top k_j/\\sqrt{d_k})}{\\sum_{t\\le i}\\exp(q_i^\\top k_t/\\sqrt{d_k})}\\,v_j',
    to: 'qkv',
  },
  'deep-contextualized-word-representations': {
    answer: {
      en: 'A task learns a set of mixing weights over language model layers and a scale. Two tasks can therefore use different mixtures even for the same word in the same sentence. The underlying contextual vectors can stay fixed.',
      zh: '每个任务学习一组语言模型层的混合权重和一个缩放系数。同一句里的同一个词，用于两个任务时也可以有不同的混合方式。底层上下文向量可以保持不动。',
    },
    math: 'v=\\gamma\\sum_j s_jh_j,\\qquad \\sum_j s_j=1',
    to: 'model',
  },
  'improving-language-understanding-generative-pre': {
    answer: {
      en: 'The original GPT recipe can keep next-token prediction as an auxiliary objective during fine-tuning. Increasing its coefficient gives that task more influence on the shared weights. A larger combined loss on the same frozen batch can simply reflect the new coefficient.',
      zh: '原始 GPT 的微调方案可以保留预测下一个词元这项辅助目标。调高它的系数，它对共享权重的影响就变大。同一批数据上固定模型，总损失增大可能只是系数变了。',
    },
    math: 'L=L_{\\rm task}+\\lambda L_{\\rm LM}',
    to: 'model',
  },
  'bert-pre-training-deep-bidirectional': {
    answer: {
      en: 'A masked word in the middle can draw on words to its right. At the end, no ordinary right-hand words remain. The extra right context compared with a left-to-right reader falls to zero without changing the encoder architecture.',
      zh: '遮住句中的词，还能借助它右边的词。移到句末，右边就没有普通词了。编码器结构没变，相对从左到右阅读多出的右侧上下文却降到了零。',
    },
    math: 'N_{\\rm right}=L-i',
    to: 'try',
  },
  'language-models-are-unsupervised-multitask': {
    answer: {
      en: 'A prefix changes the conditional probability of each continuation. In the simplified example, discard mass m from competing alternatives and divide the remaining probabilities by their sum. A real model can also change the ranking among the alternatives that remain.',
      zh: '前缀会改变各个续写的条件概率。简化算例里，从其他候选中去掉概率质量 m，再用余下的总概率做归一化。真实模型还可能改变剩余候选的排名。',
    },
    math: "p'=\\frac{0.3}{1-m},\\quad 0\\le m\\le0.7",
    to: 'model',
  },
  'exploring-limits-transfer-learning-unified': {
    answer: {
      en: 'Each gap gets a sentinel in the input and a matching sentinel in the target. The hidden token count cancels when you add the lengths. With a final target sentinel and no padding or end token, each extra gap costs two positions.',
      zh: '输入里每个缺口有一个哨兵标记，目标里也有对应标记。两边长度相加，隐藏词元数相消。算上目标末尾的哨兵，不算填充和结束符，每多一个缺口就多两个位置。',
    },
    math: 'L_{\\rm total}=(40-6+g)+(6+g+1)=41+2g',
    to: 'model',
  },
  squad: {
    answer: {
      en: 'Returning all the reference words preserves recall. Extra words reduce precision, so their harmonic mean falls. In the example an answer with both correct tokens and two extra ones gets a recall of one but precision of only one half.',
      zh: '参考答案的词全找齐，召回率就保住了。多出来的词却会拉低精确率，两者的调和平均数随之下降。算例里，两个正确词元外加两个多余词元，召回率为一，精确率只有一半。',
    },
    math: 'F_1=\\frac{2PR}{P+R}=\\frac23',
    to: 'model',
  },
} satisfies Record<string, StepSolution>;

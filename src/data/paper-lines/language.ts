import type { EquationNotes } from './types';
export default {
  'mathematics-statistical-machine-translation': {
    en: [
      'For each target position, average the lexical probability over all source positions, including the null source. Conditional independence lets the m averages multiply.',
      'Once the words are observed, divide one possible parent’s lexical probability by the sum across all parents. The uniform prior cancels.',
    ],
    zh: [
      '对每个目标位置，给所有源位置的词汇概率取平均，空源也算在内。条件独立性让这 m 个平均值可以相乘。',
      '已知两边词语后，用一个候选来源的词汇概率除以所有来源的概率之和。均匀的先验因子相互抵消。',
    ],
  },
  'bleu-method-automatic-evaluation-machine': {
    en: [
      'Limit a phrase’s match count to the largest count in any one reference. Repeating a word cannot earn unlimited credit.',
      'For a short candidate, r/c exceeds one and the exponent becomes negative. Once c reaches r, the multiplier stays at one.',
      'Exponentiating a weighted average of log precisions gives the geometric mean. Apply the length factor last. A zero precision at a positively weighted order gives zero unsmoothed BLEU.',
    ],
    zh: [
      '每个短语的匹配次数不能超过单个参考译文中出现次数的最大值。反复堆同一个词无法无限得分。',
      '译文太短时，r/c 大于一，指数为负。c 达到 r 后，乘数保持为一。',
      '对数精确率加权平均后取指数，就得到几何平均数。最后再乘长度系数。只要正权重的某一阶精确率为零，未平滑的 BLEU 就为零。',
    ],
  },
  'neural-probabilistic-language-model': {
    en: [
      'Look up one vector for each of the previous n − 1 words and concatenate them in order. Swapping two words swaps their blocks of coordinates.',
      'The hidden path mixes features through tanh. The optional direct path Wx can change scores without passing through that nonlinearity.',
      'Normalize the scores to predict the next word. For perplexity, keep the probabilities of the words actually observed, average their negative logs and exponentiate.',
    ],
    zh: [
      '把前 n − 1 个词逐个查表，向量按原序拼接。两个词换位，对应的两段坐标也会换位。',
      '隐层通路经过 tanh 混合特征。可选的直连通路 Wx 可以绕过这个非线性函数，直接影响分数。',
      '对分数归一化得到下一词的分布。计算困惑度时，只取实际出现的词的概率，负对数求平均后再取指数。',
    ],
  },
  'efficient-estimation-word-representations-vector': {
    en: [
      'CBOW averages context vectors to predict the center word. The dot product asks how well one output vector agrees with that average.',
      'Skip-gram reverses the direction. Use the center word to predict each neighbor and add the separate negative log probabilities.',
      'For the analogy test move from c by the displacement from a to b. Search for the nearest direction by cosine while excluding the three prompt words.',
    ],
    zh: [
      'CBOW 把上下文向量取平均来预测中心词。点积衡量每个输出向量与这个均值的匹配程度。',
      'Skip-gram 把方向倒过来。用中心词分别预测各个邻居，再把每项负对数概率相加。',
      '类比测试从 c 出发，加上从 a 到 b 的位移。排除题面给出的三个词，再按余弦找方向最接近的词。',
    ],
  },
  'distributed-representations-words-phrases-their': {
    en: [
      'Take word counts to the three-quarter power before normalizing. This softens the advantage frequent words would have under raw frequency sampling.',
      'Raise the positive pair’s score and lower scores for the sampled noise pairs. The signs inside the sigmoids make those goals compatible.',
      'The objective is maximized. A high score on a negative pair makes the derivative strongly negative, so ascent pushes that score down.',
    ],
    zh: [
      '把词频取四分之三次方，再归一化。和直接按词频抽样相比，高频词的优势减小。',
      '提高正例得分，同时压低抽到的噪声对得分。两个 sigmoid 内的符号方向让这两个目标一致。',
      '这里要最大化目标。负例得分高时，导数是绝对值较大的负数，梯度上升会把这个分数压低。',
    ],
  },
  glove: {
    en: [
      'Read one row of the co-occurrence table. Divide the count for j by the row total to get its conditional frequency near i.',
      'Below the cutoff, doubling the count increases its weight by less than a factor of two. At the cutoff it reaches one and stops growing.',
      'Predict a log count using two vectors and their biases. Weight each squared residual and skip zero counts, whose logarithms are undefined.',
    ],
    zh: [
      '沿共现表的一行读。把 j 的次数除以行总数，就得到它在 i 附近出现的条件频率。',
      '在阈值以下，次数翻倍时权重的增长不到一倍。达到阈值时权重为一，此后不再上升。',
      '用两个向量及各自偏置预测对数计数。残差平方后加权。零次共现没有有限对数，因此不参与求和。',
    ],
  },
  'enriching-word-vectors-subword-information': {
    en: [
      'A word inherits the sum of its fragment vectors. Known words can also have a dedicated entry. A dot product with the context vector gives a score.',
      'Two boundary markers extend a word of length L. Slide an n-character window across it. The last valid start accounts for the plus one.',
      'Add the counts for lengths three through six. This counts occurrences before any hash collisions or extra whole-word entry.',
    ],
    zh: [
      '词向量由片段向量之和构成。已知词还可有专属词项。再和上下文向量做点积得到分数。',
      '长度为 L 的词加上两个边界标记。让 n 字符窗口滑过它。最后一个合法起点也算，所以要加一。',
      '把长度三至六的片段数相加。这里数的是哈希碰撞发生前的出现次数，不包括额外的整词项。',
    ],
  },
  'sequence-sequence-learning-neural-networks': {
    en: [
      'Reverse the source sentence before encoding it. The final encoder state v must carry information needed by the decoder.',
      'Each target word is scored using v and the earlier target words. Include the stop symbol to account for when generation ends.',
      'With the illustrated one-to-one ordering, source i moves to slot n + 1 − i while its output stays at n + i. The difference is 2i − 1.',
    ],
    zh: [
      '先把源句倒序再编码。编码器最终状态 v 要携带解码器所需的信息。',
      '给每个目标词评分时都要用 v 和已有的目标前缀。停止符也参与计分，表示何时结束生成。',
      '按例中一一对应的词序，源词 i 移到 n + 1 − i，输出仍在 n + i。两者相减得 2i − 1。',
    ],
  },
  'neural-machine-translation-jointly-learning': {
    en: [
      'Fix output step i. A learned alignment function compares the previous decoder state with each source annotation hⱼ.',
      'Apply softmax across source positions for this one step. Each weight is positive and their sum is one for finite scores.',
      'Use those weights to blend source annotations. Feed the resulting context, previous output and previous state into the next state update.',
    ],
    zh: [
      '固定输出步 i。学到的对齐函数把上一时刻解码状态和各个源位置的表示 hⱼ 逐一比较。',
      '在本步沿源位置做 softmax。分数有限时，每个权重都大于零，总和为一。',
      '用这些权重混合各个源位置的表示。所得上下文、上一输出和旧状态一起用于更新状态。',
    ],
  },
  'neural-machine-translation-rare-words': {
    en: [
      'Count adjacent occurrences inside each word spelling, then multiply by its frequency. A repeated word contributes to the tally each time it appears.',
      'Pick a pair with the largest count. After merging it, neighboring pairs may change, so the counts must be updated.',
      'This line concerns evaluation. For positive precision-plus-recall, the harmonic mean rewards getting both right. A frequent merge need not improve that score.',
    ],
    zh: [
      '先在每种拼写内部数相邻符号对，再乘该词的频次。同一个词重复出现，每次都会计入。',
      '选计数最大的符号对。合并后相邻关系可能改变，因此要更新计数。',
      '这一行用于评测。当精确率与召回率之和为正时，调和平均要求两者兼顾。频繁的合并并不一定能提高这个分数。',
    ],
  },
  'attention-all-you-need': {
    en: [
      'Follow one query across the keys. Divide each dot product by the square root of the key width, add the mask, normalize that row, then use the weights to mix the value vectors. Each row needs an allowed key.',
    ],
    zh: [
      '取一个查询，依次和所有键做点积。除以键维度的平方根，加上掩码，对这一行归一化，再用所得权重混合值向量。每行至少要有一个允许读取的键。',
    ],
  },
  'deep-contextualized-word-representations': {
    en: [
      'At one word position, join the forward and backward states from the same layer. They summarize opposite sides of the sentence.',
      'Softmax over layers gives a nonnegative mixture summing to one. Layer zero contributes the original token representation.',
      'Multiply each layer vector by its task-specific share and add them. The learned scalar γ can then rescale the whole vector.',
    ],
    zh: [
      '在同一词位，把同一层的正向与反向状态拼起来。两者汇总句子不同方向的信息。',
      '沿层做 softmax，得到非负且总和为一的混合权重。第零层提供原始词元表示。',
      '每层向量乘上任务学到的占比，再相加。之后用学到的标量 γ 调节整条向量的尺度。',
    ],
  },
  'improving-language-understanding-generative-pre': {
    en: [
      'Before seeing task labels, predict each token from its left context. Adding log probabilities gives the log score for the sequence.',
      'For classification, convert the final hidden state into one score per class, normalize, then take the entry for the labeled class y.',
      'Add the task label objective to a weighted language objective on the task text. Both are log likelihoods to maximize here.',
    ],
    zh: [
      '看到任务标签之前，先用左侧上下文预测各个词元。逐项相加对数概率，就得到序列的对数分数。',
      '分类时，将最后隐状态变为各类别的分数，归一化后取真实类别 y 对应的值。',
      '把任务标签目标与任务文本上加权的语言模型目标相加。这里两者都是要最大化的对数似然。',
    ],
  },
  'bert-pre-training-deep-bidirectional': {
    en: [
      'M contains the positions selected for prediction. Read the altered sequence, score each original token at those positions, and average the negative log probabilities over M. A selected position may still show its original token.',
    ],
    zh: [
      'M 收集被选来预测的位置。读入处理后的序列，在这些位置给原词元评分，再对 M 中各项的负对数概率求平均。被选中的位置也可能仍显示原词元。',
    ],
  },
  'language-models-are-unsupervised-multitask': {
    en: [
      'Score a continuation by multiplying conditional probabilities. At each step include the task prefix and the continuation generated so far.',
      'For one step, add the original probabilities of all candidates kept by the filter. Z is the mass that survives.',
      'Give rejected candidates probability zero. Divide each survivor by the same positive total so the new probabilities again sum to one.',
    ],
    zh: [
      '把条件概率相乘，为整段续写打分。每一步都要给定任务前缀和此前已生成的续写。',
      '只看一步。把筛选后保留的全部候选在原分布中的概率加起来，Z 就是留下的总量。',
      '被筛掉的候选概率归零。保留项都除以同一个正总量，新概率的和就重新变成一。',
    ],
  },
  'exploring-limits-transfer-learning-unified': {
    en: [
      'Delete M tokens from the N originals. Put one sentinel back for each of the S missing spans.',
      'The target contains all removed tokens, the markers for their spans and one final marker. Padding and EOS are outside this count.',
      'Score each target token conditioned on the corrupted input and earlier target tokens. Sum their negative log probabilities.',
    ],
    zh: [
      '从原有 N 个词元中拿走 M 个。对 S 段缺口，每段补回一个哨兵。',
      '目标包括拿走的全部词元、各段的标记和一个末尾标记。这里不计填充和序列结束符。',
      '根据带缺口的输入和目标端已有的前缀，给每个目标词元评分。把各项负对数概率相加。',
    ],
  },
  squad: {
    en: [
      'For each normalized word, take the smaller of its two counts. A repeated prediction can match only as many copies as the reference contains.',
      'Precision divides matches by predicted length, recall by reference length. Their harmonic mean simplifies to twice the overlap divided by the sum of lengths.',
      'Choose the best reference score separately for each question. Then average those chosen scores across the N questions.',
    ],
    zh: [
      '对每个规范化后的单词，取两边计数的较小值。预测重复一个词，最多只能匹配参考答案里已有的次数。',
      '精确率用预测长度作分母，召回率用参考长度。调和平均可以化成两倍重合数除以两段长度之和。',
      '每题分别选取匹配得分最高的参考答案，再把 N 道题各自的最高分取平均。',
    ],
  },
} satisfies EquationNotes;

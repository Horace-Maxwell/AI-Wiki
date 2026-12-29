import type { EquationNotes } from './types';
export default {
  'tutorial-hidden-markov-models-selected': {
    en: [
      'To start in state j and see the first observation, multiply the starting probability of j by its observation likelihood.',
      'Collect the incoming probability from every predecessor, including self-transitions. Multiply the sum by the likelihood of the new observation at j.',
      'The final hidden state is unknown. Sum over all possible endings to obtain the likelihood of the whole observation sequence.',
    ],
    zh: [
      '要从状态 j 起步并看见第一次观测，就把 j 的初始概率乘以该状态给出这次观测的似然。',
      '把每个前驱传来的概率加起来，原地转移也算。再乘状态 j 对新观测的似然。',
      '最终隐藏状态未知。把所有可能终点的前向量相加，得到整段观测序列的似然。',
    ],
  },
  'connectionist-temporal-classification': {
    en: [
      'A path specifies one symbol or blank at every frame. Under the CTC factorization, multiply frame probabilities conditioned on the input to score that path.',
      'Collapse adjacent repeats, then remove blanks. Sum the probabilities of all paths that become the requested transcript y.',
      'Take the negative log after summing. This rewards the right transcript without requiring a hand-labeled timing for every character.',
    ],
    zh: [
      '一条路径在每帧指定一个字符或空白。按 CTC 的分解，给定输入后把各帧概率相乘，得到路径概率。',
      '先合并相邻重复，再删掉空白。把所有能变成目标转写 y 的路径概率相加。',
      '先求和再取负对数。这样能奖励正确的转写结果，无需人工逐字标注时间。',
    ],
  },
  wavenet: {
    en: [
      'Predict one waveform sample at a time from earlier samples and any conditioning information h. Multiplying those predictions gives the complete sequence probability.',
      'One convolution proposes a signed signal through tanh. A second controls how much passes through a sigmoid gate. Multiply matching coordinates.',
      'At stride one each layer adds its dilation times k − 1 to the covered span. Count the present position once at the start.',
    ],
    zh: [
      '每次依据更早的采样点和条件信息 h 预测一个波形采样点。连乘这些概率就得到完整序列的概率。',
      '一路卷积经 tanh 提供带符号的信号，另一路通过 sigmoid 门控制放行比例。两者按对应坐标相乘。',
      '步长为一时，每层把覆盖跨度增加空洞率乘 k − 1。初始的一表示当前采样点本身。',
    ],
  },
  'wav2vec-2-0': {
    en: [
      'Compare a context vector and a quantized target by the angle between them. Both lengths must be nonzero for this cosine.',
      'Normalize across the true target and its distractors. Smaller positive κ magnifies the score gaps before exponentiation.',
      'The contrastive term trains identification. The diversity term encourages using more of the codebook. The coefficient sets its influence.',
    ],
    zh: [
      '用夹角比较上下文向量和量化目标。要计算这个余弦，两个向量的长度都得非零。',
      '在真实目标与干扰项之间归一化。正的 κ 越小，取指数前分数差距放大得越多。',
      '对比项训练模型识别目标，多样性项鼓励更充分地使用码本。系数决定后者的影响。',
    ],
  },
  'robust-speech-recognition-large-scale': {
    en: [
      'Condition every predicted token on earlier text, encoded audio and the task instructions. The chain rule multiplies the token probabilities.',
      'Count substitutions, deletions and insertions in a minimum-edit alignment. Divide by reference words. Extra insertions can take the result above one.',
      'Compare the new error with a positive baseline error and subtract that ratio from one. A positive reduction means fewer errors in relative terms.',
    ],
    zh: [
      '预测每个词元时都要给定先前文本、音频编码和任务指令。按链式法则把各步概率相乘。',
      '在最小编辑对齐下数出替换、删除和插入次数，再除以参考词数。插入过多时，结果可以超过一。',
      '用新错误率除以大于零的基准错误率，再用一减去这个比值。相对降幅为正，说明错误率降低。',
    ],
  },
  'matrix-factorization-techniques-recommender-systems': {
    en: [
      'Begin with the global mean and add the viewer and item offsets. A dot product then adds the particular interaction between this viewer and this item.',
      'Sum squared mistakes only on observed training ratings Ω. Regularization discourages large parameter values from fitting isolated ratings too closely.',
      'On the held-out set T, average squared differences and take the square root. This returns the result to rating units.',
    ],
    zh: [
      '从全局均值出发，加上观众偏置和物品偏置。点积再给出这位观众与这件物品之间特有的交互。',
      '只对训练中实际观测到的评分集合 Ω 累加平方误差。正则项防止为了贴合个别评分而把参数推得过大。',
      '在留出的集合 T 上先平均误差平方，再开方。这样结果就回到评分的单位。',
    ],
  },
  'item-based-collaborative-filtering-recommendation': {
    en: [
      'Subtract each viewer’s usual rating from the rating they gave this film. A positive result means above that viewer’s own average.',
      'Use only people who rated both films. Compute the cosine of their centered ratings, provided both centered vectors have nonzero lengths.',
      'Weight the viewer’s actual neighbor ratings by similarity. Divide by total absolute similarity. If that sum vanishes the formula needs a fallback.',
    ],
    zh: [
      '从某位观众给这部电影的评分中减去该观众的平均分。结果为正说明高于这个人平常给出的评分。',
      '只取两部都评过的观众。若两个中心化评分向量长度都非零，就可以计算它们的余弦。',
      '用相似度给这位观众的邻居影片实际评分加权，再除以相似度绝对值之和。若该和为零，就要采用备用方法。',
    ],
  },
  'probabilistic-relevance-framework': {
    en: [
      'At average length the factor B equals one. Larger b puts more of the document length ratio into the denominator, reducing the effective count in long documents.',
      'When adjusted count equals k₁, the fraction reaches one half. Additional repetitions give diminishing returns before multiplying by the term weight.',
      'Compare the number of documents without the term to those containing it, adding half to each. This IDF variant turns negative for terms in more than half the corpus.',
    ],
    zh: [
      '文档等于平均长度时，B 为一。b 越大，分母受长度比影响越大，长文档中的有效词频就越低。',
      '调整后的计数等于 k₁ 时，比值到达一半。继续重复同一个词，增加的收益会越来越小。最后再乘词项权重。',
      '比较不含该词与含该词的文档数，两边各加半。这个版本的逆文档频率在超过一半文档含该词时为负。',
    ],
  },
  'translating-embeddings-modeling-multi-relational': {
    en: [
      'Add the relation vector to the head and measure the remaining distance to the tail. The two norm choices use absolute coordinates or Euclidean length.',
      'Charge a penalty until the comparison triple is at least γ farther away than the recorded triple. Beyond that gap the hinge contributes zero.',
      'To predict a tail, rank candidate entities by distance to the translated head. A smaller value ranks earlier.',
    ],
    zh: [
      '把关系向量加到头实体上，量出与尾实体间的剩余距离。两种范数分别用坐标绝对值之和或欧氏距离。',
      '只要对照三元组还没比记录三元组远出至少 γ，就要付出代价。达到这道间隔后，铰链项归零。',
      '预测尾实体时，按各候选与平移后头实体的距离排序。数值越小，排名越靠前。',
    ],
  },
  'semi-supervised-classification-graph-convolutional': {
    en: [
      'Add self-loops so a vertex receives its own message too. Transform the features with W and mix messages using the adjacency matrix. Each edge is divided by the square root of the product of its two augmented degrees, then σ acts on the aggregate.',
    ],
    zh: [
      '加入自环，让节点也收到自己的消息。用 W 变换特征，再按邻接矩阵混合。每条边的权重要除以两端加自环后度数乘积的平方根，最后对聚合结果施加 σ。',
    ],
  },
  'graph-attention-networks': {
    en: [
      'Apply the same projection W to the two nodes. Join the results in order, take a learned weighted sum and keep a small slope on negative inputs.',
      'The denominator includes neighbors of receiver i. A score change on one edge reallocates weight over that neighborhood.',
      'Multiply each neighbor’s transformed features by its attention weight. Sum first and apply the final activation to the mixture.',
    ],
    zh: [
      '给两个节点应用同一投影 W。按顺序拼接，做可学习的加权求和，在负输入一侧仍留一小段斜率。',
      '分母只汇总接收者 i 的邻域。改动一条边的分数，会让这个邻域里的权重重新分配。',
      '每个邻居变换后的特征乘其注意力权重。先求和，再对混合结果施加最后的激活函数。',
    ],
  },
  'neural-message-passing-quantum-chemistry': {
    en: [
      'Each neighbor sends a message based on the two old node states and their edge features. Summing those vectors ignores the order in which they arrive.',
      'Update the node with its old state and the new message sum. With synchronous rounds, two edges require two rounds of propagation.',
      'After T rounds collect the final states into a graph prediction. A permutation-invariant readout keeps arbitrary node numbering from changing the result.',
    ],
    zh: [
      '每个邻居根据两端旧状态和边特征发送一条消息。把消息向量相加，抵消到达顺序的影响。',
      '用旧状态和新的消息总和更新节点。若按轮同步，两条边就需要两轮传播。',
      'T 轮后把所有终态汇总成图预测。置换不变的读出函数能让任意节点编号不影响结果。',
    ],
  },
  'efficient-robust-approximate-nearest-neighbor': {
    en: [
      'A uniform random draw sets the highest layer by a negative logarithm followed by rounding down. Smaller draws can send the node higher.',
      'Rearrange the event that the maximum layer reaches ℓ. With the chosen scale the surviving fraction is divided by M at each level.',
      'Multiply that probability by the total number of nodes. The expected count can fall below one, so the layer may be empty.',
    ],
    zh: [
      '对均匀随机数取负对数，缩放后向下取整，得到最高层。随机数越小，节点就可能越高。',
      '把最高层至少达到 ℓ 的条件改写成对随机数的约束。按这里的尺度，每升一层，保留比例就除以 M。',
      '把概率乘总节点数得到预期数量。期望可以低于一，这一层也可能为空。',
    ],
  },
} satisfies EquationNotes;

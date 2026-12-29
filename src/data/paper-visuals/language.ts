import { lesson } from '../../lib/paper-picture';

export default {
  'mathematics-statistical-machine-translation': lesson(
    'lexical',
    [
      'Each possible source starts with one third of the prior. The blue link carries @x divided by three.',
      'The two fixed links contribute 0.1 in total after weighting. Add the blue link to get @b.',
      'Split one count in proportion to the link masses. Blue gets @c of that count.',
    ],
    [
      '三个候选来源的先验概率各占三分之一。蓝线分到的联合概率为 @x 除以三。',
      '另两条线加权后共贡献 0.1。加上蓝线，得到 @b。',
      '按各条线的联合概率分配一次计数，蓝线分到 @c 次。',
    ],
  ),
  'bleu-method-automatic-evaluation-machine': lesson(
    'brevity',
    [
      'Count the filled tiles up to the gold mark at ten. Only a shortfall makes the log penalty negative.',
      'Exponentiation turns that penalty into a multiplier of @b. Passing ten earns no bonus.',
      'The lower bar is half the upper one because this example fixes the precision mean at 0.5.',
    ],
    [
      '数一数填色的格子。金线标出参照长度 10，只有长度不足才会让对数惩罚为负。',
      '取指数后得到系数 @b。长度超过 10 也不会额外加分。',
      '例子把精确率的几何平均数固定为 0.5，所以下条的长度正好是上条的一半。',
    ],
  ),
  'neural-probabilistic-language-model': lesson(
    'surprise',
    [
      'A rare correct word adds a long blue segment. At probability one it contributes zero surprise.',
      'Add the gold and blue losses and cut the strip in half. The green bar measures @b nats per word.',
      'Exponentiate that mean to get @c. This is the effective number of equally likely choices.',
    ],
    [
      '正确词的概率越低，蓝段越长。概率为 1 时，信息量为零。',
      '把金、蓝两段损失相加再平分，绿条表示每个词有 @b 纳特的信息量。',
      '把均值放到指数上，得到困惑度 @c，相当于在这么多个等可能选项之间选择。',
    ],
  ),
  'efficient-estimation-word-representations-vector': lesson(
    'neighbors',
    [
      'Blue follows the midpoint of the two gold neighbors. Try −2 to cancel the fixed neighbor at 2.',
      'The candidate doubles the midpoint while its rival scores zero. Their gap is @b.',
      'The gold tick marks a tie. A positive gap takes the candidate past half of the probability mass.',
    ],
    [
      '蓝点总在两个金色邻居的中点。试试 −2，正好抵消固定的 2。',
      '候选词的分数是中点的两倍，对手得零分，两者相差 @b。',
      '金色刻度表示平局。分差为正时，候选词的概率就超过一半。',
    ],
  ),
  'distributed-representations-words-phrases-their': lesson(
    'negativepair',
    [
      'At a score of zero the odds are one, putting the dot on the halfway line.',
      'Read the curve as the probability assigned to a positive pair. Our example actually sampled a negative.',
      'Flip the curve below zero. A high score on a negative pair gives the strongest push down in gradient ascent.',
    ],
    [
      '分数为零时，几率为 1，圆点落在中间的虚线上。',
      '曲线给出模型把这对词判为正例的概率。这里抽到的其实是负例。',
      '将曲线翻到零以下。做梯度上升时，负例得分越高，向下纠正的力度越大。',
    ],
  ),
  glove: lesson(
    'cooccurrence',
    [
      'The gold weight grows with frequency until 100 observations. Counts above that all receive weight one.',
      'The signed error compares 3 with the log count. Look near 20 for the change of sign.',
      'Squaring removes the direction. Even a large miss can contribute little when its weight is small.',
    ],
    [
      '金条随频次增长，到 100 次时封顶。再多的观测也只给权重 1。',
      '用 3 减去计数的自然对数。在 20 次附近试一试，误差会改变符号。',
      '平方后方向消失了。权重很小时，即使偏差很大，对总损失的贡献也可能很小。',
    ],
  ),
  'enriching-word-vectors-subword-information': lesson(
    'ngrams',
    [
      'The two end markers count as positions. A single letter therefore makes room for one trigram.',
      'Each dot is a valid start. The line marks the final span in each row. Count the starts in rows 3 and 4.',
      'Add the green rows to get @c spans. Repeated strings still occupy separate positions here.',
    ],
    [
      '两个边界符各占一格，所以单个字母也能组成一个三元片段。',
      '每个点代表一个合法起点，线段标出每行最后一个片段。先数长度 3 和 4 两行的起点。',
      '再加上绿色两行，共 @c 个片段。同一串字符出现在不同位置时分开计数。',
    ],
  ),
  'sequence-sequence-learning-neural-networks': lesson(
    'reverseorder',
    [
      'Find the blue source tile in each row. Reversing eight inputs sends position @x to @a.',
      'The gold output stays in slot @b. Reversal leaves the target sentence in order.',
      'Compare the two brackets. Early pairs move closer together while late pairs move farther apart.',
    ],
    [
      '找出两行的蓝色输入格。把八个输入逆序后，位置 @x 移到 @a。',
      '金色输出仍在第 @b 格，目标句的词序没有变。',
      '比较两条括线的长度。靠前的词对离得更近，靠后的词对反而离得更远。',
    ],
  ),
  'neural-machine-translation-jointly-learning': lesson(
    'alignment',
    [
      'The first score is zero, so its weight before normalization is one. The second gets @a.',
      'Divide by the sum. Blue now fills @b of the strip, leaving the rest to gold.',
      'Move from 2 toward 8 by the blue fraction. Equal scores put the context exactly at 5.',
    ],
    [
      '第一项的分数是零，取指数得到 1。第二项取指数得到 @a。',
      '除以两项之和。蓝色占整条的 @b，剩余部分归金色。',
      '从 2 向 8 移动蓝色占比对应的距离。两项得分相同时，上下文恰好是 5。',
    ],
  ),
  'neural-machine-translation-rare-words': lesson(
    'prefix',
    [
      'Both words start with the same pair. Count every copy, including repeated words.',
      'Before the merge, every row costs four units per copy. The boundary marker counts too.',
      'Each copy loses one unit. Blue marks the @c remaining units and gold the @a saved.',
    ],
    [
      '两个词的开头都有同一对字母。按出现次数计数，重复出现也算。',
      '合并前每个词都占四个单元，词尾边界符也占一格。',
      '每合并一次就省一个单元。蓝色是保留的 @c 个，金色是省下的 @a 个。',
    ],
  ),
  'deep-contextualized-word-representations': lesson(
    'layerblend',
    [
      'The lower and upper layers split one unit of weight. Gold gets whatever blue leaves.',
      'The upper value is three times as large in magnitude. A quarter of the weight already cancels the lower layer.',
      'Scaling by 0.5 halves the distance to zero. The sign stays the same.',
    ],
    [
      '两层分配总和为 1 的权重。蓝色分完，剩余部分给金色。',
      '上层数值的绝对值是下层的三倍，只需四分之一的权重就能抵消下层。',
      '乘以 0.5 后，到零点的距离减半，符号保持不变。',
    ],
  ),
  'improving-language-understanding-generative-pre': lesson(
    'auxiliary',
    [
      'Each unit of auxiliary weight extends the blue segment two units to the left.',
      'Join that segment to the fixed gold term. Their left endpoint is the objective @b.',
      'Reflect across zero to turn maximization into loss minimization. This change alone says nothing about accuracy.',
    ],
    [
      '辅助权重每增加 1，蓝段就向左延伸 2 个单位。',
      '把蓝段接在固定的金段左侧，最左端就是目标函数值 @b。',
      '关于零点做镜像，把最大化目标改写为最小化损失。仅凭这个变化无法判断准确率。',
    ],
  ),
  'language-models-are-unsupervised-multitask': lesson(
    'conditioned',
    [
      'The blue answer survives. The gray tail removes only other tokens, leaving @a total mass.',
      'Stretch the two kept colors to full width. Their ratio stays fixed and blue now has probability @b.',
      'The shifted blue boundary shows a gain of @c. At the extreme the retained answer is the only option.',
    ],
    [
      '蓝色答案留下来。灰色尾段只删掉其他词元，剩下的概率总和为 @a。',
      '把留下的两种颜色拉到整条宽度。二者比例不变，蓝色的概率变成 @b。',
      '蓝色边界的位移对应 @c 的增量。删到极限时，留下的答案成了唯一选项。',
    ],
  ),
  'exploring-limits-transfer-learning-unified': lesson(
    'sentinels',
    [
      'Six content tokens disappear from the input. Each separate gap puts one gold marker back.',
      'Group the six missing tokens after their gold markers. The target also needs a final green marker.',
      'Split one gap in two. You pay one extra marker on each side, adding two tokens overall.',
    ],
    [
      '输入删去六个内容词元，每个独立缺口补回一个金色标记。',
      '把缺失的六个词元分别放到对应金色标记后，目标序列末尾还要加一个绿色标记。',
      '把一个缺口拆成两个，输入和目标各多一个标记，总长增加两个词元。',
    ],
  ),
  squad: lesson(
    'tokenf1',
    [
      'The two blue tokens match the answer. Each gold token adds length without adding a match.',
      'Precision uses the full prediction length @a as its denominator. Recall stays at one.',
      'F1 balances the two rates with a harmonic mean. It falls even though both required tokens are still present.',
    ],
    [
      '两个蓝色词元与答案吻合。每个金色词元只增加长度，不增加匹配数。',
      '精确率的分母是预测的总长度 @a。召回率一直为 1。',
      'F1 取两个比率的调和平均。即使需要的两个词元都在，多答仍然会让它下降。',
    ],
  ),
};

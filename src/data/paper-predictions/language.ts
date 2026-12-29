import type { PredictionPrompt } from '../../lib/paper-prediction';
export default {
  'mathematics-statistical-machine-translation': {
    a: 0.1,
    b: 0.3,
    prompt: {
      en: 'Three possible source words have equal prior weight. The first two likelihoods stay at 0.1 and 0.2. Raise the third. What happens to its posterior share?',
      zh: '三个候选源词的先验相同。头两个似然固定为 0.1 和 0.2。提高第三个似然，它的后验份额怎样变？',
    },
    why: {
      en: 'The common prior cancels. The third likelihood now equals the sum of the other two, so it receives exactly half of the posterior probability.',
      zh: '共同的先验因子约掉了。此时第三个似然恰好等于另外两个之和，所以它得到一半后验概率。',
    },
  },
  'bleu-method-automatic-evaluation-machine': {
    a: 10,
    b: 14,
    prompt: {
      en: 'Reference length is 10. Make a translation longer without changing its precision mean. What happens to BLEU?',
      zh: '参考译文长度为 10。延长候选译文，同时保持精确率的几何平均值不变，BLEU 会怎样变？',
    },
    why: {
      en: 'The brevity penalty has already reached one at the reference length. There is no further length bonus. In practice, extra words can also change precision.',
      zh: '长度达到参考值时，过短惩罚因子已为一。写得更长没有额外奖励。实际增词时，精确率本身也可能变化。',
    },
  },
  'neural-probabilistic-language-model': {
    a: 0.125,
    b: 0.5,
    prompt: {
      en: 'The first correct token still has probability 0.5. Quadruple the second correct token’s probability. How does perplexity change over these two positions?',
      zh: '第一个正确词元的概率仍为 0.5。把第二个正确词元的概率提到原来的四倍，两处合算的困惑度如何变化？',
    },
    why: {
      en: 'Perplexity is the reciprocal of the geometric mean of these two probabilities. The product grows fourfold, the square root doubles and the reciprocal halves.',
      zh: '这里的困惑度是两个概率的几何平均值的倒数。乘积变成四倍，平方根翻倍，倒数便减半。',
    },
  },
  'efficient-estimation-word-representations-vector': {
    a: -2,
    b: 0,
    prompt: {
      en: 'Average two neighboring word features. One is 2. Raise the other from a negative value to zero. How does the model’s probability for a positive-weight candidate change?',
      zh: '把两个邻词的特征取平均。一个固定为 2，另一个从负值升到零。模型分给正权重候选词的概率怎样变？',
    },
    why: {
      en: 'The two neighbors initially cancel, so both choices score zero. The new average is one. With weight two the candidate now gets score two and wins more than half the probability.',
      zh: '起初两个邻词互相抵消，两项得分都是零。新的平均值是一。候选词的权重为二，得分也就为二，概率超过一半。',
    },
  },
  'distributed-representations-words-phrases-their': {
    a: -2,
    b: 2,
    prompt: {
      en: 'A sampled negative gets a much higher score. What happens to the signed gradient of the objective being maximized?',
      zh: '抽到的负例得分大幅提高。对正在最大化的目标求导，有符号的分数梯度会怎样变？',
    },
    why: {
      en: 'The derivative is the negative sigmoid of the score. It moves toward minus one. Its magnitude grows, so gradient ascent pushes this mistaken high score down harder.',
      zh: '导数是得分经过 sigmoid 后再取负，数值更接近负一。它的绝对值增大，因此梯度上升会更用力地压低这个错给的高分。',
    },
  },
  glove: {
    a: 100,
    b: 200,
    prompt: {
      en: 'The count weight has reached its cap. Double the observed co-occurrence count while the fitted score stays at 3. How does weighted error change?',
      zh: '计数权重已经封顶。观测到的共现次数翻倍，拟合分数仍为 3。加权误差怎样变？',
    },
    why: {
      en: 'Only the multiplier stops growing. The logarithm of the count keeps moving farther from 3. The residual is squared, so its larger magnitude still raises the loss.',
      zh: '封顶的只有乘数。计数的对数继续远离 3。残差还要平方，绝对值增大仍会推高损失。',
    },
  },
  'enriching-word-vectors-subword-information': {
    a: 5,
    b: 6,
    prompt: {
      en: 'Add one character to a five-character word. With boundary markers on both ends, how does the number of overlapping spans of lengths 3 through 6 change?',
      zh: '给五个字符的词再加一个字符。两端各有边界标记，长度为 3 到 6 的重叠片段总数怎样变？',
    },
    why: {
      en: 'The marked word is already long enough for every allowed length. One more character creates one extra starting position for each length. Four new spans enter the count.',
      zh: '加过标记的词已经容得下所有允许长度。多一个字符就让每种长度多一个起点，共增加四个片段。',
    },
  },
  'sequence-sequence-learning-neural-networks': {
    a: 1,
    b: 8,
    prompt: {
      en: 'Reverse eight inputs, then generate eight outputs in their usual order. How does the gap between matching positions change from the first pair to the last?',
      zh: '八个输入倒序排列，八个输出仍按原顺序生成。从第一对看到最后一对，对应位置之间的间隔怎样变？',
    },
    why: {
      en: 'The first source word now touches its output. The last source word moves to the front, far from the last output. Reversal trades short gaps at one end for long gaps at the other.',
      zh: '第一个源词现在紧挨着对应输出。最后一个源词移到最前面，离最后一个输出很远。倒序缩短了一端的距离，也拉长了另一端的距离。',
    },
  },
  'neural-machine-translation-jointly-learning': {
    a: 0,
    b: 2,
    prompt: {
      en: 'An alignment mixes source values 2 and 8. Increase only the second score. Where does the context value move?',
      zh: '对齐权重混合源端的 2 和 8。只调高第二个分数，上下文向量的这个分量会往哪里移？',
    },
    why: {
      en: 'Equal scores start the mixture at 5. Raising the second score increases its exponential weight and the normalizer together. The result approaches 8 from below.',
      zh: '起初两项同分，混合值为 5。第二项分数升高，它的指数权重和归一化分母一起增大，结果从下方逼近 8。',
    },
  },
  'neural-machine-translation-rare-words': {
    a: 0,
    b: 4,
    prompt: {
      en: 'Keep four copies of “map” and add copies of “mat”. Merge the letters m and a everywhere. How does the total symbol count after merging change?',
      zh: '保留四个 map，再加入若干 mat。把所有相邻的 m 和 a 合并。合并后的符号总数会怎样变？',
    },
    why: {
      en: 'Every new “mat” still needs the merged prefix, its final letter and a boundary. Although each word saves one symbol, four extra words add twelve symbols to the final sequence.',
      zh: '每个新增的 mat 仍需合并后的前缀、末字母和边界。每词虽省下一个符号，但多四个词仍让最终序列多出十二个符号。',
    },
  },
  'attention-all-you-need': {
    a: -4,
    b: 6,
    prompt: {
      en: 'Word 2 can attend only to itself and earlier words. Raise the score of word 4. What happens to the output at word 2?',
      zh: '第 2 个词只能看自己和更早的词。提高第 4 个词的分数，第 2 个词的输出会怎么变？',
    },
    why: {
      en: 'The causal mask excludes word 4 before normalization. Its value of 8 gets zero weight in both runs. Allow all words in the lab to see that value pull the answer upward.',
      zh: '因果掩码在归一化之前就排除了第 4 个词。它的值 8 两次都乘以零权重。到实验中改成看全部词，就能看到它拉高输出。',
    },
  },
  'deep-contextualized-word-representations': {
    a: 0.25,
    b: 0.75,
    prompt: {
      en: 'One layer contributes −1 and another contributes 3. Shift more weight to the upper layer, keeping the scale positive. How does the mixed feature change?',
      zh: '底层贡献 −1，上层贡献 3。把更多权重给上层，缩放因子仍为正，混合特征会怎样变？',
    },
    why: {
      en: 'A quarter of the upper layer initially balances three quarters of the lower one. Reversing those weights makes the sum positive. Multiplying by 0.5 still leaves a positive result.',
      zh: '最初，上层的四分之一正好抵消底层的四分之三。交换权重后总和转正，再乘 0.5 仍是正值。',
    },
  },
  'improving-language-understanding-generative-pre': {
    a: 0,
    b: 0.5,
    prompt: {
      en: 'Keep the model fixed. Increase the weight of an auxiliary language task. What happens to the combined loss on this batch?',
      zh: '模型固定不动，增加辅助语言任务的权重。这批数据上的总损失怎样变？',
    },
    why: {
      en: 'The label loss stays at 0.4. Half of the auxiliary loss of 2 adds one, giving 1.4. A change of scale alone tells us little about eventual accuracy.',
      zh: '标签损失仍为 0.4。辅助损失 2 取一半，加上一就得 1.4。只看这个尺度变化，很难判断最终准确率。',
    },
  },
  'bert-pre-training-deep-bidirectional': {
    a: 1,
    b: 4,
    prompt: {
      en: 'Hide a single word in a four-word sentence. Move the blank to the end. How many extra words can a bidirectional reader now see on the right?',
      zh: '在四词句子里遮住一个词。把空缺移到最后，双向模型在右侧能额外看见的词数怎样变？',
    },
    why: {
      en: 'At the first position all three other words lie to the right. At the last position there are none on that side. The difference in available context disappears for this example.',
      zh: '空缺在第一位时，其他三个词全在右侧。移到末位后，右侧一个词也没有。这个例子里，两种读法的可用上下文差异消失了。',
    },
  },
  'language-models-are-unsupervised-multitask': {
    a: 0.1,
    b: 0.5,
    prompt: {
      en: 'An answer keeps its original probability mass of 0.3. Rule out more alternatives and renormalize. How does its gain in probability change?',
      zh: '一个答案原来占 0.3 的概率质量。排除更多其他选项后再归一化，这个答案得到的概率增量会怎样变？',
    },
    why: {
      en: 'The numerator is fixed. When only half the mass survives, dividing by that half doubles the answer’s probability. No new evidence about the answer itself was supplied.',
      zh: '分子没变。当只剩一半概率质量时，除以这一半，答案的概率就翻倍了。这里并没有增加关于答案本身的新证据。',
    },
  },
  'exploring-limits-transfer-learning-unified': {
    a: 1,
    b: 6,
    prompt: {
      en: 'Remove six tokens from a sequence of 40. Scatter the missing tokens into more gaps. How does total input plus target length change?',
      zh: '从 40 个词元中拿掉六个。把缺失位置分散成更多段，输入与目标序列的总长度会怎样变？',
    },
    why: {
      en: 'Each additional gap needs its own marker in the input and again in the target. Five extra gaps add ten tokens even though the amount of missing text stays fixed.',
      zh: '每多一个空缺，输入和目标中都要各加一个标记。多出五段空缺就多十个词元，待还原的文字量却没变。',
    },
  },
  squad: {
    a: 0,
    b: 2,
    prompt: {
      en: 'A question has two correct answer tokens. Return both and add unrelated tokens. What happens to token F1?',
      zh: '标准答案有两个词元。两个都返回，再附带几个无关词元，词元 F1 会怎样变？',
    },
    why: {
      en: 'Recall stays perfect. Two extras cut precision to one half. Their harmonic mean therefore falls to two thirds.',
      zh: '召回率仍然满分。多给两个无关词元，精确率降为一半。两者的调和平均数于是降到三分之二。',
    },
  },
} satisfies Record<string, PredictionPrompt>;

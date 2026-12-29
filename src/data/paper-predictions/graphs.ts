import type { PredictionPrompt } from '../../lib/paper-prediction';
export default {
  'matrix-factorization-techniques-recommender-systems': {
    a: -0.6,
    b: 0.4,
    prompt: {
      en: 'Two viewers have identical taste vectors, but the second gives higher ratings in general. How does the predicted rating for the same film change?',
      zh: '两位观众的口味向量相同，第二位平时打分更高。同一部电影的预测评分怎样变？',
    },
    why: {
      en: 'The movie offset and the vector dot product stay fixed. The viewer offset rises by one, and it enters the unrounded rating as a direct addition.',
      zh: '电影偏置和向量点积都没变。观众偏置增加一分，直接加进尚未取整的预测评分里。',
    },
  },
  'item-based-collaborative-filtering-recommendation': {
    a: 0.2,
    b: 0.8,
    prompt: {
      en: 'Two neighbors received five and two stars. The new film looks much more like the favorite than before. What happens to its weighted rating?',
      zh: '两部相邻影片各得五星和两星。新片比原先更像那部五星片，加权预测评分怎样变？',
    },
    why: {
      en: 'The favorite gains weight in both numerator and denominator. Its share rises from half to four fifths. The average moves toward five and stays between the two ratings.',
      zh: '五星片的权重在分子和分母里都增加了。它在总权重中的占比从一半升到五分之四。均值向五星靠拢，仍在两个评分之间。',
    },
  },
  'probabilistic-relevance-framework': {
    a: 1,
    b: 2,
    prompt: {
      en: 'A query term appears three times. Double the document length by adding unrelated text. How does the term’s contribution change?',
      zh: '查询词出现三次。补充无关文字，让文档长度翻倍。这个词对检索分数的贡献怎样变？',
    },
    why: {
      en: 'The length adjustment grows while the raw count stays fixed. The adjusted frequency falls, and the increasing saturation curve maps that smaller input to a smaller score.',
      zh: '长度校正因子变大，原始次数没变，校正后的词频就变小。饱和曲线单调递增，较小的输入也对应较小的分数。',
    },
  },
  'translating-embeddings-modeling-multi-relational': {
    a: 3,
    b: 7,
    prompt: {
      en: 'The translated head lands at five. Move a comparison tail from two units left of that point to two units right. What happens to the margin loss?',
      zh: '头实体平移后落在五。把对照尾实体从它左边两单位移到右边两单位，间隔损失怎样变？',
    },
    why: {
      en: 'Both alternatives are two units from the prediction. That exceeds the recorded tail’s half-unit error plus the required unit margin. Both incur zero loss.',
      zh: '两种对照位置离预测点都是两单位。这个距离超过了已记录尾实体的半单位误差加一单位间隔，两种情况损失都为零。',
    },
  },
  'semi-supervised-classification-graph-convolutional': {
    a: 0,
    b: 3,
    prompt: {
      en: 'Increase only the center feature in a three-node chain. With a self-loop, how does the center’s own updated value move?',
      zh: '三节点链上只调大中间节点的特征。有自环时，中间节点更新后的值怎样变？',
    },
    why: {
      en: 'The center keeps a third of its own signal. Its two neighbors contribute exactly as before. Raising the center input by three therefore adds one to the center output.',
      zh: '中间节点保留自身信号的三分之一，两端的贡献都没变。因此中间的输入加三，输出就加一。',
    },
  },
  'graph-attention-networks': {
    a: 0,
    b: 2,
    prompt: {
      en: 'The three incoming features are one, four and seven. Raise only the attention score of the largest message. What happens to the weighted feature?',
      zh: '传来的三个特征为一、四、七。只调高最大消息的注意力分数，加权特征怎样变？',
    },
    why: {
      en: 'Softmax shifts weight toward seven and away from both smaller values. The weighted mean rises above the equal-weight average of four, approaching seven from below.',
      zh: 'softmax 把权重从两个较小值转向七。加权均值高于原先等权时的四，从下方向七靠近。',
    },
  },
  'neural-message-passing-quantum-chemistry': {
    a: -2,
    b: 2,
    prompt: {
      en: 'Change C at the far end of A–B–C. There is no direct link to A. After two rounds, how does A’s value change?',
      zh: '在 A–B–C 链的另一端改变 C。它与 A 没有直连。经过两轮，A 的值怎样变？',
    },
    why: {
      en: 'After one round only B can pass C’s signal toward A. In the second round A adds that updated B. The entire four-unit difference reaches A with a one-round delay.',
      zh: '第一轮，C 的信号先到 B。第二轮，A 加上已经更新过的 B。四个单位的差异晚一轮才完整传到 A。',
    },
  },
  'efficient-robust-approximate-nearest-neighbor': {
    a: 4,
    b: 5,
    prompt: {
      en: 'Climb one layer above the layer with one expected node. What happens to the expected number of nodes there?',
      zh: '某层的节点期望数是一。再往上走一层，节点的期望数怎样变？',
    },
    why: {
      en: 'Each extra level keeps one sixteenth of the previous expectation. One sixteenth of a node means an average over many graphs. A particular graph still has a whole number of nodes.',
      zh: '每升一层，期望数就缩为原先的十六分之一。十六分之一个节点指许多张图的平均值，每张具体的图里节点数仍是整数。',
    },
  },
} satisfies Record<string, PredictionPrompt>;

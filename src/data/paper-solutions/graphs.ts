import type { StepSolution } from './types';
export default {
  'matrix-factorization-techniques-recommender-systems': {
    answer: {
      en: 'Start with the global mean, then add a bias for the viewer and another for the film. Use the dot product of their factors to model the remaining match. Viewers with identical factors can still have different baselines.',
      zh: '从总体平均分出发，加上观众的偏置和影片的偏置，再用双方因子的点积表示额外的匹配程度。两位观众的因子一样，打分基线仍可能不同。',
    },
    math: '\\hat r_{ui}=\\mu+b_u+b_i+p_u^\\top q_i',
    to: 'model',
  },
  'item-based-collaborative-filtering-recommendation': {
    answer: {
      en: 'The more similar film gets a larger share of the weighted average. For positive weights, the result lies between the observed ratings. Equal weights on a five-star and a two-star film would give three and a half stars.',
      zh: '越相似的影片在加权平均中占比越大。权重都为正时，结果介于已知评分之间。一部五星、一部二星，权重相同就得到三星半。',
    },
    math: '\\hat r=\\frac{5s+2(0.2)}{s+0.2}',
    to: 'model',
  },
  'probabilistic-relevance-framework': {
    answer: {
      en: 'With the average document length held fixed and a positive length-normalization parameter, padding increases the denominator of normalized term frequency. The same three occurrences then carry less weight. Turning off length normalization removes this penalty.',
      zh: '固定文档平均长度，长度归一化参数取正值，添加无关内容会增大归一化词频的分母。相同的三次出现就没那么有分量了。关闭长度归一化，这项惩罚就消失。',
    },
    math: "f'=\\frac{f}{1-b+bL/\\bar L}",
    to: 'model',
  },
  'translating-embeddings-modeling-multi-relational': {
    answer: {
      en: 'Add a relation vector to the head entity and measure the distance to the proposed tail. A plausible triple should cost less than a comparison triple by a margin. Equal distances on opposite sides produce the same score.',
      zh: '给头实体加上关系向量，再量它到候选尾实体的距离。合理三元组的代价应该比对照三元组至少低一个间隔。在两侧距离相同，得分也一样。',
    },
    math: 'd(h,r,t)=\\lVert h+r-t\\rVert',
    to: 'model',
  },
  'semi-supervised-classification-graph-convolutional': {
    answer: {
      en: 'After adding self-loops, the center of this chain has degree three. Symmetric normalization gives its own feature weight one third. An endpoint has degree two, so its coefficient on the center’s message is one over the square root of six.',
      zh: '加上自环，链的中点度数是三。对称归一化后，中点自己的特征权重是三分之一。端点度数为二，所以接收中点消息的系数是根号六的倒数。',
    },
    math: '\\hat A_{ij}=\\frac{\\tilde A_{ij}}{\\sqrt{\\tilde d_i\\tilde d_j}}',
    to: 'try',
  },
  'graph-attention-networks': {
    answer: {
      en: 'Softmax gives the rising score a larger fraction of the incoming weight and reduces the others’ shares. Here that message has value seven, the largest of the three, so the weighted result rises toward seven.',
      zh: 'softmax 把更多份额分给得分上升的消息，其他消息的份额随之减少。这里那条消息的值是七，在三者中最大，所以结果逐步朝七靠近。',
    },
    math: "h'=\\frac{1+4+7e^s}{2+e^s}",
    to: 'model',
  },
  'neural-message-passing-quantum-chemistry': {
    answer: {
      en: 'With synchronous updates and no direct edge from C to A, the first round changes B. The second lets A use B’s new message. Updating a node in place before its neighbors read it could accidentally skip a round.',
      zh: '同步更新且 C 到 A 没有直连边时，第一轮先影响 B，第二轮 A 才能用上 B 的新消息。若在邻居读取之前就原地更新节点，信息可能意外地提前一轮传到。',
    },
    to: 'research',
  },
  'efficient-robust-approximate-nearest-neighbor': {
    answer: {
      en: 'Search a sparse upper layer to get near a promising part of the graph. Use the result as the entry point to the denser layer below. A wider candidate search near the bottom can improve recall at the cost of more distance checks.',
      zh: '先在稀疏的上层图找到一处有希望的区域，再从那里进入较密的下一层。到底层扩大候选搜索范围，有机会提高召回率，代价是多算一些距离。',
    },
    to: 'research',
  },
} satisfies Record<string, StepSolution>;

import type { EvidenceCheck } from './types';
export default {
  'matrix-factorization-techniques-recommender-systems': {
    claim: {
      en: 'A lower rating error can leave the top-ranked items unchanged.',
      zh: '评分误差降低，排名最靠前的物品却可能不变。',
    },
    overreach: {
      en: 'Lower rating error establishes that users prefer the new recommendation list.',
      zh: '评分误差更低，证明用户更喜欢新推荐列表。',
    },
    why: {
      en: 'Shift every prediction closer to its true rating without changing the order. The error falls while the list stays identical. Evaluate the list with a ranking or user outcome measure.',
      zh: '保持顺序不变，让每个预测都更靠近真实评分。误差下降，列表却完全相同。应另外看排序指标或用户行为。',
    },
  },
  'item-based-collaborative-filtering-recommendation': {
    claim: {
      en: 'A short neighbor list can be evaluated against the rating errors of a longer list.',
      zh: '可以把短邻居列表和长列表的评分误差拿来比较。',
    },
    overreach: {
      en: 'A high item similarity is equally reliable with a handful or a crowd of common viewers.',
      zh: '无论共同观众寥寥无几还是很多，高相似度都同样可靠。',
    },
    why: {
      en: 'Remove one shared viewer and recompute similarity. When few viewers overlap, a single rating can move the estimate sharply. Include the overlap count with the score.',
      zh: '删掉一位共同观众再算相似度。共同观众很少时，一条评分就可能大幅改变估计。报告分数时也要给出重合人数。',
    },
  },
  'probabilistic-relevance-framework': {
    claim: {
      en: 'Term frequency can have diminishing returns at fixed document length.',
      zh: '文档长度固定时，继续增加词频的收益可能递减。',
    },
    overreach: {
      en: 'The basic term score distinguishes two sentences with the same terms in opposite order.',
      zh: '基础词项得分能够区分词项相同但顺序相反的两句话。',
    },
    why: {
      en: 'Reverse the subject and object while retaining all word counts and length. The term contributions are unchanged. To detect the reversal, the scorer needs order-sensitive information.',
      zh: '调换主语和宾语，保留词数和长度。每个词的贡献仍然不变。要识别倒置，打分器还需要对顺序敏感的信息。',
    },
  },
  'translating-embeddings-modeling-multi-relational': {
    claim: {
      en: 'One translated head vector can struggle to represent several widely separated valid tails.',
      zh: '一个平移后的头向量可能难以表示多个彼此很远的正确尾实体。',
    },
    overreach: {
      en: 'Every missing edge used for comparison is known to be false.',
      zh: '用于对照的每条缺失边都已被证实为假。',
    },
    why: {
      en: 'A knowledge base can omit a true relationship. Replacing a tail can therefore create a valid fact that the evaluation treats as a rival. Check other recorded answers and acknowledge remaining gaps.',
      zh: '知识库可能漏掉真实关系。替换尾实体后，评测中的竞争答案也可能是事实。要核对其他已记录的正确答案，并承认仍有遗漏。',
    },
  },
  'semi-supervised-classification-graph-convolutional': {
    claim: {
      en: 'Test labels can stay hidden while test-node features influence training.',
      zh: '测试标签可以保持隐藏，测试节点的特征却仍影响训练。',
    },
    overreach: {
      en: 'Holding out the labels shows that the network handles entirely new future nodes.',
      zh: '留出标签就能证明网络能处理未来才出现的全新节点。',
    },
    why: {
      en: 'Trace a message from an unlabeled test node to a labeled neighbor. Its feature can enter the training computation. A future-node test would also withhold that node and its edges.',
      zh: '跟踪一条从无标签测试节点传向有标签邻居的消息。测试特征可以进入训练计算。要测试未来节点，还要把节点本身和相连的边一同留出。',
    },
  },
  'graph-attention-networks': {
    claim: {
      en: 'Attention weights show how the current computation weights its neighbors.',
      zh: '注意力权重显示当前计算给各邻居分了多少权重。',
    },
    overreach: {
      en: 'The largest attention weight identifies the neighbor causing the label.',
      zh: '最大的注意力权重指出了造成该标签的邻居。',
    },
    why: {
      en: 'Inspect both the weight and the message it multiplies. A large weight on a tiny message can have little effect. Establishing causation would require additional assumptions and evidence.',
      zh: '既要看权重，也要看它乘的消息。大权重乘上很小的消息，影响也可能很小。认定因果关系还需要额外假设和证据。',
    },
  },
  'neural-message-passing-quantum-chemistry': {
    claim: {
      en: 'The reported errors measure agreement with the supplied computational targets.',
      zh: '报告的误差衡量预测与给定计算目标的一致程度。',
    },
    overreach: {
      en: 'The same errors directly measure agreement with laboratory observations.',
      zh: '这些误差直接衡量了预测和实验室观测的一致程度。',
    },
    why: {
      en: 'Trace each target to its source. A computed reference can itself differ from a measurement. Accuracy against one reference leaves the other comparison open.',
      zh: '追溯每个目标值的来源。计算得到的参考值本身就可能与实测值不同。对一种参考值很准，仍不能确定对另一种有多准。',
    },
  },
  'efficient-robust-approximate-nearest-neighbor': {
    claim: {
      en: 'A navigable index can trade search effort for recall on a fixed dataset.',
      zh: '在固定数据集上，可导航索引能在搜索开销与召回率之间作取舍。',
    },
    overreach: {
      en: 'A fast greedy descent certifies that the returned neighbor is the exact closest point.',
      zh: '贪心下降速度快，就能保证返回的邻居是真正最近的点。',
    },
    why: {
      en: 'A search can stop where none of the inspected edges helps. A better point may lie beyond an unvisited branch. Compare a sample of queries against an exact scan.',
      zh: '搜索可能停在已检查的边都无助于改进的位置。更近的点却可能在没走过的分支后。抽一批查询与精确遍历结果对照。',
    },
  },
} satisfies Record<string, EvidenceCheck>;

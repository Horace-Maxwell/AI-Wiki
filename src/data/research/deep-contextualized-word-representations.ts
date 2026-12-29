import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'deep-contextualized-word-representations',
  edition: 'NAACL, 2018',
  question: t(
    'Can the same spelling have a different vector twice in one sentence?',
    '同一句里，同一个词能有两个向量吗？',
  ),
  baseline: t(
    '“The crane lifted a crate as a crane flew past.” One crane is a machine and the other a bird. A static lookup gives both the same starting point. ELMo uses the surrounding words to build a separate representation for each occurrence.',
    '“吊车吊起箱子时，一只鹤飞过。”英文里吊车和鹤都可以是 crane。同一拼写查静态词表，得到相同的起点。ELMo 根据上下文为每次出现分别构造表示。',
  ),
  mechanism: t(
    'Train a forward language model to predict what follows and a backward one to predict what precedes. For position k, layer zero supplies the token representation. At higher layers concatenate forward and backward states. A downstream task learns softmax weights over layers and a scale γ. The mixture can be added to a task network while the pretrained language model stays fixed.',
    '正向语言模型学着预测后文，反向模型预测前文。位置 k 在第零层使用词元表示，更高层拼接正反向状态。下游任务学习各层的 softmax 权重及尺度 γ。预训练语言模型可以保持固定，把混合表示接入任务网络。',
  ),
  formula: String.raw`\begin{aligned}h_{k,j}&=[\overrightarrow h_{k,j};\overleftarrow h_{k,j}],\quad j>0\\s_j&=\frac{e^{a_j}}{\sum_{\ell=0}^Le^{a_\ell}}\\{\rm ELMo}_k&=\gamma\sum_{j=0}^Ls_jh_{k,j}\end{aligned}`,
  walk: t(
    'Suppose a coordinate is −1 in a lower layer and 3 in an upper layer. Weight the upper layer by 0.75 and the lower by 0.25. Their mixture is 2. With γ = 0.5 the task sees 1. Changing the context can change both layer values even with the same learned weights.',
    '假设一个坐标在低层为 −1，高层为 3。给高层 0.75、低层 0.25 的权重，混合得到 2。γ = 0.5 时任务看到 1。即使学到的权重不变，语境也能改变两层的值。',
  ),
  experiment: t(
    'On SQuAD reading comprehension Table 1 lists the earlier best single model separately from the authors’ baseline. On SNLI the previous best is 88.6, the baseline 88.0 and the augmented model 88.7. Those imply different gains depending on the reference.',
    '在 SQuAD 阅读理解上，表 1 将此前最佳单模型与作者自己的基线分列。在 SNLI 上，此前最佳是 88.6，基线为 88.0，加上 ELMo 后为 88.7。参照不同，增益就不同。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How much does ELMo add to its own SQuAD baseline?',
      'ELMo 给自身的 SQuAD 基线带来多少提升？',
    ),
    metric: t('SQuAD F1', 'SQuAD 的 F1'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Baseline', '自身基线'), 81.1],
      [t('Prior best', '此前最佳'), 84.4],
      [t('With ELMo', '加入 ELMo'), 85.8],
    ],
    pair: [0, 2],
    at: t('Table 1, SQuAD row, single models', '表 1，SQuAD 行，单模型'),
  },
  interpretation: t(
    'The gain is 4.7 points over the matched baseline and 1.4 over the prior result. Tables 5 and 6 show why choosing a layer matters. The second layer wins on word sense F1, 69.0 versus 67.4. The first wins on part-of-speech accuracy, 97.3 versus 96.8.',
    '相比自身基线高 4.7 个点，相比此前结果高 1.4 个点。表 5 和表 6 展示了选层的影响。词义消歧 F1 第二层胜出，69.0 对 67.4。词性准确率第一层更高，97.3 对 96.8。',
  ),
  caveat: t(
    'These probes use particular classifiers and English data. They show what can be recovered under that setup. They do not assign syntax and meaning exclusively to separate layers.',
    '探针使用特定分类器和英语数据，说明在此设置下能读出什么信息。它们无法把句法和语义完全分配给互不相干的层。',
  ),
  next: {
    title: 'BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding',
    url: 'https://aclanthology.org/N19-1423.pdf',
    guide: 'bert-pre-training-deep-bidirectional',
    where: t('BERT, Section 3.1 on masked language modeling', 'BERT 第 3.1 节的掩码语言建模'),
    lesson: t(
      'Compare two separately directed recurrent passes with a Transformer that conditions on both sides inside its layers. Hiding the target changes what context can be used without giving away the answer.',
      '对照两次方向独立的循环计算与层内同时利用两侧的 Transformer。隐藏目标会改变可以使用哪些上下文而不泄露答案。',
    ),
  },
  checks: [
    [
      t(
        'Do the mixture weights have to change for the two cranes?',
        '两处 crane 的混合权重必须变化吗？',
      ),
      t(
        'No. A task can share the same weights across positions while the contextual hidden states differ.',
        '不必。任务可在各位置共用同一套权重，上下文化隐状态仍不同。',
      ),
    ],
    [
      t(
        'Can the scale be absorbed into softmax weights by doubling each weight?',
        '能把每项 softmax 权重都翻倍来吸收尺度吗？',
      ),
      t(
        'The weights must sum to one. The separate scale permits changes in overall magnitude.',
        '权重之和必须为一。独立尺度允许调节整体大小。',
      ),
    ],
  ],
  locations: t(
    'Equation 1 on p. 3, Section 3.3, Table 1 on p. 5 and Tables 5–6 on p. 7.',
    '第 3 页公式 1、第 3.3 节、第 5 页表 1 和第 7 页表 5–6。',
  ),
  model: trace(
    'experiment',
    t('When does a mixture change sign?', '混合结果何时变号？'),
    t('Upper share', '高层占比'),
    t(
      'Keep one coordinate from each of two layers, −1 and 3. Vary the upper layer’s normalized share. Endpoint weights show limiting cases. Set γ = 0.5.',
      '只看两层的一个坐标，分别为 −1 和 3。改变高层归一化占比，端点展示极限情况。设 γ = 0.5。',
    ),
    6,
    [0.0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1.0],
    { label: t('Lower share', '低层占比'), tex: String.raw`1-@x`, compute: (x) => 1 - x },
    {
      label: t('Layer mixture', '层混合'),
      tex: String.raw`3\cdot @x-@a`,
      compute: (x, a) => 3 * x - a,
    },
    {
      label: t('Scaled feature', '缩放后特征'),
      tex: String.raw`0.5\cdot @b`,
      compute: (_x, _a, b) => 0.5 * b,
    },
  ),
} satisfies Review;

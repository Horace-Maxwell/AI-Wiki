import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'segment-anything',
  edition: 'ICCV 2023 · arXiv 2304.02643v1',
  question: t(
    'When you click a sleeve, did you mean the sleeve, the shirt or the person?',
    '点了一下袖子，想选中袖子、衣服，还是整个人？',
  ),
  baseline: t(
    'One click can be compatible with several nested objects. A model forced to average these choices may draw an implausible mask. The Segment Anything Model (SAM) can offer several candidates and rank their quality. Another click can disambiguate the request.',
    '一次点击可能对应几个嵌套物体。强迫模型平均这些选择，可能画出不合理的掩码。分割一切模型（SAM）可以给出多个候选并为质量排序。再点一次可以消除歧义。',
  ),
  mechanism: t(
    'Compute an image embedding once. A prompt encoder represents points, boxes or an input mask. A lightweight decoder combines both sources. For an ambiguous prompt the model can propose three masks. During training only the least costly candidate supplies the mask loss gradient. A separate prediction of intersection over union (IoU) helps rank candidates when ground truth is absent.',
    '图像嵌入只算一次。提示编码器表示点、框或输入掩码，轻量解码器结合两路信息。提示有歧义时，模型可给出三个掩码。训练时只有代价最低的候选提供掩码损失梯度。没有真值时，单独预测的交并比（IoU）帮助候选排序。',
  ),
  formula: String.raw`\begin{aligned}M_i,\hat q_i&=D_i(E(I),P(p))\\L_{\rm mask}&=\min_i \ell(M_i,G)\\i_{\rm show}&=\arg\max_i\hat q_i,\qquad q_i=\frac{|M_i\cap G|}{|M_i\cup G|}\end{aligned}`,
  walk: t(
    'If predicted qualities are 0.8, 0.6 and 0.5, the first mask ranks highest. Suppose actual overlaps with one reference are 0.4, 0.9 and 0.3. A judge with the reference could pick the second mask. The difference of 0.5 measures a ranking gap in this example.',
    '预测质量若为 0.8、0.6、0.5，第一张排最高。若与一份参考的实际重合为 0.4、0.9、0.3，知道答案的评审会选第二张。这个例子中的 0.5 差值衡量排序造成的损失。',
  ),
  experiment: t(
    'In Section 7.1, using a central foreground point, SAM outperforms RITM on 16 of 23 datasets. Section 4 measures a separate process, collecting masks. Time per manually annotated mask fell during assisted labeling, then rose when automatic masks covered easier cases first.',
    '第 7.1 节使用前景中心点时，SAM 在 23 个数据集中的 16 个超过 RITM。第 4 节衡量另一个流程，即收集掩码。辅助标注阶段人工每张掩码的耗时下降，后来自动掩码先覆盖简单案例，人工耗时又升高。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Why did manual annotation time rise again?', '为什么人工标注时间又上升了？'),
    metric: t('Seconds per manual mask', '每个人工掩码的秒数'),
    unit: ' s',
    precision: 0,
    direction: 'lower',
    rows: [
      [t('Assisted · early', '辅助初期'), 34.0],
      [t('Assisted · late', '辅助后期'), 14.0],
      [t('Semi-auto · manual subset', '半自动阶段人工部分'), 34.0],
    ],
    pair: [0, 2],
    at: t(
      'Section 4, first two data collection stages, automatic masks excluded from the last time',
      '第 4 节，前两个采集阶段，末项耗时排除自动掩码',
    ),
  },
  interpretation: t(
    'The same 34 seconds appears at both ends. The second group contains more difficult objects. Masks per image rise from 44 to 72 in the semi-automatic stage when automatic masks are included. The manual time alone misses that change.',
    '两端都是 34 秒，后一组物体更难。半自动阶段若计入自动掩码，每图掩码由 44 个增至 72 个。只看人工耗时会漏掉这种变化。',
  ),
  caveat: t(
    'One reference may penalize a legitimate alternative interpretation. Thin structures and disconnected pieces remain difficult. Reusing an embedding speeds repeat interactions but leaves a cost for the first image encoding.',
    '一份参考可能罚掉合理的另一种理解。纤细结构和分散片段仍难处理。复用嵌入加快后续交互，首次编码图像仍有成本。',
  ),
  next: {
    title: 'Fully Convolutional Networks for Semantic Segmentation',
    url: 'https://arxiv.org/pdf/1411.4038v2',
    guide: 'fully-convolutional-networks-semantic-segmentation',
    where: t(
      'Fully Convolutional Networks, Section 4.2 and the mean IU definition',
      '全卷积网络，第 4.2 节与平均交并比定义',
    ),
    lesson: t(
      'A semantic map assigns categories everywhere. A prompted mask selects a region consistent with an instruction. Compare the meaning of the target before comparing overlap numbers.',
      '语义图给各处指定类别。提示式掩码选择符合指示的区域。比较重合数前先比较目标的含义。',
    ),
  },
  checks: [
    [
      t(
        'Why is choosing by actual IoU an optimistic evaluation?',
        '为何按真实交并比挑选会得到乐观评测？',
      ),
      t(
        'It uses the evaluation answer. A deployed ranker sees its predicted qualities and the prompt, so it may select a worse candidate.',
        '它用到了评测答案。实际排序器能看到的是预测质量和提示，因此可能选中较差候选。',
      ),
    ],
    [
      t(
        'Does the minimum mask loss make every candidate agree with the one label?',
        '最小掩码损失会让每个候选都贴合唯一标签吗？',
      ),
      t(
        'Only the winning mask gets the direct mask-loss signal for that example, leaving room for alternatives. That alone does not guarantee distinct outputs.',
        '该样本只有胜出掩码直接得到掩码损失信号，其他解释仍有空间。这本身不保证输出一定各异。',
      ),
    ],
  ],
  locations: t(
    'Section 3 on ambiguity, Section 4 on pp. 5–6 and the one-point comparison in Section 7.1.',
    '第 3 节提示歧义、第 5–6 页第 4 节和第 7.1 节单点比较。',
  ),
  model: trace(
    'system',
    t('What does a ranking mistake cost?', '一次排序失误代价多大？'),
    t('First predicted IoU', '第一张预测 IoU'),
    t(
      'Two masks have actual IoUs 0.4 and 0.9. The second prediction stays at 0.6. Vary the first prediction. Break ties in favor of the first mask for this example.',
      '两张掩码实际 IoU 为 0.4 和 0.9。第二张预测值固定为 0.6。调第一张预测值。本例并列时选第一张。',
    ),
    9,
    [0.1, 0.2, 0.3, 0.4, 0.5, 0.55, 0.6, 0.65, 0.7, 0.8, 0.9],
    { label: t('Score margin', '预测分差'), tex: String.raw`@x-0.6`, compute: (x) => x - 0.6 },
    {
      label: t('Chosen IoU', '选中项 IoU'),
      tex: String.raw`\begin{cases}0.4&@a\ge0\\0.9&@a<0\end{cases}`,
      compute: (_x, a) => (a >= 0 ? 0.4 : 0.9),
    },
    {
      label: t('Gap to best', '距最佳差值'),
      tex: String.raw`0.9-@b`,
      compute: (_x, _a, b) => 0.9 - b,
    },
  ),
} satisfies Review;

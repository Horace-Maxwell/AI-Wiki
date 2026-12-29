import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'end-end-object-detection-transformers',
  edition: 'ECCV, 2020 · arXiv 2005.12872v3',
  question: t(
    'Two detectors see the same two objects in opposite orders. Who is wrong?',
    '同样两个物体，两组检测结果顺序相反，谁错了？',
  ),
  baseline: t(
    'A picture contains one umbrella and one person. A list loss may punish correct predictions if the label file lists the person first but the network emits the umbrella first. DETR treats detection as a set prediction problem and assigns a partner to each object before grading the predictions.',
    '画面里有一把伞、一个人。标注文件把人排在前面，网络却先报伞，按列表位置计算损失可能罚错。DETR 将检测视为集合预测，先给每个物体找搭档，再给预测打分。',
  ),
  mechanism: t(
    'A Transformer decoder updates a fixed set of learned object queries from image features. Each slot predicts a class distribution and a box. Pad targets with a no-object label. Use Hungarian matching to minimize total cost across assignments. For a real target i the cost uses negative class probability plus box discrepancy B, combining coordinate L1 distance and generalized IoU. The training loss then uses negative log probability.',
    'Transformer 解码器利用图像特征更新一组固定数量的可学习物体查询。各槽预测类别分布与框。用无物体标签补齐目标。匈牙利匹配最小化整体分配代价。对于真实目标 i，代价为负的类别概率加框差异 B，后者结合坐标 L1 距离与广义交并比。训练损失再使用负对数概率。',
  ),
  formula: String.raw`\begin{aligned}C_{ij}&=\mathbf1_{c_i\ne\varnothing}\big[-p_j(c_i)+B(b_i,\hat b_j)\big]\\\hat\pi&=\arg\min_{\pi\in S_N}\sum_i C_{i,\pi(i)}\\L_i&=-w_{c_i}\log p_{\hat\pi(i)}(c_i)+\mathbf1_{c_i\ne\varnothing}B(b_i,\hat b_{\hat\pi(i)})\end{aligned}`,
  walk: t(
    'Let the cost rows be (1,2) for the person and (2,9) for the umbrella. Greedily taking the first slot for the person leaves total cost 10. Swapping assignments costs only 4. The class weight w in the loss reduces the influence of numerous empty slots.',
    '人的代价行为 (1,2)，伞的为 (2,9)。贪心地把第一槽给人，总代价就成了 10。对调分配只花 4。损失中的类别权重 w 用来减轻大量空槽的影响。',
  ),
  experiment: t(
    'COCO validation Table 1 compares the ResNet-50 DETR with a strengthened Faster R-CNN-FPN+ baseline. Both reach 42.0 overall average precision (AP). On small objects the scores are 20.5 and 26.6 respectively. The long DETR comparison uses 500 training epochs.',
    'COCO 验证集表 1 将 ResNet-50 版 DETR 与增强的 Faster R-CNN-FPN+ 基线比较。两者整体平均精度（AP）同为 42.0。小物体分别为 20.5 与 26.6。长日程对比中的 DETR 训练了 500 轮。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Where does the tie disappear for large objects?', '只看大物体，平局如何打破？'),
    metric: t('COCO large-object AP', 'COCO 大物体 AP'),
    unit: '',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Faster R-CNN-FPN+', 'Faster R-CNN-FPN+'), 53.4],
      [t('DETR', 'DETR'), 61.1],
    ],
    pair: [0, 1],
    at: t(
      'Table 1, ResNet-50, COCO validation, large-object column',
      '表 1，ResNet-50，COCO 验证集，大物体列',
    ),
  },
  interpretation: t(
    'DETR leads by 7.7 AP on large objects and trails by 6.1 on small ones. Overall AP averages across categories and overlap thresholds. It cannot be recovered by taking the simple mean of the three size columns.',
    'DETR 大物体领先 7.7 AP，小物体落后 6.1。整体 AP 横跨类别与重合阈值取平均，不能把三个尺寸列简单平均来还原。',
  ),
  caveat: t(
    'A fixed query count limits the number of detections. One-to-one training discourages duplicates but cannot guarantee none at inference. Resolution and training schedule are important costs in this comparison.',
    '固定查询数量限制检测总数。一对一训练抑制重复，却不能保证推理时绝无重复。分辨率和训练日程是这项比较的重要成本。',
  ),
  next: {
    title: 'Faster R-CNN: Towards Real-Time Object Detection with Region Proposal Networks',
    url: 'https://arxiv.org/pdf/1506.01497v1',
    guide: 'faster-r-cnn',
    where: t(
      'Faster R-CNN, anchors and region proposals in Section 3',
      'Faster R-CNN 第 3 节的锚框与区域提议',
    ),
    lesson: t(
      'An anchor proposes a box near a grid site. A DETR slot is a learned query whose prediction is matched to a target globally. Follow where each method handles competing boxes.',
      '锚框从网格位置附近提出候选。DETR 槽是学习出来的查询，预测通过全局匹配分给目标。可以追踪两种方法各在哪里处理竞争框。',
    ),
  },
  checks: [
    [
      t('Must the Hungarian algorithm run at inference?', '推理时也得跑匈牙利算法吗？'),
      t(
        'The matching step needs ground truth during training. At inference the decoder already emits the set, and low-confidence or empty predictions can be discarded.',
        '匹配在训练时需要真值。推理时解码器直接输出集合，可丢弃低置信度或空预测。',
      ),
    ],
    [
      t('What if the list of target objects is reversed?', '目标物体列表倒序会怎样？'),
      t(
        'The rows of the cost matrix swap. The minimum total cost stays the same, though a tie may allow different optimal assignments.',
        '代价矩阵交换两行。最小总代价不变，若有并列可能选中不同的最优分配。',
      ),
    ],
  ],
  locations: t(
    'Section 3.1 on p. 5, the detector diagram and Table 1 with the schedule on p. 9.',
    '第 5 页第 3.1 节、检测器示意图与第 9 页表 1 和训练日程。',
  ),
  model: trace(
    'experiment',
    t('When should two assignments swap?', '两个分配何时该对调？'),
    t('Second diagonal cost', '对角线第二项'),
    t(
      'Use cost rows (1,2) and (2,x). Compare diagonal and crossed totals. At equality both pairings minimize cost.',
      '代价行为 (1,2) 与 (2,x)。比较对角与交叉配对的总和。两者相等时都是最优分配。',
    ),
    9,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0],
    { label: t('Diagonal', '对角分配'), tex: String.raw`1+@x`, compute: (x) => 1 + x },
    { label: t('Crossed', '交叉分配'), tex: String.raw`2+2`, compute: (_x, _a) => 2 + 2 },
    {
      label: t('Best cost', '最小代价'),
      tex: String.raw`\min(@a,@b)`,
      compute: (_x, a, b) => Math.min(a, b),
    },
  ),
} satisfies Review;

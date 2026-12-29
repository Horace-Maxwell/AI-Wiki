import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'rich-feature-hierarchies-accurate-object',
  edition: 'CVPR, 2014',
  question: t(
    'What has to change when a classifier must also point to the object?',
    '分类器还要指出物体位置，得改哪里？',
  ),
  baseline: t(
    'An image can show a cyclist, a bicycle and a building. A single label cannot specify which pixels support each answer. R-CNN starts by proposing regions that may contain objects. It turns detection into thousands of smaller classification problems with locations attached.',
    '一张图里可能有骑手、自行车和楼房。一个标签说不清每个答案对应哪里。R-CNN 先提出可能含物体的区域，将检测变成数千个带位置的小分类问题。',
  ),
  mechanism: t(
    'Warp each proposal R to a fixed input size, extract CNN features φ and score them with a linear classifier for each category c. Fine-tuning adapts features pretrained on image labels to region labels. Class-specific nonmaximum suppression removes overlapping lower scores. A separate regressor can refine coordinates. Overlap is measured by intersection over union (IoU).',
    '将每个候选区域 R 缩放到固定输入尺寸，用卷积网络提取特征 φ，再用各类别 c 的线性分类器打分。微调将整图标签上预训练的特征适配到区域标签。逐类非极大值抑制去掉重叠的低分框。独立回归器还能修正坐标。重叠用交并比（IoU）衡量。',
  ),
  formula: String.raw`\begin{aligned}s_c(R)&=w_c^\top\phi(\operatorname{warp}(R))+b_c\\{\rm IoU}(R,G)&=\frac{|R\cap G|}{|R|+|G|-|R\cap G|}\\{\rm mAP}&=\frac1C\sum_{c=1}^C{\rm AP}_c\end{aligned}`,
  walk: t(
    'Two 10 × 10 boxes shifted horizontally by 4 units overlap over 6 × 10. The union has area 140, so IoU is about 0.429. A high classification score cannot compensate if evaluation requires a match above 0.5. Average precision (AP) summarizes a ranked list for one class.',
    '两个 10 × 10 的框水平错开 4 个单位，重合 6 × 10。并集面积为 140，交并比约 0.429。若评测要求重合超过 0.5，分类分数再高也补不了定位错误。平均精度（AP）概括一类的预测排序。',
  ),
  experiment: t(
    'In Table 2 the authors compare features on PASCAL VOC 2007 test, before and after fine-tuning on trainval. Holding the fc6 layer fixed, mean AP rises from 46.2% to 53.1%. The separate VOC 2010 test comparison in Table 1 gives 53.7% with box regression against 40.4% for SegDPM.',
    '表 2 在 PASCAL VOC 2007 测试集比较特征，微调使用训练验证集。固定 fc6 层，平均精度均值从 46.2% 升至 53.1%。另看表 1 的 VOC 2010 测试，带框回归为 53.7%，SegDPM 为 40.4%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Where does adapting the features help?', '适配特征在哪些层有帮助？'),
    metric: t('VOC 2007 test mAP', 'VOC 2007 测试 mAP'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('pool5', 'pool5'), 44.2],
      [t('pool5 · tuned', 'pool5 · 微调'), 47.3],
      [t('fc6', 'fc6'), 46.2],
      [t('fc6 · tuned', 'fc6 · 微调'), 53.1],
      [t('fc7 · tuned', 'fc7 · 微调'), 54.2],
    ],
    pair: [0, 4],
    at: t(
      'Table 2, VOC 2007 test, selected rows without bounding-box regression',
      '表 2，VOC 2007 测试，选取未加框回归的行',
    ),
  },
  interpretation: t(
    'The gain at pool5 is 3.1 points. The matched fc6 gain is 6.9. Comparing the best rows on each side also changes which layer supplies the features.',
    'pool5 提升 3.1 个点。相同 fc6 的提升为 6.9 个点。若直接比较两边各自最好的结果，还会改变提供特征的层。',
  ),
  caveat: t(
    'Roughly 2,000 overlapping proposals per image repeat much of the CNN work. The classifier cannot directly recover an object missed by the region generator. Box refinement helps only when a useful candidate is available.',
    '每图约 2,000 个重叠候选让卷积网络重复大量工作。区域生成器漏掉的物体，分类器无法直接找回。框修正也需要先有可用候选。',
  ),
  next: {
    title: 'Faster R-CNN: Towards Real-Time Object Detection with Region Proposal Networks',
    url: 'https://arxiv.org/pdf/1506.01497v1',
    guide: 'faster-r-cnn',
    where: t('Faster R-CNN, Section 3 and Table 4', 'Faster R-CNN，第 3 节和表 4'),
    lesson: t(
      'Trace which computations move from a loop over warped crops to a shared feature map. The later region proposal network also learns where to look.',
      '追踪哪些计算从逐个裁剪区域循环转移到共享特征图。后来的区域提议网络还会学习看哪里。',
    ),
  },
  checks: [
    [
      t(
        'If two boxes coincide exactly, why is their union only one box area?',
        '两个框完全重合，并集为什么只有一个框的面积？',
      ),
      t(
        'Adding both areas counts the common region twice. Subtract it once to leave one copy.',
        '两块面积相加把交集算了两次。减掉一次就只留一份。',
      ),
    ],
    [
      t('Why suppress detections separately by category?', '为什么按类别分别抑制检测？'),
      t(
        'A rider and a bicycle may legitimately overlap. Cross-class suppression could remove a valid second object.',
        '骑手与自行车可以合理重叠。跨类抑制可能删掉真实存在的另一个物体。',
      ),
    ],
  ],
  locations: t(
    'Section 2, Table 1 on p. 4 and Table 2 with the layer analysis in Section 3.2.',
    '第 2 节、第 4 页表 1，以及表 2 和第 3.2 节的分层分析。',
  ),
  model: trace(
    'experiment',
    t('How many pixels of drift break a box match?', '框平移多少像素会失配？'),
    t('Horizontal shift', '水平平移'),
    t(
      'Keep two equal 10 × 10 boxes aligned vertically. Move one to the right. Use continuous edges, with no extra endpoint pixel.',
      '两个等大的 10 × 10 框竖直对齐。将一个右移。采用连续边界，不额外算端点像素。',
    ),
    4,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0],
    {
      label: t('Overlap width', '重合宽度'),
      tex: String.raw`\max(0,10-@x)`,
      compute: (x) => Math.max(0, 10 - x),
    },
    {
      label: t('Shared area', '交集面积'),
      tex: String.raw`10\cdot @a`,
      compute: (_x, a) => 10 * a,
    },
    {
      label: t('IoU', '交并比'),
      tex: String.raw`\frac{@b}{200-@b}`,
      compute: (_x, _a, b) => b / (200 - b),
    },
  ),
} satisfies Review;

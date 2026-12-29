import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'you-only-look-once',
  edition: 'CVPR, 2016',
  question: t(
    'What exactly comes out of a detector that looks only once?',
    '只看一眼的检测器到底输出什么？',
  ),
  baseline: t(
    'A detector has to answer two questions together. Where is the object and what is it? Original YOLO divides the image into a grid. The cell containing an object’s center is responsible for predicting it. A single network sees the image and emits a structured table of boxes and scores.',
    '检测器得同时回答物体在哪里、它是什么。初代 YOLO 将图像分成网格，由物体中心所在格负责预测。一个网络看整图，输出带结构的框和分数表。',
  ),
  mechanism: t(
    'Each of S squared cells predicts B boxes, each with four coordinates and one confidence. The cell shares C conditional class probabilities across those boxes. Confidence targets object presence times intersection over union (IoU) with the object. Multiply predicted confidence by a class probability for a ranking score. The actual overlap with ground truth is unavailable at inference.',
    'S 的平方个格子，每格预测 B 个框。每框含四个坐标和一个置信度。同格框共享 C 个条件类别概率。置信度的训练目标为物体存在指示量乘以与真值框的交并比（IoU）。预测置信度乘类别概率得到排序分数。推理时看不到真实交并比。',
  ),
  formula: String.raw`\begin{aligned}D&=S^2(5B+C)\\q_b^*&=\mathbf1_{\rm object}\,{\rm IoU}(b,g)\\s_{b,c}&=\hat q_b\,\widehat P(c\mid{\rm object})\end{aligned}`,
  walk: t(
    'On VOC, S = 7, B = 2 and C = 20. Each cell emits 30 numbers for a total of 1,470. If its dog probability is 0.8 and the two box confidences are 0.75 and 0.25, their dog scores are 0.60 and 0.20.',
    'VOC 上 S = 7、B = 2、C = 20。每格输出 30 个数，共 1,470 个。若狗的条件概率为 0.8，两个框的置信度为 0.75 和 0.25，狗的分数就是 0.60 和 0.20。',
  ),
  experiment: t(
    'Table 1 compares PASCAL VOC 2007 test detectors trained on the 2007 and 2012 data in these rows. Fast YOLO reports 155 frames per second and YOLO 45. Figure 4 separately examines top detections. Localization errors account for 19.0% with YOLO and 8.6% with Fast R-CNN.',
    '表 1 比较 PASCAL VOC 2007 测试检测器，这些行使用 2007 与 2012 数据训练。Fast YOLO 报告每秒 155 帧，YOLO 为 45 帧。图 4 另看高分检测。定位错误在 YOLO 占 19.0%，Fast R-CNN 占 8.6%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What accuracy accompanied those speeds?', '这些速度下准确度如何？'),
    metric: t('VOC 2007 test mAP', 'VOC 2007 测试 mAP'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Fast YOLO', 'Fast YOLO'), 52.7],
      [t('YOLO', 'YOLO'), 63.4],
      [t('Faster R-CNN VGG-16', 'Faster R-CNN VGG-16'), 73.2],
    ],
    pair: [0, 2],
    at: t(
      'Table 1, selected detectors, mean average precision. Speed figures use the authors’ reporting conditions.',
      '表 1，所选检测器的平均精度均值。速度按作者报告条件理解。',
    ),
  },
  interpretation: t(
    'YOLO gains 10.7 points over its faster variant. The two-stage model still scores 9.8 points higher. Background mistakes tell another story. Figure 4 gives 4.75% for YOLO versus 13.6% for Fast R-CNN, a different comparator.',
    'YOLO 比快速变体高 10.7 个点。两阶段模型又高 9.8 个点。背景错误呈现另一种情况。图 4 中 YOLO 为 4.75%，对照换成 Fast R-CNN，为 13.6%。',
  ),
  caveat: t(
    'Several small objects can compete for the same cell. A shared class distribution restricts what its boxes can express. A confidence product should be tested for calibration before it is interpreted as a probability of correctness.',
    '多个小物体可能争用同一个格子。共享的类别分布限制了框的表达能力。要把置信度乘积当作预测正确的概率，得先检查校准。',
  ),
  next: {
    title: 'Faster R-CNN: Towards Real-Time Object Detection with Region Proposal Networks',
    url: 'https://arxiv.org/pdf/1506.01497v1',
    guide: 'faster-r-cnn',
    where: t('Faster R-CNN, Section 3 and Table 4', 'Faster R-CNN，第 3 节与表 4'),
    lesson: t(
      'Both reuse visual features. Faster R-CNN sends selected proposals to a second classifier, whereas original YOLO predicts the class and box scores from the grid. Recheck timing protocols before comparing frame rates.',
      '两者都复用视觉特征。Faster R-CNN 将选出的候选送入第二阶段分类器，初代 YOLO 从网格预测类别和框分数。比较帧率前要核对计时协议。',
    ),
  },
  checks: [
    [
      t('Would doubling B double the output size on VOC?', 'VOC 上把 B 加倍，输出也会加倍吗？'),
      t(
        'Each cell grows from 30 to 40 entries because the 20 class scores are shared. Only the box portion doubles.',
        '每格从 30 项增到 40 项，因为 20 个类别分数是共享的。只有框的部分翻倍。',
      ),
    ],
    [
      t('Does one forward pass eliminate duplicate detections?', '一次前向就不会有重复检测吗？'),
      t(
        'Neighboring cells can still place overlapping boxes on one object. The paper uses nonmaximum suppression to reduce duplicates.',
        '相邻格子仍可能为同一物体给出重叠框。论文用非极大值抑制减少重复。',
      ),
    ],
  ],
  locations: t(
    'Equation 1 and the output layout on p. 2, Section 2.4, Table 1 and Figure 4 on p. 6.',
    '第 2 页公式 1 与输出结构、第 2.4 节、第 6 页表 1 和图 4。',
  ),
  model: trace(
    'system',
    t('How big is the prediction table?', '预测表有多大？'),
    t('Boxes per cell', '每格框数'),
    t(
      'Keep the original 7 × 7 grid and 20 shared class scores. Vary only the number of candidate boxes per cell. Each box adds five numbers.',
      '固定初代 7 × 7 网格与共享的 20 个类别分数。只改每格候选框数，每框增加五个数。',
    ),
    1,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0],
    { label: t('Box fields', '框字段数'), tex: String.raw`5\cdot @x`, compute: (x) => 5 * x },
    { label: t('Cell width', '单格宽度'), tex: String.raw`@a+20`, compute: (_x, a) => a + 20 },
    {
      label: t('Total entries', '总项数'),
      tex: String.raw`49\cdot @b`,
      compute: (_x, _a, b) => 49 * b,
    },
  ),
} satisfies Review;

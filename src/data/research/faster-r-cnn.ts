import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'faster-r-cnn',
  edition: 'NeurIPS, 2015 · arXiv 1506.01497v1',
  question: t(
    'Can the detector propose its own boxes without looking at the whole photo twice?',
    '检测器能不能只看一次整图就给自己提框？',
  ),
  baseline: t(
    'A detector can be quick at classifying a box and still wait for a separate algorithm to suggest boxes. Faster R-CNN learns a region proposal network (RPN) on the same convolutional features used by the second-stage detector. The image backbone becomes a shared expense.',
    '检测器给框分类很快，也可能得等独立算法先提框。Faster R-CNN 在第二阶段检测器所用的同一张卷积特征图上学习区域提议网络（RPN）。图像主干的费用由两阶段分摊。',
  ),
  mechanism: t(
    'At each grid site combine three scales with three aspect ratios for nine reference boxes called anchors. Predict objectness p and four offsets t per anchor. Compare foreground labels p* with predictions using classification loss. Only positive anchors incur smooth L1 regression loss. A horizontal center shift is normalized by anchor width and a width change uses a log ratio.',
    '网格每个位置用三种尺度与三种宽高比组合出九个参考框，称为锚框。每个锚框预测前景概率 p 和四个偏移量 t。用分类损失比较前景标签 p* 和预测。只有正锚框承担平滑 L1 回归损失。水平中心偏移除以锚框宽度，宽度变化取对数比。',
  ),
  formula: String.raw`\begin{aligned}t_x&=(x-x_a)/w_a,\quad t_w=\ln(w/w_a)\\L&=\frac{\sum_i L_{\rm cls}(p_i,p_i^*)}{N_{\rm cls}}\\&\quad+\lambda\frac{\sum_i p_i^*L_{\rm reg}(t_i,t_i^*)}{N_{\rm reg}}\end{aligned}`,
  walk: t(
    'For a 40-wide anchor centered at 60, a predicted tₓ of 0.25 moves the center to 70. A predicted width offset of log 2 expands the box to width 80. Its left and right edges become 30 and 110. The two loss normalizers control the relative scale of the sums.',
    '锚框宽 40，中心在 60，预测 tₓ 为 0.25，中心移到 70。宽度偏移为 log 2 会让框扩至宽 80。左右边缘变成 30 和 110。两个损失归一化因子控制两项和的相对尺度。',
  ),
  experiment: t(
    'Table 2 uses VGG-16 with VOC 2007 and 2012 trainval for the matched comparison. On VOC 2007 test, Selective Search with about 2,000 proposals reaches 70.0% mean AP. The shared RPN with 300 reaches 73.2%. Table 4 times the pipeline in Caffe with an Nvidia K40, except that Selective Search runs on CPU.',
    '表 2 的对应比较使用 VGG-16，训练采用 VOC 2007 与 2012 的训练验证集。在 VOC 2007 测试上，选择性搜索用约 2,000 个候选达到 70.0% 平均精度均值。共享 RPN 用 300 个达到 73.2%。表 4 用 Caffe 和英伟达 K40 计时，选择性搜索在 CPU 上运行。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How long does the entire detector take?', '整套检测器需要多久？'),
    metric: t('Milliseconds per image', '每图毫秒数'),
    unit: ' ms',
    precision: 0,
    direction: 'lower',
    rows: [
      [t('Selective Search + Fast R-CNN', '选择性搜索 + Fast R-CNN'), 1830.0],
      [t('RPN + Fast R-CNN', 'RPN + Fast R-CNN'), 196.0],
    ],
    pair: [0, 1],
    at: t(
      'Table 4, VGG total time including region processing, mixed hardware',
      '表 4，VGG 总耗时，含区域处理，混合硬件',
    ),
  },
  interpretation: t(
    'The faster total is 146 ms of convolution, 10 ms of proposals and 40 ms of region work. The original proposal stage alone took 1,510 ms. Dividing 1,510 by 10 would vastly overstate end-to-end acceleration.',
    '更快的总耗时包括卷积 146 毫秒、提议 10 毫秒、区域处理 40 毫秒。原先单是提议就花 1,510 毫秒。用 1,510 除以 10 会大幅夸大全程加速。',
  ),
  caveat: t(
    'The timing changes both hardware placement and proposal count. Nine shapes per site introduce prior choices about size and aspect. Check proposal recall for unusual shapes and small objects.',
    '计时对比同时改变硬件分配与候选数量。每处九种形状带有尺寸和宽高比的先验选择。需要检查特殊形状和小物体的候选召回率。',
  ),
  next: {
    title: 'Rich feature hierarchies for accurate object detection and semantic segmentation',
    url: 'https://openaccess.thecvf.com/content_cvpr_2014/papers/Girshick_Rich_Feature_Hierarchies_2014_CVPR_paper.pdf',
    guide: 'rich-feature-hierarchies-accurate-object',
    where: t('R-CNN, Section 2 on region extraction and scoring', 'R-CNN 第 2 节的区域提取与打分'),
    lesson: t(
      'Follow a pair of overlapping crops. The earlier detector extracts their visual features separately. With a shared image map the common pixels need far less duplicated convolution.',
      '追踪两个重叠的裁剪框。早期检测器分别提取视觉特征。共享图像特征图后，共同像素需要的重复卷积少得多。',
    ),
  },
  checks: [
    [
      t('Why multiply regression loss by the foreground label?', '为什么把回归损失乘以前景标签？'),
      t(
        'A background anchor has no matched object whose coordinates it should learn. Its classification signal is still useful.',
        '背景锚框没有要学习坐标的匹配物体。它的分类信号仍有用。',
      ),
    ],
    [
      t(
        'If proposals became free, what time would remain in the reported faster row?',
        '如果提议完全不耗时，较快那行还要多久？',
      ),
      t(
        'Holding the other entries fixed gives 146 + 40 = 186 ms per image. The largest remaining component is convolution.',
        '其他项不变则每图 146 + 40 = 186 毫秒。剩余最大项为卷积。',
      ),
    ],
  ],
  locations: t(
    'Section 3, the offset definitions on p. 4, VOC tables and timing Table 4 on p. 7.',
    '第 3 节、第 4 页偏移定义、第 7 页 VOC 表与计时表 4。',
  ),
  model: trace(
    'system',
    t('Where will the left edge land?', '左边缘会落在哪里？'),
    t('Center offset', '中心偏移'),
    t(
      'Anchor center 60, width 40 and predicted width offset log 2. Move the normalized center shift. Ignore image clipping.',
      '锚框中心 60、宽 40，预测宽度偏移为 log 2。调节归一化中心偏移。忽略图像边缘裁剪。',
    ),
    6,
    [-0.5, -0.375, -0.25, -0.125, 0.0, 0.125, 0.25, 0.375, 0.5],
    { label: t('Pixel shift', '像素平移'), tex: String.raw`40\cdot @x`, compute: (x) => 40 * x },
    { label: t('New center', '新中心'), tex: String.raw`60+@a`, compute: (_x, a) => 60 + a },
    {
      label: t('Left edge', '左边缘'),
      tex: String.raw`@b-\frac{40\cdot2}{2}`,
      compute: (_x, _a, b) => b - (40 * 2) / 2,
    },
  ),
} satisfies Review;

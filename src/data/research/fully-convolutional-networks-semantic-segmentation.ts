import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'fully-convolutional-networks-semantic-segmentation',
  edition: 'CVPR, 2015 · arXiv 1411.4038v2',
  question: t(
    'Why can a nearly correct pixel count hide a missing object?',
    '像素几乎全对，怎么还会漏掉整个物体？',
  ),
  baseline: t(
    'Imagine a boat occupying only a few pixels against a wide ocean. Painting everything as water may earn high pixel accuracy. Semantic segmentation asks for a category at each position, and its evaluation should still notice when the boat disappears.',
    '想象小船在大海上只占少数像素。若把一切都涂成海水，像素准确率也可能很高。语义分割要给每个位置分配类别，评测仍该发现船不见了。',
  ),
  mechanism: t(
    'Convert fully connected classifier layers into convolutions to obtain a grid of scores. Upsample coarse predictions and add aligned class scores from earlier, finer layers. The suffix in FCN-8s denotes stride in the fused score grid before final upsampling. For each class k, divide true positives by the union of predicted and reference pixels. Then average over classes.',
    '将分类器的全连接层改成卷积，得到分数网格。上采样粗预测，加上早期细层对齐后的类别分数。FCN-8s 的后缀表示最终上采样前融合分数网格的步长。每类 k 都用真正像素数除以预测与参考的并集，再跨类平均。',
  ),
  formula: String.raw`\begin{aligned}S_{16}&=\operatorname{up}_2(S_{32})+P_{4}\\S_{8}&=\operatorname{up}_2(S_{16})+P_{3}\\{\rm mIoU}&=\frac1K\sum_{k=1}^K\frac{TP_k}{TP_k+FP_k+FN_k}\end{aligned}`,
  walk: t(
    'Suppose a 100-pixel image has 10 boat pixels. If the model calls everything water, pixel accuracy is 90%. Boat IoU is 0 and water IoU is 0.9. The two-class mean is 0.45. P₃ and P₄ above are projected scores from the corresponding pooling stages.',
    '一张 100 像素的图中有 10 个船像素。如果全判为水，像素准确率是 90%。船的交并比为 0，水的为 0.9。两类平均为 0.45。上式 P₃ 与 P₄ 是对应池化阶段投影出的分数。',
  ),
  experiment: t(
    'Table 2 uses a subset of PASCAL VOC 2011 validation. Moving from FCN-32s to FCN-8s lifts pixel accuracy from 89.1% to 90.3%. Table 3 separately reports 62.2% mean IoU for FCN-8s on VOC 2012 test, compared with 51.6% for SDS.',
    '表 2 使用 PASCAL VOC 2011 验证集的子集。从 FCN-32s 到 FCN-8s，像素准确率由 89.1% 升至 90.3%。另在表 3，VOC 2012 测试集上 FCN-8s 的平均交并比为 62.2%，SDS 为 51.6%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What do the finer skip connections recover?', '更细的跳连找回了什么？'),
    metric: t('Validation mean IoU', '验证集平均交并比'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('FCN-32s', 'FCN-32s'), 59.4],
      [t('FCN-16s', 'FCN-16s'), 62.4],
      [t('FCN-8s', 'FCN-8s'), 62.7],
    ],
    pair: [0, 2],
    at: t(
      'Table 2, VOC 2011 validation subset, mean IU column',
      '表 2，VOC 2011 验证子集，平均交并比列',
    ),
  },
  interpretation: t(
    'The first skip gains 3.0 points and the second 0.3. A finer score map helps here, with a smaller incremental improvement. Neither number directly measures boundary distance.',
    '第一条跳连提升 3.0 个点，第二条提升 0.3 个点。更细的分数图在这里有帮助，边际提升缩小。两个数字都没有直接测边界距离。',
  ),
  caveat: t(
    'Upsampling cannot recreate a class that the network failed to recognize. Semantic labels also merge adjacent objects of the same class unless an instance mechanism separates them.',
    '网络没有识别出的类别无法靠上采样重建。若无实例分离机制，语义标签还会把相邻同类物体连在一起。',
  ),
  next: {
    title: 'U-Net: Convolutional Networks for Biomedical Image Segmentation',
    url: 'https://arxiv.org/pdf/1505.04597v1',
    guide: 'u-net',
    where: t('U-Net, Section 2 and Figure 1', 'U-Net 第 2 节与图 1'),
    lesson: t(
      'FCN adds aligned class scores. U-Net concatenates cropped encoder features with expanding-path features and learns to combine them. Compare the channel dimensions at each join.',
      'FCN 加的是对齐的类别分数。U-Net 拼接裁过的编码特征与扩张路径特征，再学习组合方式。可以比较每次连接时的通道维数。',
    ),
  },
  checks: [
    [
      t(
        'If a missed boat pixel becomes water, where does the error appear?',
        '一个船像素被错判成水，错误记在哪里？',
      ),
      t(
        'It is a false negative for boat and a false positive for water. Both unions must account for it.',
        '它是船的假负例、水的假正例。两类并集都要计入。',
      ),
    ],
    [
      t(
        'Why can two score maps be added only after alignment?',
        '为什么两张分数图要先对齐才能相加？',
      ),
      t(
        'A location and channel must refer to the same image coordinate and class in both maps. Equal array sizes alone do not establish that.',
        '两张图中相同位置、通道要表示相同图像坐标和类别。数组大小相同本身不能保证这一点。',
      ),
    ],
  ],
  locations: t(
    'Section 4.2 and Table 2 on p. 6, metric definitions and Table 3 on p. 7.',
    '第 6 页第 4.2 节与表 2，第 7 页指标定义与表 3。',
  ),
  model: trace(
    'experiment',
    t('How much does recovering one small object count?', '找回一个小物体有多大影响？'),
    t('Missed boat pixels', '漏掉的船像素'),
    t(
      'Of 100 pixels, 10 are boat and 90 are water. All water pixels are correct. Vary how many boat pixels are missed. Report fractions.',
      '100 个像素中 10 个是船，90 个是水。所有水像素都正确。调节漏掉的船像素数，结果用小数表示。',
    ),
    10,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0],
    {
      label: t('Boat IoU', '船的交并比'),
      tex: String.raw`(10-@x)/10`,
      compute: (x) => (10 - x) / 10,
    },
    {
      label: t('Water IoU', '水的交并比'),
      tex: String.raw`90/(90+@x)`,
      compute: (x, _a) => 90 / (90 + x),
    },
    {
      label: t('Mean IoU', '平均交并比'),
      tex: String.raw`\frac{@a+@b}{2}`,
      compute: (_x, a, b) => (a + b) / 2,
    },
  ),
} satisfies Review;

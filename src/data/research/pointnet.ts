import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'pointnet',
  edition: 'CVPR, 2017',
  question: t(
    'What if the same 3D scan arrives in a different order?',
    '同一份三维扫描换个顺序送入，会怎样？',
  ),
  baseline: t(
    'A point cloud lists coordinates without a natural first or last point. A network reading the list as a sentence could change its mind when two points swap. PointNet applies the same feature extractor to each point, then combines the features using an operation that ignores order.',
    '点云列出坐标，却没有天然的首尾。把这份列表当句子读的网络可能因两点交换而改变判断。PointNet 给每个点应用同一个特征提取器，再用忽略顺序的运算汇总。',
  ),
  mechanism: t(
    'For point xᵢ, learn a feature h with multiple channels. Keep the maximum over points independently for each channel j. A network γ reads the resulting global vector. For part labeling, combine this vector with each local feature. Learned alignment modules can adapt coordinates, while the symmetric pooling step supplies permutation invariance.',
    '对点 xᵢ 学习多通道特征 h。每个通道 j 分别对点取最大值。网络 γ 读取所得全局向量。做部件标注时，把全局向量和各局部特征结合。学习式对齐模块可以调整坐标，对称池化则提供置换不变性。',
  ),
  formula: String.raw`\begin{aligned}u_j(S)&=\max_{x\in S}h_j(x)\\f(S)&=\gamma(u(S)),\qquad u(\pi S)=u(S)\\y_i&=\psi([h(x_i),u(S)])\end{aligned}`,
  walk: t(
    'Three points yield features (2,1), (0,4) and (1,3). Pooling gives (2,4), a vector no individual point produced. Deleting the third point leaves both maxima. Deleting the first drops the first coordinate to 1. Assume fixed features for this calculation.',
    '三个点的特征是 (2,1)、(0,4)、(1,3)。池化得到 (2,4)，没有一个点单独产生过它。删掉第三点不影响两项最大值。删掉第一点会让首坐标降到 1。这里假设各点特征固定。',
  ),
  experiment: t(
    'On ModelNet40, PointNet reports 89.2% overall classification accuracy and 86.2% mean class accuracy. The Subvolume grid baseline also reaches 89.2% overall. In a different task, ShapeNet part segmentation, Table 2 reports mean IoU 83.7% compared with 81.4% for Yi and colleagues.',
    '在 ModelNet40 上，PointNet 报告分类总体准确率 89.2%，类别平均准确率 86.2%。体素基线 Subvolume 的总体准确率也是 89.2%。另一项 ShapeNet 部件分割任务中，表 2 报告平均交并比为 83.7%，Yi 等人的方法为 81.4%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What if every class counts equally?', '若每个类别等权，排名如何？'),
    metric: t('ModelNet40 mean class accuracy', 'ModelNet40 类别平均准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Subvolume', 'Subvolume'), 86.0],
      [t('PointNet', 'PointNet'), 86.2],
      [t('MVCNN', 'MVCNN'), 90.1],
    ],
    pair: [0, 2],
    at: t(
      'Table 1, ModelNet40, mean class column, different input representations',
      '表 1，ModelNet40，类别平均列，输入表示不同',
    ),
  },
  interpretation: t(
    'PointNet leads Subvolume by 0.2 points under equal class weighting. The multi-view MVCNN result is 3.9 points above PointNet, using 80 views. An absent overall score in that row cannot be inferred from the class average.',
    '类别等权时 PointNet 比 Subvolume 高 0.2 个点。多视图 MVCNN 高出 PointNet 3.9 个点，用了 80 个视图。该行缺失的总体分数无法从类别平均推出。',
  ),
  caveat: t(
    'Symmetry guarantees order invariance of the global summary. It does not guarantee rotation invariance or immunity to losing a point that supplies a maximum. Clean CAD models differ from incomplete sensor scans.',
    '对称性保证全局摘要与顺序无关，却不保证旋转不变，也不保证丢掉提供最大值的点后仍稳定。规整的 CAD 模型与残缺的传感器扫描有差异。',
  ),
  next: {
    title: 'Masked Autoencoders Are Scalable Vision Learners',
    url: 'https://openaccess.thecvf.com/content/CVPR2022/papers/He_Masked_Autoencoders_Are_Scalable_Vision_Learners_CVPR_2022_paper.pdf',
    guide: 'masked-autoencoders-are-scalable-vision',
    where: t(
      'Masked Autoencoders, Section 3 on visible patches and positions',
      '掩码自编码器，第 3 节的可见图块与位置',
    ),
    lesson: t(
      'A bag of image patches needs spatial addresses to reconstruct a picture. In a point cloud coordinates already travel with each point. Separate the order of the list from the geometry encoded in its values.',
      '一批图块需要空间地址才能重建图像。点云里的坐标已随点一起传入。应区分列表顺序与数值所编码的几何关系。',
    ),
  },
  checks: [
    [
      t(
        'Does reordering points leave the output list of part labels unchanged?',
        '重排点之后，部件标签列表也原样不动吗？',
      ),
      t(
        'The global vector stays fixed. Per-point labels should reorder with their points, a property called equivariance.',
        '全局向量不变。逐点标签应随点一起重排，这叫等变性。',
      ),
    ],
    [
      t(
        'Can repeating an identical feature change a coordinatewise maximum?',
        '重复相同特征能改变逐坐标最大值吗？',
      ),
      t(
        'No. Repeating a value cannot raise the maximum. A sum or average can react differently to duplicates.',
        '不能。重复已有值不会抬高最大值。求和或平均对重复项的反应可以不同。',
      ),
    ],
  ],
  locations: t(
    'Figure 2, the symmetric function analysis, Tables 1–2 on pp. 5–6 and Section 5.2.',
    '图 2、对称函数分析、第 5–6 页表 1–2 和第 5.2 节。',
  ),
  model: trace(
    'experiment',
    t('When does the third point become critical?', '第三个点何时变得关键？'),
    t('Third point’s first feature', '第三点的首维特征'),
    t(
      'Fix two features at (2,1) and (0,4). The third is (x,3). Use the sum of pooled coordinates as a simple readout, with no learned transform.',
      '前两个特征固定为 (2,1) 和 (0,4)，第三个是 (x,3)。直接相加池化后的坐标作为读出，不用可学习变换。',
    ),
    3,
    [-2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0],
    {
      label: t('First maximum', '首维最大值'),
      tex: String.raw`\max(2,0,@x)`,
      compute: (x) => Math.max(2, 0, x),
    },
    {
      label: t('Second maximum', '次维最大值'),
      tex: String.raw`\max(1,4,3)`,
      compute: (_x, _a) => Math.max(1, 4, 3),
    },
    { label: t('Readout', '读出值'), tex: String.raw`@a+@b`, compute: (_x, a, b) => a + b },
  ),
} satisfies Review;

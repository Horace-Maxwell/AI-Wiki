import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: '3d-gaussian-splatting-real-time',
  edition: 'SIGGRAPH 2023 · arXiv 2308.04079v1',
  question: t(
    'What if the scene came to each pixel instead of the pixel searching the scene?',
    '如果让场景主动投向像素，会怎样？',
  ),
  baseline: t(
    'A neural renderer may query a network many times along every viewing ray. Gaussian splatting instead keeps an explicit collection of soft ellipsoids. Project them onto the image, group them by screen tile and blend the ones covering each pixel in depth order.',
    '神经渲染器可能沿每条视线反复查询网络。高斯泼溅显式保存一组边缘柔和的椭球。先投到图像上，再按屏幕小块分组，按深度顺序混合覆盖各像素的椭球。',
  ),
  mechanism: t(
    'Each Gaussian has a center, rotation R, diagonal scale S, opacity and view-dependent color. A rotation–scale product gives a positive semidefinite covariance Σ. Transform it to the camera frame with W and locally linearize projection with Jacobian J. The resulting screen footprint determines the opacity contribution α at the pixel. Training can split, clone or remove primitives.',
    '每个高斯有中心、旋转 R、对角尺度 S、不透明度和视角相关颜色。旋转与缩放的乘积构造半正定协方差 Σ。用 W 转到相机坐标系，再用雅可比矩阵 J 对投影作局部线性近似。所得屏幕足迹决定对该像素的不透明度贡献 α。训练时可以分裂、复制或移除图元。',
  ),
  formula: String.raw`\begin{aligned}\Sigma&=RSS^\top R^\top\\\Sigma_{\rm screen}&=JW\Sigma W^\top J^\top\\C&=\sum_i c_i\alpha_i\prod_{j<i}(1-\alpha_j)\end{aligned}`,
  walk: t(
    'Place a red splat with opacity 0.6 in front of a blue one with opacity 0.5 on black. The red weight is 0.6. Only 0.4 reaches blue, giving it weight 0.2. Reverse the order and the weights become 0.3 red and 0.5 blue. Total opacity stays 0.8.',
    '黑底上，红色图元不透明度 0.6，位于不透明度 0.5 的蓝色图元前方。红色权重为 0.6。传到蓝色只剩 0.4，蓝色权重为 0.2。对调顺序，红色变 0.3、蓝色变 0.5。总不透明度仍为 0.8。',
  ),
  experiment: t(
    'On Mip-NeRF 360, Table 1 reports 160 frames per second at 7,000 iterations and 134 after 30,000. Corresponding model storage rises from 523 MB to 734 MB. The longer run takes 41 minutes 33 seconds in that table. Figure 1 shows a particular scene with different rates.',
    '在 Mip-NeRF 360 上，表 1 报告 7,000 次迭代后每秒 160 帧，30,000 次后为 134 帧。模型存储从 523 MB 增至 734 MB。表中的长训练用时 41 分 33 秒。图 1 展示的是单独场景，帧率不同。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Which representation gives the highest PSNR here?', '这里哪种表示的 PSNR 最高？'),
    metric: t('Mip-NeRF 360 PSNR', 'Mip-NeRF 360 的 PSNR'),
    unit: ' dB',
    precision: 2,
    direction: 'higher',
    rows: [
      [t('INGP-Big', 'INGP-Big'), 25.59],
      [t('3DGS 7K', '3DGS 7K'), 25.6],
      [t('3DGS 30K', '3DGS 30K'), 27.21],
      [t('Mip-NeRF 360†', 'Mip-NeRF 360†'), 27.69],
    ],
    pair: [0, 3],
    at: t(
      'Table 1, first dataset, † quality taken from the cited work',
      '表 1，首个数据集，† 的质量分数取自所引论文',
    ),
  },
  interpretation: t(
    'Training longer adds 1.61 dB for splatting. The reference method leads by 0.48 dB and uses 8.6 MB in the table. Splatting at 30K has the better LPIPS distance, 0.214 versus 0.237. Quality, storage and speed point to different choices.',
    '泼溅模型延长训练提升 1.61 分贝。参考方法仍高 0.48 分贝，表中存储仅为 8.6 MB。30K 泼溅的感知距离 LPIPS 更好，0.214 对 0.237。画质、存储、速度会引出不同选择。',
  ),
  caveat: t(
    'Sparse viewpoints can leave elongated blobs or visible popping. The screen projection is a local approximation. Timings depend on hardware, scene complexity and resolution.',
    '视角稀疏可能留下拉长的斑块或突跳。屏幕投影是局部近似。计时依赖硬件、场景复杂度和分辨率。',
  ),
  next: {
    title: 'NeRF: Representing Scenes as Neural Radiance Fields for View Synthesis',
    url: 'https://arxiv.org/pdf/2003.08934v2',
    guide: 'nerf-representing-scenes-neural-radiance',
    where: t('NeRF, Equation 3 on volume rendering', 'NeRF 的体渲染公式 3'),
    lesson: t(
      'Match each splat weight to a sample’s transmittance times opacity. The compositing logic survives a large change in representation and in the cost of finding the contributors.',
      '将每个图元的权重对应到采样点的透射率乘不透明度。表示方式和寻找贡献者的开销发生很大变化，合成逻辑仍然相通。',
    ),
  },
  checks: [
    [
      t(
        'Does the total opacity reveal which object is in front?',
        '总不透明度能告诉我们哪个物体在前面吗？',
      ),
      t(
        'No. The remaining transparency is a product and is unchanged by reordering. Color contributions depend on the preceding terms.',
        '不能。剩余透明度是乘积，交换次序不变。颜色贡献却依赖排在前面的项。',
      ),
    ],
    [
      t(
        'What if the front splat is fully opaque at this pixel?',
        '若前面图元在该像素完全不透明呢？',
      ),
      t(
        'The remaining transmittance becomes zero. Every subsequent color contribution vanishes in this idealized calculation.',
        '剩余透射率变为零。理想计算中后续颜色贡献全为零。',
      ),
    ],
  ],
  locations: t(
    'Sections 4 and 6, Table 1 on p. 8 and the artifact discussion in Section 7.4.',
    '第 4、6 节，第 8 页表 1 与第 7.4 节的伪影讨论。',
  ),
  model: trace(
    'system',
    t('How does a front splat dim the one behind it?', '前面图元怎样遮暗后面图元？'),
    t('Front opacity', '前方不透明度'),
    t(
      'Keep the rear opacity at 0.5. Vary the front opacity at one pixel. Both contributions count toward combined opacity.',
      '后方不透明度固定为 0.5。调节一个像素上前方的不透明度，两项贡献共同形成总不透明度。',
    ),
    6,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    { label: t('Remaining light', '剩余透射率'), tex: String.raw`1-@x`, compute: (x) => 1 - x },
    {
      label: t('Rear weight', '后方权重'),
      tex: String.raw`0.5\cdot @a`,
      compute: (_x, a) => 0.5 * a,
    },
    {
      label: t('Total opacity', '总不透明度'),
      tex: String.raw`@x+@b`,
      compute: (x, _a, b) => x + b,
    },
  ),
} satisfies Review;

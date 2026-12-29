import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'nerf-representing-scenes-neural-radiance',
  edition: 'ECCV 2020 · arXiv 2003.08934v2',
  question: t(
    'When a camera ray hits fog before a wall, who gets the pixel?',
    '一条相机射线先遇到雾再遇到墙，像素该算谁的？',
  ),
  baseline: t(
    'A camera records one color per pixel. A scene contains many points along that pixel’s ray. NeRF learns a continuous field from photographs with known camera poses. Rendering turns its many local predictions into a single color that can be compared with a photograph.',
    '相机每个像素只记录一种颜色，像素对应的射线上却有很多空间点。NeRF 从已知相机位姿的照片学习连续场。渲染将众多局部预测变成一个颜色，才能和照片比较。',
  ),
  mechanism: t(
    'Query a network at position x and viewing direction d. Density σ depends on position and color c can also depend on direction. For interval length δ, turn density into opacity α. Multiply each contribution by transmittance T, the fraction still visible after earlier intervals. Use stratified samples and a second pass that concentrates samples where the first found weight.',
    '给网络输入位置 x 和视线方向 d。密度 σ 取决于位置，颜色 c 还可依赖方向。对长度 δ 的区间，将密度转成不透明度 α。每份贡献乘以透射率 T，也就是通过前面区间后仍可见的比例。先分层采样，第二遍再将采样集中到首轮权重大的地方。',
  ),
  formula: String.raw`\begin{aligned}r(t)&=o+td,\quad\alpha_i=1-e^{-\sigma_i\delta_i}\\T_i&=\prod_{j<i}(1-\alpha_j)\\\hat C(r)&=\sum_i T_i\alpha_i c_i\end{aligned}`,
  walk: t(
    'A foreground layer with optical depth log 2 transmits half the light. In one color channel let the fog value be 0.2 and the opaque wall value 0.8. Their contributions are 0.1 and 0.4, producing 0.5. Increasing density makes the wall less visible.',
    '前景层光学厚度为 log 2，透过一半光。看一个颜色通道，雾为 0.2，不透明墙为 0.8。贡献分别是 0.1 和 0.4，结果为 0.5。密度升高，墙的贡献就减弱。',
  ),
  experiment: t(
    'On realistic synthetic 360-degree scenes, Table 1 gives NeRF 31.01 dB in peak signal-to-noise ratio (PSNR), against 26.05 for Neural Volumes. Table 2 varies how many training views are available while keeping positional encoding and the two sampling budgets fixed.',
    '在写实合成的 360 度场景上，表 1 中 NeRF 的峰值信噪比（PSNR）为 31.01 分贝，Neural Volumes 为 26.05。表 2 改变训练视图数，保持位置编码与两轮采样预算不变。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How much do more camera views help?', '多给几个相机视图有多大帮助？'),
    metric: t('Synthetic scene PSNR', '合成场景 PSNR'),
    unit: ' dB',
    precision: 2,
    direction: 'higher',
    rows: [
      [t('25 views', '25 个视图'), 27.78],
      [t('50 views', '50 个视图'), 29.79],
      [t('100 views', '100 个视图'), 31.01],
    ],
    pair: [0, 2],
    at: t(
      'Table 2, rows 5, 6 and 9, 64 coarse and 128 additional samples',
      '表 2 第 5、6、9 行，64 个粗样本，再加 128 个样本',
    ),
  },
  interpretation: t(
    'The first doubling gains 2.01 dB and the second 1.22 dB. PSNR is logarithmic. With a common peak intensity, 3 dB roughly halves mean squared error for an individual comparison.',
    '第一次翻倍提升 2.01 分贝，第二次提升 1.22 分贝。PSNR 取对数。峰值强度相同时，在单次比较中提升 3 分贝大致意味着均方误差减半。',
  ),
  caveat: t(
    'Each scene requires optimization and rendering samples many points. On real forward-facing images LLFF has a better perceptual LPIPS distance, 0.212 versus 0.250, even as NeRF wins on PSNR. No one metric summarizes every artifact.',
    '每个场景都要优化，每次渲染还要采很多点。真实前视图像上，虽然 NeRF 的 PSNR 更高，LLFF 的感知距离 LPIPS 更好，0.212 对 0.250。单一指标概括不了全部伪影。',
  ),
  next: {
    title: '3D Gaussian Splatting for Real-Time Radiance Field Rendering',
    url: 'https://arxiv.org/pdf/2308.04079v1',
    guide: '3d-gaussian-splatting-real-time',
    where: t(
      '3D Gaussian Splatting, projected Gaussians and compositing in Section 4',
      '三维高斯泼溅，第 4 节的高斯投影与合成',
    ),
    lesson: t(
      'Trace the same product of remaining transparency while changing how contributions arrive. NeRF samples a field along a ray. Splatting projects explicit primitives onto pixels.',
      '跟踪同一个剩余透明度的乘积，改变贡献的来源。NeRF 沿射线对场采样，高斯泼溅把显式图元投到像素上。',
    ),
  },
  checks: [
    [
      t(
        'If an early interval has density zero, does it give black color?',
        '前段密度为零，是给像素涂黑吗？',
      ),
      t(
        'It contributes no color and passes the entire remaining fraction to the next interval. A black opaque surface would block later light.',
        '它不贡献颜色，剩余份额全部通过。不透明的黑色表面反而会挡住后面的光。',
      ),
    ],
    [
      t('What happens if every interval is partly transparent?', '如果每段都部分透明，会怎样？'),
      t(
        'The weights may sum to less than 1. Multiply any background color by the final transmittance and add it to the sum.',
        '权重之和可能小于 1。若有背景色，将它乘以最终透射率，再加入总和。',
      ),
    ],
  ],
  locations: t(
    'Figure 2, Equation 3 on p. 6, Table 1 on p. 10 and Table 2 on p. 14.',
    '图 2、第 6 页公式 3、第 10 页表 1 与第 14 页表 2。',
  ),
  model: trace(
    'experiment',
    t('How much of the wall shines through?', '墙还有多少能透过来？'),
    t('Optical depth', '光学厚度'),
    t(
      'One channel, foreground value 0.2, opaque background 0.8. Vary optical depth, the product of density and interval length.',
      '单通道，前景值 0.2，不透明背景 0.8。改变光学厚度，即密度与区间长度的乘积。',
    ),
    3,
    [0.0, 0.1, 0.25, 0.5, 0.69314718, 1.0, 1.5, 2.0, 3.0, 4.0],
    { label: t('Transmission', '透射率'), tex: String.raw`e^{-@x}`, compute: (x) => Math.exp(-x) },
    {
      label: t('Foreground term', '前景项'),
      tex: String.raw`0.2(1-@a)`,
      compute: (_x, a) => 0.2 * (1 - a),
    },
    {
      label: t('Pixel value', '像素值'),
      tex: String.raw`@b+0.8\cdot @a`,
      compute: (_x, a, b) => b + 0.8 * a,
    },
  ),
} satisfies Review;

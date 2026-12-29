import type { EvidenceCheck } from './types';
export default {
  'auto-encoding-variational-bayes': {
    claim: {
      en: 'A sampled latent can be written as a differentiable transformation of fixed noise.',
      zh: '给定噪声后，可以把潜变量样本写成参数的可微变换。',
    },
    overreach: {
      en: 'Reparameterization makes a single sample equal to the expected reconstruction loss.',
      zh: '重参数化让单个样本的重建损失等于期望重建损失。',
    },
    why: {
      en: 'Hold the encoder parameters fixed and draw another noise value. The gradient path is still available, yet the reconstruction can change. Averaging addresses that sampling variability.',
      zh: '固定编码器参数，再抽一个噪声值。梯度通路仍然存在，重建结果却可能改变。取平均可以缓解这种采样波动。',
    },
  },
  'generative-adversarial-nets': {
    claim: {
      en: 'A discriminator giving equal odds can be consistent with matching distributions.',
      zh: '判别器给出一半对一半的概率，与两种分布相同的情况相容。',
    },
    overreach: {
      en: 'A discriminator giving equal odds certifies that the generator matches the data.',
      zh: '判别器给出一半对一半的概率，就证明生成分布与数据分布相同。',
    },
    why: {
      en: 'The theoretical argument uses a best-response discriminator. A poorly trained discriminator can also guess at chance. Check its capacity and optimization before inferring equality.',
      zh: '理论推导用的是已达到最优响应的判别器。训练不足的判别器也可能只会猜。推断分布相同前，先检查判别能力和优化情况。',
    },
  },
  'deep-unsupervised-learning-using-nonequilibrium': {
    claim: {
      en: 'Many small forward perturbations can gradually erase the input signal.',
      zh: '许多次小扰动可以逐步抹去输入信号。',
    },
    overreach: {
      en: 'A plausible reconstruction of one damaged image measures the usual recovery rate.',
      zh: '一幅受损图像修复得像真的，就测出了通常的恢复率。',
    },
    why: {
      en: 'Several completions could fit the visible pixels. To estimate a rate, specify what counts as recovery and evaluate many held-out images with known originals.',
      zh: '可见像素可能允许多种补全。要估计恢复率，得先规定怎样算恢复，再用大量留出的、有原图可对照的样本来测。',
    },
  },
  'pixel-recurrent-neural-networks': {
    claim: {
      en: 'Scoring a known image lets the model condition on the true preceding pixels.',
      zh: '给已知图像打分时，模型可以看见真实的前序像素。',
    },
    overreach: {
      en: 'A fast likelihood calculation implies equally fast generation pixel by pixel.',
      zh: '似然算得快，说明逐像素生成也同样快。',
    },
    why: {
      en: 'Hide the image and try sampling. The next conditional depends on a predecessor that may not yet exist. During scoring, the correct predecessor is already available.',
      zh: '遮住图像再尝试采样。下一项条件分布依赖的前序值可能还没生成。打分时，对应的真实值已经给出。',
    },
  },
  'wasserstein-gan': {
    claim: {
      en: 'An ideal transport distance can reflect a small shift between disjoint supports.',
      zh: '理想的运输距离能反映两个不相交支撑集之间的微小位移。',
    },
    overreach: {
      en: 'Clipping the critic’s weights sets its Lipschitz constant to exactly one.',
      zh: '把评价网络的权重裁剪后，它的利普希茨常数就恰好等于一。',
    },
    why: {
      en: 'A bound on each weight constrains the available functions. The slope of the complete network also depends on its width and the composition of its layers. A constant critic has zero slope.',
      zh: '逐个限制权重约束了可选函数。整个网络的斜率还取决于宽度和各层如何复合。一个常数评价函数的斜率就是零。',
    },
  },
  'neural-discrete-representation-learning': {
    claim: {
      en: 'A decoder can reconstruct images from selected codebook entries.',
      zh: '解码器可以用选中的码本条目重建图像。',
    },
    overreach: {
      en: 'Good reconstruction establishes that independent uniform code draws generate realistic images.',
      zh: '重建效果好，就说明独立均匀抽码也能生成逼真的图像。',
    },
    why: {
      en: 'Watch which codes occur next to each other in encoded images. Random independent draws ignore those relationships. A learned prior can model the combinations the decoder usually sees.',
      zh: '观察编码后的图像里，哪些码常挨着出现。独立抽样会忽略这种关系。学到的先验可以描述解码器平时见到的组合。',
    },
  },
  'style-based-generator-architecture-generative': {
    claim: {
      en: 'The ablation sequence measures changes in a particular order.',
      zh: '消融序列测量的是按特定顺序修改系统的结果。',
    },
    overreach: {
      en: 'Each score change is the isolated effect of a component in any architecture.',
      zh: '每次分数变化都是该组件在任意架构中的独立效果。',
    },
    why: {
      en: 'A later change is tested on top of earlier changes. Reverse two additions or test their combinations. Interactions can change how much credit each appears to deserve.',
      zh: '后一次改动建立在前面改动之上。把两次添加的顺序颠倒，或测试不同组合。交互作用会改变每个组件看起来贡献了多少。',
    },
  },
  'denoising-diffusion-probabilistic-models': {
    claim: {
      en: 'Squared loss favors the conditional mean noise prediction for a given noisy input.',
      zh: '给定带噪输入，平方损失偏向预测噪声的条件均值。',
    },
    overreach: {
      en: 'The predicted noise identifies the exact clean image that produced a noisy observation.',
      zh: '预测出的噪声能唯一确定产生这次观测的原始干净图像。',
    },
    why: {
      en: 'Write down two clean pixels and choose compensating noise values. They can give the same observation. Averaging over plausible explanations can minimize loss without identifying which draw occurred.',
      zh: '写下两个干净像素，再分别配上能补偿差异的噪声。它们可以产生相同观测。对可能的解释取平均能使损失最小，却未必能认出实际抽到的那一次。',
    },
  },
  'denoising-diffusion-implicit-models': {
    claim: {
      en: 'A deterministic DDIM path can reproduce an output from a fixed initial latent.',
      zh: '固定初始潜变量后，确定性的 DDIM 路径可以复现输出。',
    },
    overreach: {
      en: 'A deterministic path removes the need to choose an initial latent.',
      zh: '路径确定之后，就无需选择初始潜变量。',
    },
    why: {
      en: 'Fix the model and time grid, then change the starting noise. The update rule stays deterministic while its trajectory and final image can change.',
      zh: '固定模型和时间网格，只换起始噪声。更新规则仍是确定的，轨迹和最终图像却可能变化。',
    },
  },
  'score-based-generative-modeling-through': {
    claim: {
      en: 'An ideal probability flow can match the stochastic process’s distribution at each time.',
      zh: '理想的概率流可以在各个时刻匹配随机过程的分布。',
    },
    overreach: {
      en: 'Matching these distributions means each particle follows the same path in both processes.',
      zh: '各时刻的分布相同，意味着每个粒子在两个过程中走相同的路径。',
    },
    why: {
      en: 'Take a snapshot at each time, then remove the particle labels. The clouds can agree even when the links between snapshots differ. The theorem concerns those clouds.',
      zh: '每个时刻拍一张快照，再擦去粒子编号。两组点云可以相同，快照之间的连线却不同。定理谈的是这些点云。',
    },
  },
  'high-resolution-image-synthesis-latent': {
    claim: {
      en: 'Spatial compression reduces the number of latent positions that interact with a caption.',
      zh: '空间压缩会减少与描述文本发生交互的潜空间位置数。',
    },
    overreach: {
      en: 'Increasing compression preserves every small detail needed for caption fidelity.',
      zh: '加强压缩仍会保留忠实呈现描述所需的全部细节。',
    },
    why: {
      en: 'Encode and decode an image of a sign before running diffusion. If the letters already vanish, the bottleneck has lost detail. Measure reconstruction alongside generated image quality.',
      zh: '先把一张招牌图编码再解码，暂时不做扩散。若字已经消失，细节在瓶颈处就丢了。要同时评测重建和生成画质。',
    },
  },
  'classifier-free-diffusion-guidance': {
    claim: {
      en: 'Stronger guidance can trade sample diversity for stronger conditioning.',
      zh: '增强引导可能用样本多样性换取更强的条件约束。',
    },
    overreach: {
      en: 'Increasing guidance must improve the distribution score at every step.',
      zh: '持续增大引导强度，分布指标就会一路改善。',
    },
    why: {
      en: 'Follow the entire sweep, including the turn in FID. Pushing samples toward recognizable prototypes can reduce coverage. Inspect within-class variety as well as recognizability.',
      zh: '沿着整个扫描范围看，留意 FID 的拐点。把样本推向易辨认的典型形象可能减少覆盖。除了辨识度，还要看类内多样性。',
    },
  },
  'scalable-diffusion-models-transformers': {
    claim: {
      en: 'Doubling patch side can reduce the count of attention pairs by a factor of sixteen.',
      zh: '块边长翻倍，注意力配对数可以降至十六分之一。',
    },
    overreach: {
      en: 'The pair count determines the exact peak memory of every attention implementation.',
      zh: '配对数决定了每种注意力实现的精确峰值内存。',
    },
    why: {
      en: 'A tiled implementation can process many pairs while keeping only a block in fast memory. Count live tensors and the rest of the network before estimating the peak.',
      zh: '分块实现能处理许多配对，同时只把一块保留在高速内存里。估计峰值前要数同时存活的张量，还要看其余网络。',
    },
  },
  'flow-matching-generative-modeling': {
    claim: {
      en: 'A straight path between a chosen pair defines a simple velocity target.',
      zh: '在指定的一对端点之间走直线，得到的速度目标很简单。',
    },
    overreach: {
      en: 'A field learned from straight conditional paths must move every sample in a straight line.',
      zh: '用直线条件路径学习场，就保证每个样本都沿直线移动。',
    },
    why: {
      en: 'At one location, several training pairs may imply different velocities. The learned average can change with position and time. Following it can bend a trajectory.',
      zh: '同一位置可能有多对训练样本给出不同速度。学到的平均方向会随位置和时间变化。沿着它走，轨迹就可能弯曲。',
    },
  },
  'adding-conditional-control-text-image': {
    claim: {
      en: 'A zero-initialized connector can leave the initial output unchanged and still receive a gradient.',
      zh: '零初始化的连接层能让初始输出保持不变，同时收到梯度。',
    },
    overreach: {
      en: 'An initially zero contribution means the connector cannot learn.',
      zh: '连接层起初贡献为零，说明它无法学习。',
    },
    why: {
      en: 'Differentiate the product of weight and branch signal with respect to the weight. The branch signal remains. It can drive the first update even when the forward product is zero.',
      zh: '把权重和支路信号的乘积对权重求导，剩下的是支路信号。即使前向乘积为零，这个信号仍可能推动第一次更新。',
    },
  },
} satisfies Record<string, EvidenceCheck>;

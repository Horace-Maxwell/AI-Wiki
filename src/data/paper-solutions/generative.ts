import type { StepSolution } from './types';
export default {
  'auto-encoding-variational-bayes': {
    answer: {
      en: 'Draw standard noise independently of the encoder. Shift and scale it using the encoder’s outputs. Hold the noise fixed while differentiating. The mean has derivative one and the scale has derivative equal to the draw.',
      zh: '先抽取独立于编码器的标准噪声，再用编码器的输出平移和缩放。求导时固定这次噪声。样本对均值的导数是一，对尺度的导数就是抽到的噪声。',
    },
    math: 'z=\\mu+\\sigma\\epsilon,\\quad \\epsilon\\sim\\mathcal N(0,1)',
    to: 'paper-formula',
  },
  'generative-adversarial-nets': {
    answer: {
      en: 'With equal prior odds, the optimal discriminator compares how much probability mass the two sources put in this bin. As more generated samples arrive, a sample found here is less likely to be real.',
      zh: '真假样本先验比例相同时，最优判别器比较两个来源在这个区间里各放了多少概率质量。生成样本越往这里集中，落在这里的样本就越不可能是真的。',
    },
    math: 'D^*(x)=\\frac{p_{\\rm data}(x)}{p_{\\rm data}(x)+p_G(x)}',
    to: 'model',
  },
  'deep-unsupervised-learning-using-nonequilibrium': {
    answer: {
      en: 'Each step here retains four fifths of the previous signal power. Starting at a known pixel, the conditional mean shrinks over time. Independent Gaussian increments bring the conditional variance closer to one.',
      zh: '这里每步保留上一步信号功率的五分之四。起点像素已知时，条件均值随时间向零靠近。独立高斯增量让条件方差越来越接近一。',
    },
    math: 'x_t\\mid x_0\\sim\\mathcal N(\\sqrt{0.8^t}\\,x_0,1-0.8^t)',
    to: 'model',
  },
  'pixel-recurrent-neural-networks': {
    answer: {
      en: 'In red, green, blue order, predicting blue can use earlier pixels plus the current red and green. The negative log probabilities add, so saving three bits on blue saves one bit per channel on average.',
      zh: '按红、绿、蓝的顺序，预测蓝色时可以用先前像素和当前像素的红色、绿色。负对数概率可以相加，所以蓝色省三比特，平均每通道省一比特。',
    },
    math: 'p(r,g,b\\mid h)=p(r\\mid h)p(g\\mid r,h)p(b\\mid r,g,h)',
    to: 'model',
  },
  'wasserstein-gan': {
    answer: {
      en: 'Choose a matching that respects both distributions and minimizes mean transport distance. A horizontal shift costs its absolute length if heights match. Pairing different heights adds a vertical component and lengthens the route.',
      zh: '选一个同时满足两边分布、又使平均搬运距离最小的配对。高度相同，水平搬运只花位移的绝对值。配错高度会增加竖直分量，路就变长了。',
    },
    math: '\\sqrt{x^2+0.6^2}-\\lvert x\\rvert\\ge0',
    to: 'model',
  },
  'neural-discrete-representation-learning': {
    answer: {
      en: 'Place two codes at zero and two. Points equally far to either side of one have different nearest codes but the same squared distance to their winner. The selected code jumps at the midpoint.',
      zh: '把两个编码放在零和二。取一左右等距的两个点，最近的编码不同，离各自最近编码的距离平方却相等。选中的编码在中点发生跳变。',
    },
    math: '\\ell=\\tfrac14\\min\\{x^2,(x-2)^2\\}',
    to: 'model',
  },
  'style-based-generator-architecture-generative': {
    answer: {
      en: 'Scale normalized features and then shift them. For opposite unit features, the scale controls separation while the midpoint stays at five. A change of sign swaps the two outputs.',
      zh: '先缩放归一化的特征，再平移。两个特征分别为正一和负一时，尺度决定间距，中点仍在五。尺度变号，两个输出就交换位置。',
    },
    math: '\\lvert(5+s)-(5-s)\\rvert=2\\lvert s\\rvert',
    to: 'model',
  },
  'denoising-diffusion-probabilistic-models': {
    answer: {
      en: 'If s is noise power, its amplitude is the square root of s. The clean pixel carries the square root of the remaining power. With a fixed negative noise draw, increasing s lowers a positive pixel.',
      zh: '噪声功率为 s，振幅系数就取 s 的平方根。干净像素的系数是剩余功率的平方根。固定负噪声样本，加大 s 就会把正的像素值往下拉。',
    },
    math: 'x_t=\\sqrt{1-s}\\,x_0+\\sqrt{s}\\,\\epsilon',
    to: 'try',
  },
  'denoising-diffusion-implicit-models': {
    answer: {
      en: 'Attributing more of the point to positive noise lowers the inferred clean value. Recombine that value with the same noise estimate at the earlier noise level. Here the negative contribution dominates, so the earlier coordinate falls.',
      zh: '把当前点更多地归因于正噪声，反推的干净值就会变小。按较早时刻的噪声水平，把它与同一噪声估计重新组合。这里负向影响较大，上一步的坐标降低。',
    },
    math: 'x_{\\rm prev}=0.9\\,\\frac{1-\\sqrt{0.75}\\,\\epsilon}{0.5}+\\sqrt{0.19}\\,\\epsilon',
    to: 'model',
  },
  'score-based-generative-modeling-through': {
    answer: {
      en: 'For this centered Gaussian the score points toward zero. Multiply the reverse drift by a negative time increment. The conditional mean moves closer to zero even though individual random steps can move away.',
      zh: '这个高斯分布以零为中心，分数指向零。把反向漂移乘以负的时间增量，条件均值就更靠近零。单次随机更新仍可能往外走。',
    },
    math: 's(x)=-x/4,\\quad \\mathbb E[x_{\\rm prev}\\mid x]=x+(-4s(x))(-0.1)=0.9x',
    to: 'model',
  },
  'high-resolution-image-synthesis-latent': {
    answer: {
      en: 'Downsample both axes by a factor f. Each remaining location compares with all 77 text slots. Doubling f leaves one quarter of the cross-attention pairs for one head at this resolution.',
      zh: '图像两轴都缩小 f 倍。每个剩下的位置还得和全部 77 个文本位置配对。f 翻倍，这一分辨率下每个头的交叉注意力配对就只剩四分之一。',
    },
    math: 'N=77(256/f)^2',
    to: 'model',
  },
  'classifier-free-diffusion-guidance': {
    answer: {
      en: 'Start with the unconditional estimate and move toward the conditional one. In this guide the coefficient is one plus w, so w equal to zero already gives the conditional prediction.',
      zh: '从无条件估计出发，朝有条件估计的方向移动。本篇把系数写成一加 w，因此 w 为零时就已经是有条件预测。',
    },
    math: '\\hat\\epsilon=\\epsilon_u+(1+w)(\\epsilon_c-\\epsilon_u)',
    to: 'model',
  },
  'scalable-diffusion-models-transformers': {
    answer: {
      en: 'Doubling patch side length quarters the patch count. A quarter as many queries meet a quarter as many keys. The dense score table has one sixteenth of the original entries.',
      zh: '图块边长翻倍，图块数缩为四分之一。查询和键的数量都只剩四分之一。稠密分数表因此只需要原来十六分之一的格子。',
    },
    math: 'N(p)=(32/p)^4,\\quad N(2p)=N(p)/16',
    to: 'model',
  },
  'flow-matching-generative-modeling': {
    answer: {
      en: 'Differentiate the paired path with respect to time. This pair moves at constant velocity. Different pairs can pass near the same point with different velocities. Squared loss favors the conditional mean given position and time.',
      zh: '把选定路径对时间求导。这对样本匀速移动。不同样本对可以带着不同速度经过同一位置附近。用平方损失训练，模型学的是给定位置和时间的条件平均速度。',
    },
    math: 'x_t=-2(1-0.9t)+3t,\\quad \\dot x_t=4.8',
    to: 'model',
  },
  'adding-conditional-control-text-image': {
    answer: {
      en: 'At zero weight the branch adds nothing, but its output’s derivative with respect to the weight still equals the input feature. With feature three, the incoming gradient is tripled at the weight. A descent step changes the output.',
      zh: '权重为零，分支暂时没有贡献，可输出对这个权重的导数仍等于输入特征。特征为三，传到权重的梯度就是上游梯度的三倍。做一步梯度下降，输出就会改变。',
    },
    math: 'y=4+3w,\\quad \\frac{\\partial L}{\\partial w}=3\\frac{\\partial L}{\\partial y}',
    to: 'model',
  },
} satisfies Record<string, StepSolution>;

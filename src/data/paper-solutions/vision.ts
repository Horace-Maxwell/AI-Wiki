import type { StepSolution } from './types';
export default {
  'distinctive-image-features-scale-invariant': {
    answer: {
      en: 'If the closest two descriptors are almost tied, a repeated texture could explain the match. A small ratio signals that the best match stands apart. Geometric consistency still needs checking.',
      zh: '最近和次近两个描述子相差无几时，重复纹理就可能造成这样的匹配。比值小，表示第一名明显领先。几何位置能否对上，仍要检查。',
    },
    math: 'r=\\frac{d_{\\rm nearest}}{d_{\\rm second}}',
    to: 'model',
  },
  imagenet: {
    answer: {
      en: 'Pooling counts gives more influence to the class with more examples. The average of the two class precisions gives them equal weight. Here that average stays at 70% while the pooled result shifts toward the more common class.',
      zh: '合并计数，样本多的类别影响更大。直接平均两类的精确率，权重就相等。例子里后者保持在 70%，合并结果则向更常见的类别靠拢。',
    },
    math: '(0.5+0.9)/2=0.7',
    to: 'model',
  },
  'very-deep-convolutional-networks-large': {
    answer: {
      en: 'With stride one, each small convolution adds two pixels to the receptive field’s side. Three layers reach the width of one large kernel. At constant channel count C and ignoring biases, count the weights by kernel area.',
      zh: '步幅为一时，每层小卷积让感受野边长增加两个像素。叠三层就达到大卷积核的宽度。通道数 C 保持不变，忽略偏置，按核面积数权重。',
    },
    math: '3\\cdot 3^2C^2=27C^2<7^2C^2',
    to: 'model',
  },
  'going-deeper-convolutions': {
    answer: {
      en: 'A pointwise projection spends some work reducing the channel count. Every position in the wide kernel then reads fewer channels. In the example, add the projection’s cost to the spatial convolution cost before comparing with the direct route.',
      zh: '逐点投影先花一部分运算压缩通道，让后续大卷积核在每个位置少读一些通道。算例中，要把投影和空间卷积的开销相加，再和直接卷积比较。',
    },
    math: 'C_{\\rm work}=192r+25r\\cdot32',
    to: 'model',
  },
  'rich-feature-hierarchies-accurate-object': {
    answer: {
      en: 'Slide one of two equal squares by half its width. The intersection covers half a square. The union covers one and a half squares because the overlap must be counted just once. Their ratio is one third.',
      zh: '两个一样大的正方形，其中一个横移半个边长。交集占半个正方形。重叠区域只计一次，并集占一个半正方形。两者相除得三分之一。',
    },
    math: '\\mathrm{IoU}=\\frac{0.5}{1+1-0.5}=\\frac13',
    to: 'model',
  },
  'fully-convolutional-networks-semantic-segmentation': {
    answer: {
      en: 'Compute intersection over union for the boat and the water separately. If all pixels become water, boat overlap is zero and water overlap is nine tenths. Mean overlap gives the two classes equal weight.',
      zh: '把船和水的交并比分开算。如果所有像素都预测为水，船的交并比是零，水的交并比是十分之九。取平均时给两类相同的权重。',
    },
    math: '\\mathrm{mIoU}=(0+0.9)/2=0.45',
    to: 'model',
  },
  'u-net': {
    answer: {
      en: 'A background pixel squeezed between two objects lies near both boundaries. The distance sum is small there, so the extra loss weight is large. Farther from the second boundary, the added weight decays.',
      zh: '夹在两个物体之间的背景像素离两条边界都近。距离之和小，损失的额外权重就大。离第二条边界远一些，这份额外权重就会衰减。',
    },
    math: 'w_{\\rm extra}=10\\exp\\!\\left(-\\frac{(d_1+d_2)^2}{50}\\right)',
    to: 'model',
  },
  'faster-r-cnn': {
    answer: {
      en: 'Multiply the normalized horizontal offset by the anchor width to recover a pixel displacement. Add it to the anchor center, then subtract half the predicted box width to find the left edge.',
      zh: '把归一化横向偏移乘以锚框宽度，就还原出像素位移。加到锚框中心坐标上，再减去预测框宽度的一半，就得到左边缘。',
    },
    math: 'x_{\\rm left}=x_a+t_xw_a-\\tfrac12w',
    to: 'model',
  },
  'you-only-look-once': {
    answer: {
      en: 'The original grid design adds four coordinates and one confidence per box. Class scores are shared within the cell. Adding one candidate to every cell of the example grid therefore adds five numbers per cell.',
      zh: '原始网格设计给每个框四个坐标和一个置信度。同一格里的框共用类别分数。给算例中的每格多加一个候选框，每格就多五个数。',
    },
    math: '\\Delta N=7\\cdot7\\cdot5=245',
    to: 'model',
  },
  'explaining-harnessing-adversarial-examples': {
    answer: {
      en: 'Apply the two fixed group error rates to the new group proportions. In the exercise a larger share p of the higher-error group raises the pooled figure. Report both conditional rates and the mix to make that change interpretable.',
      zh: '把两个固定的组内错误率按新群体比例加权。练习中，高错误率组的占比 p 增大，总错误率就上升。把两个条件错误率和群体构成都列出来，变化才说得清楚。',
    },
    math: 'e=0.01(1-p)+0.20p',
    to: 'model',
  },
  'grad-cam': {
    answer: {
      en: 'First sum the feature maps with weights derived from gradients of the chosen class score. The final rectifier suppresses locations where that sum is negative. A dark spot may hide substantial opposing contributions.',
      zh: '先用目标类别得分的梯度算出权重，对各通道特征图加权求和。最后的整流把总和为负的位置压成零。图上一块暗处也可能有很强的信号在相互抵消。',
    },
    math: 'L^c_{ij}=\\max\\!\\left(0,\\sum_k\\alpha_k^c A_{ij}^k\\right)',
    to: 'model',
  },
  pointnet: {
    answer: {
      en: 'Each channel keeps its largest value across the points. A new ordering changes where the maximum appears but leaves its value intact. A second point tying the maximum can change which point is credited without changing the pooled feature.',
      zh: '每个通道保留所有点中的最大值。调换顺序只会改变最大值出现的位置。另一个点追平最大值时，贡献算给哪个点可能改变，池化结果却不变。',
    },
    math: 'z_j=\\max_i h_j(x_i)',
    to: 'model',
  },
  'end-end-object-detection-transformers': {
    answer: {
      en: 'A target can be assigned only once. In the two-box example, switching one match forces the other box to switch too. Compare the two complete assignment costs. At a tie, the minimum cost stays the same even if the pairing changes.',
      zh: '每个目标只能配一次。在只有两个框的例子里，一对换了，另一对也得换。要把两套完整分配的总成本拿来比。打平时，配对可以不同，最低成本却相同。',
    },
    math: 'C_{\\mathrm{min}}=\\min(1+x,2+2)',
    to: 'model',
  },
  'image-worth-16x16-words': {
    answer: {
      en: 'Divide each image side by the patch side p and multiply the two counts. Add one class token. Full attention scores every ordered pair of tokens, so it squares the total. This counts scores per head. Other network operations add work.',
      zh: '图像的两条边分别除以图块边长 p，把所得数量相乘。再加一个分类词元。全注意力给所有有序词元对打分，所以总数还得平方。这里统计单个头的分数个数，网络还要做其他运算。',
    },
    math: 'S=\\left(1+(224/p)^2\\right)^2',
    to: 'try',
  },
  'simple-framework-contrastive-learning-visual': {
    answer: {
      en: 'Treat the two crops as a positive pair. Raise their similarity relative to other images in the batch. A useful representation must survive the crop, so the choice of augmentations matters. Cropping out the subject can give the wrong lesson.',
      zh: '把同一张图的两块裁剪配成正例，提高它们相对于批内其他图像的相似度。表示得经得住裁剪，所以增强方式很重要。把主体都裁没了，模型就可能学偏。',
    },
    to: 'research',
  },
  'emerging-properties-self-supervised-vision': {
    answer: {
      en: 'The teacher keeps a fraction m of its old parameters and borrows only the remaining fraction from the student. With momentum close to one, the old teacher dominates. The student can move quickly while its target changes gradually.',
      zh: '教师保留旧参数的比例为 m，其余部分才从学生那里取。动量接近一时，原来的教师占主导。学生可以快速变化，学习目标却慢慢移动。',
    },
    math: "\\theta_T'\\!=m\\theta_T+(1-m)\\theta_S",
    to: 'model',
  },
  'masked-autoencoders-are-scalable-vision': {
    answer: {
      en: 'Keep a quarter of the patch tokens. Both the number of queries and the number of keys shrink to a quarter, leaving a sixteenth of the patch scores. This estimate excludes the decoder and other operations.',
      zh: '只保留四分之一的图块词元。查询和键的数量都缩到四分之一，图块间的分数个数就只剩十六分之一。这里没算解码器和其他运算。',
    },
    math: '\\frac{49^2}{196^2}=\\frac1{16}',
    to: 'model',
  },
  'learning-transferable-visual-models-natural': {
    answer: {
      en: 'With normalized embeddings, turning toward a competing label can increase its cosine similarity while lowering the original one. At the angle bisector the two scores tie. Other labels still receive probability, so the tied pair need not split the whole mass.',
      zh: '向量归一化后，转向另一标签可以提升与它的余弦相似度，同时降低与原标签的相似度。转到角平分线上，两者得分相同。其他标签仍会分走概率，打平的两个标签未必各占一半。',
    },
    to: 'try',
  },
  'nerf-representing-scenes-neural-radiance': {
    answer: {
      en: 'A foreground with optical depth d passes a fraction of light equal to the exponential of minus d. Multiply the background by that fraction, then add the foreground contribution. A thick foreground drives the result toward its own color.',
      zh: '光学厚度为 d 的前景让光线按负 d 的指数比例通过。用这个比例乘背景值，再加上前景贡献。前景越来越厚，结果就靠近它自己的颜色。',
    },
    math: 'C=0.2(1-e^{-d})+0.8e^{-d}',
    to: 'model',
  },
  '3d-gaussian-splatting-real-time': {
    answer: {
      en: 'Each layer transmits a fraction of what reaches it. Two half-opaque layers let half of a half through. Subtract the transmitted quarter from one to get three quarters combined opacity.',
      zh: '每一层只透过到达它的光的一部分。两层各挡掉一半，透过的就是一半的一半。用一减去透过的四分之一，总不透明度就是四分之三。',
    },
    math: '\\alpha_{\\rm total}=1-(1-\\alpha_1)(1-\\alpha_2)',
    to: 'model',
  },
  'segment-anything': {
    answer: {
      en: 'The system ranks masks by predicted quality. To audit the choice, compare the selected mask’s actual overlap with the best actual overlap in the set. Even a tie in the predicted scores can conceal a large difference in quality.',
      zh: '系统按预测质量给掩码排序。检查选择时，用入选掩码的实际重叠度和所有候选里最高的实际重叠度比较。预测分数即使打平，真实质量也可能差很远。',
    },
    math: '\\Delta=\\max_i q_i-q_{\\arg\\max_i\\hat q_i}',
    to: 'model',
  },
} satisfies Record<string, StepSolution>;

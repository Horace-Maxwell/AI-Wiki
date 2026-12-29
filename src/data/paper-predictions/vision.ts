import type { PredictionPrompt } from '../../lib/paper-prediction';
export default {
  'distinctive-image-features-scale-invariant': {
    a: 4,
    b: 8,
    prompt: {
      en: 'The closest image descriptor stays 4 units away. The runner-up moves farther away. How does the margin below a ratio threshold of 0.8 change?',
      zh: '最近的图像描述子仍相距 4 个单位，第二名离得更远。到比值阈值 0.8 的余量会怎样变？',
    },
    why: {
      en: 'At first the nearest two are tied, giving a ratio of one. Moving the second to 8 halves that ratio. The margin becomes positive because the best match now stands out.',
      zh: '起初前两名打平，比值为一。第二名移到 8 时，比值减半。最佳匹配有了区分度，余量就转为正值。',
    },
  },
  imagenet: {
    a: 10,
    b: 50,
    prompt: {
      en: 'One class stays at 50% precision, the other at 90%. Collect more examples of the second. What happens when you pool their counts?',
      zh: '第一类精确率固定在 50%，第二类固定在 90%。增加第二类的样本，合并计数后的精确率怎样变？',
    },
    why: {
      en: 'Pooling weights the larger class more heavily. The second run has 45 correct examples from that class and 5 from the first, out of 60 total. The unweighted class average still equals 70%.',
      zh: '合并统计让样本多的类别占更大比重。第二次共 60 条，第二类对 45 条，第一类对 5 条。按类别等权平均仍为 70%。',
    },
  },
  'very-deep-convolutional-networks-large': {
    a: 32,
    b: 64,
    prompt: {
      en: 'Replace one 7 × 7 filter bank with three 3 × 3 banks at equal width. Double that width. How does the number of saved weights change?',
      zh: '把一层 7 × 7 卷积换成三层等宽的 3 × 3 卷积。通道宽度翻倍，节省的权重数会怎样变？',
    },
    why: {
      en: 'Each input–output channel pair saves 49 − 27 = 22 weights. Doubling both channel counts creates four times as many pairs, so the saving also quadruples.',
      zh: '每对输入输出通道省下 49 − 27 = 22 个权重。两边的通道数同时翻倍，配对数变为四倍，节省量也变为四倍。',
    },
  },
  'going-deeper-convolutions': {
    a: 152,
    b: 160,
    prompt: {
      en: 'A projection feeds a 5 × 5 convolution. Let more channels through the projection. How much work does it save per image location?',
      zh: '投影后接一层 5 × 5 卷积。让投影通过更多通道，每个图像位置节省的计算量会怎样变？',
    },
    why: {
      en: 'Each added channel costs 192 operations in the projection and 800 in the filter. Eight more channels consume the last savings and make the two-stage route more expensive.',
      zh: '每多一个通道，投影多算 192 次，后续卷积多算 800 次。新增八个通道就吃掉了剩余的节省量，两步计算反而更贵。',
    },
  },
  'rich-feature-hierarchies-accurate-object': {
    a: 0,
    b: 5,
    prompt: {
      en: 'Two identical boxes start on top of each other. Slide one sideways by half its width. What happens to intersection over union?',
      zh: '两个一样大的框完全重合。让其中一个横移半个框宽，交并比会怎样变？',
    },
    why: {
      en: 'Half of one box remains shared, while the union now covers one and a half boxes. Dividing those areas gives one third, even though half the box still overlaps.',
      zh: '重合区域还剩半个框，并集却有一个半框大。两者相除得三分之一，不能直接拿重合的一半当作交并比。',
    },
  },
  'fully-convolutional-networks-semantic-segmentation': {
    a: 0,
    b: 10,
    prompt: {
      en: 'All 90 water pixels stay correct. Lose the entire ten-pixel boat. How does mean overlap across the two classes change?',
      zh: '90 个水面像素全对，却把十个像素的小船完全漏掉。两类的平均交并比怎样变？',
    },
    why: {
      en: 'The boat gets zero overlap. Water now has 90 correct pixels out of a union of 100. Giving each class equal weight produces 0.45, despite high pixel accuracy.',
      zh: '小船的交并比为零。水面交集为 90 个像素，并集为 100 个。两类等权平均只得 0.45，尽管像素准确率仍然很高。',
    },
  },
  'u-net': {
    a: 1,
    b: 9,
    prompt: {
      en: 'A pixel stays close to one object boundary. Move the second boundary farther away. What happens to the pixel’s training weight?',
      zh: '某个像素始终靠近一道物体边界。把第二道边界移远，它的训练权重会怎么变？',
    },
    why: {
      en: 'The bonus uses the sum of both distances. A narrow gap keeps both distances small. With one boundary far away the exponential bonus fades toward zero, leaving the base weight.',
      zh: '额外权重看两段距离之和。狭缝里两段都短。移远一道边界后，指数形式的额外权重逐渐接近零，最后只剩基础权重。',
    },
  },
  'faster-r-cnn': {
    a: 0,
    b: 0.25,
    prompt: {
      en: 'The predicted box stays twice the width of a 40-pixel anchor. Increase its normalized center offset. Where does the left edge move?',
      zh: '预测框始终是 40 像素宽的锚框的两倍。增大归一化中心偏移，左边界的坐标如何变化？',
    },
    why: {
      en: 'Offsets use the anchor width. A quarter of 40 shifts the center by 10 pixels. The predicted width stays fixed, so both edges travel right by 10 as well.',
      zh: '偏移量按锚框宽度计算。40 的四分之一就是 10 像素。预测宽度不变，左右边界都跟着向右移了 10 个像素。',
    },
  },
  'you-only-look-once': {
    a: 1,
    b: 2,
    prompt: {
      en: 'Each grid cell gains one candidate box but shares its class scores. How does the total size of the detector output change?',
      zh: '每个网格单元多预测一个候选框，类别分数仍然共享。检测器的总输出量会怎么变？',
    },
    why: {
      en: 'The extra box adds five numbers at each of 49 cells. That adds 245 entries. The 20 class scores per cell are still stored just once.',
      zh: '额外的框让 49 个单元各多五个数，合计增加 245 项。每格的 20 个类别分数仍只存一份。',
    },
  },
  'explaining-harnessing-adversarial-examples': {
    a: 0.1,
    b: 0.5,
    prompt: {
      en: 'In a hypothetical audit, two groups keep error rates of 1% and 20%. Increase the second group’s share. Which way does the overall rate move?',
      zh: '假想审核中，两组的错误率一直是 1% 和 20%。提高第二组的占比，总体错误率会怎样变？',
    },
    why: {
      en: 'At equal shares the overall error is halfway between the two rates. At a tenth, the higher rate had much less influence. Comparing totals alone can hide the fixed gap between groups.',
      zh: '两组占比相等时，总体错误率取两组的中点。第二组只占十分之一时，较高的错误率影响较小。光比总体，会漏掉一直存在的组间差距。',
    },
  },
  'grad-cam': {
    a: 6,
    b: 10,
    prompt: {
      en: 'An inhibitory channel already cancels the positive signal of 3. Increase that channel’s activation. What does the heatmap show after rectification?',
      zh: '抑制通道已抵消数值为 3 的正信号。再增大它的激活值，经过整流后的热图会怎样变？',
    },
    why: {
      en: 'The raw sum drops from zero to a negative number. The rectifier maps both to zero. A blank pixel can hide different amounts of negative evidence.',
      zh: '原始和从零变成负数。整流函数把两者都映到零。热图上同样一块空白，背后的负证据可能不同。',
    },
  },
  pointnet: {
    a: -1,
    b: 2,
    prompt: {
      en: 'Each feature keeps the maximum across three points. Raise one feature until it ties the current maximum. How does the sum of the maxima change?',
      zh: '每个特征都取三个点中的最大值。把其中一个分量提高到与现有最大值并列，最大值之和怎样变？',
    },
    why: {
      en: 'The first coordinate already reaches 2 and the second stays at 4. Tying a winner changes which points can supply it. Only exceeding it would change the pooled value.',
      zh: '第一维已有 2，第二维仍是 4。打平只改变哪些点能提供最大值，超过原来的最大值才会改变汇总结果。',
    },
  },
  'end-end-object-detection-transformers': {
    a: 3,
    b: 8,
    prompt: {
      en: 'Two pairings cost the same. Raise just one diagonal cost. What happens to the cheapest assignment?',
      zh: '两种配对原本同价。只提高一个对角位置的成本，最低配对成本会怎么变？',
    },
    why: {
      en: 'The crossed pairing still costs 2 + 2. At first it ties the diagonal pair. It becomes the only optimum while the minimum cost stays at 4.',
      zh: '交叉配对的成本仍是 2 + 2。它从与对角配对并列变为唯一最优解，最低成本仍为 4。',
    },
  },
  'image-worth-16x16-words': {
    a: 16,
    b: 8,
    prompt: {
      en: 'Keep the image at 224 pixels per side. Halve the side of each square patch. What happens to the number of attention scores per head?',
      zh: '图像边长固定为 224 像素。将方形图块的边长减半，每个头要计算的注意力分数数量怎样变化？',
    },
    why: {
      en: 'There are four times as many patches. Adding one class token gives sequence lengths 197 and 785. Each score matrix squares that length, so the number of scores grows nearly sixteenfold.',
      zh: '图块数变为四倍。各加一个分类词元，序列长度为 197 和 785。分数矩阵的元素数是长度的平方，因而接近原来的十六倍。',
    },
  },
  'simple-framework-contrastive-learning-visual': {
    a: 0,
    b: 0.4,
    prompt: {
      en: 'A positive pair ties two negatives. Pull the positive pair closer while the negatives stay fixed. How does the contrastive loss change?',
      zh: '一对正样本原本与两对负样本同分。只拉近正样本，对比损失会怎样变？',
    },
    why: {
      en: 'The positive pair begins with one third of the probability. Its relative weight then grows by a factor of exp(2). Taking a negative logarithm turns the higher probability into a smaller loss.',
      zh: '起初正样本分到三分之一概率。它的相对权重随后增至原来的 exp(2) 倍。取负对数，概率越大损失越小。',
    },
  },
  'emerging-properties-self-supervised-vision': {
    a: 0.5,
    b: 0.9,
    prompt: {
      en: 'A teacher weight starts at 2 and the student has moved to 6. Increase the teacher’s momentum. Where does its next weight land?',
      zh: '教师的一个权重起初为 2，学生已移到 6。增大教师的动量，教师下一步的权重会怎样变？',
    },
    why: {
      en: 'Momentum multiplies the old teacher. At 0.9 the teacher keeps nine tenths of its old value and takes only a tenth from the student, landing at 2.4.',
      zh: '动量乘的是教师的旧权重。取 0.9 时，教师保留自身旧值的九成，学生只占一成，结果是 2.4。',
    },
  },
  'masked-autoencoders-are-scalable-vision': {
    a: 98,
    b: 147,
    prompt: {
      en: 'The encoder sees only visible patches. Hide three quarters of a 196-patch image instead of half. What happens to its share of dense attention scores?',
      zh: '编码器只看可见图块。一张图有 196 块，从遮住一半改为遮住四分之三，稠密注意力分数占原来的比例会怎样变？',
    },
    why: {
      en: 'The visible count halves from 98 to 49. Squaring that count gives a quarter of the previous work, or 6.25% of the full grid. Special tokens are excluded.',
      zh: '可见数从 98 降到 49。平方后，工作量降到上次的四分之一，即完整网格的 6.25%。这里不计特殊词元。',
    },
  },
  'learning-transferable-visual-models-natural': {
    a: 0,
    b: 30,
    prompt: {
      en: 'The image starts aligned with label A. Rotate it halfway toward label B at 60°. What happens to the probability assigned to A?',
      zh: '图像起初与标签 A 对齐。向位于 60° 的标签 B 转过一半角度，A 的概率怎样变？',
    },
    why: {
      en: 'At 30° the image has the same similarity to A and B. Their probabilities tie. Label C still takes some probability, leaving A with slightly less than half.',
      zh: '转到 30° 时，图像与 A、B 的相似度相同，概率也相等。标签 C 还占一小份，所以 A 分到的略少于一半。',
    },
  },
  'nerf-representing-scenes-neural-radiance': {
    a: 0,
    b: 1,
    prompt: {
      en: 'Look through a dark foreground with value 0.2 at a bright background of 0.8. Increase optical depth. How does the pixel value change?',
      zh: '透过数值为 0.2 的暗前景看数值为 0.8 的亮背景。增加光学厚度，像素值怎样变？',
    },
    why: {
      en: 'At zero depth all the background light gets through. At unit depth the transmitted fraction is about 0.368. The darker foreground now carries most of the weight.',
      zh: '光学厚度为零时，背景光全部透过。厚度为一时，透过比例约为 0.368。此时较暗的前景占了大部分权重。',
    },
  },
  '3d-gaussian-splatting-real-time': {
    a: 0,
    b: 0.5,
    prompt: {
      en: 'The rear layer blocks half the light. Add a front layer that also blocks half. What happens to total opacity?',
      zh: '后层挡住一半光。再加一层也挡住一半光的前景，总不透明度如何变化？',
    },
    why: {
      en: 'A quarter of the light passes through both layers. Total opacity becomes 0.75. Simply adding the two opacities would count the same light twice.',
      zh: '光穿过两层还剩四分之一，总不透明度为 0.75。把两层的不透明度直接相加，会把部分光重复计算。',
    },
  },
  'segment-anything': {
    a: 0.55,
    b: 0.6,
    prompt: {
      en: 'Mask one has worse actual overlap. Raise its predicted score to tie the better mask. If ties go to the first mask, what happens to the gap from the best choice?',
      zh: '第一个掩码的实际重合度较低。把它的预测分调高到与更优的掩码同分。平局先选第一个，距最优选择的差距会怎样变？',
    },
    why: {
      en: 'The ranking flips at the tie even though neither mask changed. Actual overlap falls from 0.9 to 0.4, so the cost of picking the wrong mask jumps to 0.5.',
      zh: '打平时选择翻转，两个掩码本身都没变。实际重合度从 0.9 降到 0.4，错选的代价一下子升到 0.5。',
    },
  },
} satisfies Record<string, PredictionPrompt>;

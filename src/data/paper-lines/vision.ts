import type { EquationNotes } from './types';
export default {
  'distinctive-image-features-scale-invariant': {
    en: [
      'Blur the same image twice at neighboring scales. Subtract the two images to find structures that stand out at a particular scale.',
      'Rank the descriptor distances. Divide the smallest by the second smallest. A small ratio means the best match is well separated from its rival.',
      'This rule rejects ratios strictly above 0.8. Equality stays on the accepted side. Equal zero distances need a separate tie rule.',
    ],
    zh: [
      '把同一幅图像按相邻两个尺度模糊，再相减，寻找在某个尺度上格外突出的结构。',
      '对描述子距离排序。用最小距离除以次小距离。比值越小，最佳匹配和竞争者就分得越开。',
      '按这个规则，比值严格大于 0.8 才剔除。恰好等于 0.8 时仍保留。两个距离都为零时要另行处理。',
    ],
  },
  imagenet: {
    en: [
      'Within category i, divide the number of correct labels by the number checked. An unchecked category has no measured precision.',
      'Give each of the K category precisions one vote. A small category matters as much as a large one.',
      'Alternatively pool all the counts first. A category with twice as many checked images now has twice the influence.',
    ],
    zh: [
      '在类别 i 内，用正确标签数除以受审标签数。未经审核的类别没有测得的精确率。',
      '让 K 个类别的精确率各投一票。小类和大类的分量一样。',
      '也可以先汇总所有计数。此时一个类别受审图片数翻倍，在平均值中的权重也相应增大。',
    ],
  },
  'very-deep-convolutional-networks-large': {
    en: [
      'With unit stride and no dilation, a kernel of side k adds k − 1 to the receptive field along one axis.',
      'Three successive three-pixel windows extend the covered side from one to three, then five, then seven.',
      'At constant width C there are C² input-output channel pairs. Three kernels use 27 weights per pair versus 49 for one wide kernel, excluding biases.',
    ],
    zh: [
      '步长为 1 且无空洞时，边长 k 的卷积核让单轴感受野增加 k − 1。',
      '连续三个宽度为三的窗口，让覆盖边长从一变三，再变五，最后变七。',
      '通道宽度固定为 C，共有 C² 对输入输出通道。不计偏置时，三层小核每对用 27 个权重，单层大核要 49 个。',
    ],
  },
  'going-deeper-convolutions': {
    en: [
      'At one output position each of F filters reads C channels over k² offsets. Multiply the three counts for the direct cost.',
      'A one-pixel projection costs CR. The spatial filters then read only R channels, so the second term can shrink.',
      'Factor R out of the reduced cost and compare with the original. At equality the projection costs exactly what it saves.',
    ],
    zh: [
      '一个输出位置上，F 个滤波器分别读取 C 个通道的 k² 个偏移。三者相乘就是直接计算的开销。',
      '逐点投影花费 CR 次乘加。后面的空间滤波器只读 R 个通道，第二项因此可以缩小。',
      '把降维方案中的 R 提出来，再同原开销比较。取等号时，投影本身的代价恰好抵消节省量。',
    ],
  },
  'rich-feature-hierarchies-accurate-object': {
    en: [
      'Resize a proposed image region to a common shape. Extract its features and apply the linear classifier for class c.',
      'Count overlap once in the denominator by subtracting it from the two areas’ sum. Identical nonempty boxes score one.',
      'Compute average precision separately for each class, then average those values equally. This score also depends on the ranking of detections.',
    ],
    zh: [
      '把候选区域变换到统一尺寸，提取特征，再用类别 c 对应的线性分类器评分。',
      '分母中两块面积之和减去交集，重叠部分就只算一次。两个完全相同的非空框得 1 分。',
      '先逐类计算平均精度，再让各类等权平均。这个分数还取决于检测结果的排序。',
    ],
  },
  'fully-convolutional-networks-semantic-segmentation': {
    en: [
      'Double the resolution of the coarse score map and align it with the projected pool4 features. Add matching class scores.',
      'Repeat with pool3 to reach stride eight. Earlier features contribute finer spatial information.',
      'For each class count correctly labeled pixels over all pixels predicted or labeled as that class. Average the class ratios equally.',
    ],
    zh: [
      '把粗分数图的分辨率翻倍，与经过投影的 pool4 特征对齐，再把同类分数相加。',
      '再和 pool3 做一次同样的融合，达到步幅 8。较早层的特征带来更细的空间信息。',
      '逐类计算正确像素数占预测或标注为该类的全部像素的比例，再把各类比值等权平均。',
    ],
  },
  'u-net': {
    en: [
      'Add a bonus to the class weight when the two nearest object borders are both close. The scale σ sets how quickly the bonus fades with distance.',
      'Take the negative log probability of the correct class at each pixel. Multiply by its weight before summing, so a narrow gap can matter greatly.',
    ],
    zh: [
      '最近两条物体边界都很近时，给类别权重再加一项奖励。尺度 σ 决定距离增大时这项权重下降得多快。',
      '逐像素取正确类别概率的负对数，乘上该处权重再求和。这样，狭小缝隙也能对损失产生较大影响。',
    ],
  },
  'faster-r-cnn': {
    en: [
      'Measure the center displacement in units of anchor width. The width target uses a log ratio, so doubling and halving have opposite signs and equal magnitudes.',
      'The classification term asks which sampled anchors contain an object. Normalize its sum by the classification count.',
      'Only positive anchors contribute to box regression because their target indicator is one. The separate divisor and λ set the relative scale.',
    ],
    zh: [
      '中心位移以锚框宽度为单位。宽度目标用对数比，因此翻倍和减半的数值大小相同、符号相反。',
      '分类项判断采样锚框是否包含物体。把各项损失相加，再按分类用的计数归一化。',
      '只有正锚框的目标指示量为一，才参与框回归。回归自己的分母和 λ 一起决定两项的相对尺度。',
    ],
  },
  'you-only-look-once': {
    en: [
      'Each grid cell emits B sets of four box coordinates and one confidence score. The C class scores are shared by that cell’s boxes.',
      'The confidence target includes overlap when the object is assigned. Without an object the indicator makes that target zero.',
      'At inference multiply a box’s predicted confidence by the cell’s conditional class probability to rank boxes for that class.',
    ],
    zh: [
      '每格输出 B 组预测，每组四个框坐标加一个置信度。该格内的框共用 C 个类别分数。',
      '分配到物体时，置信度目标包含框的交并比。没有物体时，指示量让这个目标变成零。',
      '推理时，用框的预测置信度乘所在格的条件类别概率，得到该类的框排序分数。',
    ],
  },
  'explaining-harnessing-adversarial-examples': {
    en: [
      'The linear score adds the contributions of all coordinates and a constant bias.',
      'Subtracting the two scores removes the bias. The triangle inequality and the per-coordinate bound limit how far the score can move.',
      'The pooled error depends on the share q of changed cases. Two evaluations with different mixtures can report different headline errors.',
    ],
    zh: [
      '线性分数把每个坐标的贡献相加，再加固定偏置。',
      '两次得分相减，偏置消掉。用三角不等式和每个坐标的变化上限，可以限制得分最多移动多少。',
      '汇总错误率取决于变化样本的占比 q。即使分组结果相同，混合比例不同的评估也会给出不同的总错误率。',
    ],
  },
  'grad-cam': {
    en: [
      'For one class c, measure how its score changes with each location in feature map k. Average those derivatives across Z locations to get the channel weight.',
      'At a fixed pixel, multiply each activation by its channel weight and add the products. Keep the positive part for the heat map.',
    ],
    zh: [
      '选定类别 c，求得分对第 k 张特征图各位置的导数。对 Z 个位置求平均，就得到通道权重。',
      '固定一个像素，把各通道激活值乘以相应权重再相加。只取正的部分绘制热图。',
    ],
  },
  pointnet: {
    en: [
      'For each channel, find the point with the largest response. Different channels can select different points.',
      'Reordering a set leaves each maximum unchanged. The global prediction therefore sees the same pooled vector after any permutation.',
      'To label individual points, concatenate each point’s own features with the common global vector before predicting its label.',
    ],
    zh: [
      '逐通道找响应最大的点。不同通道可以选中不同的点。',
      '给点集重新排序不会改变各个最大值。无论怎样置换，全局预测看到的汇总向量都相同。',
      '要逐点标注，就把每个点自己的特征同公共全局向量拼接起来，再预测该点的标签。',
    ],
  },
  'end-end-object-detection-transformers': {
    en: [
      'A real target favors a high class probability and a low box cost. An empty target has zero matching cost here.',
      'Choose the permutation that minimizes total cost. Each prediction is used once, so two targets cannot take the same prediction.',
      'After matching, train with weighted negative log probabilities, including the empty class. Apply the box term only to real objects.',
    ],
    zh: [
      '真实目标偏好高类别概率和低框代价。这里空目标的匹配代价为零。',
      '选择让总代价最小的排列。每项预测只用一次，两个目标不能抢同一个预测。',
      '匹配完成后，用加权负对数概率训练，空类别也要计入。框损失只对真实物体计算。',
    ],
  },
  'image-worth-16x16-words': {
    en: [
      'Divide an image into nonoverlapping square patches. Flatten each patch’s P²C values, project them to D coordinates and add a position embedding. N counts only the patches.',
    ],
    zh: [
      '把图像切成互不重叠的正方形块。每块的 P²C 个值拉平后投影到 D 维，再加位置嵌入。N 只计图像块。',
    ],
  },
  'simple-framework-contrastive-learning-visual': {
    en: [
      'Compare two nonzero projected vectors by their cosine. Dividing by both lengths removes overall magnitude.',
      'For anchor i, normalize across every view except itself. The positive partner j remains in the denominator as well as the numerator.',
      'Each of the 2N views takes a turn as anchor. The two directions of a pair can have different losses because their competitors differ.',
    ],
    zh: [
      '用余弦比较两个非零投影向量。除以两者的长度，就消除了整体大小的影响。',
      '对锚点 i，把它自己以外的所有视图都计入归一化。正例搭档 j 既在分子，也在分母。',
      '2N 个视图轮流作锚点。同一对视图交换方向，参与比较的对象改变，损失也可能不同。',
    ],
  },
  'emerging-properties-self-supervised-vision': {
    en: [
      'Center the teacher logits, then apply the teacher temperature before softmax. The center and temperature play different roles.',
      'The student uses its own temperature. It tries to predict a teacher distribution produced from a different view.',
      'Use the teacher probabilities as weights for the student’s negative log probabilities. Treat the teacher as fixed during this gradient calculation.',
      'After the student update, blend a small part of its weights into the teacher. Larger m retains more of the previous teacher.',
    ],
    zh: [
      '先给教师分数减去中心，再按教师温度缩放，最后用 softmax 归一化。中心和温度的作用不同。',
      '学生使用自己的温度。它要预测教师从另一个视图产生的分布。',
      '用教师概率给学生的负对数概率加权。算这一步梯度时，教师端保持固定。',
      '学生更新后，把一部分学生权重混入教师。m 越大，保留的原教师权重越多。',
    ],
  },
  'masked-autoencoders-are-scalable-vision': {
    en: [
      'Divide both image dimensions by the patch side and multiply. Subtract the number of masked positions to count visible tokens.',
      'Only visible patches reach the encoder. The decoder receives their representation plus placeholders for the missing patches.',
      'Sum squared reconstruction errors only at masked positions. Divide by the masked patch count and the number of values d per patch.',
    ],
    zh: [
      '图像两边分别除以块边长再相乘。减去被遮位置数，就得到可见词元数。',
      '编码器只接收可见图块。解码器再接收这些图块的表示和缺失图块的占位词元。',
      '只在被遮位置累加重建误差平方。除以被遮图块数，再除以每块的数值个数 d。',
    ],
  },
  'learning-transferable-visual-models-natural': {
    en: [
      'Normalize image and text embeddings, take their dot products, then multiply by the learned positive scale. The displayed softmax runs across captions for one image. Training also uses the reverse direction.',
    ],
    zh: [
      '图像和文本嵌入归一化后做点积，再乘以学到的正尺度。式中对一张图的所有候选文本做 softmax，训练还会交换方向。',
    ],
  },
  'nerf-representing-scenes-neural-radiance': {
    en: [
      'Follow a ray from its origin in direction d. A denser or longer interval blocks a larger fraction of light through its opacity α.',
      'Multiply the fractions transmitted by all earlier intervals. Before the first one this empty product equals one.',
      'Each color is weighted by the light that reaches its interval and the fraction captured there. Sum along the ray.',
    ],
    zh: [
      '从射线原点沿方向 d 前进。区间越密或越长，不透明度 α 就越大，挡住的光也越多。',
      '把前面各段的透射比例相乘。第一段前面没有遮挡，空乘积为 1。',
      '给每种颜色乘两项权重，一项是到达该区间的比例，另一项是该区间截获的比例。沿射线累加。',
    ],
  },
  '3d-gaussian-splatting-real-time': {
    en: [
      'Scale a unit shape along its axes, then rotate it. Multiplying the transform by its transpose yields a positive semidefinite covariance.',
      'W takes the shape into camera coordinates. The local projection Jacobian J maps that covariance to an approximate screen footprint.',
      'Blend contributions from front to back. Every earlier splat leaves only a fraction of the pixel available for later ones.',
    ],
    zh: [
      '先沿各轴缩放单位形状，再旋转。变换矩阵乘自身转置，得到半正定协方差。',
      'W 把形状变换到相机坐标。投影的局部雅可比矩阵 J 再把协方差映射为近似的屏幕足迹。',
      '按从前到后的顺序混合。每个前方高斯斑点只给后方贡献留下部分像素份额。',
    ],
  },
  'segment-anything': {
    en: [
      'Encode the image and the prompt separately. Candidate i supplies a mask and a prediction of how well it will overlap the target.',
      'For ambiguous prompts the smallest candidate loss supplies the mask training signal. A candidate can specialize in one plausible interpretation.',
      'At inference choose the largest predicted quality. The actual overlap on the right requires a reference mask and can rank candidates differently.',
    ],
    zh: [
      '图像和提示分别编码。候选 i 同时给出一个掩码和它与目标重叠程度的预测。',
      '提示有歧义时，取候选中最小的掩码损失来训练。这样，一个候选可以专注于某一种合理解释。',
      '推理时选预测质量最高的掩码。右侧的真实交并比需要参照掩码，给出的排序可能不同。',
    ],
  },
} satisfies EquationNotes;

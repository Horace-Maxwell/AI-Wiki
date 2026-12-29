import type { EvidenceCheck } from './types';
export default {
  'distinctive-image-features-scale-invariant': {
    claim: {
      en: 'The distance ratio measures how clearly the closest candidate beats its runner-up.',
      zh: '距离比衡量最近候选比次近候选突出多少。',
    },
    overreach: {
      en: 'A small ratio proves the correct object is in the candidate set.',
      zh: '距离比小就能证明候选集中有正确对象。',
    },
    why: {
      en: 'Remove the true match and repeat the ranking. One wrong candidate can still be much nearer than all other wrong ones. Check geometric consistency across several matches.',
      zh: '移走真匹配再排序。某个错误候选仍可能远比其他错误候选近。可以把多组匹配放在一起，检查几何关系是否一致。',
    },
  },
  imagenet: {
    claim: {
      en: 'The audit estimates label precision in the branches that were sampled.',
      zh: '抽查估计的是被抽中分支上的标签精度。',
    },
    overreach: {
      en: 'An accepted image label verifies the location of every object in the picture.',
      zh: '图像标签通过审核，就等于核实了图中每个物体的位置。',
    },
    why: {
      en: 'A reviewer can confirm that a dog appears without tracing its outline or mentioning a nearby bicycle. Presence, location and completeness require different annotations.',
      zh: '审核员能确认有狗，却没有画出轮廓，也可能没提旁边的自行车。有没有、在哪里、标全了没有，需要不同标注。',
    },
  },
  'very-deep-convolutional-networks-large': {
    claim: {
      en: 'Stacked small filters can cover the same region with fewer weights under matched channel widths.',
      zh: '通道宽度相同时，叠加小卷积核能用较少权重覆盖同样的区域。',
    },
    overreach: {
      en: 'A smaller weight count guarantees a shorter inference time.',
      zh: '权重数更少就保证推理时间更短。',
    },
    why: {
      en: 'Count the intermediate feature maps written and read between layers. A sequence of small filters can save parameters and still spend time on extra memory traffic.',
      zh: '数数层与层之间要读写多少中间特征图。小卷积核串起来能省参数，额外的数据搬运仍要花时间。',
    },
  },
  'going-deeper-convolutions': {
    claim: {
      en: 'A narrow projection can reduce the input width of an expensive convolution.',
      zh: '窄投影能减少高成本卷积接收的通道数。',
    },
    overreach: {
      en: 'The crop comparison isolates the benefit of the narrow projection.',
      zh: '裁剪方式的对照单独测出了窄投影的收益。',
    },
    why: {
      en: 'Identify what varies between rows. More crops change how many views reach the classifier. Isolating the projection requires changing its width while holding the crop policy fixed.',
      zh: '先找两行之间改变了什么。增加裁剪会改变分类器看到的视图数。要单看投影，得固定裁剪方式再改变投影宽度。',
    },
  },
  'rich-feature-hierarchies-accurate-object': {
    claim: {
      en: 'A detector can fail because the proposal stage misses an object.',
      zh: '候选区域阶段漏掉物体，就可能使检测器失败。',
    },
    overreach: {
      en: 'Better classification of the same proposals can recover any missed object.',
      zh: '只要分类更准，沿用同一批候选框就能找回所有漏检物体。',
    },
    why: {
      en: 'Inspect the boxes before classification. If none covers the object well enough, the classifier lacks a useful input. Measure proposal recall separately from label accuracy.',
      zh: '分类前先检查框。如果没有一个框能较好覆盖物体，分类器就缺少有效输入。候选框召回率和标签准确率要分开测。',
    },
  },
  'fully-convolutional-networks-semantic-segmentation': {
    claim: {
      en: 'Finer features can help place a semantic boundary.',
      zh: '更细的特征可以帮助定位语义边界。',
    },
    overreach: {
      en: 'A correct class at every pixel gives a separate identity to every object.',
      zh: '每个像素的类别都对，就能区分每一个物体。',
    },
    why: {
      en: 'Draw two touching cars using one color. Every pixel can carry the correct class while the line between the two cars disappears. Instance labels add that missing distinction.',
      zh: '把两辆挨着的车涂成同一种颜色。像素类别可以全对，两车之间的分界却会消失。实例标签补上了这层区分。',
    },
  },
  'u-net': {
    claim: {
      en: 'The boundary weighting rule increases the cost of errors between nearby objects.',
      zh: '边界加权规则会提高相邻物体之间出错的代价。',
    },
    overreach: {
      en: 'The reported system comparison isolates the improvement due to that weighting rule.',
      zh: '论文中的系统对照单独测出了边界加权带来的提升。',
    },
    why: {
      en: 'The formula specifies how a mistake is charged. To measure its contribution to the final score, train otherwise matched systems with and without the weights.',
      zh: '公式说明一次错误要付出多少代价。若想知道这项设计对最终分数的贡献，要让其他条件相同，分别带权和不带权训练。',
    },
  },
  'faster-r-cnn': {
    claim: {
      en: 'Sharing features can spare the proposal stage a second feature extraction pass.',
      zh: '共享特征能让候选框阶段省去一次重复的特征提取。',
    },
    overreach: {
      en: 'The total speed difference measures only the benefit of feature sharing.',
      zh: '总速度差只衡量了共享特征的收益。',
    },
    why: {
      en: 'The timed systems also differ in how many candidates they process and where that work runs. Match proposal count and device before assigning the whole gap to sharing.',
      zh: '被计时的系统还处理了不同数量的候选框，执行这些工作的设备也有差别。先统一候选数和设备，再判断速度差有多少来自共享。',
    },
  },
  'you-only-look-once': {
    claim: {
      en: 'Several boxes in one original YOLO cell share its class distribution.',
      zh: '初版 YOLO 同一个网格中的多个框共用类别分布。',
    },
    overreach: {
      en: 'Each extra box in that cell receives a new independent class distribution.',
      zh: '同一网格每增加一个框，就会新增一套独立类别分布。',
    },
    why: {
      en: 'Count what an extra box adds. Geometry and confidence grow per box. The class scores are stored once per cell, so nearby objects can compete for that prediction.',
      zh: '数一数每个新增框带来什么。几何量和置信度随框增加，类别分数却每格只存一套。相邻物体会争用这次预测。',
    },
  },
  'explaining-harnessing-adversarial-examples': {
    claim: {
      en: 'A combined error rate depends on how often each test condition occurs.',
      zh: '综合错误率取决于不同测试条件各自出现的频率。',
    },
    overreach: {
      en: 'A lower average error proves the model improved under every tested condition.',
      zh: '平均错误率降低，证明每种测试条件下都进步了。',
    },
    why: {
      en: 'Keep the two error rates fixed and change the mixture. The average moves with no change to the model. Compare the separate rates at the same mixture before attributing an improvement.',
      zh: '固定两种错误率，只改变混合比例。模型完全没动，平均值也会变。要判断是否改进，先看各项错误率，再用相同的比例比较。',
    },
  },
  'grad-cam': {
    claim: {
      en: 'A bright region marks positive evidence under the selected class and aggregation.',
      zh: '亮区标出在所选类别和聚合方式下的正向证据。',
    },
    overreach: {
      en: 'The bright region traces the precise outline of the object.',
      zh: '亮区画出了物体的精确轮廓。',
    },
    why: {
      en: 'The map starts on a coarse feature grid. Upsampling interpolates between those measurements. A smooth border in the enlarged map can therefore have little pixel-level support.',
      zh: '热图从粗特征网格出发。放大时在测得的值之间插值。大图上的平滑边缘可能缺乏像素级证据。',
    },
  },
  pointnet: {
    claim: {
      en: 'A symmetric maximum gives the same result after reordering the points.',
      zh: '对称的最大值聚合在点的顺序打乱后结果相同。',
    },
    overreach: {
      en: 'The same maximum makes the result invariant to rotating the point cloud.',
      zh: '同一最大值聚合还保证旋转点云时结果不变。',
    },
    why: {
      en: 'Reordering keeps every point’s coordinates intact. Rotation changes those coordinates before the feature function sees them. The ordering proof covers only the first operation.',
      zh: '重排保留了每个点的坐标。旋转则在特征函数看到输入前改变了坐标。顺序不变性的证明只覆盖前一种操作。',
    },
  },
  'end-end-object-detection-transformers': {
    claim: {
      en: 'One-to-one matching discourages duplicate predictions during training.',
      zh: '一对一匹配能在训练时抑制重复预测。',
    },
    overreach: {
      en: 'The matching step guarantees that test predictions contain no duplicates.',
      zh: '匹配步骤保证测试时不会出现重复预测。',
    },
    why: {
      en: 'Training can assign one prediction to each labeled object. At inference there is no labeled set to match against. Check whether different queries still choose the same object.',
      zh: '训练时可以给每个标注物体分配一个预测。推理时没有标注集可供匹配。还得检查不同查询会不会选中同一个物体。',
    },
  },
  'image-worth-16x16-words': {
    claim: {
      en: 'Halving the patch side quadruples the number of patches at fixed image size with exact tiling.',
      zh: '图像大小不变且能整齐分块时，块边长减半会让块数变成四倍。',
    },
    overreach: {
      en: 'That change makes the total training time exactly sixteen times longer.',
      zh: '这个改动会让总训练时间恰好变成十六倍。',
    },
    why: {
      en: 'Two axes double the number of patches along each side. Pair counts then grow quadratically, but the class token, projections and other layers have their own costs. Time the full step.',
      zh: '横纵两边的块数都翻倍。两两配对的数量再按平方增长，但分类词元、投影和其他层各有开销。总耗时要测完整一步。',
    },
  },
  'simple-framework-contrastive-learning-visual': {
    claim: {
      en: 'Training treats two chosen views of the same image as a positive pair.',
      zh: '训练把同一张图选出的两个视图当成正样本对。',
    },
    overreach: {
      en: 'Every pair of different source images belongs to different semantic classes.',
      zh: '来自不同原图的一对样本必然属于不同语义类别。',
    },
    why: {
      en: 'Two photos of different dogs can face each other as negatives in one batch. The pairing rule knows which photo a view came from. It has no class labels to resolve that collision.',
      zh: '两张不同的狗照片在同一批里可能互为负样本。配对规则知道视图来自哪张照片，却没有类别标签来排除这种冲突。',
    },
  },
  'emerging-properties-self-supervised-vision': {
    claim: {
      en: 'A neighbor vote can evaluate features learned without class labels.',
      zh: '近邻投票可以评测在没有类别标签时学到的特征。',
    },
    overreach: {
      en: 'The neighbor-vote score is obtained without using labels at any stage.',
      zh: '近邻投票的分数在所有阶段都不需要标签。',
    },
    why: {
      en: 'Follow a query to its closest examples. Turning those neighbors into a class prediction needs the labels of the reference images. That information enters during evaluation.',
      zh: '跟着查询找到相近样本。要把邻居变成类别预测，还需要参考图片的标签。这份信息在评测阶段才加入。',
    },
  },
  'masked-autoencoders-are-scalable-vision': {
    claim: {
      en: 'Hiding three quarters of the patches leaves one sixteenth of the encoder’s patch-to-patch pairs.',
      zh: '遮住四分之三的块，编码器里剩下的块对数是原来的十六分之一。',
    },
    overreach: {
      en: 'The entire training process becomes sixteen times faster.',
      zh: '整个训练过程会快十六倍。',
    },
    why: {
      en: 'Only the visible patch pairs enter that count. The decoder still reconstructs missing patches, and projections and data loading still take time. Compare measured step times.',
      zh: '这个计数只包括可见块之间的配对。解码器仍要重建缺失的块，投影和数据读取照样花时间。速度得看每步实测耗时。',
    },
  },
  'learning-transferable-visual-models-natural': {
    claim: {
      en: 'Adding a plausible caption can redistribute probability among existing choices.',
      zh: '加入一条合理描述可能重新分配原有选项的概率。',
    },
    overreach: {
      en: 'The probability for each caption is independent of the other choices.',
      zh: '每条描述的概率与其他候选描述无关。',
    },
    why: {
      en: 'Keep the image and its original caption fixed. Another high score enters the softmax denominator, so the old probability falls even though its similarity stays the same.',
      zh: '固定图像和原描述。另一个高分进入 softmax 的分母，原概率随之下降，尽管原来的相似度没变。',
    },
  },
  'nerf-representing-scenes-neural-radiance': {
    claim: {
      en: 'Two image-quality measures can rank the same renderers differently.',
      zh: '两种画质指标可能给同一批渲染方法排出不同顺序。',
    },
    overreach: {
      en: 'The method with the best PSNR also wins the perceptual comparison in this study.',
      zh: '这项研究里 PSNR 最高的方法也赢得了感知质量对照。',
    },
    why: {
      en: 'Look at the real forward-facing scenes and compare the LPIPS column, where smaller is better. Its ordering differs from PSNR because the measures penalize different discrepancies.',
      zh: '看真实前向场景的 LPIPS 那一列，数值越小越好。它与 PSNR 的排序不同，因为两种指标惩罚的是不同偏差。',
    },
  },
  '3d-gaussian-splatting-real-time': {
    claim: {
      en: 'Two layers can give the same total opacity in either order.',
      zh: '两层交换先后顺序，总不透明度可以保持相同。',
    },
    overreach: {
      en: 'Unchanged total opacity means swapping the layers preserves pixel color.',
      zh: '总不透明度不变，交换两层也就不会改变像素颜色。',
    },
    why: {
      en: 'Put a red layer in front of a blue one. The front color arrives first and attenuates what comes through from behind. The product of the two transmittances stays the same after a swap.',
      zh: '把红层放在蓝层前面。前景先贡献颜色，还会削弱从后面透来的光。交换两层后，两个透射率的乘积却不变。',
    },
  },
  'segment-anything': {
    claim: {
      en: 'One prompt can admit several defensible masks.',
      zh: '同一个提示可能对应多个合理的掩码。',
    },
    overreach: {
      en: 'Any mask that differs from the single reference is an invalid interpretation.',
      zh: '只要与唯一参考掩码不一致，就属于错误理解。',
    },
    why: {
      en: 'A click on a shirt could refer to the garment or the person wearing it. A single overlap score records agreement with one choice. It cannot enumerate all reasonable readings.',
      zh: '点在衬衫上，可能指衣服，也可能指穿衣服的人。一个重叠分数记录的是与其中一种选择的一致程度，列不全所有合理理解。',
    },
  },
} satisfies Record<string, EvidenceCheck>;

import { lesson } from '../../lib/paper-picture';

export default {
  'distinctive-image-features-scale-invariant': lesson(
    'ratio',
    [
      'The nearest distance stays at four. Squaring both distances makes the ratio @a.',
      'Take the square root before comparing with a threshold stated in ordinary distances.',
      'The lower mark is at 0.8. Increasing only the runner-up distance makes the nearest match more distinctive.',
    ],
    [
      '最近距离固定为四。两项都平方后，比值为 @a。',
      '先开平方，再与普通距离之比的阈值比较。',
      '下方刻度在 0.8。只增大次近距离，就能让最近匹配更突出。',
    ],
  ),
  imagenet: lesson(
    'pooled',
    [
      'Blue represents the larger pool. Its correct count grows with size even while its rate stays at 90%.',
      'The smaller group contributes five correct labels. Add those to @a before dividing.',
      'The pooled value moves toward 90%. The gold reference weights classes equally and stays at 70%.',
    ],
    [
      '蓝色是较大的一组。即使准确比例保持 90%，数量增加也会让答对数上升。',
      '小组贡献五个正确标签。先加到 @a 上，再做除法。',
      '合并值逐渐靠近 90%。金色参照给每类相同权重，保持 70%。',
    ],
  ),
  'very-deep-convolutional-networks-large': lesson(
    'kernel',
    [
      'Each position in a kernel has @a input-output channel pairs. Both designs use the same width.',
      'Three small kernels need 27 spatial weights per channel pair. Their stride-one receptive field grows from 3 to 5 to 7.',
      'Subtract from the 49 weights per pair on the left. This compares parameter counts, without asserting identical functions.',
    ],
    [
      '每个卷积核位置都有 @a 对输入输出通道。两种设计的宽度相同。',
      '三个小核每对通道需 27 个空间权重。步长为一时，感受野从 3 扩到 5 再到 7。',
      '用左边每对通道的 49 个权重减去右边。这里只比参数量，不能推出两者函数相同。',
    ],
  ),
  'going-deeper-convolutions': lesson(
    'reduction',
    [
      'The gold segment pays for turning 192 channels into @x with a pointwise projection.',
      'Blue pays for the wider filter on those projected channels. Add both costs before judging the design.',
      'The dashed mark is the direct branch. Pushing the colored total past it makes the projection cost extra.',
    ],
    [
      '金色段是用逐点投影把 192 个通道变为 @x 个的代价。',
      '蓝色段是宽卷积核处理投影通道的代价。两项相加再判断是否划算。',
      '虚线是直接分支。彩色总量超过它时，投影反而更贵。',
    ],
  ),
  'rich-feature-hierarchies-accurate-object': lesson(
    'overlap',
    [
      'Shift one box by @x. The dark strip is the width both boxes still cover. It cannot become negative.',
      'Multiply that width by the unchanged height of ten to get shared area @b.',
      'Count the shared region once in the union. At shift three IoU exceeds one half. At shift four it falls below.',
    ],
    [
      '把一个框移动 @x。深色带是两框仍共同覆盖的宽度，最小为零。',
      '重合宽度乘不变的高度十，得到交集面积 @b。',
      '并集只算一次重合区。偏移三时交并比超过一半，偏移四时已经低于一半。',
    ],
  ),
  'fully-convolutional-networks-semantic-segmentation': lesson(
    'pixels',
    [
      'The top row is the whole boat. Blue pixels were found. Gold pixels were missed.',
      'Each missed pixel also joins the predicted water region. Its union grows even though all 90 true water pixels were found.',
      'Average the two class scores. The tiny boat counts as much as all the water in this metric.',
    ],
    [
      '最上面一行就是整条船。蓝色像素被找到，金色像素漏掉了。',
      '漏掉的像素也进入预测水域。即使 90 个真实水面像素全找到，水域并集仍会扩大。',
      '把两类的分数平均。用这个指标，小船与整片水面同等重要。',
    ],
  ),
  'u-net': lesson(
    'boundaries',
    [
      'The dot is one unit from the blue edge. Moving the gold edge changes the sum of both distances.',
      'A narrow gap raises the Gaussian bonus. This bar runs from zero to ten.',
      'Gold adds the base weight of one. The strip now spans eleven units. Even a pixel with almost no bonus still counts in training.',
    ],
    [
      '圆点到蓝边始终为一个单位。移动金边会改变两段距离之和。',
      '间隙越窄，高斯函数给出的额外权重越大。这里的条形刻度从 0 到 10。',
      '金色部分是基础权重 1。这里的满刻度是 11，即使额外权重接近零，这个像素仍会参与训练。',
    ],
  ),
  'faster-r-cnn': lesson(
    'anchorbox',
    [
      'The offset is measured in reference widths. Gold shows the shift after converting to pixels.',
      'Add that shift to 60 to place the new center. The dashed line marks the original center.',
      'The new box is twice as wide. Subtract 40 from the new center to find its left edge.',
    ],
    [
      '偏移以参照框宽度为单位。金色段是换算成像素的位移。',
      '用 60 加位移确定新中心。虚线是原中心。',
      '新框宽度翻倍。用新中心减去 40 就得到左边缘。',
    ],
  ),
  'you-only-look-once': lesson(
    'gridbox',
    [
      'Blue singles out one of the 49 cells. Each candidate in it contributes five numbers.',
      'Add the 20 shared class scores once per cell. Adding boxes does not multiply these scores.',
      'Multiply by 49. At two boxes per cell the complete table contains 1,470 entries.',
    ],
    [
      '蓝色突出 49 格中的一格。格内每个候选提供五个数。',
      '每格只加一次共享的 20 个类别分数。增加候选框不会让这部分成倍增长。',
      '乘以 49。每格两个框时，完整表共有 1,470 项。',
    ],
  ),
  'explaining-harnessing-adversarial-examples': lesson(
    'groups',
    [
      'Blue has a fixed error rate of 1%. The top strip shows how much of the population it represents.',
      'Gold has a 20% error rate. Even a small population share can account for many mistakes.',
      'The lower strip adds contributions per hundred people. Changing composition moves this number even with fixed group performance.',
    ],
    [
      '蓝组错误率固定为 1%。上条表示它占总人口的比例。',
      '金组错误率为 20%。即使人口份额很小，也可能贡献很多错误。',
      '下条把每百人的两组贡献相加。即使组内表现不变，换构成也会改变这个数。',
    ],
  ),
  'grad-cam': lesson(
    'heat',
    [
      'Each unit of the second activation subtracts one half. Follow the shift away from the positive starting value 3.',
      'The gray point tracks the signed sum. It crosses zero when the moving activation passes six.',
      'The rectifier keeps only positive evidence. Blue disappears from the cell once the sum reaches zero.',
    ],
    [
      '第二个激活每增加一，就扣掉一半。观察从正起点 3 向左的移动。',
      '灰点跟随带符号的和。移动的激活超过六时，它越过零。',
      '整流只保留正证据。合计到零时，格子里的蓝色就消失了。',
    ],
  ),
  pointnet: lesson(
    'points',
    [
      'Read the maximum down the first column. Point C must exceed two to become the unique winner.',
      'The second column always gives four from B. The two maxima can come from different points.',
      'Add the maxima. Changes below the winning value can leave the readout completely unchanged.',
    ],
    [
      '沿第一列找最大值。C 点要超过二才能单独胜出。',
      '第二列的最大值始终来自 B 的四。两列最大值可以来自不同点。',
      '把两个最大值相加。低于胜出值的改变可能完全不影响读出。',
    ],
  ),
  'end-end-object-detection-transformers': lesson(
    'assignment',
    [
      'The two horizontal edges cost one plus the slider value. Each item must be used once.',
      'The crossed edges cost two each. This alternative stays fixed while the horizontal cost moves.',
      'Blue marks minimum-cost pairings. At input three both pairings have total cost four.',
    ],
    [
      '两条水平边的代价为一加滑块值。每项必须各用一次。',
      '交叉的两条边各花二。水平边总成本变化时，这个备选保持不变。',
      '蓝色标示最小成本配对。输入为三时，两种配对成本都是四。',
    ],
  ),
  'simple-framework-contrastive-learning-visual': lesson(
    'contrast',
    [
      'Blue is the partner. Scaling by a low temperature makes its exponential weight sensitive to small similarity changes.',
      'The two negatives each have weight one. Divide the partner weight by the sum of all three.',
      'The lower bar is negative log probability. The more of the upper strip the partner claims, the smaller the loss.',
    ],
    [
      '蓝色代表搭档。温度低时，相似度的微小变化也会明显改变指数权重。',
      '两个负例各有单位权重。用搭档权重除以三项总和。',
      '下条是负对数概率。搭档在上条中占得越多，损失越小。',
    ],
  ),
  'emerging-properties-self-supervised-vision': lesson(
    'ema',
    [
      'Gold is the old teacher’s share. Multiplying by its current value of two gives @a.',
      'Blue is the new student’s share. The student contributes its value six times that share.',
      'The dot gives the updated teacher. At momentum one it stays at two and ignores the new student.',
    ],
    [
      '金色是旧教师的份额。乘以旧值二得到 @a。',
      '蓝色是新学生的份额。学生的贡献是它的值六乘以这份权重。',
      '圆点是更新后的教师。动量为一时留在二，完全忽略新学生。',
    ],
  ),
  'masked-autoencoders-are-scalable-vision': lesson(
    'patches',
    [
      'Only colored patches reach the encoder. The drawing uses a fixed display order to make the count easy to compare.',
      'Every visible patch can score every visible patch, including itself. The right square has @a rows and @a columns of scores.',
      'Keep one quarter of the patches and the score matrix takes one sixteenth of the area. Other encoder work scales differently.',
    ],
    [
      '只有着色块进入编码器。示意图固定展示顺序，方便比较数量。',
      '每个可见块与包括自己在内的所有可见块打分。右侧方阵有 @a 行、@a 列分数。',
      '保留四分之一图块，分数矩阵面积只剩十六分之一。编码器的其他计算另有比例。',
    ],
  ),
  'nerf-representing-scenes-neural-radiance': lesson(
    'volume',
    [
      'The top bar is how much light gets through the foreground. Increasing optical depth reduces transmission exponentially.',
      'Gold in the lower strip is foreground brightness weighted by the blocked fraction.',
      'The wall’s brightness is multiplied by the remaining transmission. Add both colors to get one pixel channel.',
    ],
    [
      '上条表示穿过前景的光量。光学厚度增加会让透射率指数下降。',
      '下条金色是前景亮度乘以被挡住的份额。',
      '墙的亮度乘剩余透射率。把两种贡献相加得到一个像素通道。',
    ],
  ),
  '3d-gaussian-splatting-real-time': lesson(
    'splat',
    [
      'The first layer covers the blue fraction. Only the unfilled fraction remains available behind it.',
      'The rear layer takes half of that remaining fraction. It cannot cover the first layer a second time.',
      'Add gold and blue for total opacity. Even a half-opaque rear layer contributes nothing behind an opaque front.',
    ],
    [
      '第一层覆盖蓝色份额。后面只能使用余下的空白份额。',
      '后层只取剩余份额的一半。它不能再覆盖一次前层已占的份额。',
      '金色和蓝色相加是总不透明度。前层完全不透明时，半透明的后层也没有贡献。',
    ],
  ),
  'segment-anything': lesson(
    'masks',
    [
      'The upper number in each box is the predicted overlap. Compare it with the fixed second prediction of 0.6.',
      'The selected box depends on predicted scores. The lower numbers are the actual overlaps used to judge that choice.',
      'The better actual mask scores 0.9. Selecting the first loses 0.5 even though its predicted score can be higher.',
    ],
    [
      '框里上方数字是预测重合度。第一项与固定为 0.6 的第二项比较。',
      '按预测分数选框。下方数值是评判选择所用的真实重合度。',
      '真实较好的掩码得 0.9。即使第一项预测分数更高，选它仍损失 0.5。',
    ],
  ),
};

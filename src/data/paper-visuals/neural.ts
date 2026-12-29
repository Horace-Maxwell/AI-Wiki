import { lesson } from '../../lib/paper-picture';

export default {
  'neural-networks-physical-systems-emergent': lesson(
    'hop',
    [
      'Compare the moving threshold with the fixed input of 1.5. Subtract the threshold to get the net drive.',
      'Only positive drive switches the bit on. At equality the bit keeps its original zero.',
      'The energy falls when the bit turns on. If it stays off there is no change.',
    ],
    [
      '把移动阈值与固定输入 1.5 比较。输入减去阈值就是净驱动。',
      '只有正驱动会让状态位开启。相等时它保留原来的零。',
      '状态位开启会降低能量。若保持关闭，能量就不变。',
    ],
  ),
  'approximation-superpositions-sigmoidal-function': lesson(
    'sigmoid',
    [
      'Measure the distance from 0.5. Multiplication by 16 turns half a unit on the first scale into eight on the second.',
      'The blue curve approaches one on the right. At the boundary it still passes through one half.',
      'The gold vertical gap is the miss. A steep transition can make that gap tiny away from the boundary.',
    ],
    [
      '从 0.5 开始量距离。乘以 16 后，第一条刻度上的半个单位变成第二条刻度上的 8。',
      '蓝线向右逐渐靠近一。在分界点，它仍然经过二分之一。',
      '竖向金色间隙是误差。陡峭的过渡能让远离边界的误差很小。',
    ],
  ),
  'long-short-term-memory': lesson(
    'chain',
    [
      'The dashed line is the original gradient of one. Ten multiplications leave @a on this single path.',
      'Five ten-step blocks give @b. Even a small departure from one compounds as the chain lengthens.',
      'Square the 50-step factor. Compare 0.99, 1 and 1.01 to see decay, preservation and growth. The vertical range adapts.',
    ],
    [
      '虚线代表初始梯度一。沿这条路径连乘十次后剩 @a。',
      '五段十步得到 @b。稍微偏离一，差异也会随链条增长而累积。',
      '把五十步的因子平方。比较 0.99、1 和 1.01，观察衰减、保持与增长。纵轴会自适应。',
    ],
  ),
  'gradient-based-learning-applied-document': lesson(
    'filters',
    [
      'The gold filter must fit entirely inside the input. Each slide creates a new output location.',
      'The stack contains six maps. Each has @a positions across and the same number down.',
      'Each activation uses 25 filter weights and a bias. There are @c uses but still only 156 trainable numbers.',
    ],
    [
      '金色卷积核要完全落在输入内。每滑动一次就得到一个新的输出位置。',
      '右侧叠着六张图。每张横向有 @a 个位置，纵向同样多。',
      '每个激活使用 25 个核权重和一个偏置。共有 @c 次使用，可训练数仍只有 156 个。',
    ],
  ),
  'reducing-dimensionality-data-neural-networks': lesson(
    'bend',
    [
      'The code sets the horizontal coordinate. Its square gives the height of the blue curve.',
      'Gold stays on the horizontal line. The vertical separation is @b because the straight decoder predicts zero height.',
      'Squaring the miss penalizes the ends much more than the center. Changing the sign of the code leaves this error unchanged.',
    ],
    [
      '编码给出横坐标。把它平方得到蓝色曲线的高度。',
      '金点留在水平线上。直线解码器预测高度为零，所以竖向相差 @b。',
      '误差平方对两端的惩罚远大于中间。把编码变号，损失保持不变。',
    ],
  ),
  'understanding-difficulty-training-deep-feedforward': lesson(
    'fans',
    [
      'Left is the fixed input width. Right is the output width. Add the two widths for the fan sum.',
      'Widening the output spreads the initialization scale over a larger fan sum. Each weight gets less variance.',
      'The multiplier uses 100 input terms. With equal widths the near-linear calculation preserves variance.',
    ],
    [
      '左边是固定输入宽度，右边是输出宽度。两者相加就是扇入扇出之和。',
      '加宽输出会让初始化尺度分摊到更大的总连接数，每个权重分到的方差变小。',
      '前向倍数计入 100 个输入项。两端一样宽时，这个近线性计算保持方差。',
    ],
  ),
  'imagenet-classification-deep-convolutional-neural': lesson(
    'ranking',
    [
      'Gold is the correct label. Count its competitors on the left and add one to get its rank.',
      'The dashed cutoff follows rank five. Zero spare slots means the label still fits.',
      'One move across the cutoff changes the error from zero to one. Other moves on the same side leave it fixed.',
    ],
    [
      '金色是正确标签。数左侧排在它前面的对手，再加一得到名次。',
      '虚线在第五名之后。空位数为零表示刚好还能入选。',
      '跨过分界一次，错误指示量就从零变一。同侧移动不改变它。',
    ],
  ),
  'difficulty-training-recurrent-neural-networks': lesson(
    'clip',
    [
      'The gray arrow follows the 3–4–5 triangle. Its length grows five times as fast as the input multiplier.',
      'Within the ring keep scale one, including at zero. Beyond it multiply by two divided by the raw length.',
      'The blue point stops at the ring of radius two. Its direction stays fixed for every nonzero input.',
    ],
    [
      '灰箭头沿 3、4、5 直角三角形方向。长度是输入倍数的五倍。',
      '环内保留原尺度，零点也一样。超出圆环才乘上二除以原长度。',
      '蓝点停在半径为二的圆环上。输入非零时方向始终不变。',
    ],
  ),
  dropout: lesson(
    'drop',
    [
      'The unit either sends eight or sends zero. The dot shows the mean across draws, which need not be a possible draw.',
      'Squaring before averaging makes the two outcomes 64 and zero. Their probabilities stay the same.',
      'Subtract the squared mean. Variation peaks halfway and vanishes when either outcome is certain.',
    ],
    [
      '单元只会输出八或零。圆点是多次抽取的均值，本身未必能被抽到。',
      '先平方再平均，两种结果变成 64 和零，概率保持不变。',
      '减去均值的平方。两种结果机会相同时波动最大，任何一种确定时方差都为零。',
    ],
  ),
  'batch-normalization': lesson(
    'batch',
    [
      'Each cell is a different example. Move the gold example and watch the dashed batch mean cross the fixed blue value 2.',
      'Variance averages squared horizontal distances to the dashed line. A faraway example changes the denominator too.',
      'Subtract the batch mean from 2, then divide by the stabilized spread. The same example can change sign.',
    ],
    [
      '每格是不同样本。移动金色样本，观察批均值虚线如何经过固定的蓝色数值 2。',
      '方差是到虚线的水平距离平方的平均。远处样本也会改变分母。',
      '用 2 减批均值，再除以加过稳定项的尺度。同一个样本也会变号。',
    ],
  ),
  'delving-deep-rectifiers': lesson(
    'slope',
    [
      'Blue shows the activation. The negative half retains the square of its slope in the second moment. Gold is the identity.',
      'A smaller retained fraction needs more initial weight variance to offset the loss across 128 inputs.',
      'Take the square root to obtain the sampling standard deviation. Try the flat and linear endpoints.',
    ],
    [
      '蓝线是激活函数。负半轴的二阶矩保留斜率的平方倍。金线是恒等映射。',
      '保留比例越小，就需要越大的初始权重方差，来抵消 128 个输入汇总后的损失。',
      '开平方得到抽样所用的标准差。试试一端完全平坦、另一端完全线性的情况。',
    ],
  ),
  'layer-normalization': lesson(
    'layer',
    [
      'The cells are three coordinates of one example. The moving gold feature shifts the mean of that row.',
      'Use the squared deviations inside this row. The three dots share one scale even when one feature is far away.',
      'The blue coordinate stays at one. Its normalized value changes with the other coordinates, even in a batch of one.',
    ],
    [
      '各格是同一样本的三个坐标。移动金色特征会改变整行均值。',
      '计算这一行内部的偏差平方。即使有一个特征很远，三个点仍共用一个尺度。',
      '蓝色坐标固定为一。即使一批只有一个样本，它的归一化结果也会受其他坐标影响。',
    ],
  ),
  'distilling-knowledge-neural-network': lesson(
    'student',
    [
      'Divide the gap by the temperature. Relative to the middle logit, the other two now sit the same distance to either side.',
      'After dividing through by the second weight, its relative weight is one. Add all three to form the denominator.',
      'Blue is the second probability. High temperature makes the three classes look more alike to the student.',
    ],
    [
      '把分差除以温度。以中间的分数为零点，另外两个分数恰好分列两边，距离相等。',
      '全部除以第二项权重后，它的相对权重为一。三项相加得到分母。',
      '蓝条是第二名的概率。温度高时，学生看到的三类概率更加接近。',
    ],
  ),
  'lottery-ticket-hypothesis': lesson(
    'prune',
    [
      'Each column shows what survives another round. Every step keeps 80% of the previous column.',
      'The missing fraction is one minus the current height relative to the starting column.',
      'Sparsity reports the removed share as a percent. The seventh round is the first to leave less than one quarter.',
    ],
    [
      '每根柱子代表又过一轮后的剩余量。每一步都保留前一柱的 80%。',
      '当前高度除以起始高度，再用一减去这个比例，就是移除份额。',
      '稀疏度以百分数表示移除份额。第七轮首次只剩不到四分之一。',
    ],
  ),
  'reconciling-modern-machine-learning-practice': lesson(
    'weak',
    [
      'The horizontal component stays one. A weak second direction requires a large vertical coefficient to reproduce a unit target.',
      'Square the two coefficient lengths and add them. The horizontal and vertical drawing scales differ.',
      'Take the square root to get the fit norm. The training fit can stay exact as the coefficients grow.',
    ],
    [
      '水平分量固定为一。第二个方向越弱，越需要大的竖向系数来还原单位目标。',
      '把两个系数长度平方后相加。图中横纵轴比例不同。',
      '开平方得到拟合解的范数。系数不断增大，训练数据仍能被精确拟合。',
    ],
  ),
  'model-agnostic-meta-learning-fast': lesson(
    'meta',
    [
      'Blue shows one step from zero toward the support optimum 4. A rate above one can overshoot it.',
      'Compare the blue point with the query optimum 5. Their signed difference is the query gradient.',
      'The starting value influences the adapted point through 1 − α. At α = 1 that influence disappears even with nonzero query error.',
    ],
    [
      '蓝段表示从零向支持集最优点 4 迈出一步。步长高于一可能越过它。',
      '把蓝点与查询集最优点 5 比较，两者的带符号差就是查询梯度。',
      '初值通过 1 − α 影响更新后的位置。α = 1 时，即使查询误差非零，这种影响也会消失。',
    ],
  ),
  'overcoming-catastrophic-forgetting-neural-networks': lesson(
    'anchor',
    [
      'The new task pulls toward 8 with weight one. The old task pulls toward 2 with the chosen importance.',
      'Add the two curvatures. Dividing by this sum turns their weighted targets into an average.',
      'The blue solution slides toward 2 as importance rises. Equal importance places it at 5.',
    ],
    [
      '新任务以单位权重拉向 8。旧任务按选定的重要性拉向 2。',
      '把两项曲率加起来。加权目标之和除以总曲率就变成平均值。',
      '重要性提高，蓝色解就向 2 滑动。两边同等重要时落在 5。',
    ],
  ),
  'neural-ordinary-differential-equations': lesson(
    'euler',
    [
      'The blue path uses equal time steps of @a. The dashed gold path follows the exact exponential.',
      'Each step keeps one minus the step size of the previous state. After @x steps the blue endpoint is @b.',
      'Compare endpoints at time one. Smaller steps shrink the gap while requiring more evaluations.',
    ],
    [
      '蓝色路径每步时间相同，为 @a。金色虚线沿精确指数解前进。',
      '每步保留上次状态的比例是一减步长。@x 步后蓝色终点为 @b。',
      '比较时刻一的两个终点。减小步长会缩小差距，也会多做几次求值。',
    ],
  ),
};

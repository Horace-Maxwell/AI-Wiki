import type { Bilingual } from '../lib/types';

function read(en: string, zh: string): Bilingual {
  return { en, zh };
}
/** Each quick experiment has one observation, one derivation and a boundary.
 * Numerical claims here describe the supplied example, never a model family. */
export const reading: Record<string, [Bilingual, Bilingual, Bilingual]> = {
  'train-gpt': [
    read(
      'Read “a small cat” as the start of the sentence. The six training lines include “a small cat sleeps”. Each space-separated word has its own ID. A tenth ID marks both ends of a line.',
      '把 “a small cat” 当成句首。六个训练句中有一句是 “a small cat sleeps”。按空格分出的每个单词有自己的编号，另一个编号同时标记句首和句尾，合计十个编号。',
    ),
    read(
      'The bars group the ten next-token probabilities into two named words and eight other choices. For each target in training we measure −ln p, where p is the probability of the observed next token. The curve averages those losses over 30 predictions. One update uses the whole batch and Adam at 0.03.',
      '十个候选词元中，单列两个单词，其余八个合并。训练时，真实下一词元的预测概率为 p，这一位置的损失为 −ln p。曲线对 30 个预测位置取平均。每一步都用整批数据，Adam 的学习率是 0.03。',
    ),
    read(
      'A better guess on a sentence the model has seen is weak evidence of generalization. In the full trainer, compare loss on the two sentences held out of training.',
      '在见过的句子上猜得更准，说明不了多少泛化能力。打开完整训练器，比较另外两个没有参加训练的句子的损失。',
    ),
  ],
  'kv-cache': [
    read(
      'A query asks which earlier positions matter. Keys help match it, and values carry the information to mix. Each colored connection joins a query head to the pair of key and value heads it reads.',
      '查询决定关注哪些已有位置，键用来匹配，值提供要混合的信息。每条彩线把一个查询头连到它读取的那组键值头。',
    ),
    read(
      'Multiply 2 tensors × 2,048 positions × KV heads × 8 layers × 64 numbers per head × 2 bytes. Divide by 1,048,576 for MiB. The program numbers groups from zero, while the picture labels them from one.',
      '依次相乘，2 个张量 × 2,048 个位置 × 键值头数 × 8 层 × 每头 64 个数 × 每数 2 字节。除以 1,048,576 得到 MiB。程序从 0 给分组编号，图里从 1 开始。',
    ),
    read(
      'This counts one sequence. Model weights, padding and working memory cost extra. Sharing heads changes the architecture. Reducing this byte count alone cannot establish quality or speed.',
      '这里算的是一条序列。权重、填充和工作内存另占空间。共享头会改变模型结构，光看字节数还无法判断质量或速度。',
    ),
  ],
  'code-review': [
    read(
      'A dot product multiplies matching entries and adds the products. The two input vectors need the same length.',
      '点积先把对应位置相乘，再把积加起来。两个输入向量要一样长。',
    ),
    read(
      'Python’s zip stops at the shorter input by default. Both the valid pair and one with an extra 9 can produce 2 × 4 + 3 × 5 = 23. The extra item has no partner.',
      'Python 的 zip 默认在短列表结束时停止。合法输入和多了一个 9 的输入都可能得到 2 × 4 + 3 × 5 = 23。多出来的那一项找不到搭档。',
    ),
    read(
      'Test a shorter input on each side. Then test two empty lists. In this example that last pair is valid, because a sum over zero terms gives 0.',
      '分别让两个列表短一项，再试两个空列表。在这个约定下最后一种输入合法，零项求和得到 0。',
    ),
  ],
  transformer: [
    read(
      'The last position can read both tokens. Move only its query Q = [1, y]. Keep keys [1, 1] and [1, 2] fixed. The two dot products are 1 + y and 1 + 2y.',
      '最后一个位置能看到两个词元。只改变它的查询 Q = [1, y]，保持键 [1, 1] 和 [1, 2] 不变。两个点积分别为 1 + y 和 1 + 2y。',
    ),
    read(
      'Divide both by √2 for two coordinates. Softmax exponentiates and divides by the total. At y = 0 the scores tie. Half of [2, 0] plus half of [1, 3] is [1.5, 1.5].',
      '因为有两个坐标，先把两个分数都除以 √2。softmax 取指数再除以总和。y = 0 时分数相同，各取 [2, 0] 和 [1, 3] 的一半，相加得到 [1.5, 1.5]。',
    ),
    read(
      'These weights mix values inside one head. The final next-token distribution comes later, after the remaining layers and an output projection.',
      '这些权重只在一个头里混合值向量。接下来还要走过其余层和输出投影，才能得到下一词元的概率分布。',
    ),
  ],
  backpropagation: [
    read(
      'Two multiplications give h = xw and ŷ = 1.5h. With x = 2 and w = 0.5 they produce 1 and 1.5. The loss L is the squared distance to 2.',
      '连续做两次乘法，h = xw，ŷ = 1.5h。代入 x = 2 和 w = 0.5，依次得到 1 和 1.5。损失 L 是预测与目标 2 之差的平方。',
    ),
    read(
      'On the backward pass the first node switches from x to w. Differentiate the loss through ŷ and h. The factors are 2(ŷ − 2), 1.5 and x. Their product is −3.',
      '反向时最左边的节点从 x 换成 w。沿着 ŷ、h 对损失求导，各段的因子分别是 2(ŷ − 2)、1.5 和 x，乘起来得到 −3。',
    ),
    read(
      'Hold the second weight fixed. The new first weight is 0.5 − 0.05 × (−3) = 0.65. Run forward again to measure the new loss. Larger learning rates can overshoot.',
      '固定第二个权重。第一个权重更新为 0.5 − 0.05 × (−3) = 0.65。再做一次前向计算，检查新损失。学习率过大时可能越过最低点。',
    ),
  ],
  convolution: [
    read(
      'A 1 means bright, a 0 dark. The gold frame encloses nine pixels. Slide right one column at a time, then start at the left of the next row.',
      '1 表示亮，0 表示暗。金色框圈住九个像素。每次向右移一列，一行走完再从下一行最左边开始。',
    ),
    read(
      'Multiply each pixel by the number in the matching filter cell. With columns of −1, 0 and +1, only the difference between the right and left matters. No padding and stride 1 leave 5 − 3 + 1 = 3 positions along each axis.',
      '每个像素乘滤波器同一位置的数。三列分别是 −1、0、+1，因此只剩右列与左列总和之差。无填充、步长为 1，每个方向有 5 − 3 + 1 = 3 个位置。',
    ),
    read(
      'This example uses the filter as drawn, the cross-correlation convention common in convolution layers. A reversed edge would give a negative response.',
      '这里直接使用图示的滤波器，采用卷积层常见的互相关约定。明暗方向反过来，响应就会变负。',
    ),
  ],
  memory: [
    read(
      'Begin at 1. Each step multiplies the previous value by k and adds zero. The retained fraction at step t is k raised to the power t.',
      '从 1 开始，每步把旧值乘以 k，新输入为 0。第 t 步保留的比例就是 k 的 t 次方。',
    ),
    read(
      'Ten halvings leave 1/1,024. Keeping 90% each time leaves 0.9¹⁰ ≈ 0.349. The lines show fractions and the bars show percentages of the same starting value.',
      '连续减半十次只剩 1/1,024，每次留九成则剩 0.9¹⁰ ≈ 0.349。折线给出小数，条形图给出相对于初值的百分比。',
    ),
    read(
      'In this linear recurrence, the derivative with respect to the initial state is also kᵗ. In a real recurrent network, inputs, learned gates and nonlinearities can change the factor at each step.',
      '这条线性递推对初始状态的导数也是 kᵗ。真实循环网络中，输入、学到的门以及非线性函数都可能改变每一步的因子。',
    ),
  ],
  classic: [
    read(
      'The diamond marks the query at the origin. Numbers rank neighbors by distance, starting with the closest. Only solid dots vote.',
      '菱形标记原点上的查询。按距离从近到远给邻居编号，只有实心点投票。',
    ),
    read(
      'Compare squared distances x² + y². Their order is the same as for Euclidean distance. The two closest blue points can outvote the single closest gold point.',
      '比较距离平方 x² + y²，顺序和直接比较欧氏距离相同。两个较近的蓝点可以在投票时超过最近的那一个金点。',
    ),
    read(
      'These data have no distance ties. Odd k breaks binary vote ties, but choosing a good k requires testing on points the classifier has not already seen.',
      '这里没有距离并列。奇数 k 能避免两类平票，选多大的 k 还要用分类器没见过的点检验。',
    ),
  ],
  search: [
    read(
      'The highlighted X is your proposed move. The other board shows a possible ending when both players play optimally. The numbers on empty cells are positions, counted from 1.',
      '亮起的 X 是你打算走的那一步。另一块棋盘给出双方最优应对时的一种终局。空格中的数字是从 1 开始的位置编号。',
    ),
    read(
      'Score a win for X as +1, a draw as 0 and a win for O as −1. Starting at the leaves, X picks the highest child score and O the lowest.',
      'X 胜记 +1，和棋记 0，O 胜记 −1。从叶子往回走，轮到 X 时取子局面的最大值，轮到 O 时取最小值。',
    ),
    read(
      'Several moves can have the same score. The illustrated continuation prefers quicker wins and slower losses. The visit count includes repeated boards in the complete scoring search.',
      '多种走法可能同分。图示续局偏向尽早取胜、尽晚落败。完整的评分搜索会计入重复出现的棋盘。',
    ),
  ],
  rewards: [
    read(
      'The first row pays 4 now. The second pays 10 at time 2. Everything else pays zero, with no uncertainty or intermediate costs.',
      '第一行立刻给 4 分，第二行到时刻 2 才给 10 分。其他时刻都是 0，忽略不确定性和中间成本。',
    ),
    read(
      'Multiply a reward at time t by γᵗ. Waiting wins when 10γ² > 4, or γ > √0.4 ≈ 0.632. Try 0.6 and 0.7 on either side of that point.',
      '时刻 t 的奖励要乘以 γᵗ。当 10γ² > 4，也就是 γ > √0.4 ≈ 0.632 时，等待更好。试试临界点两边的 0.6 和 0.7。',
    ),
    read(
      'The discount says how much the return values later rewards. A stochastic environment would also require an average over possible outcomes.',
      '折扣因子决定计算回报时怎样看待未来奖励。在随机环境中，还要按各种结果出现的概率取平均。',
    ),
  ],
  generate: [
    read(
      'A clean ring contains 96 equally spaced dots. The gold dot starts at (1.6, 0). Keep an eye on that one as you increase the noise.',
      '干净的圆环上有 96 个均匀分布的点。金色点从 (1.6, 0) 出发。调高噪声时盯住它看。',
    ),
    read(
      'At step t, set a = 1 − t/12. Multiply the clean point by √a and a two-dimensional standard normal draw by √(1 − a). Add them coordinate by coordinate. The two coefficients have squares summing to 1.',
      '第 t 步令 a = 1 − t/12。原始点乘以 √a，二维标准正态随机数乘以 √(1 − a)，对应坐标相加。两个系数的平方和为 1。',
    ),
    read(
      'Rewinding reveals the original data because the demo knows each clean point. Learning to undo noise without that information is the task in the full explainer.',
      '回放时能找回原图，因为这里保留了每个干净点。没有这份记录时怎样学习去噪，可以在完整图解里试。',
    ),
  ],
  retrieval: [
    read(
      'The three coordinates correspond to hours, prices and ingredients. Their page vectors are [5, 0, 0], [0, 5, 1] and [0, 1, 5]. We chose these numbers for the example.',
      '三个坐标依次代表时间、价格和配料。三页的向量为 [5, 0, 0]、[0, 5, 1]、[0, 1, 5]。这些数是为演示手工选的。',
    ),
    read(
      'Score a page by multiplying matching coordinates with the query and adding them. For the price question, [0, 3, 1] gives the price page 0 + 15 + 1 = 16. These are scores, so they need not add up to 1.',
      '用查询向量与页面向量的对应坐标相乘再相加。问价格时，[0, 3, 1] 给价格页的分数是 0 + 15 + 1 = 16。这里算的是分数，总和无需等于 1。',
    ),
    read(
      'Inspect the actual sentence on the winning page. This exercise uses known support labels. Real applications must check whether the retrieved passage entails the answer.',
      '检查最高分页的原句。本练习预先标出了哪些资料能支持答案。实际应用还得核对段落能否推出答案。',
    ),
  ],
  chance: [
    read(
      'Imagine 1,000 emails. The slider changes how many are spam before you see the filter result. This starting proportion is the base rate.',
      '想象有 1,000 封邮件。滑块控制看到过滤结果之前，有多少封属于垃圾邮件。这个起始比例叫基础比例。',
    ),
    read(
      'Suppose the filter catches 90% of spam and flags 5% of normal mail. Among 20 spam and 980 normal messages, it flags 18 spam and 49 normal. Only 18/67 of its flags are correct.',
      '假设过滤器能抓住 90% 的垃圾邮件，同时误报 5% 的正常邮件。在 20 封垃圾邮件和 980 封正常邮件中，它会标出 18 封垃圾邮件和 49 封正常邮件。标记中只有 18/67 是对的。',
    ),
    read(
      'Hold both detection rates fixed. As you change the starting proportion, the chance of spam given a flag changes. That conditional probability is the target here.',
      '保持命中率和误报率不动。改变基础比例，被标记的邮件属于垃圾邮件的概率也会变。我们求的正是这个条件概率。',
    ),
  ],
  optimizers: [
    read(
      'Start both runs at x = 2. The objective is L(x) = x². Each update subtracts the learning rate η times the slope 2x.',
      '两次都从 x = 2 出发，目标函数是 L(x) = x²。每一步都从 x 中减去学习率 η 乘以斜率 2x。',
    ),
    read(
      'Factor out x. The new coordinate is (1 − 2η)x. At 0.12 the factor is 0.76. At 1.02 it is −1.04, which reverses the sign and increases the distance from zero.',
      '提出公因子 x，新坐标是 (1 − 2η)x。学习率为 0.12 时因子是 0.76，为 1.02 时因子是 −1.04，符号反转，离 0 也更远了。',
    ),
    read(
      'The plotted loss stays nonnegative even as x changes sign. The stable interval in this example depends on the curvature of x². Other losses have different limits.',
      '即使 x 改变符号，图上的损失仍然非负。这里的稳定区间取决于 x² 的曲率，其他损失函数的范围会不同。',
    ),
  ],
};

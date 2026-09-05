import type { Bilingual } from '../lib/types';
export interface KnowledgeCheck {
  question: Bilingual;
  options: Bilingual[];
  answer: number;
  explanation: Bilingual;
}
const make = (
  zh: string,
  en: string,
  options: [string, string][],
  answer: number,
  ez: string,
  ee: string,
): KnowledgeCheck => ({
  question: { zh, en },
  options: options.map(([zh, en]) => ({ zh, en })),
  answer,
  explanation: { zh: ez, en: ee },
});
export const checks: Record<string, KnowledgeCheck> = {
  'scalars-vectors': make(
    '两份长度相同的特征列表，一份先写价格、一份先写重量，能直接逐项相加吗？',
    'Two feature lists have equal length, but one starts with price and the other with weight. Can they be added directly?',
    [
      ['能，长度相同就足够', 'Yes, equal length is sufficient'],
      ['先对齐坐标含义与单位', 'Align coordinate meanings and units first'],
      ['任何向量都不能相加', 'Vectors can never be added'],
    ],
    1,
    '维数相同只是数学形状的条件。特征的顺序和单位还决定运算是否有意义。',
    'Matching dimension is only a shape condition. Feature order and units determine whether the operation is meaningful.',
  ),
  'matrix-multiplication': make(
    'A 的形状为 7×3，B 为 3×2，AB 的形状是什么？',
    'A has shape 7×3 and B has shape 3×2. What is the shape of AB?',
    [
      ['7×2', '7×2'],
      ['3×3', '3×3'],
      ['7×3', '7×3'],
    ],
    0,
    '乘法汇总中间的三个坐标，保留 A 的七行与 B 的两列。',
    'Multiplication sums over the three shared coordinates, retaining seven rows and two columns.',
  ),
  'inner-products': make(
    '把候选向量乘以正数 5，查询向量不变，余弦相似度怎样变化？',
    'Multiply a candidate vector by positive 5 while keeping the query fixed. What happens to cosine similarity?',
    [
      ['乘以 5', 'It increases fivefold'],
      ['变成原来的五分之一', 'It becomes one fifth as large'],
      ['非零向量之间保持不变', 'It is unchanged for nonzero vectors'],
    ],
    2,
    '分子和候选长度同时乘以 5，比例抵消；点积分数本身则会改变。',
    'Both the numerator and candidate length scale by 5, so their ratio is unchanged. The raw dot product changes.',
  ),
  norms: make(
    '残差 a=(5,0)、b=(3,3)，哪一句正确？',
    'For residuals a=(5,0) and b=(3,3), which statement is correct?',
    [
      ['L1 偏好 a，L2 偏好 b', 'L1 prefers a; L2 prefers b'],
      ['所有范数都偏好 a', 'Every norm prefers a'],
      ['L1 与 L2 都是 5 对 6', 'L1 and L2 both compare 5 with 6'],
    ],
    0,
    'L1 分别是 5 与 6；L2 分别是 5 与 √18。不同汇总表达不同误差偏好。',
    'The L1 values are 5 and 6; the L2 values are 5 and √18. Different aggregates express different error preferences.',
  ),
  'linear-transformations': make(
    '只观察到 T(0)=0，能否证明 T 是线性变换？',
    'Does observing T(0)=0 prove that T is linear?',
    [
      ['能，这是完整定义', 'Yes, this is the complete definition'],
      ['不能，平方函数就是反例', 'No, squaring is a counterexample'],
      ['不能，因为线性变换必须把零变成一', 'No, linear maps must send zero to one'],
    ],
    1,
    '平方函数把零送到零，却不满足 T(1+1)=T(1)+T(1)。还必须检查可加性与齐次性。',
    'Squaring maps zero to zero but fails T(1+1)=T(1)+T(1). Additivity and homogeneity are also required.',
  ),
  'orthogonal-projection': make(
    '把直线的方向向量 u 换成 -3u，正交投影点会怎样？',
    'Replace a line direction u with -3u. What happens to its orthogonal projection point?',
    [
      ['变成 -3 倍', 'It is multiplied by -3'],
      ['保持不变', 'It stays unchanged'],
      ['必定变成零', 'It necessarily becomes zero'],
    ],
    1,
    '非零缩放没有改变所张成的直线，最接近原数据的点也没有改变。',
    'Nonzero scaling leaves the spanned line unchanged, so its closest point to the data stays the same.',
  ),
  'probability-axioms': make(
    '什么时候可以直接用 P(A)+P(B) 计算并集概率？',
    'When can P(A)+P(B) directly give the union probability?',
    [
      ['只要 A 与 B 名字不同', 'Whenever A and B have different names'],
      ['只要 A 与 B 独立', 'Whenever A and B are independent'],
      ['当交集概率为零', 'When the intersection has probability zero'],
    ],
    2,
    '容斥公式需要扣除交集。互不相交足以保证交集概率为零，但独立不等于互不相交。',
    'Inclusion–exclusion subtracts the intersection. Disjointness ensures zero intersection probability, but independence does not imply disjointness.',
  ),
  'conditional-probability': make(
    '四格表中有 26 台报警设备，其中 18 台故障。已知报警，故障概率的分母是什么？',
    'There are 26 alarming machines, including 18 faulty ones. Given an alarm, what is the denominator for fault probability?',
    [
      ['全部 100 台设备', 'All 100 machines'],
      ['26 台报警设备', 'The 26 alarming machines'],
      ['20 台故障设备', 'The 20 faulty machines'],
    ],
    1,
    '条件是已经报警，因此应在报警组中归一化，得到 18/26。',
    'The condition is that an alarm occurred, so normalization uses the alarm group, giving 18/26.',
  ),
  'ai-origins': make(
    '1955 年提案和 1956 年项目应怎样记录？',
    'How should the 1955 proposal and 1956 project be recorded?',
    [
      ['统一写成 1956 年发明 AI', 'Combine them as the invention of AI in 1956'],
      ['分别记录提出计划和开展项目', 'Distinguish the proposal from the project'],
      ['只保留较早的日期', 'Keep only the earlier date'],
    ],
    1,
    '提案日期与项目开展年份代表不同事件，不能互相替代。',
    'The proposal and project dates describe different events.',
  ),
  'bayes-theorem': make(
    '故障率 1%、真阳性率 90%、误报率 5%：报警后故障概率约为？',
    'With 1% prevalence, 90% sensitivity, and 5% false positives, what is the posterior after an alarm?',
    [
      ['90%', '90%'],
      ['95%', '95%'],
      ['15.4%', '15.4%'],
    ],
    2,
    '0.009 ÷ (0.009 + 0.0495) ≈ 0.154。误报也贡献了报警。',
    '0.009 ÷ (0.009 + 0.0495) ≈ 0.154. False alarms also contribute to the evidence.',
  ),
  'a-star': make(
    '把可采纳启发式乘以 3，最优性一般怎样变化？',
    'What generally happens to optimality when an admissible heuristic is multiplied by 3?',
    [
      ['仍然无条件最优', 'It remains unconditionally optimal'],
      ['一般不再保证最优', 'Optimality is generally no longer guaranteed'],
      ['一定找不到路径', 'It necessarily finds no path'],
    ],
    1,
    '放大后的估计可能高于真实剩余代价，从而破坏可采纳性。',
    'The scaled estimate can exceed the true remaining cost and break admissibility.',
  ),
  'decision-trees': make(
    '两个子节点的不纯度怎样合并？',
    'How should child impurities be combined?',
    [
      ['按各自样本数加权', 'Weight by their sample counts'],
      ['总是各占一半', 'Always weight each by one half'],
      ['只看最纯的节点', 'Use only the purest node'],
    ],
    0,
    '分裂目标衡量全部样本，不应让很小的节点获得过高权重。',
    'The split objective accounts for all samples rather than overemphasizing a tiny child.',
  ),
  backpropagation: make(
    '反向传播本身负责哪一步？',
    'Which operation is backpropagation responsible for?',
    [
      ['选择最好的数据集', 'Selecting the best dataset'],
      ['计算梯度', 'Computing gradients'],
      ['保证损失下降', 'Guaranteeing a loss decrease'],
    ],
    1,
    '优化器决定怎样使用梯度更新参数。',
    'The optimizer determines how gradients update parameters.',
  ),
  convolution: make(
    '5×5 输入，3×3 核，步幅 1、无填充，输出大小是？',
    'For a 5×5 input, 3×3 kernel, stride 1, and no padding, what is the output size?',
    [
      ['5×5', '5×5'],
      ['2×2', '2×2'],
      ['3×3', '3×3'],
    ],
    2,
    '每个方向都能放置 5−3+1=3 个有效窗口。',
    'There are 5−3+1=3 valid window positions along each dimension.',
  ),
  transformer: make(
    'Softmax 注意力通常沿哪个方向归一化？',
    'Along which direction is attention normally normalized?',
    [
      ['每个查询对应的一行', 'Each row corresponding to a query'],
      ['每一列', 'Each column'],
      ['整个矩阵总和为 1', 'The entire matrix sums to one'],
    ],
    0,
    '每个查询对可访问的键分配权重，自己的权重和为 1。',
    'Each query distributes weights across allowed keys; its row sums to one.',
  ),
  'diffusion-models': make(
    '本页代码使用真实噪声还原样本，证明了什么？',
    'What does the code prove when it reconstructs a sample using the true noise?',
    [
      ['已训练出生成模型', 'A generative model has been trained'],
      ['前向公式的代数关系正确', 'The algebra of the forward formula is consistent'],
      ['任意噪声都能恢复原图', 'Any noise can recover the original image'],
    ],
    1,
    '真实生成时并不知道原样本对应的噪声，需要学习逆过程。',
    'Generation does not provide the original sample’s noise; a reverse process must be learned.',
  ),
  'q-learning': make(
    '真正终止的转移目标应怎样计算？',
    'What is the target for a truly terminal transition?',
    [
      ['奖励加上最大未来价值', 'Reward plus the maximum future value'],
      ['始终为零', 'Always zero'],
      ['只有即时奖励', 'Immediate reward only'],
    ],
    2,
    '终止后没有未来回报，因此不再自举。',
    'There is no future return after termination, so the target does not bootstrap.',
  ),
  'model-evaluation': make(
    '多数类占 95%，始终预测多数类的模型说明什么？',
    'What does a model always predicting a 95% majority class demonstrate?',
    [
      ['已解决分类问题', 'The classification problem is solved'],
      ['95% 准确率可能只是平凡基线', '95% accuracy may be a trivial baseline'],
      ['召回率一定为 95%', 'Recall must be 95%'],
    ],
    1,
    '它会完全漏掉少数正类。应比较基线并选择符合使用目标的指标。',
    'It can miss every minority positive. Compare baselines and choose metrics for the use case.',
  ),
};

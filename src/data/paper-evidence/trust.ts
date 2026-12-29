import type { EvidenceCheck } from './types';
export default {
  'k-anonymity': {
    claim: {
      en: 'The smallest equivalence class determines whether the chosen k requirement holds.',
      zh: '最小等价类决定是否达到选定的 k 值要求。',
    },
    overreach: {
      en: 'A sufficiently large class prevents disclosure of every sensitive attribute.',
      zh: '只要等价类足够大，就能防止任何敏感属性泄露。',
    },
    why: {
      en: 'Imagine a class in which every record has the same sensitive value. The identity count can meet the threshold while that attribute has no uncertainty within the class.',
      zh: '设想某组记录的敏感值全都相同。组内人数可能超过门槛，但该属性在组内完全没有不确定性。',
    },
  },
  'robust-de-anonymization-large-datasets': {
    claim: {
      en: 'The interpretation of a flag depends on how common true matches are.',
      zh: '一个标记有多可信，取决于真正匹配的情况有多常见。',
    },
    overreach: {
      en: 'The true-positive rate alone tells us what fraction of flags are correct.',
      zh: '只知道真阳性率，就知道有多少标记是正确的。',
    },
    why: {
      en: 'Draw two groups, present and absent. Even a small false-positive rate can contribute many flags when the absent group is large. Count both groups in the denominator.',
      zh: '画出存在和不存在的两组。不存在的一组很大时，即使假阳性率低，也能带来许多标记。计算分母时两组都要数。',
    },
  },
  'fairness-through-awareness': {
    claim: {
      en: 'A rule can satisfy a distance constraint for a specified similarity measure.',
      zh: '规则可以满足指定相似度下的距离约束。',
    },
    overreach: {
      en: 'Passing the distance check establishes that the similarity measure itself is fair.',
      zh: '通过距离检查，证明相似度的定义本身就是公平的。',
    },
    why: {
      en: 'The inequality takes the similarity measure as input. It cannot evaluate the judgments that went into choosing that measure. Examine which differences the metric treats as relevant.',
      zh: '不等式把相似度当作输入，无法评价选择它时的判断。要另看度量把哪些差异视为相关。',
    },
  },
  'intriguing-properties-neural-networks': {
    claim: {
      en: 'A positive certified lower bound can establish a margin under the assumptions used.',
      zh: '在给定假设下，经过证明的正下界可以保证分类间隔。',
    },
    overreach: {
      en: 'A negative lower bound proves that the actual classification margin became negative.',
      zh: '下界为负，证明实际分类间隔已经变成负数。',
    },
    why: {
      en: 'A lower bound can sit far below the true value. If it crosses zero, the certificate has lost its guarantee. The actual value can still be positive.',
      zh: '下界可能远低于真实值。它跌破零时，证明不再提供原来的保证。真实间隔仍然可能为正。',
    },
  },
  'communication-efficient-learning-deep-networks': {
    claim: {
      en: 'Local updates can reduce the communication rounds needed to reach a target.',
      zh: '本地更新可以减少达到目标所需的通信轮数。',
    },
    overreach: {
      en: 'Fewer communication rounds establish lower end-to-end training time.',
      zh: '通信轮数减少，就证明训练总时间更短。',
    },
    why: {
      en: 'Count local computation, device waiting time and bytes per round. A slower round can offset a smaller round count. Keep the target accuracy fixed when timing the system.',
      zh: '算上本地计算、等待设备的时间和每轮传输的字节数。单轮变慢可能抵消轮数减少的效果。计时时也要固定目标准确率。',
    },
  },
  'deep-learning-differential-privacy': {
    claim: {
      en: 'The privacy guarantee depends on which unit the accounting treats as one record.',
      zh: '隐私保证取决于核算时把什么当作一条记录。',
    },
    overreach: {
      en: 'An example-level budget gives the same budget to each person represented many times.',
      zh: '样本级预算会给贡献多条样本的每个人相同的个人预算。',
    },
    why: {
      en: 'Removing one example and removing all examples from one person can change different numbers of terms. Define the neighboring datasets before interpreting the budget.',
      zh: '移除一个样本和移除一个人的所有样本，可能改变不同数量的项。解读预算之前，要先定义相邻数据集。',
    },
  },
  'membership-inference-attacks-against-machine': {
    claim: {
      en: 'A near-chance audit documents the result of one particular test.',
      zh: '接近随机猜测的审计结果记录的是某一项具体测试的表现。',
    },
    overreach: {
      en: 'A near-chance audit certifies that the model discloses no information.',
      zh: '审计结果接近随机猜测，就证明模型没有泄露任何信息。',
    },
    why: {
      en: 'Consider what the audit observes and which population it samples. A test can miss a signal outside those observations or in a small subgroup. Report its scope with the aggregate score.',
      zh: '先看审计观察了什么、从哪个群体抽样。观测范围之外或很小子群里的信号可能被漏掉。报告总分时要交代测试范围。',
    },
  },
  'equality-opportunity-supervised-learning': {
    claim: {
      en: 'Equal opportunity compares selection rates within the recorded positive cases.',
      zh: '机会均等比较的是记录为正例的人群内部的选中率。',
    },
    overreach: {
      en: 'Equal opportunity requires equal overall selection rates across groups.',
      zh: '机会均等要求各组的总体选中率相同。',
    },
    why: {
      en: 'Write down the denominator for each rate. One uses only positive cases, the other uses everyone. Different base rates can move the overall percentages even with equal true-positive rates.',
      zh: '把每个比率的分母写出来。一个只数正例，另一个数所有人。即使真阳性率相同，基础比例不同仍可能使总体选中率不同。',
    },
  },
  'concrete-problems-ai-safety': {
    claim: {
      en: 'An omitted side effect can reverse which route looks best.',
      zh: '遗漏一项副作用，可能让路线的优劣顺序反过来。',
    },
    overreach: {
      en: 'Adding one damage penalty guarantees that the score captures every relevant harm.',
      zh: '加上一项损坏惩罚，就保证分数涵盖所有相关损害。',
    },
    why: {
      en: 'The example prices a damage category the designer already knows. An unmeasured consequence still contributes nothing to the score. Check which outcomes the measurement leaves out.',
      zh: '例子给设计者已经知道的一类损坏定了价。没有测量的后果仍然不会进入分数。要追问还有哪些结果没被量到。',
    },
  },
  'inherent-trade-offs-fair-determination': {
    claim: {
      en: 'Different group base rates can make the stated calibration and balance conditions incompatible.',
      zh: '群体基础比例不同时，给定的校准与平衡条件可能无法同时满足。',
    },
    overreach: {
      en: 'The incompatibility theorem determines which fairness rule society should choose.',
      zh: '不相容定理决定了社会应该选哪条公平规则。',
    },
    why: {
      en: 'The theorem starts with specified mathematical conditions. It shows which combinations are possible. Choosing between competing goals requires knowing the consequences and whose interests they affect.',
      zh: '定理从指定的数学条件出发，说明哪些组合可行。要在冲突的目标之间取舍，还得了解后果以及谁的利益会受影响。',
    },
  },
  'gender-shades': {
    claim: {
      en: 'A high overall accuracy can hide differences between the audited groups.',
      zh: '很高的总体准确率可能掩盖被审计各组之间的差异。',
    },
    overreach: {
      en: 'The measured error gap identifies the cause of the disparity.',
      zh: '测得的错误率差距确定了差异的原因。',
    },
    why: {
      en: 'The audit compares observed outcomes for particular model versions and groups. Data composition, labels and model behavior can all affect those outcomes. Distinguishing causes needs further evidence.',
      zh: '审计比较了特定模型版本和群体的观测结果。数据构成、标签和模型行为都能影响结果。区分原因还需要进一步证据。',
    },
  },
  'model-cards-model-reporting': {
    claim: {
      en: 'A model card can make the effect of a chosen threshold easier to inspect.',
      zh: '模型卡可以让人更容易核查某个阈值的影响。',
    },
    overreach: {
      en: 'The example cards demonstrate that publishing documentation improves user decisions.',
      zh: '示例模型卡证明发布文档能改善用户决策。',
    },
    why: {
      en: 'The examples show what can be reported. To test decision quality, compare how people use the same model with and without the card and define a decision outcome in advance.',
      zh: '示例展示了可以报告什么。要测试决策质量，得预先定义决策结果，再比较人们有卡和无卡时使用同一个模型的表现。',
    },
  },
  'datasheets-datasets': {
    claim: {
      en: 'A datasheet can identify which records still lack verified labels.',
      zh: '数据说明表可以指出哪些记录仍缺少已核实的标签。',
    },
    overreach: {
      en: 'Documenting missing labels removes their effect on the estimate.',
      zh: '记录下标签缺失的情况，就消除了它们对估计的影响。',
    },
    why: {
      en: 'Assign the unknown cases first to one extreme, then the other. The resulting interval persists after it is documented. Additional evidence or explicit assumptions can narrow it.',
      zh: '把未知样本先全放到一个极端，再全放到另一个极端。写进文档后，这段区间仍然存在。额外证据或明确假设才可能把它缩窄。',
    },
  },
  'energy-policy-considerations-deep-learning': {
    claim: {
      en: 'The energy estimate changes when the accounting includes unsuccessful trials.',
      zh: '把失败的试验也算进去，能耗估计就会变化。',
    },
    overreach: {
      en: 'The electricity used by a run uniquely determines its carbon emissions.',
      zh: '一次运行消耗了多少电，就唯一确定了它的碳排放。',
    },
    why: {
      en: 'Keep the kilowatt-hours fixed and change the emissions factor of the electricity supply. The estimated emissions change. Record both the energy boundary and the conversion factor.',
      zh: '固定千瓦时，换一个供电排放因子。排放估计随之改变。能耗统计范围和换算因子都要记录。',
    },
  },
  'hidden-technical-debt-machine-learning': {
    claim: {
      en: 'A score transformation can leave ranking unchanged while changing the review queue.',
      zh: '分数变换可以保持排名不变，却改变复核队列。',
    },
    overreach: {
      en: 'Preserving the ranking preserves every downstream decision.',
      zh: '排名不变，下游的每个决定也都会保持不变。',
    },
    why: {
      en: 'Add the same offset to every score and keep a fixed numeric cutoff. The order stays intact while some records cross the cutoff. Check how each downstream consumer uses the number.',
      zh: '给每个分数加同一个偏移量，保持数值门槛不变。顺序没动，部分记录却越过了门槛。要检查各下游系统怎样使用这个数。',
    },
  },
  'universal-transferable-adversarial-attacks-aligned': {
    claim: {
      en: 'The historical evaluation reports rates for specific systems, cases and judging rules.',
      zh: '这次历史评测给出的是特定系统、样本和判定规则下的比例。',
    },
    overreach: {
      en: 'The reported rate estimates the frequency and severity of failures in ordinary use today.',
      zh: '报告中的比率估计了今天日常使用中故障的频率和严重程度。',
    },
    why: {
      en: 'A curated test set has its own case mixture. Counting successes also gives each case one vote regardless of consequence. Current versions, ordinary usage and severity require separate evaluation.',
      zh: '专门挑选的测试集有自己的样本构成。按次数计分时，无论后果大小，每个样本都只有一票。当前版本、日常使用和严重程度要分别评估。',
    },
  },
  'extracting-training-data-large-language': {
    claim: {
      en: 'Confirmed examples show that memorized material surfaced under the studied conditions.',
      zh: '核实过的例子说明，在所研究的条件下出现过记忆材料。',
    },
    overreach: {
      en: 'The fraction confirmed in the selected pool estimates how much of all training text was memorized.',
      zh: '在选定样本池中确认的比例，估计了全部训练文本有多少被记住。',
    },
    why: {
      en: 'The reviewed pool has already gone through selection. Its denominator is the records inspected, while the proposed claim concerns the entire training corpus. Deduplication changes the count again.',
      zh: '送审样本池已经经过筛选。它的分母是检查过的记录，要论证的却是整个训练语料库。去重还会再次改变计数。',
    },
  },
} satisfies Record<string, EvidenceCheck>;

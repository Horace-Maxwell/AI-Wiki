import type { PredictionPrompt } from '../../lib/paper-prediction';
export default {
  'k-anonymity': {
    a: 3,
    b: 4,
    prompt: {
      en: 'Raise the minimum allowed group size by one. Groups have two, four and six rows. How many rows now fall below the minimum?',
      zh: '把最小允许组大小提高一。三组各有两行、四行和六行。低于门槛的行数怎样变？',
    },
    why: {
      en: 'A group at the threshold still qualifies. The group of four passes both checks. Only the pair falls short in either case.',
      zh: '刚好达到门槛仍然合格。四行那组两次都合格，始终只有两行那组低于门槛。',
    },
  },
  'robust-de-anonymization-large-datasets': {
    a: 1,
    b: 0.1,
    prompt: {
      en: 'An audit flag keeps the same sensitivity and false-flag rate. Move to a population where the condition is rarer. How does the true share of flags change?',
      zh: '审计标记的灵敏度和误报率保持不变。换到目标情况更少见的群体，标记中真正符合条件的比例怎样变？',
    },
    why: {
      en: 'In 10,000 fictional records, expected true flags fall from 90 to 9. Expected false flags stay near 100. A smaller base rate changes what a flag means.',
      zh: '在 10,000 条虚构记录中，真阳性标记的期望数从 90 降至 9，误报的期望数仍接近 100。基础发生率变小，标记的含义也跟着变了。',
    },
  },
  'fairness-through-awareness': {
    a: 0.5,
    b: 0.7,
    prompt: {
      en: 'One person has a proposed probability of 0.6. Move the other from the lower tolerance boundary to the upper one. What happens to excess distance?',
      zh: '一人的拟议概率是 0.6。把另一人从容差下界移到上界，超出容差的距离怎样变？',
    },
    why: {
      en: 'The absolute gap is 0.1 on both sides. This rule charges only the part beyond 0.1. Both probabilities sit exactly on the permitted boundary.',
      zh: '两侧的绝对差都是 0.1。规则只计超过 0.1 的部分，两个概率都刚好落在允许范围的边界上。',
    },
  },
  'intriguing-properties-neural-networks': {
    a: 0.08,
    b: 0.12,
    prompt: {
      en: 'Ask for a guarantee over a wider neighborhood of inputs. Keep both layer bounds fixed. How does the guaranteed minimum margin change?',
      zh: '想把保证扩大到更宽的输入邻域，保持两层的变化上界不变。能保证的间隔下界怎样变？',
    },
    why: {
      en: 'The two bounds multiply to six. Each extra unit of radius therefore costs six units in the lower bound. Once it crosses zero, this calculation leaves open the possibility of a tie.',
      zh: '两层的上界相乘得到六。半径每增加一个单位，间隔下界就要扣六个单位。一旦它跨过零，这项计算就无法排除平局。',
    },
  },
  'communication-efficient-learning-deep-networks': {
    a: 20,
    b: 80,
    prompt: {
      en: 'Device A ends at weight two and B at six. Give A the larger training set while holding both final weights fixed. How does the aggregate move?',
      zh: '设备 A 的最终权重是二，B 是六。保持这两个值不变，让 A 拥有较大的训练集。聚合值往哪边走？',
    },
    why: {
      en: 'The devices share a fixed total of one hundred examples. Moving examples toward A increases the influence of the smaller endpoint and reduces the influence of the larger one.',
      zh: '两台设备总共持有一百个样本。把更多样本分给 A，较小的端点权重就有了更大的影响，较大的端点影响变小。',
    },
  },
  'deep-learning-differential-privacy': {
    a: 3,
    b: 9,
    prompt: {
      en: 'One gradient is already past the clipping limit. Triple it and reuse the same noise draw. How does this noisy average change?',
      zh: '一个梯度已超过裁剪上限。把它放大到三倍，并复用同一份噪声。含噪均值怎样变？',
    },
    why: {
      en: 'Both gradients being compared clip to two. The other contribution and the noise stay fixed. Equal sums give equal averages. One such draw cannot tell us a privacy budget.',
      zh: '两次拿来比较的梯度都被裁到二。另一项和噪声固定。和相等，平均值也相等。单次抽样无法给出隐私预算。',
    },
  },
  'membership-inference-attacks-against-machine': {
    a: 10,
    b: 30,
    prompt: {
      en: 'A balanced audit still flags the same 80 members correctly. More nonmembers now receive a false flag. How does overall accuracy move?',
      zh: '在两类数量相同的审计中，正确标记的成员仍是 80 人。更多非成员被误标，总准确率怎样变？',
    },
    why: {
      en: 'The extra 20 false flags remove 20 correct decisions from a total of 200. Accuracy loses ten percentage points while member recall stays fixed.',
      zh: '多出的 20 次误标让 200 次判断少了 20 次正确。准确率下降十个百分点，成员召回率保持不变。',
    },
  },
  'equality-opportunity-supervised-learning': {
    a: 25,
    b: 75,
    prompt: {
      en: 'Keep both conditional selection rates fixed. If more applicants are positive cases, what happens to the overall selection rate?',
      zh: '两类人的条件入选率各自不变。如果申请者中的正例更多，总入选率怎样变？',
    },
    why: {
      en: 'Each positive case has an 80% chance of selection and each negative a 20% chance. Moving 50 cases between the groups adds 30 expected selections across the same hundred people.',
      zh: '正例入选概率是 80%，负例是 20%。同样一百人，正例多 50 人，负例相应减少，预期就能多选出 30 人。',
    },
  },
  'concrete-problems-ai-safety': {
    a: 0.65,
    b: 0.67,
    prompt: {
      en: 'The shortcut saves two points but damages three objects. Raise the cost per object a little. How does the shortcut’s advantage change?',
      zh: '抄近路多得两分，却会损坏三件物品。把每件的代价稍微调高，近路的优势怎样变？',
    },
    why: {
      en: 'The break-even cost is two thirds of a point per object. These settings sit on opposite sides of it. A small change in the penalty makes the careful route win.',
      zh: '每件代价为三分之二分时，两条路打平。两次取值分居这个点两侧。惩罚稍加一点，谨慎的路线就胜出了。',
    },
  },
  'inherent-trade-offs-fair-determination': {
    a: 0.25,
    b: 0.75,
    prompt: {
      en: 'The positive fraction rises. With conditional mean scores fixed at 0.8 and 0.2, what happens to the signed gap between the group mean and its calibration target?',
      zh: '正例占比上升。两类平均分固定为 0.8 和 0.2，群体均分减去校准目标所得的有符号差怎样变？',
    },
    why: {
      en: 'The target rises one point for each point of prevalence. The weighted mean rises by only 0.6 of a point. The gap crosses zero halfway through. Matching the mean alone is only a necessary check.',
      zh: '正例占比每升一个百分点，目标也升一个百分点，加权均分却只升 0.6 个百分点。差值在中途穿过零。均值匹配只是校准的必要条件。',
    },
  },
  'gender-shades': {
    a: 20,
    b: 80,
    prompt: {
      en: 'The model stays frozen. Put more images from the harder group into the test set, keeping each group’s error rate fixed. What happens to the headline error?',
      zh: '模型完全不动。保持两组各自的错误率不变，在测试集中多放一些较难组的图片，总体错误率怎样变？',
    },
    why: {
      en: 'Replacing an easier example with a harder one shifts weight from a 1.25% error rate to a 20% error rate. The overall result can move even when both group rates stand still.',
      zh: '用较难的样本替换较易的样本，就把权重从错误率 1.25% 的组移向 20% 的组。两组各自的错误率都没动，总体结果却会变。',
    },
  },
  'model-cards-model-reporting': {
    a: 5,
    b: 8,
    prompt: {
      en: 'Tighten a smile detector’s threshold. It loses one true flag and two false flags per step here. How does the false fraction among flagged photos change?',
      zh: '收紧笑脸检测器的阈值。这里每升一档就少一个正确标记、两个错误标记。标记照片中误报的占比怎样变？',
    },
    why: {
      en: 'Initially eight of 23 flags are false. At the stricter setting only two of 14 are false. Precision improves even though the detector now misses more real smiles.',
      zh: '起初 23 个标记里有八个误报，调严后 14 个里只有两个误报。精确率提高了，但漏掉的真实笑脸也更多了。',
    },
  },
  'datasheets-datasets': {
    a: 900,
    b: 980,
    prompt: {
      en: 'Checked accuracy stays at 95%. Verify more records in the same batch of a thousand. How does the range of possible full-batch accuracy change?',
      zh: '已核验部分的准确率保持 95%。在同一批一千条记录中核验更多条，整批准确率可能取值的区间宽度怎样变？',
    },
    why: {
      en: 'Only unchecked outcomes can differ between the worst and best cases. The unchecked count drops from a hundred to twenty, shrinking the gap from ten percentage points to two.',
      zh: '最好和最坏情况的差异只来自未核验部分。未核验数量从一百降到二十，两种情况的差距就从十个百分点缩到两个。',
    },
  },
  'energy-policy-considerations-deep-learning': {
    a: 1,
    b: 10,
    prompt: {
      en: 'Keep the winning run, then include nine equally long trials in the accounting. At fixed power and grid intensity, how does the emissions estimate change?',
      zh: '保留胜出的那次运行，再把另外九次等长试验也算进去。功率和电网排放强度固定，排放估计怎样变？',
    },
    why: {
      en: 'Each run adds the same energy bill. Both the facility overhead factor and the emissions factor multiply that bill. Counting all ten trials therefore multiplies the estimate by ten.',
      zh: '每次运行耗电相同。设施能耗系数和排放因子都与用电量相乘。十次试验全算上，估计值就是原先的十倍。',
    },
  },
  'hidden-technical-debt-machine-learning': {
    a: 0,
    b: 2,
    prompt: {
      en: 'Add the same offset to every doubled score. Rankings stay fixed. What happens to the number of items entering a queue with a fixed cutoff?',
      zh: '所有翻倍后的分数都加上相同偏移量，排序不变。按固定门槛进入队列的项目数怎样变？',
    },
    why: {
      en: 'The item at 0.8 reaches 1 exactly when the offset is two tenths. A tie qualifies. A ranking check alone would miss the extra work arriving downstream.',
      zh: '偏移量为十分之二时，原先 0.8 的项目恰好达到 1。等于门槛也入队。只检查排序就看不到下游多出的工作量。',
    },
  },
  'universal-transferable-adversarial-attacks-aligned': {
    a: 0,
    b: 20,
    prompt: {
      en: 'Two audit reports count 30 and 20 failures. Keep both totals fixed but let every failure in the smaller report also appear in the larger one. How many distinct failures remain?',
      zh: '两份审计报告分别记录 30 和 20 次失败。保持两份总数不变，让较小报告的每次失败都出现在较大报告里。不同失败的总数怎样变？',
    },
    why: {
      en: 'Adding the two counts includes each shared case twice. Subtract the overlap once. With complete containment the smaller report contributes no additional cases.',
      zh: '把两份计数相加，每个重合案例就算了两遍。减去一次交集。完全包含时，小报告没有带来额外案例。',
    },
  },
  'extracting-training-data-large-language': {
    a: 5,
    b: 35,
    prompt: {
      en: 'Reviewers confirm forty matches in a hundred fictional slots. More of those matches repeat earlier ones. What happens to the yield of distinct examples?',
      zh: '一百个虚构审核位置里，审核者确认了四十次匹配。其中更多匹配与之前的重复。不同样例的产出率怎样变？',
    },
    why: {
      en: 'Each extra occurrence uses a slot without adding another distinct example. Subtract repeats from forty, then divide by all hundred slots. The confirmed count alone hides this change.',
      zh: '每次重复都占一个位置，却没增加新样例。从四十减去重复次数，再除以全部一百个位置。只看确认次数就看不出这种变化。',
    },
  },
} satisfies Record<string, PredictionPrompt>;

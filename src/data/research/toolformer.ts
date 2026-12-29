import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'toolformer',
  edition: 'arXiv 2302.04761v1',
  question: t(
    'How can a model learn when a calculator was worth calling?',
    '模型怎么学会判断计算器值不值得调用？',
  ),
  baseline: t(
    'A calculator can correctly return 12 on a page about a dozen roses and still add no information. The training problem is to find examples where seeing the result changes the model’s prediction of the surrounding text.',
    '一段话已经写着“一打玫瑰”，计算器即使正确返回 12，也可能没提供新信息。训练难点是找到那些看见工具结果后，模型对后文预测会改变的例子。',
  ),
  mechanism: t(
    'Toolformer prompts a language model to propose calls inside unlabeled text, executes candidates, then measures weighted negative log likelihood on the original continuation. Compare loss with the result against the better of two alternatives, no call and call text alone. Keep the example when the improvement reaches threshold τ. Train on the augmented text.',
    'Toolformer 提示语言模型在无标注文本中建议调用，执行候选，再对原有后文算加权负对数似然。把拿到结果后的损失与两个对照中较小的一个比较，两个对照分别是完全不调用、只写调用不返回结果。改善达到阈值 τ 就留下，再用增广文本训练。',
  ),
  formula: String.raw`\begin{aligned}L^-&=\min(L_{\varnothing},L_{\rm call})\\g&=L^- - L_{\rm result}\\\text{keep}&=\mathbf1[g\ge\tau]\end{aligned}`,
  walk: t(
    'Suppose the original loss is 6 and the call alone lowers it to 4. A returned number lowers it to 3. The incremental gain is 1, not 3. At a teaching threshold of 1.5 this candidate fails. A result loss of 2.5 clears the threshold exactly.',
    '假设原损失是 6，光写调用就降到 4。返回数字后降到 3。返回值的额外收益是 1，直接拿 6 减会误算成 3。教学阈值设为 1.5，这次未过关。若结果损失为 2.5，就刚好过关。',
  ),
  experiment: t(
    'Table 4 tests zero-shot math questions on ASDiv, SVAMP and MAWPS. The evaluation takes the first predicted number, with an exception for equations where the first number after the equals sign is used. Compare GPT-J, continued text training, and Toolformer with tool access switched off or on. The last two share training.',
    '表 4 在 ASDiv、SVAMP、MAWPS 上做零样本数学问答。评分取预测中的第一个数字，若有等式则例外，取等号后第一个数字。对照 GPT-J、继续文本训练，以及关闭或打开工具的 Toolformer。最后两种训练相同。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What remains when the calculator is unavailable?', '计算器关掉后还剩多少收益？'),
    metric: t('ASDiv accuracy', 'ASDiv 准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('GPT-J', 'GPT-J'), 7.5],
      [t('GPT-J + CC', 'GPT-J + CC'), 9.6],
      [t('Tools off', '关工具'), 14.8],
      [t('Tools on', '开工具'), 40.4],
    ],
    pair: [0, 3],
    at: t('Table 4, ASDiv column', '表 4，ASDiv 列'),
  },
  interpretation: t(
    'Enabling the tools raises the result from 14.8 to 40.4, a gain of 25.6 points. With calls disabled it still exceeds continued training by 5.2 points. The first gap varies access at inference. The second also changes the examples seen during training.',
    '打开工具，得分从 14.8 升到 40.4，提高 25.6 个百分点。关闭调用仍比继续文本训练高 5.2 个百分点。前一个差值改变推理时的可用工具，后一个还改变训练时见过的样本。',
  ),
  caveat: t(
    'A call that makes the next words predictable can still be unnecessary, slow or wrong about the world. The filter does not directly price latency. Number extraction also cannot certify a whole derivation.',
    '调用即使让后文好预测，也可能多余、耗时或不合事实。筛选器没有直接计入延迟成本。抽取数字也无法验证整段推导。',
  ),
  next: {
    title: 'ReAct: Synergizing Reasoning and Acting in Language Models',
    url: 'https://arxiv.org/pdf/2210.03629v3',
    guide: 'react',
    where: t('ReAct, Section 3.2 and Table 1', 'ReAct 第 3.2 节与表 1'),
    lesson: t(
      'ReAct demonstrates actions and observations in context. Ask whether choosing another tool depends on an earlier result. A one-call loss comparison cannot capture every multi-step dependency.',
      'ReAct 在上下文里示范动作和观察。可以追问，下一次选工具是否依赖上一次的结果？单次调用的损失比较难以覆盖所有多步依赖。',
    ),
  },
  checks: [
    [
      t('Why include the call-only control?', '为什么要保留只写调用的对照？'),
      t(
        'The arguments can repeat a useful fact. Without this control, the returned value receives credit for the prompt’s own information.',
        '参数可能重复了有用事实。缺少这个对照，提示本身提供的信息就被记到返回值头上。',
      ),
    ],
    [
      t(
        'Does a negative gain imply the calculator made a mistake?',
        '收益为负表示计算器算错了吗？',
      ),
      t(
        'No. The result may be correct but poorly placed or irrelevant to the scored continuation.',
        '不一定。结果可能正确，却放错位置，或与拿来评分的后文无关。',
      ),
    ],
  ],
  locations: t(
    'Pages 3–4 on scoring and augmentation. Tables 2–4, especially p. 6 footnote 7.',
    '第 3–4 页的评分与增广，表 2–4，尤其是第 6 页脚注 7。',
  ),
  model: trace(
    'experiment',
    t('Does this result earn a training example?', '这个返回值够资格进训练集吗？'),
    t('Loss after tool output', '拿到结果后的损失'),
    t(
      'Fix the no-call loss at 6 and the call-only loss at 4. Require a gain of 1.5. A nonnegative margin passes.',
      '不调用损失固定为 6，只写调用为 4，要求收益至少 1.5。余量非负即通过。',
    ),
    4,
    [0.0, 1.0, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 7.0],
    {
      label: t('Better control', '较优对照'),
      tex: String.raw`\min(6,4)`,
      compute: (_x) => Math.min(6, 4),
    },
    { label: t('Incremental gain', '额外收益'), tex: String.raw`@a-@x`, compute: (x, a) => a - x },
    {
      label: t('Margin over threshold', '超过阈值的余量'),
      tex: String.raw`@b-1.5`,
      compute: (_x, _a, b) => b - 1.5,
    },
  ),
} satisfies Review;

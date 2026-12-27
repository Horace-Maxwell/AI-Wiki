import type { Locale } from '../lib/types';

/** These are questions to bring to the text. The evidence, mathematics and
 * examples themselves always come from the reader's current article. */
type PromptSet = [string, string, string];
const prompts: Record<string, Record<Locale, PromptSet>> = {
  history: {
    en: [
      'Which dates come from contemporary records? Which come from later recollections?',
      'What could someone actually demonstrate at the time? Separate the method from later uses of it.',
      'Which earlier contribution, rival explanation or practical limit changes the story?',
    ],
    zh: [
      '哪些日期有当年的记录？哪些来自后来的回忆？',
      '当时能实际演示什么？把原有方法和后来的用途分开看。',
      '哪项前人贡献、不同解释或实际限制会改变你对这段历史的理解？',
    ],
  },
  math: {
    en: [
      'Give each symbol a job. Which quantities can vary and which are held fixed?',
      'Try a small input you can check by hand. Do the shape, sign and scale of the result make sense?',
      'Where could an operation become undefined or lose numerical precision?',
    ],
    zh: [
      '每个符号负责什么？哪些量可以变，哪些保持不变？',
      '代入一个能手算的小例子。结果的形状、正负和量级合理吗？',
      '哪些操作在某些输入下无定义，或者容易损失数值精度？',
    ],
  },
  probability: {
    en: [
      'What counts as one observation? Which events or variables are we conditioning on?',
      'Write down the denominator first. Which observations enter the calculation?',
      'If the sample were smaller or selected differently, which inference would become less secure?',
    ],
    zh: [
      '什么算一次观测？已知条件是哪些事件或变量？',
      '先写分母。哪些观测真正参与了计算？',
      '样本更小或抽取方式改变时，哪个推断最容易站不住脚？',
    ],
  },
  computing: {
    en: [
      'What information is represented? Track the type and shape of one item.',
      'Trace one value from its first assignment to the line or operation that uses it.',
      'What would break on an empty input, a duplicate or a change of ordering?',
    ],
    zh: [
      '要表示什么信息？追踪一个元素的类型和形状。',
      '选一个值，从第一次赋值跟到使用它的那一行或那一步。',
      '输入为空、出现重复或顺序改变，哪里会出问题？',
    ],
  },
  symbolic: {
    en: [
      'What are the states or facts? Which rule permits a transition or inference?',
      'Follow one decision. What gets added, discarded or postponed?',
      'Which guarantee depends on the rules, search order or available memory?',
    ],
    zh: [
      '有哪些状态或事实？哪条规则允许转移或推理？',
      '追踪一次选择。哪些内容被加入、舍弃或推迟？',
      '哪些保证依赖规则、搜索次序或可用内存？',
    ],
  },
  ml: {
    en: [
      'What does one example contain, and which quantity is the model trying to estimate?',
      'Pick a single prediction. What did fitting learn, and which steps happen only when making that prediction?',
      'Where would you expect the model to generalise poorly? Which held-out example would test that?',
    ],
    zh: [
      '一个样本包含什么？模型想估计哪个量？',
      '追踪一次预测。哪些东西是拟合时学到的，哪些计算要到预测时才做？',
      '哪里最可能泛化不好？用哪个留出样本可以检验？',
    ],
  },
  neural: {
    en: [
      'Pick one activation. Which inputs and parameters set its value?',
      'Follow one number forward. If the loss changes, which path carries the gradient back?',
      'Where could a gradient vanish, explode or fail to exist?',
    ],
    zh: [
      '选一个激活值。哪些输入和参数决定了它？',
      '跟着一个数往前算。损失发生变化时，梯度沿哪条路径返回？',
      '梯度可能在哪里消失、爆炸或不存在？',
    ],
  },
  training: {
    en: [
      'Which quantities are trainable? Which control how an update is computed?',
      'Compare two consecutive updates. Identify what gets recomputed and what is carried forward.',
      'Which apparent gain could depend on a particular scale, batch or learning rate?',
    ],
    zh: [
      '哪些量可以训练？哪些量控制更新的算法？',
      '比较前后两次更新。哪些量要重算，哪些会传到下一步？',
      '哪些收益可能依赖特定的规模、批次或学习率？',
    ],
  },
  representation: {
    en: [
      'Which differences between inputs should the representation preserve? Which should it ignore?',
      'Follow a pair of examples through the method. What pulls them closer or pushes them apart?',
      'What shortcut could satisfy the objective and still discard useful information?',
    ],
    zh: [
      '表示应该保留哪些输入差异，又该忽略哪些？',
      '跟着一对样本往下走。什么把它们拉近或推远？',
      '哪种捷径既能满足训练目标，又可能丢失有用信息？',
    ],
  },
  vision: {
    en: [
      'Which pixels or regions can influence one output? Check the coordinate system.',
      'Trace one patch or object through the operations. What are the output dimensions?',
      'What would happen if the object moved, shrank or became partly hidden?',
    ],
    zh: [
      '哪些像素或区域会影响一个输出？先认清坐标系。',
      '追踪一个图块或物体。经过各步操作后，输出尺寸是多少？',
      '物体移动、缩小或被挡住一部分时会怎样？',
    ],
  },
  nlp: {
    en: [
      'Which units of language enter the method, and how much context can each one use?',
      'Follow a word that has more than one meaning. Which clues reach it?',
      'What happens with a new word, another language or a different writing style?',
    ],
    zh: [
      '方法接收哪些语言单位？每个单位能利用多长的上下文？',
      '追踪一个多义词。哪些线索能传到它？',
      '遇到新词、另一种语言或不同文体时会怎样？',
    ],
  },
  audio: {
    en: [
      'What represents time, frequency and amplitude in this passage?',
      'Follow a short window of the signal. Where does the method pool or discard detail?',
      'How might background noise, an unfamiliar speaker or latency affect the result?',
    ],
    zh: [
      '这段里的时间、频率和振幅分别怎样表示？',
      '跟着一小段信号往下看。方法在哪里汇总或舍弃细节？',
      '背景噪声、不熟悉的说话人或延迟会怎样影响结果？',
    ],
  },
  generative: {
    en: [
      'What is given to the generator, and where does randomness enter?',
      'Follow one sample. Separate the training objective from the procedure used to generate it.',
      'Which failure would a single impressive example hide?',
    ],
    zh: [
      '生成器收到了什么？随机性在哪一步进入？',
      '跟踪一个样本。分清训练的目标和生成时实际走的过程。',
      '只看一个很精彩的样本，可能漏掉哪种失败？',
    ],
  },
  llm: {
    en: [
      'Which tokens or signals are available at this point? Which are targets?',
      'Follow one token or one decision. Which computations happen at training time and which happen at inference?',
      'Could the model score well here yet answer a different prompt incorrectly? Why?',
    ],
    zh: [
      '此刻能看到哪些词元或信号？哪些是预测目标？',
      '追踪一个词元或一次决定。哪些计算在训练时做，哪些在推理时做？',
      '模型在这里得分很高，换个提问还可能答错吗？为什么？',
    ],
  },
  retrieval: {
    en: [
      'What turns a query and a candidate into something comparable?',
      'Follow one candidate from retrieval to its final score or rank. At which step could it be missed?',
      'Does a high score mean the item really answers the question? What would establish that?',
    ],
    zh: [
      '查询和候选项怎样变得可以比较？',
      '从召回跟到最后的分数或名次。候选项可能在哪一步被漏掉？',
      '高分就说明这个条目回答了问题吗？还需要什么证据？',
    ],
  },
  rl: {
    en: [
      'What does the agent observe before acting? Which signal arrives only afterwards?',
      'Follow one action. Which part of its value comes from immediate reward and which from possible futures?',
      'How might a different reward, discount or exploration rule change the preferred behaviour?',
    ],
    zh: [
      '行动前智能体看到了什么？哪些信号要在行动后才到？',
      '跟着一次行动算。价值中有多少来自即时奖励，有多少来自未来的可能结果？',
      '奖励、折扣或探索规则变了，偏好的行为会怎样改变？',
    ],
  },
  agents: {
    en: [
      'What can each participant observe, remember and change?',
      'Trace one action from proposal through permission to an observed result.',
      'What if the tool fails, a message is stale or two participants disagree?',
    ],
    zh: [
      '各参与者能观察、记住、改变什么？',
      '把一次行动从提议、授权跟到可观察的结果。',
      '工具失效、消息过期或参与者意见不一致会怎样？',
    ],
  },
  robotics: {
    en: [
      'What state is being estimated or controlled? Which reference frame and units apply?',
      'Follow a sensor reading into a control decision and back to the next observation.',
      'Where might delay, noise or an unmodelled physical constraint change the outcome?',
    ],
    zh: [
      '要估计或控制什么状态？使用哪个参考系和单位？',
      '从一次传感器读数跟到控制决策，再回到下一次观测。',
      '延迟、噪声或未建模的物理约束可能在哪里改变结果？',
    ],
  },
  causal: {
    en: [
      'What quantity is being explained or estimated? Which assumptions make it identifiable?',
      'Change one variable in the example. Which other variables should stay fixed, and why?',
      'Which unobserved factor or plausible alternative explanation could undermine the conclusion?',
    ],
    zh: [
      '要解释或估计的是哪个量？哪些假设让它可以识别？',
      '改动例子中的一个变量。哪些其他变量应该保持不变？为什么？',
      '什么未观测因素或其他合理解释可能动摇结论？',
    ],
  },
  systems: {
    en: [
      'What must move or be stored? Check the unit attached to each number.',
      'Trace one request. Which step spends compute, which moves data and which waits?',
      'At a different batch size or sequence length, would the same bottleneck remain?',
    ],
    zh: [
      '什么需要搬运或存储？逐个检查数字的单位。',
      '追踪一个请求。哪步耗算力，哪步搬数据，哪步在等待？',
      '批量或序列长度变化后，还是同一个瓶颈吗？',
    ],
  },
  applications: {
    en: [
      'What decision changes for a real person, and what information is available at decision time?',
      'Follow one case through the workflow. Where could a simpler baseline make the same decision?',
      'Who bears the cost of a wrong result? When should a person take over?',
    ],
    zh: [
      '真实使用者的哪项决定会改变？做决定时能拿到哪些信息？',
      '沿工作流程追踪一个案例。更简单的基线也能在哪一步作出相同决定？',
      '误判代价由谁承担？何时需要人接手？',
    ],
  },
  evaluation: {
    en: [
      'What is the unit of evaluation? Which examples contributed to this number?',
      'Recompute a metric on a tiny example. Identify the split, the baseline and the denominator.',
      'Could leakage, repeated selection or a shift in the sample change the comparison?',
    ],
    zh: [
      '评测的单位是什么？哪些样本贡献了这个数字？',
      '在小例子上重算一个指标，找到数据划分、基线和分母。',
      '信息泄露、反复挑选或样本变化会改变比较结果吗？',
    ],
  },
  safety: {
    en: [
      'Which behaviour or harm is being discussed? Whose perspective defines the target?',
      'Trace one incident, safeguard or evaluation. What evidence would show it changed the outcome?',
      'Which group or condition might the evidence miss? Check any dates and scope restrictions.',
    ],
    zh: [
      '讨论的是哪种行为或伤害？目标从谁的视角定义？',
      '追踪一件事、一道防护或一次评测。什么证据能说明它改变了结果？',
      '证据可能遗漏哪类人群或条件？核对时间与适用范围。',
    ],
  },
  frontiers: {
    en: [
      'What is the central mechanism, and how does it differ from the closest familiar method?',
      'Follow one update or example. Which part is computed and which part is an analogy?',
      'What evidence would discriminate this approach from a simpler alternative?',
    ],
    zh: [
      '核心机制是什么？和最熟悉的相近方法相比，哪里不同？',
      '跟踪一次更新或一个例子。哪一部分是实际计算，哪一部分只是类比？',
      '什么证据可以区分这种方法和一个更简单的替代方案？',
    ],
  },
};
export function readingPrompts(volume: string, lang: Locale) {
  if (!prompts[volume]) throw Error('Missing reading prompts for ' + volume);
  return prompts[volume]![lang];
}

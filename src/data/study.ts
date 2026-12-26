import type { Bilingual } from '../lib/types';
import type { ExperimentId } from './experiments';

const t = (en: string, zh: string): Bilingual => ({ en, zh });
export interface Stage {
  id: string;
  title: Bilingual;
  challenge: Bilingual;
  // The first experiment is the one shown on entry. The rest are extensions.
  experiments: ExperimentId[];
  lessons: string[];
  action: string;
  verb: Bilingual;
  paper: string;
  project: string;
  practice: Bilingual;
  repair?: string;
  check: { prompt: Bilingual; answers: Bilingual[]; correct: number; why: Bilingual };
}
const option = (v: string) => t(v, v);
const check = (prompt: Bilingual, answers: Bilingual[], correct: number, why: Bilingual) => ({
  prompt,
  answers,
  correct,
  why,
});
export const stages: Stage[] = [
  {
    id: 'python',
    title: t('Python', 'Python 编程'),
    challenge: t('What does the loop remember?', '循环记住了什么？'),
    experiments: ['loop', 'logic'],
    lessons: [
      'what-ai-does',
      'first-code',
      'variables',
      'lists',
      'loops',
      'functions',
      'counting-words',
      'errors',
    ],
    action: 'learn/counting-words/',
    verb: t('Count words', '数词频'),
    paper: 'computing-machinery-intelligence',
    project: 'text-classification',
    repair: 'mean',
    practice: t(
      'Change one word in a message. Record which counts and predictions change.',
      '换掉消息里的一个词，记下哪些计数和预测变了。',
    ),
    check: check(
      t(
        'After three turns the total is 10. The next item is 4. What does the loop print as the new total?',
        '三轮过后总数是 10。下一项是 4，循环会输出哪个总数？',
      ),
      [option('4'), option('14'), option('40')],
      1,
      t(
        'The accumulator keeps the old 10. It adds 4 once. Resetting it inside the loop would give 4.',
        '累加器保留了原来的 10，再加一次 4。把清零写在循环里才会得到 4。',
      ),
    ),
  },
  {
    id: 'linear',
    title: t('Linear algebra', '线性代数'),
    challenge: t('Where does this point land?', '这个点会移到哪里？'),
    experiments: ['matrix', 'distance'],
    lessons: ['vectors', 'dot-product', 'matrices', 'numpy'],
    action: 'labs/projection/',
    verb: t('Project a vector', '做向量投影'),
    paper: 'lines-planes-closest-fit-systems',
    project: 'recommendation',
    repair: 'dot',
    practice: t(
      'Give two people identical film ratings. Explain why their similarity scores tie.',
      '让两个人给电影打出完全一样的评分，解释为什么相似度相同。',
    ),
    check: check(
      t(
        'Apply the same shear with s = 2 to (3, 0). Where does it go?',
        '用同样的错切变换，令 s = 2。点 (3, 0) 去了哪里？',
      ),
      [option('(5, 0)'), option('(6, 0)'), option('(3, 0)')],
      2,
      t(
        'x becomes x + s × y. Zero height means zero horizontal shift. The point (3, 1) would move to (5, 1).',
        '横坐标变为 x + s × y。高度为零时没有水平位移。换成 (3, 1)，才会到 (5, 1)。',
      ),
    ),
  },
  {
    id: 'probability',
    title: t('Probability', '概率'),
    challenge: t('What does a flagged file tell you?', '被标记的文件真能匹配吗？'),
    experiments: ['base', 'forecast'],
    lessons: ['probability', 'exp-log', 'softmax'],
    action: 'explainers/chance/',
    verb: t('Update a belief', '更新概率'),
    paper: 'mathematical-theory-communication',
    project: 'time-series',
    practice: t(
      'Move the cutoff one day forward. Keep a list of what was known on each date.',
      '把预测日期往后挪一天，列出每一天当时能看到的记录。',
    ),
    check: check(
      t(
        'Out of 1,000 files, 100 match. A filter catches 90% of matches and flags 10% of the rest. What fraction of its flags are real?',
        '1,000 份文件里有 100 份符合条件。筛选器能抓到其中 90%，其余文件有 10% 被误报。所有提示中有多少是真的？',
      ),
      [option('50%'), option('90%'), option('10%')],
      0,
      t(
        'There are 90 hits and 90 false alarms. You want 90 divided by all 180 flags. The 90% uses a different denominator.',
        '90 个命中加 90 个误报。要算的是 90 除以全部 180 次提示。90% 用的分母不同。',
      ),
    ),
  },
  {
    id: 'models',
    title: t('Classical models', '经典模型'),
    challenge: t('Would you stock 40 cups or 80?', '备 40 杯还是 80 杯？'),
    experiments: ['tree', 'fit'],
    lessons: ['decisions', 'fit-a-line', 'yes-or-no', 'overfitting'],
    action: 'explainers/classic/',
    verb: t('Compare models', '比较模型'),
    paper: 'induction-decision-trees',
    project: 'tabular',
    repair: 'split',
    practice: t(
      'Pick a threshold using the training rows. Score it on rows you kept aside.',
      '用训练行选一个阈值，用提前留出的行打分。',
    ),
    check: check(
      t(
        'The branch test is “below 20°C”. At exactly 20°C, what happens if a programmer changes < to ≤?',
        '分支条件是「低于 20°C」。有人把 < 写成 ≤，恰好 20°C 时会怎样？',
      ),
      [
        t('Still 80', '还是 80 杯'),
        t('80 becomes 40', '80 杯变成 40 杯'),
        t('40 becomes 80', '40 杯变成 80 杯'),
      ],
      1,
      t(
        'At equality, < is false and ≤ is true. Add 19, 20 and 21 as three regression tests.',
        '相等时，< 为假，≤ 为真。把 19、20、21 都写进回归测试。',
      ),
    ),
  },
  {
    id: 'descent',
    title: t('Gradient descent', '梯度下降'),
    challenge: t('Can a larger step cancel all progress?', '步子太大会原地打转吗？'),
    experiments: ['overshoot', 'slope', 'momentum'],
    lessons: ['functions-graphs', 'slope', 'derivatives', 'many-knobs', 'loss', 'gradient-descent'],
    action: 'explainers/optimizers/',
    verb: t('Compare updates', '比较更新方法'),
    paper: 'adam-method-stochastic-optimization',
    project: 'reproduction',
    practice: t(
      'Keep both players’ chances fixed. Change only the number of throws. How often does the weaker player win?',
      '固定两人的命中率，只改投掷次数。较弱的一方多久能赢一次？',
    ),
    check: check(
      t(
        'For loss w², start at −1 and use a learning rate of 1. What are the next two weights?',
        '损失为 w²，从 −1 出发，学习率为 1。接下来两个权重是多少？',
      ),
      [option('0, 0'), option('−3, −9'), option('1, −1')],
      2,
      t(
        'The slope is 2w. Subtracting it at rate 1 changes w into −w every time. Both positions have loss 1.',
        '斜率为 2w。以学习率 1 减去这个斜率，w 每次都变成 −w，两个位置的损失都是 1。',
      ),
    ),
  },
  {
    id: 'backprop',
    title: t('Backpropagation', '反向传播'),
    challenge: t('Which way should this weight move?', '这个权重该往哪边调？'),
    experiments: ['network'],
    lessons: ['neuron', 'activation', 'layers', 'chain-rule', 'backprop'],
    action: 'explainers/backpropagation/',
    verb: t('Trace the gradient', '追踪梯度'),
    paper: 'learning-representations-back-propagating-errors',
    project: 'small-language-model',
    repair: 'gradient',
    practice: t(
      'Compare a table of letter counts with a model trained by gradients. Which entries change when you add one name?',
      '对照字母计数表和梯度训练的模型。加一个名字，表里哪些数会变？',
    ),
    check: check(
      t(
        'Set w to 0.8. The loss has a negative slope here. Which small change should reduce it?',
        '设 w 为 0.8。此处损失的斜率为负，怎样微调能降低损失？',
      ),
      [
        t('Increase w', '增大 w'),
        t('Decrease w', '减小 w'),
        t('Neither direction', '两个方向都不行'),
      ],
      0,
      t(
        'For a small positive change, slope × change is negative. Compare 0.8 and 0.85. A large step would need a new check.',
        '正的小变化乘以负斜率，得到负的损失变化。比较 0.8 和 0.85。步子很大时要另做检查。',
      ),
    ),
  },
  {
    id: 'signals',
    title: t('Images & sequences', '图像与序列'),
    challenge: t('Which window detects the edge?', '哪扇窗口能看出边缘？'),
    experiments: ['edge', 'memory', 'sample-wave', 'noise', 'boxes'],
    lessons: ['images', 'sequences'],
    action: 'explainers/convolution/',
    verb: t('Slide a filter', '移动卷积核'),
    paper: 'image-worth-16x16-words',
    project: 'image-classification',
    practice: t(
      'Draw a second picture with the same bright pixels in different places. Does the classifier change its mind?',
      '把同样多的亮点移到别处，再画一张图。分类器会改答案吗？',
    ),
    check: check(
      t(
        'The filter subtracts the left column from the right. If both columns are all white, what comes out?',
        '滤镜用右列减去左列。如果两列全白，输出是什么？',
      ),
      [option('−3'), option('3'), option('0')],
      2,
      t(
        'Each column sums to 3, so the difference is zero. Brightness and a change of brightness answer different questions.',
        '每列相加都是 3，差值为零。整块很亮，左右却一样亮。',
      ),
    ),
  },
  {
    id: 'attention',
    title: t('Attention', '注意力'),
    challenge: t('Which word gets the largest share?', '哪个词能分到最大的一份？'),
    experiments: ['attention', 'retrieve'],
    lessons: ['tokens', 'embeddings', 'attention', 'qkv', 'no-peeking'],
    action: 'explainers/transformer/',
    verb: t('Inspect a head', '观察注意力头'),
    paper: 'attention-all-you-need',
    project: 'retrieval',
    repair: 'mask',
    practice: t(
      'Add a tempting but irrelevant passage to retrieval. Check the selected text before judging the answer.',
      '在检索库加入一段看似有关的干扰文本。先看选中了哪段，再判断答案。',
    ),
    check: check(
      t(
        'Two visible tokens have equal scores. A third token is masked before softmax. What are the three weights?',
        '两个可见词元同分，第三个在 softmax 前被遮住。权重各是多少？',
      ),
      [option('⅓, ⅓, ⅓'), option('½, ½, 0'), option('0, 0, 1')],
      1,
      t(
        'The hidden position contributes no probability. The two remaining equal scores divide one unit of weight equally.',
        '被遮住的位置不分概率，其余两个分数相同，平分总权重 1。',
      ),
    ),
  },
  {
    id: 'gpt',
    title: t('Train a GPT', '训练 GPT'),
    challenge: t('Why does the ending change?', '结尾为什么会变？'),
    experiments: ['sample', 'budget', 'smooth'],
    lessons: ['next-word', 'transformer-block', 'sampling', 'train-tiny-gpt', 'training-loop'],
    action: 'explainers/train-gpt/',
    verb: t('Train a tiny GPT', '训练小 GPT'),
    paper: 'training-compute-optimal-large-language',
    project: 'generative',
    repair: 'next',
    practice: t(
      'Use two random seeds. Keep the data and settings fixed and report what changes in the samples.',
      '试两个随机种子。固定数据和其他设置，记录生成样本的变化。',
    ),
    check: check(
      t(
        'Raise a positive sampling temperature from 0.5 to 2. Which change is possible for these fixed scores?',
        '分数固定，把采样温度从 0.5 调到 2，哪项可能发生？',
      ),
      [
        t('The top choice loses probability', '第一名的概率下降'),
        t('The top two swap ranks', '前两名交换排名'),
        t('The trained weights change', '训练好的权重改变'),
      ],
      0,
      t(
        'Dividing by a larger positive number shrinks score gaps and preserves their order. The softmax distribution gets flatter.',
        '除以更大的正数使差距缩小，排序保持不变。softmax 得到的概率更均匀。',
      ),
    ),
  },
  {
    id: 'inference',
    title: t('Inference', '推理系统'),
    challenge: t('How far will the cache grow?', '缓存会涨到多大？'),
    experiments: ['cache', 'batch'],
    lessons: ['qkv', 'transformer-block', 'sampling'],
    action: 'explainers/kv-cache/',
    verb: t('Follow the bytes', '追踪字节'),
    paper: 'efficient-memory-management-large-language',
    project: 'model-service',
    repair: 'stable',
    practice: t(
      'Send one valid request and one malformed request to the mango service. Check its reply to each.',
      '给芒果服务发一条正常请求，再发一条格式错误的，分别检查返回值。',
    ),
    check: check(
      t(
        'Context doubles while KV heads fall from eight to two. Other dimensions are fixed. How large is the new KV tensor?',
        '上下文翻倍，键值头从 8 个降为 2 个。其余维度不变，键值张量有多大？',
      ),
      [t('Twice as large', '两倍'), t('Unchanged', '不变'), t('Half as large', '一半')],
      2,
      t(
        'The tensor scales with tokens times KV heads. The ratio is 2 × 2 / 8 = ½. An allocator may reserve extra space.',
        '张量大小与词元数乘键值头数成正比，比例是 2 × 2 / 8 = ½。内存分配器还可能预留空间。',
      ),
    ),
  },
  {
    id: 'decisions',
    title: t('Decisions & agents', '决策与智能体'),
    challenge: t('Should the agent wait three turns?', '智能体值得多等三步吗？'),
    experiments: ['reward', 'route', 'tool', 'control', 'gene'],
    lessons: ['decisions', 'using-llms', 'chat-assistant'],
    action: 'explainers/rewards/',
    verb: t('Train an agent', '训练智能体'),
    paper: 'q-learning',
    project: 'reinforcement-learning',
    practice: t(
      'Change one reward. Trace the action sequence as well as the final score.',
      '改一项奖励。除了最终总分，还要记下动作顺序。',
    ),
    check: check(
      t(
        'At discount 0.5, compare 4 now with 8 after three steps. Which has higher present value?',
        '折扣为 0.5，现在拿 4，或三步后拿 8，哪个现值更高？',
      ),
      [t('Wait for 8', '等 8'), t('Take 4 now', '现在拿 4'), t('They tie', '一样')],
      1,
      t(
        'Three discounts reduce 8 to 8 × 0.5³ = 1. At discount 1 you would prefer to wait.',
        '折扣连乘三次，8 × 0.5³ = 1。折扣为 1 时才会更想等。',
      ),
    ),
  },
  {
    id: 'evidence',
    title: t('Evidence', '证据与评测'),
    challenge: t('Can the averages reverse the verdict?', '平均值会逆转结论吗？'),
    experiments: ['confound', 'fair', 'cutoff'],
    lessons: ['overfitting', 'limits'],
    action: 'labs/causal/',
    verb: t('Compare groups', '比较分组'),
    paper: 'gender-shades',
    project: 'causal',
    repair: 'ranking',
    practice: t(
      'Report one aggregate score and two subgroup scores. Which comparison makes groups more alike?',
      '报一个总分和两个分组分数。哪一种比较让两组更可比？',
    ),
    check: check(
      t(
        'Both groups now have 40% hard cases. B leads by five percentage points in each difficulty level. Who leads overall?',
        '两组难题都占 40%。在每个难度上 B 都领先 5 个百分点。总分谁领先？',
      ),
      [
        t('B, by 5 points', 'B 领先 5 个百分点'),
        t('A, by 5 points', 'A 领先 5 个百分点'),
        t('It is a tie', '平局'),
      ],
      0,
      t(
        'The same weights give 0.6 × 5 + 0.4 × 5 = 5. With different case mixes the ranking can flip. A causal claim needs assumptions beyond this arithmetic.',
        '相同权重下，0.6 × 5 + 0.4 × 5 = 5。题目构成不同，排名可能反转。要谈因果还需要额外假设。',
      ),
    ),
  },
];
export const stageById = new Map(stages.map((s) => [s.id, s]));

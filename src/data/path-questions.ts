import type { Bilingual } from '../lib/types';
const q = (en: string, zh: string): Bilingual => ({ en, zh });
/** The short question beside the article is a reading goal. It can recur when
 * the same topic belongs to two routes. */
export const readingQuestions: Record<string, Bilingual> = {
  'ai-origins': q(
    'Why did logic, learning and computing come together?',
    '逻辑、学习和计算怎么走到了一起？',
  ),
  'turing-test': q(
    'What can a written conversation tell a judge?',
    '只隔着文字聊天，裁判能判断什么？',
  ),
  'symbolic-connectionist-debate': q(
    'Should we write down the rules or learn them from examples?',
    '规则该由人写下，还是让机器从例子中学？',
  ),
  'bayes-theorem': q('How much should one clue change your mind?', '一条线索该让你改变多少判断？'),
  'decision-trees': q('Which question should a tree ask first?', '一棵决策树该先问哪个问题？'),
  'model-evaluation': q(
    'When would a higher score make the product worse?',
    '什么时候分数高了，产品却更难用了？',
  ),
  transformer: q(
    'How does a word borrow information from its neighbors?',
    '一个词怎样用到周围词的信息？',
  ),
  'diffusion-models': q(
    'What can a model learn by removing a little noise?',
    '每次去掉一点噪声，模型能学到什么？',
  ),
  'llm-hallucinations': q(
    'Why can a made-up detail sound so plausible?',
    '为什么编出来的细节也显得很可信？',
  ),
  'responsible-ai': q(
    'Who pays for a wrong answer? Who can challenge it?',
    '谁承担答错的后果？谁能提出异议？',
  ),
  'scalars-vectors': q(
    'What can a list of numbers say that one number can’t?',
    '一个数说不清的事，一列数能说清吗？',
  ),
  'matrix-multiplication': q('How does one row meet one column?', '一行和一列怎样算出一个数？'),
  'inner-products': q(
    'When do two directions count as perpendicular?',
    '怎样算出两个方向是否垂直？',
  ),
  norms: q('Which ruler should you use to measure a vector?', '用哪把尺子量向量的长度？'),
  'partial-derivatives': q(
    'Which numbers stay fixed when you measure a slope?',
    '量斜率时，哪些数得保持不变？',
  ),
  'chain-rule': q(
    'How do two small changes multiply along a path?',
    '一条路径上的两次小变化怎样相乘？',
  ),
  'conditional-probability': q(
    'Which cases are left once you know the condition?',
    '知道条件后，还剩哪些情况？',
  ),
  'a-star': q(
    'Can a useful shortcut make the answer worse?',
    '用提示少走几步，有可能错过最短路吗？',
  ),
  'gradient-descent': q(
    'Why can a downhill step leave you higher up?',
    '明明往下走，怎么反而站得更高了？',
  ),
  backpropagation: q(
    'Why add the slopes where two branches meet?',
    '两条分支相遇时，为什么把斜率相加？',
  ),
  convolution: q(
    'What happens when the same little filter moves one pixel?',
    '把同一个小滤镜挪一个像素会怎样？',
  ),
  'q-learning': q(
    'How much is a move worth before the game ends?',
    '游戏还没结束，怎样给一步棋估价？',
  ),
  'data-leakage': q(
    'How does tomorrow’s information sneak into training?',
    '明天才有的信息怎么混进了训练集？',
  ),
  'train-test-splits': q(
    'When should two rows stay together in a split?',
    '分数据时，哪两行应该待在一起？',
  ),
  'experiment-tracking': q(
    'Which details would you need to replay this run?',
    '要再跑一遍，哪些细节得记下来？',
  ),
  'retrieval-metrics': q(
    'Can you find more useful pages and lose precision?',
    '找到更多有用页面，精确率却下降了？',
  ),
  rag: q(
    'Which line in the retrieved document supports the answer?',
    '搜到的文档里，哪一行支持这个回答？',
  ),
  'model-serving': q(
    'What happens between a request and a prediction?',
    '从收到请求到返回预测，中间发生了什么？',
  ),
  'ml-testing': q(
    'How do you turn one mistake into a lasting test?',
    '如何把这次错误写成能反复用的测试？',
  ),
  'ml-monitoring': q(
    'What can you measure before the true labels arrive?',
    '真实标签还没到，能先测什么？',
  ),
  'data-drift': q('Does a change in inputs always hurt accuracy?', '输入变了，准确率一定会掉吗？'),
  'ai-cost-models': q(
    'What goes into the cost of a single answer?',
    '回答一个问题要算上哪些成本？',
  ),
  'model-rollback': q(
    'What must you save to restore yesterday’s behavior?',
    '想恢复昨天的表现，提前要留好什么？',
  ),
  'ablation-studies': q(
    'Which part of the system earned its keep?',
    '去掉哪个部件，系统的表现才会变差？',
  ),
  'benchmark-contamination': q(
    'Has the model seen a copy of the test before?',
    '模型以前是不是见过这份考卷的副本？',
  ),
  'effect-sizes': q(
    'How large is the improvement in everyday units?',
    '换成日常单位，这个提升有多大？',
  ),
  reproducibility: q(
    'What would convince a second team of the result?',
    '另一组研究者怎样核对这个结果？',
  ),
  'causal-inference': q(
    'What else might explain the difference between groups?',
    '还有什么可能造成两组之间的差异？',
  ),
  'out-of-distribution': q(
    'Will the result hold in a place the model has never seen?',
    '换到一个全新的环境，结果还成立吗？',
  ),
  'ai-open-problems': q(
    'Which observation could settle an open question?',
    '怎样的观察能帮我们解开悬而未决的问题？',
  ),
};

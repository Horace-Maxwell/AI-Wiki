import type { Bilingual } from '../lib/types';
import { explainers } from './explainers';
const t = (en: string, zh: string): Bilingual => ({ en, zh });
function item(
  id: string,
  start: number,
  end: number,
  title: Bilingual,
  question: Bilingual,
  quantity: Bilingual,
  action: Bilingual,
  topic: string,
  read: Bilingual,
) {
  const full = explainers.find((e) => e.id === id)!;
  return { id, start, end, title, question, quantity, action, topic, read, full };
}
export const demos = [
  item(
    'train-gpt',
    5,
    24,
    t('Train a tiny GPT', '训练一个小 GPT'),
    t(
      'What changes after a model sees the same sentence again?',
      '同一句话再练一遍，预测会怎么变？',
    ),
    t('Step', '步'),
    t('Train one step', '训练一步'),
    'gradient-descent',
    t('Read about gradients', '了解梯度下降'),
  ),
  item(
    'kv-cache',
    0,
    3,
    t('Inside the KV cache', '拆开 KV 缓存'),
    t(
      'Can eight query heads share just one set of keys and values?',
      '八个查询头能共用一组键和值吗？',
    ),
    t('Grouping', '分组'),
    t('Share more', '减少键值头'),
    'grouped-query-attention',
    t('Read about GQA', '了解分组查询注意力'),
  ),
  item(
    'code-review',
    0,
    3,
    t('Catch the bug', '找出代码里的错误'),
    t(
      'Which input can make a dot product silently drop a number?',
      '什么输入会让点积少算一个数，还不报错？',
    ),
    t('Test', '测试'),
    t('Next test', '下个测试'),
    'software-testing-ai',
    t('Read about testing', '了解软件测试'),
  ),
  item(
    'transformer',
    4,
    8,
    t('Inside a Transformer', '走进 Transformer'),
    t(
      'What happens when the last token changes its query?',
      '最后一个词元改变查询，注意力会转向哪里？',
    ),
    t('Query', '查询'),
    t('Shift query', '移动查询'),
    'self-attention',
    t('Read about attention', '了解自注意力'),
  ),
  item(
    'backpropagation',
    0,
    5,
    t('Backpropagation', '反向传播'),
    t(
      'Why should the first weight move if the error occurs at the end?',
      '误差在最后才出现，第一个权重为什么要变？',
    ),
    t('Step', '步骤'),
    t('Trace next', '跟踪下一步'),
    'chain-rule',
    t('Read the chain rule', '了解链式法则'),
  ),
  item(
    'convolution',
    0,
    8,
    t('Convolution', '卷积'),
    t('Where will this filter find a bright vertical edge?', '这个滤波器会在哪里找到变亮的竖边？'),
    t('Window', '窗口'),
    t('Slide filter', '滑动滤波器'),
    'convolution',
    t('Read about filters', '了解卷积'),
  ),
  item(
    'memory',
    1,
    10,
    t('Sequence memory', '序列记忆'),
    t(
      'How much of the first signal is left after ten quiet steps?',
      '连续十步没有新信号，还能留下多少最初的记忆？',
    ),
    t('Step', '步'),
    t('Wait one step', '再等一步'),
    'rnn',
    t('Read about RNNs', '了解循环神经网络'),
  ),
  item(
    'classic',
    0,
    3,
    t('Classical ML', '经典机器学习'),
    t('Can a point change groups without moving?', '查询点原地不动，分类结果也会变吗？'),
    t('Vote', '投票'),
    t('Add two voters', '增加两个近邻'),
    'knn',
    t('Read about kNN', '了解近邻分类'),
  ),
  item(
    'search',
    0,
    4,
    t('Search & games', '搜索与下棋'),
    t(
      'Try each legal move for X. Which one guarantees a win?',
      '让 X 试遍所有合法走法。哪几步能保证获胜？',
    ),
    t('Move', '走法'),
    t('Try next move', '试下一步'),
    'minimax',
    t('Read about minimax', '了解极小极大搜索'),
  ),
  item(
    'rewards',
    2,
    10,
    t('Reinforcement learning', '强化学习'),
    t(
      'Would you take four points now or ten points two steps later?',
      '现在拿 4 分，还是两步之后拿 10 分？',
    ),
    t('Discount', '折扣'),
    t('Raise discount', '增加折扣因子'),
    'rewards-returns',
    t('Read about rewards', '了解折扣回报'),
  ),
  item(
    'generate',
    3,
    12,
    t('Diffusion & generation', '扩散与生成'),
    t('How does a ring of dots disappear into noise?', '一圈点怎样逐渐淹没在噪声里？'),
    t('Noise', '噪声'),
    t('Add noise', '加噪声'),
    'diffusion-models',
    t('Read about diffusion', '了解扩散模型'),
  ),
  item(
    'retrieval',
    0,
    3,
    t('Retrieval & agents', '检索与智能体'),
    t(
      'When does the top result still leave a question unanswered?',
      '什么时候排名第一的资料也回答不了问题？',
    ),
    t('Question', '提问'),
    t('Next question', '换个问题'),
    'rag',
    t('Read about RAG', '了解检索增强生成'),
  ),
  item(
    'chance',
    1,
    10,
    t('Bayes’ rule', '贝叶斯法则'),
    t(
      'A filter flags a message. How likely is it to be spam?',
      '过滤器标出了一封邮件。它有多大可能是垃圾邮件？',
    ),
    t('Base rate', '基础比例'),
    t('Raise base rate', '提高基础比例'),
    'bayes-theorem',
    t('Read about Bayes', '了解贝叶斯定理'),
  ),
  item(
    'optimizers',
    0,
    12,
    t('Optimizers', '优化器'),
    t(
      'Can a larger learning rate make the first step worse?',
      '加大学习率，第一步会不会走得更糟？',
    ),
    t('Update', '更新'),
    t('Update both', '同时更新'),
    'momentum',
    t('Read about momentum', '了解动量法'),
  ),
];
export type Demo = (typeof demos)[number];
export function demoFromUrl(params: URLSearchParams) {
  const active = demos.findIndex((d) => d.id === params.get('demo'));
  const index = Math.max(0, active);
  const demo = demos[index]!;
  const frame = params.get('frame');
  const at =
    frame !== null && /^\d{1,2}$/.test(frame) && +frame <= demo.end ? Number(frame) : demo.start;
  return { index, at };
}
const relatedTerms: Record<string, string> = {
  'train-gpt': 'Adam 交叉熵 过拟合 大语言模型 LLM next token training',
  'kv-cache': 'GQA MHA MQA MLA KVCache K V memory 键值缓存 查询头',
  'code-review': 'debug exception test AI coding 调试 代码 测试 错误',
  transformer: 'QKV attention mask heads 自注意力 掩码 注意力头',
  backpropagation: 'backprop BP autograd 梯度 链式法则 反传',
  convolution: 'CNN convnet 图像 像素 计算机视觉 卷积神经网络',
  memory: 'LSTM RNN GRU 循环 门控',
  classic: 'ML kNN K-means SVM clustering decision tree 聚类 决策树 最近邻 支持向量机',
  search: 'A* BFS DFS Alpha Beta minimax MCTS 对弈 搜索 剪枝',
  rewards: 'RL Q-learning SARSA reinforcement 策略 奖励 回报',
  generate: 'DDPM diffusion VAE GAN 降噪 去噪',
  retrieval: 'RAG Agent LLM vector search embedding retrieval 向量 语义 工具 智能体',
  chance: 'Bayes HMM hidden Markov network probability 贝叶斯 概率 条件概率 马尔可夫',
  optimizers:
    'Adam SGD learning rate momentum L1 L2 optimisation optimization 动量 梯度下降 学习率',
};
export function matchesDemo(demo: Demo, query: string) {
  const { title, full, topic, question } = demo;
  const contents = [
    title.en,
    title.zh,
    question.en,
    question.zh,
    full.title.en,
    full.title.zh,
    full.description.en,
    full.description.zh,
    topic,
    relatedTerms[demo.id],
    ...full.topics,
  ]
    .join(' ')
    .replace(/[-_]/g, ' ')
    .toLowerCase();
  return query
    .toLowerCase()
    .trim()
    .split(/[\s_-]+/)
    .every((term) => contents.includes(term));
}

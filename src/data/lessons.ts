import type { Locale } from '../lib/types';

/** The from-zero course, in order. A lesson is published once its MDX file exists in both languages. */
type Text = Record<Locale, string>;
export interface LessonMeta {
  id: string;
  title: Text;
  /** Encyclopedia articles for readers who want more. */
  topics: string[];
  /** Ids from courses.json. */
  courses?: string[];
}
export interface LessonPart {
  id: string;
  title: Text;
  goal: Text;
  lessons: LessonMeta[];
}
const l = (
  id: string,
  zh: string,
  en: string,
  topics: string[] = [],
  courses: string[] = [],
): LessonMeta => ({
  id,
  title: { zh, en },
  topics,
  courses,
});

export const moduleTitle: Record<string, Text> = {
  start: { en: 'Start here', zh: '从这里开始' },
  code: { en: 'Python', zh: 'Python 编程' },
  math: { en: 'Math', zh: '数学基础' },
  learning: { en: 'Learning', zh: '机器学习' },
  networks: { en: 'Neural networks', zh: '神经网络' },
  llm: { en: 'Language models', zh: '语言模型' },
};

export const parts: LessonPart[] = [
  {
    id: 'start',
    title: { zh: '出发', en: 'Start here' },
    goal: {
      zh: '亲手“训练”一次，知道学习是什么意思。',
      en: 'Train something by hand and see what learning means.',
    },
    lessons: [
      l(
        'what-ai-does',
        'AI 到底在做什么',
        'What AI actually does',
        ['gradient-descent'],
        ['google-mlcc'],
      ),
    ],
  },
  {
    id: 'code',
    title: { zh: '代码基础', en: 'Code' },
    goal: { zh: '能读懂、改动并运行一段 Python。', en: 'Read, change and run a piece of Python.' },
    lessons: [
      l('first-code', '第一行代码', 'Your first line of code', ['python-ai'], ['harvard-cs50-ai']),
      l('variables', '变量：给数值起名字', 'Variables: giving values a name', ['python-ai']),
      l('lists', '列表：一次放很多数', 'Lists: many values at once', ['python-ai']),
      l('decisions', '如果……就……', 'If this, then that', ['python-ai']),
      l('loops', '循环：让电脑重复干活', 'Loops: let the computer repeat', ['python-ai']),
      l('functions', '函数：把步骤装进盒子', 'Functions: steps in a box', ['python-ai']),
      l('counting-words', '字典：数一数每个词', 'Dictionaries: counting words', ['python-ai']),
      l('errors', '报错不可怕', 'Reading error messages', ['python-ai']),
      l('numpy', 'NumPy：整排一起算', 'NumPy: whole rows at once', [
        'numpy-arrays',
        'vectorization',
      ]),
    ],
  },
  {
    id: 'math',
    title: { zh: '数学基础', en: 'Math' },
    goal: {
      zh: '只学后面真正会用到的数学，每个都能画出来。',
      en: 'Only the math used later, and all of it as pictures.',
    },
    lessons: [
      l('functions-graphs', '函数就是一台机器', 'A function is a machine', ['python-ai']),
      l('slope', '斜率：变化有多快', 'Slope: how fast things change', ['derivatives']),
      l('derivatives', '导数：某一点的斜率', 'Derivatives: slope at one point', ['derivatives']),
      l('chain-rule', '链式法则：一环扣一环', 'The chain rule: one change causes the next', [
        'chain-rule',
      ]),
      l('many-knobs', '梯度：同时拧很多旋钮', 'Gradients: many knobs at once', [
        'partial-derivatives',
      ]),
      l('vectors', '向量：一串有顺序的数', 'Vectors: numbers in order', ['scalars-vectors']),
      l('dot-product', '点积：两串数有多像', 'Dot product: how alike are two lists', [
        'inner-products',
      ]),
      l('matrices', '矩阵：一次算很多点积', 'Matrices: many dot products at once', [
        'matrix-multiplication',
      ]),
      l('exp-log', '指数与对数', 'Exponentials and logarithms', ['softmax']),
      l('probability', '概率：用数字表示把握', 'Probability: putting a number on chance', [
        'conditional-probability',
      ]),
    ],
  },
  {
    id: 'learning',
    title: { zh: '机器怎样学习', en: 'How machines learn' },
    goal: { zh: '从头写出一个会自己改进的模型。', en: 'Write a model that improves itself.' },
    lessons: [
      l('fit-a-line', '从数据里找一条线', 'Finding a line in data', ['loss-functions']),
      l('loss', '损失：错得有多离谱', 'Loss: how wrong are we', ['mean-squared-error']),
      l('gradient-descent', '梯度下降：往低处走', 'Gradient descent: walking downhill', [
        'gradient-descent',
      ]),
      l('yes-or-no', '回答是或否', 'Answering yes or no', ['sigmoid-tanh', 'binary-cross-entropy']),
      l('softmax', 'Softmax：从多个答案里选', 'Softmax: choosing among many', ['softmax']),
      l('overfitting', '背答案不算学会', 'Memorising is not learning', [
        'early-stopping',
        'model-evaluation',
      ]),
    ],
  },
  {
    id: 'networks',
    title: { zh: '神经网络架构', en: 'Neural network architecture' },
    goal: {
      zh: '看懂网络由哪些零件组成，各自有什么用。',
      en: 'Know the parts of a network and what each is for.',
    },
    lessons: [
      l('neuron', '一个神经元', 'One neuron', ['artificial-neuron']),
      l('activation', '为什么要拐个弯', 'Why a network needs a bend', [
        'activation-functions',
        'relu',
      ]),
      l('layers', '把神经元叠成层', 'Stacking neurons into layers', ['multilayer-perceptron']),
      l('backprop', '反向传播：谁该负责', 'Backpropagation: who is responsible', [
        'backpropagation',
      ]),
      l('training-loop', '完整的训练循环', 'The full training loop', [
        'epochs-steps',
        'minibatches',
      ]),
      l('images', '卷积：怎样看图片', 'Convolution: how to look at a picture', [
        'convolution',
        'pooling',
      ]),
      l('sequences', '循环网络：怎样读句子', 'Recurrent networks: how to read in order', [
        'rnn',
        'lstm',
      ]),
    ],
  },
  {
    id: 'llm',
    title: { zh: '大语言模型', en: 'Large language models' },
    goal: {
      zh: '看懂 Transformer 里的每个数字，知道聊天助手怎么来的。',
      en: 'Read every number in a Transformer and know how a chat assistant is made.',
    },
    lessons: [
      l('next-word', '语言模型：猜下一个词', 'Language models: guess the next word', [
        'next-token-prediction',
      ]),
      l('tokens', 'Token：把文字切开', 'Tokens: cutting up text', [
        'tokenization',
        'tokenizer-bpe',
      ]),
      l('embeddings', '嵌入：把词变成数', 'Embeddings: turning words into numbers', [
        'embedding-layers',
      ]),
      l('attention', '注意力：该看哪些词', 'Attention: which words to look at', ['self-attention']),
      l('qkv', 'Q、K、V 是什么', 'What Q, K and V are', ['self-attention', 'multihead-attention']),
      l('no-peeking', '不许偷看后文', 'No looking ahead', [
        'causal-masking',
        'positional-encoding',
      ]),
      l('transformer-block', '拼出一个 Transformer', 'Assembling a Transformer', [
        'transformer',
        'residual-connections',
        'layer-normalization',
      ]),
      l('sampling', '温度：稳妥还是大胆', 'Temperature: safe or bold', [
        'sampling-temperature',
        'top-k-top-p',
      ]),
      l('train-tiny-gpt', '训练一个小 GPT', 'Training a tiny GPT', ['transformer']),
      l('chat-assistant', '从续写到聊天助手', 'From autocomplete to assistant', [
        'chain-of-thought',
      ]),
      l('using-llms', '检索、工具与智能体', 'Retrieval, tools and agents', [
        'vector-databases',
        'function-calling',
      ]),
      l('limits', '它为什么会胡说', 'Why it makes things up', [
        'llm-hallucinations',
        'responsible-ai',
      ]),
    ],
  },
];
export const lessonOrder = parts.flatMap((part) =>
  part.lessons.map((lesson) => ({ part, lesson })),
);

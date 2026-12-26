import type { LearningPath } from '../lib/types';
export const paths: LearningPath[] = [
  {
    id: 'foundations',
    title: {
      zh: '看懂 AI',
      en: 'Understand AI',
    },
    description: {
      zh: '读一份早期提案，跟着模型学几个例子，再查一条听起来很靠谱的回答。',
      en: 'Read an early proposal, see a model learn from examples and check a convincing answer.',
    },
    prerequisites: {
      zh: '会算百分比就够了，无需写代码。',
      en: 'Basic percentages. No coding required.',
    },
    stages: [
      {
        title: {
          zh: 'AI 从哪里来',
          en: 'Where AI came from',
        },
        topics: ['ai-origins', 'turing-test', 'symbolic-connectionist-debate'],
        task: {
          zh: '选一条 AI 新闻，把事实、看法和宣传分开。找一份原始资料支持其中一句，标出还缺什么证据。',
          en: 'Mark facts, opinions and advertising in a news story. Find a source for one claim and name the evidence still missing.',
        },
      },
      {
        title: {
          zh: '机器怎样从例子中学习',
          en: 'How machines learn',
        },
        topics: ['bayes-theorem', 'decision-trees', 'model-evaluation'],
        task: {
          zh: '把十道题分给训练、挑模型和最后测试三个环节。解释为什么根据最后的成绩调了模型后，就得另找新题。',
          en: 'Divide ten examples among training, selection and a final test. Explain why tuning on the final score uses up your fresh test.',
        },
      },
      {
        title: {
          zh: '模型会犯哪些错',
          en: 'When a model gets it wrong',
        },
        topics: ['transformer', 'diffusion-models', 'llm-hallucinations', 'responsible-ai'],
        task: {
          zh: '任选一个 AI 工具，说出它读什么、给出什么、会怎样出错，以及你怎样核对。',
          en: 'Choose an AI tool. Show what goes in, what comes out, one way it can go wrong and how you’d check the result.',
        },
      },
    ],
  },
  {
    id: 'mathematics',
    title: {
      zh: '数学与算法',
      en: 'Math & algorithms',
    },
    description: {
      zh: '从算一张订单的总价开始，接着求一次梯度，最后给机器人的下一步估价。',
      en: 'Price a shopping basket, trace a gradient and estimate what a robot’s next move is worth.',
    },
    prerequisites: {
      zh: '会解 2x + 3 = 11 这样的方程。Python 可以边做边学。',
      en: 'You can solve 2x + 3 = 11. Pick up some Python along the way.',
    },
    stages: [
      {
        title: {
          zh: '从一张小表开始',
          en: 'Start with a tiny table',
        },
        topics: [
          'scalars-vectors',
          'matrix-multiplication',
          'inner-products',
          'norms',
          'partial-derivatives',
          'chain-rule',
          'conditional-probability',
          'bayes-theorem',
        ],
        task: {
          zh: '用纸笔算出两张小数字表相乘的结果、一条曲线在某点的坡度，以及一个“已知……时”的概率。',
          en: 'Multiply two small tables on paper. Find the slope at one point on a curve and work out one conditional probability.',
        },
      },
      {
        title: {
          zh: '搜索和学习',
          en: 'Search and learning',
        },
        topics: ['a-star', 'decision-trees', 'gradient-descent', 'backpropagation'],
        task: {
          zh: '给 A* 两种不同的提示，分别数一数它展开了多少个节点。再对同一输入做正反两次微调，核对导数。',
          en: 'Compare two A* runs with different hints. Count the nodes each expands. Check a derivative by nudging the same input in both directions.',
        },
      },
      {
        title: {
          zh: '拆开今天的模型',
          en: 'Take today’s models apart',
        },
        topics: ['convolution', 'transformer', 'diffusion-models', 'q-learning'],
        task: {
          zh: '运行一个小模型，跟着一个数从头走到尾，再找出一个会让它出错的输入。',
          en: 'Run a small model. Follow one number from input to output, then find an input that trips it up.',
        },
      },
    ],
  },
  {
    id: 'engineering',
    title: {
      zh: '工程实践',
      en: 'Engineering',
    },
    description: {
      zh: '从一次靠得住的实验开始，做成别人能用的程序，再让它一直好好运行。',
      en: 'Start with an experiment you can trust, turn it into a program others can use, and keep it running well.',
    },
    prerequisites: {
      zh: '读得懂 Python，知道“猜类别”和“猜数字”的区别。',
      en: 'You can read Python and tell a classification task from a regression task.',
    },
    stages: [
      {
        title: {
          zh: '做一次信得过的实验',
          en: 'A trustworthy experiment',
        },
        topics: ['model-evaluation', 'data-leakage', 'train-test-splits', 'experiment-tracking'],
        task: {
          zh: '记录数据划分、随机种子和运行命令。请同伴重跑，核对结果，并证明测试样本没有混进训练集。',
          en: 'Record the split, seed and command. Have someone reproduce the score and verify that test examples stayed out of training.',
        },
      },
      {
        title: {
          zh: '做一个应用',
          en: 'Build an application',
        },
        topics: ['retrieval-metrics', 'rag', 'model-serving', 'ml-testing'],
        task: {
          zh: '报告答对的比例，找一条答错的例子，为它写一条自动测试。',
          en: 'Report the fraction of answers it gets right. Pick a mistake and write an automated test for it.',
        },
      },
      {
        title: {
          zh: '让它一直好用',
          en: 'Keep it working',
        },
        topics: ['ml-monitoring', 'data-drift', 'ai-cost-models', 'model-rollback'],
        task: {
          zh: '写清上线条件、每天要看的指标和回滚阈值。给出一组会触发回滚的数据。',
          en: 'Write down launch criteria, daily metrics and a rollback threshold. Give an example that would trigger a rollback.',
        },
      },
    ],
  },
  {
    id: 'research',
    title: {
      zh: '研究入门',
      en: 'Research',
    },
    description: {
      zh: '读懂论文到底证明了什么，看出实验的漏洞，再提出一个能被检验的新问题。',
      en: 'See what a paper really shows, spot the holes in an experiment, then ask a new question that can be tested.',
    },
    prerequisites: {
      zh: '大学一二年级的线性代数、概率和微积分，并且自己训练过模型。',
      en: 'First-year linear algebra, probability and calculus. You’ve trained a model yourself.',
    },
    stages: [
      {
        title: {
          zh: '弄懂一个方法',
          en: 'Understand a method',
        },
        topics: ['backpropagation', 'transformer', 'diffusion-models', 'q-learning'],
        task: {
          zh: '合上论文，从定义出发自己推出它的主要公式。',
          en: 'Close the paper and derive its main equation from the definitions.',
        },
      },
      {
        title: {
          zh: '检查证据',
          en: 'Check the evidence',
        },
        topics: ['ablation-studies', 'benchmark-contamination', 'effect-sizes', 'reproducibility'],
        task: {
          zh: '找出论文的对照基线，检查比较是否公平、结果是否靠运气、考题是否泄漏。',
          en: 'Identify the baseline. Check for an unfair comparison, a lucky run and leaked test examples.',
        },
      },
      {
        title: {
          zh: '提出自己的问题',
          en: 'Ask your own question',
        },
        topics: ['causal-inference', 'out-of-distribution', 'ai-open-problems'],
        task: {
          zh: '写一页研究计划，列出预测、能推翻预测的结果、所需资源和停止条件。',
          en: 'Write a one-page proposal. Include your prediction, a result that would prove it wrong, a budget and a stopping rule.',
        },
      },
    ],
  },
];

export const pathStops = paths.flatMap((path) =>
  path.stages.map((stage, i) => ({
    id: path.id + '-' + (i + 1),
    title: stage.title,
    path: path.title,
    href: 'paths/?stop=' + (i + 1) + '#' + path.id,
  })),
);

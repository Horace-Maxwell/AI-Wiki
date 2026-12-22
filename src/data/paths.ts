import type { LearningPath } from '../lib/types';
export const paths: LearningPath[] = [
  {
    id: 'foundations',
    title: { zh: '看懂 AI', en: 'Understand AI' },
    description: {
      zh: '不写代码也能走完：AI 从哪里来，机器怎样从例子中学习，今天的模型会做什么、会在哪里出错。',
      en: 'No code needed: where AI came from, how a machine learns from examples, what today’s models can do and where they fail.',
    },
    prerequisites: {
      zh: '什么都不用会。会算百分比就够了。',
      en: 'Nothing. If you can work out a percentage, you are ready.',
    },
    stages: [
      {
        title: { zh: 'AI 从哪里来', en: 'Where AI came from' },
        topics: ['ai-origins', 'turing-test', 'symbolic-connectionist-debate'],
        task: {
          zh: '读一条 AI 新闻，能分清哪句是事实，哪句是看法，哪句只是宣传。',
          en: 'read a news story about AI and tell the facts from the opinions and the advertising.',
        },
      },
      {
        title: { zh: '机器怎样从例子中学习', en: 'How a machine learns from examples' },
        topics: ['bayes-theorem', 'decision-trees', 'model-evaluation'],
        task: {
          zh: '向朋友讲清楚：为什么要把一部分例子藏起来，留到最后考试用。',
          en: 'tell a friend why some examples must be hidden from the machine until the final test.',
        },
      },
      {
        title: { zh: '今天的模型，和它们会犯的错', en: 'Today’s models and their mistakes' },
        topics: ['transformer', 'diffusion-models', 'llm-hallucinations', 'responsible-ai'],
        task: {
          zh: '任选一个 AI 工具，说出它读什么、给出什么、会怎样出错，以及你怎样核对。',
          en: 'take any AI tool and say what goes in, what comes out, how it can go wrong and how you would check.',
        },
      },
    ],
  },
  {
    id: 'mathematics',
    title: { zh: '懂它的数学', en: 'Know the math inside' },
    description: {
      zh: '把“大概明白”变成“能自己算出来”：先学几样数学工具，再用它们拆开模型。',
      en: 'Go from “I roughly get it” to “I can work it out”: a few math tools first, then use them to take models apart.',
    },
    prerequisites: {
      zh: '会解 2x + 3 = 11 这样的方程；一边走一边学点 Python。',
      en: 'You can solve 2x + 3 = 11. Pick up some Python along the way.',
    },
    stages: [
      {
        title: { zh: '几样数学工具', en: 'A few math tools' },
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
          en: 'work out with pen and paper: two small tables multiplied, the slope of a curve at a point, and a chance “given that…”.',
        },
      },
      {
        title: { zh: '从写规则到自己变好', en: 'From written rules to learning' },
        topics: ['a-star', 'decision-trees', 'gradient-descent', 'backpropagation'],
        task: {
          zh: '说出有提示的搜索为什么少走弯路；把一个数稍微改一点，验证你算的坡度对不对。',
          en: 'say why a search with a hint takes fewer detours, and check a slope you worked out by nudging one number a little.',
        },
      },
      {
        title: { zh: '拆开今天的模型', en: 'Take today’s models apart' },
        topics: ['convolution', 'transformer', 'diffusion-models', 'q-learning'],
        task: {
          zh: '运行一个小模型，跟着一个数从头走到尾，再找出一个会让它出错的输入。',
          en: 'run a small model, follow one number from start to end, and find an input that breaks it.',
        },
      },
    ],
  },
  {
    id: 'engineering',
    title: { zh: '做出能用的东西', en: 'Build something that works' },
    description: {
      zh: '从一次靠得住的实验开始，做成别人能用的程序，再让它一直好好运行。',
      en: 'Start with an experiment you can trust, turn it into a program others can use, and keep it running well.',
    },
    prerequisites: {
      zh: '读得懂 Python；知道“猜类别”和“猜数字”的区别。学完本站课程就够了。',
      en: 'You can read Python and know the difference between guessing a label and guessing a number. The lessons here are enough.',
    },
    stages: [
      {
        title: { zh: '做一次信得过的实验', en: 'Run an experiment you can trust' },
        topics: ['model-evaluation', 'data-leakage', 'train-test-splits', 'experiment-tracking'],
        task: {
          zh: '别人用你的代码能得到同样的结果，而且考试题没有混进练习题。',
          en: 'hand your code to someone else, they get the same result, and no test question was in the practice data.',
        },
      },
      {
        title: { zh: '做一个应用', en: 'Build an application' },
        topics: ['retrieval-metrics', 'rag', 'model-serving', 'ml-testing'],
        task: {
          zh: '拿出三样东西：它答对多少，它答错的例子，以及一套自动检查。',
          en: 'show three things: how often it is right, examples where it is wrong, and tests that run by themselves.',
        },
      },
      {
        title: { zh: '让它一直好用', en: 'Keep it working' },
        topics: ['ml-monitoring', 'data-drift', 'ai-cost-models', 'model-rollback'],
        task: {
          zh: '上线之前写下：什么情况才能上线，每天看哪几个数，坏到什么程度就退回旧版。',
          en: 'write down before launch: when it may go live, which numbers you watch, and when you go back to the old version.',
        },
      },
    ],
  },
  {
    id: 'research',
    title: { zh: '学会做研究', en: 'Do research' },
    description: {
      zh: '读懂论文到底证明了什么，看出实验的漏洞，再提出一个能被检验的新问题。',
      en: 'See what a paper really shows, spot the holes in an experiment, then ask a new question that can be tested.',
    },
    prerequisites: {
      zh: '大学一二年级的线性代数、概率和微积分，并且自己训练过模型。',
      en: 'First-year university linear algebra, probability and calculus, and you have trained a model yourself.',
    },
    stages: [
      {
        title: { zh: '弄懂一个方法', en: 'Understand a method' },
        topics: ['backpropagation', 'transformer', 'diffusion-models', 'q-learning'],
        task: {
          zh: '合上论文，从定义出发自己推出它的主要公式。',
          en: 'close the paper and derive its main formula yourself, starting from the definitions.',
        },
      },
      {
        title: { zh: '检查证据', en: 'Check the evidence' },
        topics: ['ablation-studies', 'benchmark-contamination', 'effect-sizes', 'reproducibility'],
        task: {
          zh: '对一篇论文问四个问题：和谁比，比得公平吗，是不是运气，考题有没有提前泄漏。',
          en: 'ask four things of a paper: compared with what, was it fair, could it be luck, and had the test leaked?',
        },
      },
      {
        title: { zh: '提出自己的问题', en: 'Ask your own question' },
        topics: ['causal-inference', 'out-of-distribution', 'ai-open-problems'],
        task: {
          zh: '用一页纸写下：你猜会怎样，什么结果会证明你错了，要花多少资源，什么时候该停。',
          en: 'write on one page: your guess, the result that would prove you wrong, what it costs and when you will stop.',
        },
      },
    ],
  },
];

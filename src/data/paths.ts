import type { LearningPath } from '../lib/types';
export const paths: LearningPath[] = [
  {
    id: 'foundations',
    title: { zh: '零基础通识', en: 'Foundations for everyone' },
    description: {
      zh: '先建立历史、概念与判断力，再逐步进入数学和代码。',
      en: 'Build historical context and sound judgment before moving into mathematics and code.',
    },
    prerequisites: {
      zh: '无需编程基础；愿意画图和计算简单比例。',
      en: 'No programming required; willingness to sketch and calculate simple ratios.',
    },
    stages: [
      {
        title: { zh: '理解 AI 从何而来', en: 'Understand where AI came from' },
        topics: ['ai-origins', 'turing-test', 'symbolic-connectionist-debate'],
        task: {
          zh: '区分历史事实、解释和能力声明。',
          en: 'Separate historical facts, interpretations, and capability claims.',
        },
      },
      {
        title: { zh: '理解如何从数据中学习', en: 'Understand learning from data' },
        topics: ['bayes-theorem', 'decision-trees', 'model-evaluation'],
        task: {
          zh: '手算一个后验，解释过拟合和测试集的用途。',
          en: 'Calculate a posterior and explain overfitting and the purpose of a test set.',
        },
      },
      {
        title: { zh: '理解现代模型与边界', en: 'Understand modern models and limitations' },
        topics: ['transformer', 'diffusion-models', 'llm-hallucinations', 'responsible-ai'],
        task: {
          zh: '解释一个模型的输入、输出、失败模式和验证方法。',
          en: 'Explain a model’s inputs, outputs, failure modes, and verification methods.',
        },
      },
    ],
  },
  {
    id: 'mathematics',
    title: { zh: '数学与算法', en: 'Mathematics & algorithms' },
    description: {
      zh: '把直觉写成数学，用小规模实现验证推导。',
      en: 'Translate intuition into mathematics and verify derivations with small implementations.',
    },
    prerequisites: {
      zh: '高中代数；建议同时学习 Python 与 NumPy。',
      en: 'High-school algebra; learn Python and NumPy alongside this path.',
    },
    stages: [
      {
        title: { zh: '数学工具箱', en: 'Build a mathematical toolkit' },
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
          zh: '手算矩阵乘法、梯度和条件概率。',
          en: 'Compute matrix products, gradients, and conditional probabilities by hand.',
        },
      },
      {
        title: { zh: '从规则到优化', en: 'From rules to optimization' },
        topics: ['a-star', 'decision-trees', 'gradient-descent', 'backpropagation'],
        task: {
          zh: '比较 A* 与无启发式搜索；用有限差分检查梯度。',
          en: 'Compare A* with uninformed search and check gradients using finite differences.',
        },
      },
      {
        title: { zh: '组合现代模型', en: 'Compose modern models' },
        topics: ['convolution', 'transformer', 'diffusion-models', 'q-learning'],
        task: {
          zh: '解释模型假设，复现小规模计算，并报告失败边界。',
          en: 'Explain assumptions, reproduce small computations, and report failure boundaries.',
        },
      },
    ],
  },
  {
    id: 'engineering',
    title: { zh: '工程实践', en: 'Engineering practice' },
    description: {
      zh: '从可靠基线、数据和评测开始，走向部署与运行。',
      en: 'Start with reliable baselines, data, and evaluation, then move to deployment and operation.',
    },
    prerequisites: {
      zh: '能阅读 Python；理解基本分类与回归。',
      en: 'Ability to read Python and understand basic classification and regression.',
    },
    stages: [
      {
        title: { zh: '建立可信实验', en: 'Build trustworthy experiments' },
        topics: ['model-evaluation', 'data-leakage', 'train-test-splits', 'experiment-tracking'],
        task: {
          zh: '完成一次可重跑、无数据泄漏的基线实验。',
          en: 'Complete a rerunnable baseline experiment without data leakage.',
        },
      },
      {
        title: { zh: '构建应用', en: 'Build an application' },
        topics: ['retrieval-metrics', 'rag', 'model-serving', 'ml-testing'],
        task: {
          zh: '给出离线指标、失败案例和服务接口测试。',
          en: 'Provide offline metrics, failure cases, and service-interface tests.',
        },
      },
      {
        title: { zh: '运行与迭代', en: 'Operate and improve' },
        topics: ['ml-monitoring', 'data-drift', 'ai-cost-models', 'model-rollback'],
        task: {
          zh: '定义上线判据、监控和回滚条件。',
          en: 'Define launch criteria, monitoring, and rollback conditions.',
        },
      },
    ],
  },
  {
    id: 'research',
    title: { zh: '研究入门', en: 'Beginning research' },
    description: {
      zh: '读懂论文的主张、实验与局限，设计可证伪的问题。',
      en: 'Read claims, experiments, and limitations critically, then formulate falsifiable questions.',
    },
    prerequisites: {
      zh: '大学线性代数、概率和微积分；能运行学习算法。',
      en: 'Undergraduate linear algebra, probability, calculus, and experience running learning algorithms.',
    },
    stages: [
      {
        title: { zh: '理解方法', en: 'Understand the method' },
        topics: ['backpropagation', 'transformer', 'diffusion-models', 'q-learning'],
        task: {
          zh: '从定义出发推导核心公式，不依赖论文结论。',
          en: 'Derive a core equation from definitions rather than relying on the paper’s conclusion.',
        },
      },
      {
        title: { zh: '检验证据', en: 'Evaluate the evidence' },
        topics: ['ablation-studies', 'benchmark-contamination', 'effect-sizes', 'reproducibility'],
        task: {
          zh: '审查基线、公平比较、方差和数据污染。',
          en: 'Audit baselines, fair comparisons, variance, and data contamination.',
        },
      },
      {
        title: { zh: '提出研究问题', en: 'Formulate a research question' },
        topics: ['causal-inference', 'out-of-distribution', 'ai-open-problems'],
        task: {
          zh: '写出假设、反例、资源预算与停止条件。',
          en: 'State a hypothesis, counterexample, resource budget, and stopping condition.',
        },
      },
    ],
  },
];

import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'latent-dirichlet-allocation',
  edition: 'JMLR 2003',
  question: t(
    'Can a newspaper article be about both baseball and money?',
    '同一篇报道能同时谈棒球和钱吗？',
  ),
  baseline: t(
    'A report about a team’s payroll may use both sports vocabulary and finance vocabulary. A model assigning one topic to the whole document has to choose. Latent Dirichlet allocation (LDA) draws a topic mixture for the article and a topic for each token.',
    '一篇讲球队薪资的报道可能既有体育词汇又有财经词汇。每篇只分配一个主题的模型必须二选一。潜在狄利克雷分配（LDA）为整篇文章抽取主题比例，再逐个词元抽取主题。',
  ),
  mechanism: t(
    'Draw document proportions θ from a Dirichlet prior with parameter α. For each position sample topic z from θ and then word w from that topic’s row of probability matrix β. Summing over the unobserved topic gives a mixture for one word. For a new document integrate over θ. The coupled posterior motivates approximate variational inference.',
    '用参数为 α 的狄利克雷先验抽取文档比例 θ。每个位置先从 θ 抽主题 z，再从概率矩阵 β 中该主题对应的行抽词 w。对未观测的主题求和就得到单个词的混合分布。新文档还要对 θ 积分。由于后验变量耦合，论文采用近似变分推断。',
  ),
  formula: String.raw`\begin{aligned}\theta&\sim{\rm Dir}(\alpha),\qquad z_n\sim{\rm Cat}(\theta)\\p(w_n=v\mid\theta)&=\sum_k\theta_k\beta_{kv}\\p(w\mid\alpha,\beta)&=\int p(\theta\mid\alpha)\prod_n\sum_k\theta_k\beta_{k,w_n}\,d\theta\end{aligned}`,
  walk: t(
    'Let the sports weight be 0.7. The word salary has probability 0.02 under sports and 0.12 under finance. Its total probability is 0.014 + 0.036 = 0.05. Given the word and these proportions, finance gets posterior responsibility 0.036/0.05 = 0.72 despite its smaller document share.',
    '体育权重为 0.7。“薪资”在体育下概率为 0.02，在财经下为 0.12。总概率为 0.014 + 0.036 = 0.05。给定这个词和比例，财经的后验责任为 0.036/0.05 = 0.72，尽管它占整篇的比例更小。',
  ),
  experiment: t(
    'Table 1 demonstrates overfitting of baseline models on Associated Press text. The plotted column belongs to probabilistic latent semantic indexing (pLSI). In Section 7.2 a separate Reuters experiment uses 8,000 documents and 15,818 word features. A 50-topic representation feeds a support vector classifier.',
    '表 1 展示基线模型在美联社文本上的过拟合。图中取的是概率潜在语义索引（pLSI）列。第 7.2 节另用 8,000 篇路透文档与 15,818 个词特征。50 主题表示交给支持向量分类器。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'What went wrong in the baseline as topics increased?',
      '主题增多后，基线出了什么问题？',
    ),
    metric: t('AP baseline perplexity', '美联社基线困惑度'),
    unit: '',
    precision: 0,
    direction: 'lower',
    rows: [
      [t('2 topics', '2 个主题'), 7052.0],
      [t('5 topics', '5 个主题'), 17588.0],
      [t('10 topics', '10 个主题'), 63800.0],
    ],
    pair: [0, 2],
    at: t(
      'Table 1, AP corpus, pLSI in the overfitting demonstration, first three rows',
      '表 1，美联社语料，过拟合演示中的 pLSI，取前三行',
    ),
  },
  interpretation: t(
    'The ten-topic baseline has about nine times the perplexity of the two-topic baseline. Tiny assigned probabilities can dominate log loss on new documents. The table diagnoses a baseline failure. It does not show LDA becoming worse with additional topics.',
    '十主题基线的困惑度约为两主题基线的九倍。新文档中极小的预测概率会主导对数损失。该表诊断基线问题，不能据此说 LDA 增加主题就变差。',
  ),
  caveat: t(
    'The model ignores word order and requires a topic count. Reuters topics were fitted using all documents without labels, so representation learning had access to the evaluation text. Test a strictly inductive workflow by fitting topics on training documents alone.',
    '模型忽略词序，还要指定主题数。路透实验在所有文档上无标签拟合主题，因此表示学习见过评测文本。若要严格检验对全新数据的归纳能力，可只在训练文档上拟合主题。',
  ),
  next: {
    title: 'Maximum Likelihood from Incomplete Data via the EM Algorithm',
    url: 'https://web.mit.edu/6.435/www/Dempster77.pdf',
    guide: 'maximum-likelihood-incomplete-data-em',
    where: t('EM for incomplete data, Section 3 on monotonicity', '缺失数据 EM，第 3 节的单调性'),
    lesson: t(
      'An exact E step would use the full conditional distribution. Variational EM optimizes a tractable lower bound with a restricted posterior family. Track that bound when checking improvement.',
      '精确 E 步使用完整条件分布。变分 EM 用受限的后验族优化可计算的下界。检查进展时要跟踪这一下界。',
    ),
  },
  checks: [
    [
      t(
        'Does the most common topic in a document explain every word best?',
        '文档中最常见的主题对每个词的解释都最好吗？',
      ),
      t(
        'No. The topic share and the word’s conditional frequency enter as a product. A distinctive word can reverse the ranking.',
        '不是。主题占比与词的条件频率相乘。有辨别力的词可以颠倒排名。',
      ),
    ],
    [
      t('What changes if you shuffle all words within one document?', '将文档内部的词打乱会怎样？'),
      t(
        'The bag-of-words likelihood is unchanged. The product over positions has the same factors in a different order.',
        '词袋似然不变。各位置乘积的因子相同，只换了顺序。',
      ),
    ],
  ],
  locations: t(
    'The generative model, variational inference, Table 1 on p. 19 and Section 7.2 on p. 20.',
    '生成模型、变分推断、第 19 页表 1 与第 20 页第 7.2 节。',
  ),
  model: trace(
    'experiment',
    t('Which topic explains the word salary?', '“薪资”一词更可能来自哪个主题？'),
    t('Sports share', '体育占比'),
    t(
      'Keep the word likelihoods at 0.02 for sports and 0.12 for finance. Vary sports share. The final value is the conditional probability of finance for this token.',
      '固定词似然，体育为 0.02，财经为 0.12。改变体育占比。最终值是这个词元来自财经的条件概率。',
    ),
    7,
    [0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95],
    {
      label: t('Sports mass', '体育质量'),
      tex: String.raw`0.02\cdot @x`,
      compute: (x) => 0.02 * x,
    },
    {
      label: t('Finance mass', '财经质量'),
      tex: String.raw`0.12(1-@x)`,
      compute: (x, _a) => 0.12 * (1 - x),
    },
    {
      label: t('Finance posterior', '财经后验'),
      tex: String.raw`\frac{@b}{@a+@b}`,
      compute: (_x, a, b) => b / (a + b),
    },
  ),
} satisfies Review;

import { t, type Review } from './review';

export default {
  id: 'direct-preference-optimization',
  edition: 'arXiv 2305.18290v2',
  question: t(
    'Can a model learn from a choice if neither answer gets a score?',
    '两份答案都没打分，只选了更好的那份，模型能学到什么？',
  ),
  baseline: t(
    'Show a reader two summaries of the same post. They pick A. A common pipeline learns a reward model from many such votes, then uses reinforcement learning to improve a writer. DPO fits the writer on those pairs directly. It still needs the votes and a starting model.',
    '让读者看同一篇帖子的两份摘要，读者选了 A。常见做法是收集许多这样的选择，先拟合奖励模型，再用强化学习改进写摘要的模型。DPO 直接用这些配对训练写摘要的模型，仍然需要读者的选择和起始模型。',
  ),
  mechanism: t(
    'Call the chance of an answer under the current writer π and under a fixed reference π₀. For the same prompt, s measures the log change in that chance. Under a logistic model of pairwise choice and a penalty for drifting from the reference, the prompt-specific constant cancels between answers. The sigmoid σ turns the scaled gap into a preference probability.',
    '对同一个提示，π 是当前模型给一份答案的概率，π₀ 是固定参考模型给它的概率。s 衡量概率在对数尺度上改了多少。用逻辑函数描述两两偏好，再对偏离参考模型的行为加惩罚。比较两份答案时，只跟提示有关的常数相消。σ 把缩放后的分差转成偏好概率。',
  ),
  formula: String.raw`s(y)=\log\frac{\pi(y)}{\pi_0(y)},\quad \ell=-\log\sigma\big(\beta[s(A)-s(B)]\big)`,
  walk: t(
    'Suppose A doubles from 0.1 to 0.2 while B halves from 0.4 to 0.2. Other replies take the remaining probability. With β = 1 the gap is log 4, so σ gives 4/5 and the loss is −log 0.8 ≈ 0.223. A and B now have equal probability. What changed is their standing relative to the starting model.',
    '假设 A 从 0.1 翻到 0.2，B 从 0.4 减到 0.2，其他回答分走剩余概率。取 β = 1，分差为 log 4，σ 给出 4/5，损失为 −log 0.8 ≈ 0.223。此时 A 和 B 本身的概率相等。变的是它们相对起始模型的地位。',
  ),
  experiment: t(
    'The summarizers started from the same supervised GPT-J checkpoint and learned on Reddit TL;DR. For this task DPO used β = 0.5, batches of 64 and RMSprop. For a transfer test, the authors fed them news articles from the CNN/DailyMail test split. GPT-4 compared each output to a reference summary. The two temperatures control how much randomness enters generation.',
    '两种摘要模型从同一份监督微调后的 GPT-J 权重出发，在 Reddit TL;DR 上学习。该任务的 DPO 取 β = 0.5，批量为 64，使用 RMSprop。作者用 CNN/DailyMail 测试集的新闻检验迁移，让 GPT-4 把每份输出与参考摘要比较。两个温度控制生成时的随机程度。',
  ),
  comparison: {
    kind: 'reported',
    title: t('From forum posts to news', '从论坛帖子换到新闻'),
    metric: t('Win rate against the reference', '相对参考摘要的胜率'),
    unit: '',
    precision: 2,
    direction: 'higher',
    rows: [
      [t('PPO, T = 0', 'PPO，温度 0'), 0.26],
      [t('DPO, T = 0', 'DPO，温度 0'), 0.36],
      [t('PPO, T = 0.25', 'PPO，温度 0.25'), 0.23],
      [t('DPO, T = 0.25', 'DPO，温度 0.25'), 0.31],
    ],
    pair: [0, 1],
    at: t(
      'Table 1. The scale runs from 0 to 1. A change of 0.10 means ten percentage points. The two systems face the same reference, each in a separate comparison.',
      '表 1。胜率用 0 到 1 表示，相差 0.10 就是差十个百分点。两个系统分别与同一参考摘要比较。',
    ),
  },
  interpretation: t(
    'With temperature fixed at zero, DPO leads by 0.10. Both scores remain below half. On Reddit the same judge gave DPO about 61% against the reference. A separate head-to-head human test preferred DPO 58% of the time, with temperature 0.25 for DPO and 0 for PPO. These are three different questions.',
    '固定温度为零，DPO 领先 0.10，但两者的胜率都不到一半。回到 Reddit，同一裁判给 DPO 相对参考摘要的胜率约为 61%。另一次让人直接比较两种输出，58% 的时候人们选 DPO，两个模型的温度分别为 0.25 和 0。这三场比较问的都不同。',
  ),
  caveat: t(
    'The score is tied to a particular reference, the pairs in the dataset and the judge. A win could reflect preferred wording even when both summaries omit a key fact. For a factual task, check claims against the source in a separate evaluation.',
    '分数取决于参考模型、收集的配对和裁判。两份摘要都漏掉关键事实时，某份仍可能凭措辞取胜。若任务看重事实，要另做一次逐项对照原文的评测。',
  ),
  next: {
    title: 'SimPO: Simple Preference Optimization with a Reference-Free Reward',
    url: 'https://arxiv.org/pdf/2405.14734v1',
    where: t('Meng et al., 2024, §2.3', 'Meng 等，2024 年，第 2.3 节'),
    lesson: t(
      'SimPO replaces the reference ratio with the writer’s average log probability per token and adds a target margin. Try comparing a one-sentence answer with a paragraph and ask how the length normalization changes the score.',
      'SimPO 改用模型给每个词元的平均对数概率，省去参考概率比，另加目标间隔。比较一句话和一整段话，看看按长度归一化会怎样改变分数。',
    ),
  },
  checks: [
    [
      t(
        'At the starting checkpoint, what probability does the preference model give A?',
        '刚从参考权重开始时，偏好模型给 A 多大胜算？',
      ),
      t(
        'Both log ratios are zero, even when A is rarer. The predicted preference is 1/2 and the loss is log 2.',
        '即使 A 更罕见，两边对数比也都是零。预测偏好概率为 1/2，损失是 log 2。',
      ),
    ],
    [
      t('Could the loss fall while A itself gets less likely?', 'A 的概率变小，损失也能下降吗？'),
      t(
        'Yes. Let A fall to half its old probability and B to one quarter. Their relative ratio doubles, so the gap grows for a fixed reference and positive β.',
        '能。让 A 降到原来的一半，B 降到四分之一。两者的概率比翻倍，参考模型固定、β 为正时分差就变大。',
      ),
    ],
  ],
  locations: t(
    '§4, Eqs. 3–7 for the cancellation and loss. Figure 2, §§6.2–6.4 and Table 1 for the different judges, datasets and temperatures. Training settings on PDF p. 20.',
    '第 4 节式 3–7 给出常数消去过程和损失。裁判、数据集和温度见图 2、第 6.2–6.4 节与表 1。训练设置见 PDF 第 20 页。',
  ),
} satisfies Review;

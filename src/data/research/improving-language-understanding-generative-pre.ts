import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'improving-language-understanding-generative-pre',
  edition: 'OpenAI preprint, 2018',
  question: t('What does reading books buy a classifier?', '先读一遍书，能帮分类器多少？'),
  baseline: t(
    'A small labeled collection may contain only a few ways to express disagreement. Raw books offer many more examples of how language unfolds. This first GPT report separates learning to continue text from learning which label a particular task wants.',
    '小型标注集里表达反对的方式可能只有几种。未标注的书籍提供了更多语言展开的例子。第一篇 GPT 报告把学习续写与学习特定任务需要哪个标签分开。',
  ),
  mechanism: t(
    'A causal Transformer first maximizes the log probability of each token given earlier ones. At fine-tuning time serialize the task inputs, including delimiters, into a sequence. Map the last hidden state h to class scores using W. Update the pretrained parameters too. An optional auxiliary term keeps next-token prediction active on task text.',
    '因果 Transformer 先根据前文最大化各词元的对数概率。微调时将任务输入连同分隔符串成序列。用 W 将最后隐状态 h 映射为类别分数。预训练参数也一起更新。可另加辅助项，让模型在任务文本上继续预测下一词元。',
  ),
  formula: String.raw`\begin{aligned}L_1&=\sum_t\log p_\theta(u_t\mid u_{<t})\\p(y\mid x)&=\operatorname{softmax}(h_{\rm last}W)_y\\L_3&=L_2+\lambda L_1,\quad L_2=\sum_{(x,y)}\log p(y\mid x)\end{aligned}`,
  walk: t(
    'Suppose one labeled example has log probability −0.4 and its text contributes −2 to the language objective. At λ = 0.2, maximize −0.8. A minimization library would instead receive loss 0.8. More weight changes the gradients as well as the displayed number.',
    '设一个标注样本的对数概率为 −0.4，其文本给语言目标贡献 −2。λ = 0.2 时要最大化 −0.8。使用最小化的程序库则传入损失 0.8。增大权重既改变显示的数值也改变梯度。',
  ),
  experiment: t(
    'Table 3 reports 86.5% accuracy on Story Cloze versus 77.6% for the listed hidden coherence model. For a cleaner test of pretraining look at Table 5. It averages eight task scores, including correlations, F1 and accuracy. That mean has no single interpretation as a percentage correct.',
    '表 3 的故事结尾选择准确率为 86.5%，所列隐连贯性模型为 77.6%。若要更直接地检查预训练，看表 5。它平均八项任务的分数，包含相关系数、F1 和准确率。这个均值不能统一理解为答对的百分比。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Which training stage drives the average?', '哪个训练阶段对均分影响更大？'),
    metric: t('Unweighted task score', '任务分数算术平均'),
    unit: '',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('No pretraining', '无预训练'), 59.9],
      [t('No auxiliary LM', '无辅助语言目标'), 75.0],
      [t('Full Transformer', '完整 Transformer'), 74.7],
    ],
    pair: [0, 2],
    at: t(
      'Table 5, eight-task mean, Transformer rows only',
      '表 5，八任务均分，只取 Transformer 各行',
    ),
  },
  interpretation: t(
    'Starting without pretraining loses 14.8 points against the full model. Removing just the auxiliary objective raises the average by 0.3, even though MNLI drops from 81.8 to 81.1. A gain from pretraining does not imply a gain from continuing it during fine-tuning.',
    '相对完整模型，不预训练低 14.8 分。只去掉辅助目标，均分反而高 0.3，尽管 MNLI 从 81.8 降到 81.1。预训练有益并不能推出微调时继续做语言建模也有益。',
  ),
  caveat: t(
    'This study still fits supervised models for the tasks. Its mean weights each task equally and can hide large changes on a small subset. Compare task columns and training budgets before transferring a recipe.',
    '该研究仍需针对各任务训练监督模型。均值让每项任务等权，可能掩盖少数任务的大幅变化。迁移训练方法之前应比较各任务列与训练预算。',
  ),
  next: {
    title: 'Language Models are Unsupervised Multitask Learners',
    url: 'https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf',
    guide: 'language-models-are-unsupervised-multitask',
    where: t('GPT-2, Sections 3.3 and 3.5', 'GPT-2，第 3.3 与 3.5 节'),
    lesson: t(
      'Try presenting the task as a continuation with fixed model weights. Later zero-shot results change the evaluation protocol by removing the supervised update, while formatting decisions remain.',
      '尝试固定模型权重，把任务写成续写。后来的零样本结果去掉监督更新，改变了评测协议，但仍需决定输入格式。',
    ),
  },
  checks: [
    [
      t('Does setting λ to zero erase pretraining?', 'λ 设为零会抹掉预训练吗？'),
      t(
        'It removes the auxiliary gradient during fine-tuning. The starting weights can still come from the book corpus.',
        '它去掉微调时的辅助梯度。起始权重仍可来自书籍语料。',
      ),
    ],
    [
      t(
        'Why compare the same architecture with and without pretraining?',
        '为什么要让同一架构分别有无预训练？',
      ),
      t(
        'Otherwise a difference in the sequence model could explain a score change. Holding architecture fixed removes that particular alternative.',
        '否则序列模型本身的差异也能解释分数变化。固定架构就排除了这一项解释。',
      ),
    ],
  ],
  locations: t(
    'Section 3, Equation 5, Table 3 on p. 6 and ablation Table 5 on p. 8.',
    '第 3 节公式 5、第 6 页表 3 与第 8 页消融表 5。',
  ),
  model: trace(
    'experiment',
    t('What happens to the loss when the auxiliary term grows?', '辅助项变重时损失怎样变？'),
    t('Auxiliary weight λ', '辅助权重 λ'),
    t(
      'Hold log probabilities at −0.4 for labels and −2 for text. Convert the maximization objective to a loss. This arithmetic alone cannot predict accuracy after training.',
      '标签与文本的对数概率分别固定为 −0.4 和 −2。将最大化目标转为损失。单看算术无法预测训练后准确率。',
    ),
    2,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.75, 1.0],
    { label: t('Auxiliary term', '辅助项'), tex: String.raw`-2\cdot @x`, compute: (x) => -2 * x },
    { label: t('Objective', '目标值'), tex: String.raw`-0.4+@a`, compute: (_x, a) => -0.4 + a },
    { label: t('Loss', '损失'), tex: String.raw`-@b`, compute: (_x, _a, b) => -b },
  ),
} satisfies Review;

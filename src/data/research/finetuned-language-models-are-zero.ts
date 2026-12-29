import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'finetuned-language-models-are-zero',
  edition: 'arXiv 2109.01652v1',
  question: t(
    'When does a “zero-shot” model still need examples?',
    '“零样本”模型什么时候还需要例子？',
  ),
  baseline: t(
    '“A implies B” and “Given A, must B be true?” can encode the same task. A language model may find one format much easier to continue. FLAN trains on instructions for many tasks and asks whether a new kind of instruction works without a demonstration.',
    '“A 蕴含 B”和“已知 A，B 一定成立吗？”可以表达同一任务，语言模型却可能更容易续写其中一种。FLAN 用许多任务的指令训练，再问一种新任务能否不看示例就完成。',
  ),
  mechanism: t(
    'Group datasets by task type. Hold out a whole cluster, turn the other tasks into text input and output pairs with several templates, then update one decoder. In the training objective below, τ is the task, u the instruction template, x the example and y the target string. The loss sums prediction errors on target tokens. Repeating the holdout changes which tasks may contribute gradients.',
    '按任务类型给数据集分组。整组留出，把其他任务按多个模板改成文本输入输出对，训练同一个解码器。下式用 τ 表示任务，u 表示指令模板，x 表示样本，y 表示目标文本。损失累加目标词元的预测误差。换一组留出，就改变了哪些任务能贡献梯度。',
  ),
  formula: String.raw`L=\mathbb E_{\tau,u,x,y}\left[-\sum_t\log p_\theta(y_t\mid u(x),y_{<t})\right]`,
  walk: t(
    'Suppose a development set gives templates A and B scores of 76 and 80. Choose B before opening the test set. Test scores of 72 and 78 give a mean of 75 and a selected score of 78. If A later scores 84, the procedure still reports B at 78. Reporting 84 would use the test labels twice.',
    '假设开发集上模板 A、B 得分为 76 和 80。看测试集前先选 B。若测试分是 72、78，均值为 75，所选模板为 78。若换个场景，A 考到 84，程序仍应报告 B 的 78。改报 84 就让测试标签又参与了选择。',
  ),
  experiment: t(
    'For natural language inference the authors withhold the inference cluster. The 137-billion-parameter model must decide whether a hypothesis follows from a premise. On RTE, Table 1 gives a test mean across up to ten templates, a standard deviation of 7.9 points, and a separate score for the development winner. The 175-billion-parameter GPT-3 zero-shot result provides an external reference.',
    '自然语言推断实验留出整个推断任务组。1,370 亿参数的模型判断假设能否由前提推出。表 1 的 RTE 一列汇总了最多十种模板的测试结果，列出均值和 7.9 个百分点的标准差。作者还用开发集选出最佳模板，单列它的测试分数。1,750 亿参数 GPT-3 的零样本结果作为外部参照。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Does the wording policy change RTE accuracy?', '措辞选择怎样影响 RTE 准确率？'),
    metric: t('RTE accuracy', 'RTE 准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('GPT-3, zero-shot', 'GPT-3 零样本'), 58.9],
      [t('Base LM', '底座'), 73.3],
      [t('FLAN mean', 'FLAN 均值'), 78.3],
      [t('FLAN dev pick', 'FLAN 开发集优选'), 84.1],
    ],
    pair: [0, 3],
    at: t('Table 1, RTE test column, zero-shot rows', '表 1，RTE 测试列，零样本各行'),
  },
  interpretation: t(
    'FLAN’s mean exceeds its own base by 5 points. The selected template adds another 5.8 relative to the mean without changing the weights. A score obtained after selecting instructions answers a more specific question.',
    'FLAN 平均比自己的底座高 5 个百分点。权重不变，开发集优选模板又比均值高 5.8 个百分点。经过指令选择的分数回答的是一个条件更具体的问题。',
  ),
  caveat: t(
    'A held-out cluster does not rule out pretraining overlap. Section 4.2 finds worse held-out performance after instruction tuning at 8 billion parameters and below in this sweep. The large-model effect cannot simply be scaled down.',
    '留出任务组不能排除预训练重叠。第 4.2 节的规模实验里，80 亿参数及以下的模型做指令微调后，留出任务表现反而下降。大模型的收益无法直接按比例缩小。',
  ),
  next: {
    title: 'Language Models are Few-Shot Learners',
    url: 'https://arxiv.org/pdf/2005.14165v4',
    guide: 'language-models-are-few-shot',
    where: t('GPT-3, Table 3.8 and its caption', 'GPT-3 表 3.8 与表注'),
    lesson: t(
      'GPT-3’s few-shot SuperGLUE evaluation used 32 examples in the prompt. FLAN’s transfer experiment changes parameters on other tasks and then withholds demonstrations for the target task.',
      'GPT-3 的少样本 SuperGLUE 测试在提示里放 32 个例子。FLAN 在其他任务上更新参数，再对目标任务撤去示例。',
    ),
  },
  checks: [
    [
      t(
        'Is choosing a template on development data free of target labels?',
        '开发集选模板完全不用目标任务标签吗？',
      ),
      t(
        'No. The prediction prompt can contain zero examples while the choice of wording has already used labeled development data.',
        '用过。预测提示可以不含示例，但措辞选择已经用到带标签的开发数据。',
      ),
    ],
    [
      t('Why hold out a cluster rather than one dataset?', '为什么留出一类任务而非单个数据集？'),
      t(
        'Another dataset could teach the same input and output relation. Removing the family tests transfer across task types more directly.',
        '另一个数据集也可能教会同一输入输出关系。拿掉整类任务，更能检验跨类型迁移。',
      ),
    ],
  ],
  locations: t(
    'Sections 2–3 on templates and splits. Table 1 and Section 4.2, Figure 6.',
    '第 2–3 节的模板与划分，表 1，第 4.2 节图 6。',
  ),
  model: trace(
    'experiment',
    t('Can the chosen template lose to the average?', '优选模板会输给平均数吗？'),
    t('A on the test set', 'A 的测试分'),
    t(
      'A and B scored 76 and 80 on development data. Freeze the choice of B. Its test score is 78. Vary only A’s test score.',
      '开发集 A、B 各为 76、80，已选定 B。它在测试集得 78 分。只改变 A 的测试分。',
    ),
    2,
    [60.0, 66.0, 72.0, 75.0, 78.0, 81.0, 84.0, 90.0],
    {
      label: t('Mean over templates', '模板均值'),
      tex: String.raw`(@x+78)/2`,
      compute: (x) => (x + 78) / 2,
    },
    { label: t('Selected B', '所选 B'), tex: String.raw`78`, compute: (_x, _a) => 78 },
    {
      label: t('Selection gap', '优选减均值'),
      tex: String.raw`@b-@a`,
      compute: (_x, a, b) => b - a,
    },
  ),
} satisfies Review;

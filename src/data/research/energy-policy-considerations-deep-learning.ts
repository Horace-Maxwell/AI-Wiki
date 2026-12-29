import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'energy-policy-considerations-deep-learning',
  edition: 'ACL 2019 · arXiv 1906.02243v1',
  fullText: 'https://arxiv.org/pdf/1906.02243v1',
  question: t(
    'How much electricity did the winning model’s unsuccessful siblings use?',
    '最后胜出的模型之外，其他试验用了多少电？',
  ),
  baseline: t(
    'A final training script can run once. Finding the configuration may have required months of trials, including runs that stopped early. This study separates the cost of training one published model from the larger cost of the project that produced it. The first step is to draw the accounting boundary.',
    '最终训练脚本可能只跑一次。找到这套配置却可能用了数月试验，其中有许多半路停止的运行。这篇研究把训练一个已发表模型的成本与整个研发项目分开。第一步是画清核算范围。',
  ),
  mechanism: t(
    'Add average watts for processors, memory and accelerators. Multiply by elapsed hours and divide by 1,000 for kilowatt-hours. Power usage effectiveness, or PUE, scales equipment energy to estimated facility energy. Multiplying by an electricity emission factor γ yields an emissions estimate. Sum across jobs using each job’s duration and hardware.',
    '把处理器、内存和加速器的平均功率按瓦相加。乘运行小时数再除以 1,000，得到千瓦时。电能使用效率指标 PUE 把设备能耗换算为估计的设施能耗。再乘用电排放因子 γ，得到排放估计。跨任务求和时要用各自的运行时长和硬件。',
  ),
  formula: String.raw`\begin{aligned}P_j&=P_{\rm CPU}+P_{\rm RAM}+g_jP_{\rm GPU}\\E_j&=t_j P_j\,\mathrm{PUE}_j/1000\\C_{\rm total}&=\sum_j\gamma_j E_j\end{aligned}`,
  walk: t(
    'Use 500 W for 10 hours. The equipment draws 5 kWh. With the paper’s PUE of 1.58 that becomes 7.9 kWh. Its historical factor of 0.954 pounds per kWh gives about 7.54 pounds of estimated emissions for one job.',
    '设备以 500 瓦运行 10 小时，消耗 5 千瓦时。使用论文中的 PUE 1.58，设施能耗变成 7.9 千瓦时。按文中历史因子每千瓦时 0.954 磅，这次任务估计排放约 7.54 磅。',
  ),
  experiment: t(
    'The authors sampled hardware power, combined it with run-time information and estimated emissions. For the parsing and semantic role labeling pipeline, Section 4.2 records 123 small grid searches over 172 days and 4,789 jobs in all. Job durations differed, with some ending after minutes.',
    '作者抽样测量硬件功率，结合运行时间估算排放。对句法分析与语义角色标注流水线，第 4.2 节记录了 172 天中的 123 次小规模网格搜索，总计 4,789 个任务。任务时长不一，有些几分钟就结束。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How much does the accounting boundary change the estimate?',
      '核算范围能让估计改变多少？',
    ),
    metric: t('Estimated emissions in pounds', '估计排放量（磅）'),
    unit: ' lb',
    precision: 0,
    direction: 'lower',
    rows: [
      [t('One pipeline training run', '流水线单次训练'), 39.0],
      [t('Including tuning and experiments', '计入调参与实验'), 78468.0],
    ],
    pair: [0, 1],
    at: t(
      'Table 1, NLP pipeline only, historical estimates with overlapping scopes',
      '表 1，仅自然语言处理流水线，历史估计，范围相互包含',
    ),
  },
  interpretation: t(
    'Including development gives roughly 2,012 times the single-run estimate. The larger total already contains experimentation. Adding the two bars would mix overlapping scopes. A tiny first bar still represents 39 pounds.',
    '计入开发后约为单次估计的 2,012 倍。较大总量包含实验，不能把范围重叠的两根柱子相加。很短的第一根柱仍代表 39 磅。',
  ),
  caveat: t(
    'A watt is power and a kilowatt-hour is energy. Neither determines emissions without information about the electricity source. Historical conversion factors, chip assumptions and system boundaries can dominate comparisons. The estimate excludes many life-cycle costs such as hardware manufacture.',
    '瓦是功率，千瓦时是能量。若不了解供电来源，两者都不足以确定排放。历史换算因子、芯片假设和系统边界都可能左右比较。估计还未计入硬件制造等许多生命周期成本。',
  ),
  next: {
    title: 'Hidden Technical Debt in Machine Learning Systems',
    url: 'https://papers.nips.cc/paper_files/paper/2015/file/86df7dcfd896fcaf2674f757a2463eba-Paper.pdf',
    guide: 'hidden-technical-debt-machine-learning',
    where: t('Hidden Technical Debt, Figure 1', '《机器学习系统中的隐性技术债》图 1'),
    lesson: t(
      'The system diagram expands attention beyond the learner. Make the same move in an energy report by listing data preparation, failed trials, training and serving separately and specifying which were measured.',
      '系统图把视野扩展到学习器以外。能耗报告也可以把数据准备、失败试验、训练和服务分列，再说明实际测了哪些。',
    ),
  },
  checks: [
    [
      t(
        'If a faster chip doubles power and halves runtime, what happens to energy?',
        '芯片功率翻倍、运行时间减半，能耗如何变化？',
      ),
      t(
        'Their product stays constant if the stated power is for the whole equipment and overhead stays fixed. A change in only one component requires recomputing total power.',
        '如果说的是设备总功率且设施开销系数不变，两者乘积不变。若只改变一个部件，要重新计算总功率。',
      ),
    ],
    [
      t('Can job count alone explain the emissions multiple?', '只看任务数能解释排放倍数吗？'),
      t(
        'No. Jobs vary in length, number of devices, utilization and location. The study reports trials that failed early as well as full training runs.',
        '不能。任务时长、设备数、利用率和位置都有差别。论文既记录了提前失败的试验，也有完整训练。',
      ),
    ],
  ],
  locations: t(
    'Table 1, Section 2 and Equations 1–2, Table 4 and Section 4.2 on project development.',
    '表 1、第 2 节与式 1–2、表 4 和第 4.2 节项目研发记录。',
  ),
  model: trace(
    'system',
    t(
      'How expensive are repeated trials under the same assumptions?',
      '相同假设下反复试验要付出多少？',
    ),
    t('Trial count', '试验次数'),
    t(
      'Make each trial last 10 hours at 500 W. Use the historical PUE of 1.58 and 0.954 pounds per kWh. Change the number of identical trials. Actual project jobs varied.',
      '每次试验以 500 瓦运行 10 小时。沿用历史 PUE 1.58 和每千瓦时 0.954 磅。改变相同试验的次数。实际项目里的任务各有不同。',
    ),
    0,
    [1.0, 2.0, 3.0, 5.0, 10.0, 20.0, 30.0, 50.0, 75.0, 100.0],
    {
      label: t('Equipment kWh', '设备用电（千瓦时）'),
      tex: String.raw`500\cdot10\cdot @x/1000`,
      compute: (x) => 5 * x,
    },
    {
      label: t('Facility kWh', '设施用电（千瓦时）'),
      tex: String.raw`1.58\cdot @a`,
      compute: (_x, a) => 1.58 * a,
    },
    {
      label: t('Estimated pounds', '估算排放（磅）'),
      tex: String.raw`0.954\cdot @b`,
      compute: (_x, _a, b) => 0.954 * b,
    },
  ),
} satisfies Review;

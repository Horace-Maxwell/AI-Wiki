import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'exploring-limits-transfer-learning-unified',
  edition: 'JMLR, 2020',
  question: t(
    'Could translation, classification and question answering all use the same output layer?',
    '翻译、分类和问答能共用一个输出层吗？',
  ),
  baseline: t(
    'Many language tasks use a special prediction head. T5 gives each task a textual instruction and asks for a string. A sentiment class can be the word positive. A translation can be an entire sentence. The same encoder and decoder can train on both formats.',
    '许多语言任务都有专用预测头。T5 用文字说明任务，再要求输出字符串。情感类别可以是“正面”一词，译文可以是一整句。两种形式都能由同一套编码器和解码器学习。',
  ),
  mechanism: t(
    'During pretraining replace each missing span with a unique marker called a sentinel. Decode the markers followed by their missing text in order, ending with a final sentinel. For N original tokens, M removed tokens and S nonempty spans, count the remaining input and the new target separately. Ignore padding and end-of-sequence tokens in these counts.',
    '预训练时将每段空缺换成独一的标记，叫哨兵。解码时按顺序输出各标记和对应缺文，末尾再加一个哨兵。原有 N 个词元，移去 M 个，分成 S 个非空片段。分别数剩下的输入和新目标，忽略填充及序列结束符。',
  ),
  formula: String.raw`\begin{aligned}N_{\rm in}&=N-M+S\\N_{\rm out}&=M+S+1\\L&=-\sum_{t=1}^{N_{\rm out}}\log p_\theta(y_t\mid y_{<t},x)\end{aligned}`,
  walk: t(
    'Take 40 tokens and hide six, matching a 15% corruption rate. Two spans of three produce 36 input tokens and 9 targets. Six isolated gaps instead need 40 input tokens and 13 targets. The same amount of missing text creates more bookkeeping.',
    '取 40 个词元，隐藏六个，恰好遮掉 15%。每段三个，共两段，得到 36 个输入、9 个目标。若散成六个独立缺口，就需 40 个输入、13 个目标。缺文字数相同，记号开销却多了。',
  ),
  experiment: t(
    'The authors compare span lengths at a fixed 15% rate and favor a mean length of 3. Table 8 changes the pretraining source. Filtered C4 occupies 745 GB compared with 6.1 TB unfiltered. A 17 GB WebText-like subset also appears in the comparison.',
    '作者固定 15% 的遮盖率比较片段长度，倾向选平均长度 3。表 8 改变预训练来源。过滤版 C4 占 745 GB，未过滤版为 6.1 TB。还有一份 17 GB 的类 WebText 子集参与比较。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Is the largest source always best on GLUE?', '来源最大，GLUE 就最高吗？'),
    metric: t('GLUE aggregate', 'GLUE 综合分'),
    unit: '',
    precision: 2,
    direction: 'higher',
    rows: [
      [t('Unfiltered C4', '未过滤 C4'), 81.46],
      [t('C4', 'C4'), 83.28],
      [t('RealNews-like', '类 RealNews'), 83.83],
      [t('WebText-like', '类 WebText'), 84.03],
    ],
    pair: [0, 3],
    at: t(
      'Table 8, GLUE column, pretraining data variants in the baseline comparison',
      '表 8，基线实验更换预训练数据的 GLUE 列',
    ),
  },
  interpretation: t(
    'Filtering coincides with a 1.82 point gain here. The WebText-like set leads C4 by 0.75. The separate T5-11B result of 88.9 on SuperGLUE in Table 14 changes both the training recipe and the benchmark.',
    '这里过滤后高 1.82 分。类 WebText 比 C4 高 0.75 分。表 14 另有 T5-11B 在 SuperGLUE 上的 88.9 分，训练方案和评测集都换了。',
  ),
  caveat: t(
    'Archive size measures available text. It tells us neither how often examples repeat nor how well their domains match a task. Generating labels also makes the spelling and scoring policy part of the interface.',
    '存档大小衡量可用文本量，无法说明样本重复次数或领域与任务的匹配度。用生成方式输出标签，还要约定拼写和评分方式。',
  ),
  next: {
    title: 'BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding',
    url: 'https://aclanthology.org/N19-1423.pdf',
    guide: 'bert-pre-training-deep-bidirectional',
    where: t(
      'BERT, Section 3.1 and the masked prediction objective',
      'BERT 第 3.1 节与掩码预测目标',
    ),
    lesson: t(
      'BERT predicts selected tokens at their positions in an encoded sequence. T5 asks a decoder to reconstruct a shorter sequence of missing spans. Compare what each model must generate to fill a three-word gap.',
      'BERT 在编码序列的指定位置预测词元。T5 要求解码器重建较短的缺失片段序列。比较补一个三词缺口时，两者各要生成什么。',
    ),
  },
  checks: [
    [
      t('Why keep different markers for two gaps?', '为什么两个缺口用不同的标记？'),
      t(
        'The decoder can indicate which missing span it is filling even when the lengths of both gaps are unknown.',
        '即使两个缺口的长度都未知，解码器也能指明正在填哪段。',
      ),
    ],
    [
      t(
        'If M is fixed and S rises by one, how many tokens are added overall?',
        '固定 M，S 增加一，总共多几个词元？',
      ),
      t(
        'One more marker in the input and one more in the target add two. The final sentinel was already present.',
        '输入和目标各多一个标记，共增加两个。末尾哨兵原本就有。',
      ),
    ],
  ],
  locations: t(
    'Span examples on p. 21, Tables 6–8 and the final model comparison in Table 14 on p. 39.',
    '第 21 页的片段例子、表 6–8 与第 39 页表 14 的最终模型比较。',
  ),
  model: trace(
    'experiment',
    t('What does each extra gap cost?', '每多一处空缺要花多少？'),
    t('Number of gaps', '缺口数'),
    t(
      'Remove six of 40 tokens in nonadjacent groups. Count one marker per group on each side and one final marker on the target side. Exclude padding and EOS.',
      '从 40 个词元中移除六个，分成互不相邻的组。两侧每组各有一个标记，目标末尾再加一个。忽略填充与 EOS。',
    ),
    1,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0],
    { label: t('Input length', '输入长度'), tex: String.raw`40-6+@x`, compute: (x) => 40 - 6 + x },
    {
      label: t('Target length', '目标长度'),
      tex: String.raw`6+@x+1`,
      compute: (x, _a) => 6 + x + 1,
    },
    { label: t('Total length', '合计长度'), tex: String.raw`@a+@b`, compute: (_x, a, b) => a + b },
  ),
} satisfies Review;

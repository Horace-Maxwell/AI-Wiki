import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'enriching-word-vectors-subword-information',
  edition: 'TACL, 2017',
  question: t('How do you look up a word that has no entry?', '词表里没有的词，到哪里查？'),
  baseline: t(
    'A whole-word model may have seen jump and jumping but missed jumps. Spellings share fragments. This extension of Skip-gram gives those fragments parameters so that a rare form can borrow evidence from its relatives, even before it has its own dictionary entry.',
    '整词模型可能见过 jump 和 jumping，却漏掉 jumps。不同拼写共享片段。这项 Skip-gram 扩展为片段分配参数，让罕见词形即使没有自己的词表项，也能从相近词形借到证据。',
  ),
  mechanism: t(
    'Surround a spelling with boundary markers and extract overlapping character sequences, usually of lengths 3 through 6. Sum their vectors z and include a special whole-word vector for a known word. Score a context c by a dot product with u. Hashing maps a large set of fragments into a fixed number of buckets. Unknown words can still use the fragment terms.',
    '在拼写两端加边界标记，抽取相互重叠的字符序列，通常长度从 3 到 6。将其向量 z 相加，已知词另加一个专用整词向量。与 u 做点积，给上下文 c 打分。哈希把大量片段映射到固定数量的桶。未知词仍可用片段项。',
  ),
  formula: String.raw`\begin{aligned}v(w)&=\sum_{g\in G(w)}z_g,\quad s(w,c)=u_c^\top v(w)\\N_n(L)&=\max(0,L+2-n+1)\\N(L)&=\sum_{n=3}^{6}N_n(L)\end{aligned}`,
  walk: t(
    'For cat, adding two markers produces five characters. The three trigrams are the start marker plus ca, cat itself and at plus the end marker. Two four-character spans and one five-character span give six fragment occurrences. A known word can also have its independent ID.',
    'cat 加两端标记后长五。三个三元片段分别是起始标记加 ca、cat 本身、at 加结束标记。另有两个四字符片段和一个五字符片段，共六次片段出现。已知词还可以有独立编号。',
  ),
  experiment: t(
    'In Table 5 the authors initialize a language model with Skip-gram (sg) or subword Skip-gram (sisg) vectors and report test perplexity. On Russian the two scores are 237 and 206. On French the corresponding values are 162 and 159. Read changes within each language.',
    '表 5 用 Skip-gram（sg）或子词 Skip-gram（sisg）向量初始化语言模型，报告测试困惑度。俄语两项为 237 与 206。法语对应为 162 与 159。应在每种语言内部看变化。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What happens on the Russian test split?', '俄语测试集上有什么变化？'),
    metric: t('Russian test perplexity', '俄语测试困惑度'),
    unit: '',
    precision: 0,
    direction: 'lower',
    rows: [
      [t('LSTM', 'LSTM'), 262.0],
      [t('sg', 'sg'), 237.0],
      [t('sisg', 'sisg'), 206.0],
    ],
    pair: [0, 2],
    at: t(
      'Table 5, Russian column, 63k vocabulary. The last two rows compare initializations.',
      '表 5，俄语列，词表规模 6.3 万。后两行比较初始化方式。',
    ),
  },
  interpretation: t(
    'Relative to sg, sisg reduces perplexity by about 13% in Russian and 2% in French. Different vocabularies and corpora prevent treating absolute differences between languages as a controlled test of morphology.',
    '以 sg 为基准，sisg 让俄语困惑度约降 13%，法语约降 2%。词表和语料各异，跨语言的绝对差值无法作为形态学的受控检验。',
  ),
  caveat: t(
    'Similar spelling can mislead. A shared suffix can indicate grammar without revealing meaning. Bucket collisions can also tie together unrelated fragments. Check rare words separately from common ones.',
    '相似拼写可能误导。相同后缀能提示语法，却未必揭示词义。哈希碰撞也可能把无关片段绑在一起。罕见词要与高频词分开检查。',
  ),
  next: {
    title: 'Distributed Representations of Words and Phrases and their Compositionality',
    url: 'https://arxiv.org/pdf/1310.4546v1',
    guide: 'distributed-representations-words-phrases-their',
    where: t('Skip-gram with negative sampling, Section 2.2', '负采样 Skip-gram，第 2.2 节'),
    lesson: t(
      'Keep the contrast between an observed neighbor and a noise word. Replace the single input vector in its score with a sum. One update can now reach many word forms.',
      '保留真实邻词与噪声词之间的对照，将打分用的单个输入向量换成一个和。一次更新就能影响多种词形。',
    ),
  },
  checks: [
    [
      t('Why add boundary markers?', '为什么加边界标记？'),
      t(
        'A fragment at the end of a word can then have a different identity from the same letters in the middle.',
        '这样，词尾片段与词中同样的字母可以有不同身份。',
      ),
    ],
    [
      t(
        'Does a count of six spans guarantee six learned vectors?',
        '六个片段位置就一定对应六个学过的向量吗？',
      ),
      t(
        'Repeated fragments and hash collisions can share a bucket, and a bucket may have received little training.',
        '重复片段和哈希碰撞可能共用桶，桶也可能很少参与训练。',
      ),
    ],
  ],
  locations: t(
    'Section 3 on p. 3, Section 5.4, Section 5.6 and Table 5 on p. 9 of the PDF.',
    'PDF 第 3 页第 3 节、第 5.4 节、第 5.6 节及第 9 页表 5。',
  ),
  model: trace(
    'experiment',
    t('How many fragment positions does a spelling create?', '一种拼写能产生多少个片段位置？'),
    t('Word length L', '词长 L'),
    t(
      'Count all overlapping spans of lengths 3 to 6 after adding two markers. Exclude the separate word ID and count repeats before hashing.',
      '加两个标记后数所有长度 3 到 6 的重叠片段。排除单独的整词编号，哈希前重复位置照计。',
    ),
    2,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0],
    { label: t('Marked length', '带标记长度'), tex: String.raw`@x+2`, compute: (x) => x + 2 },
    {
      label: t('3- and 4-grams', '三、四元组'),
      tex: String.raw`\max(0,@a-2)+\max(0,@a-3)`,
      compute: (_x, a) => Math.max(0, a - 2) + Math.max(0, a - 3),
    },
    {
      label: t('All spans', '全部片段'),
      tex: String.raw`@b+\max(0,@a-4)+\max(0,@a-5)`,
      compute: (_x, a, b) => b + Math.max(0, a - 4) + Math.max(0, a - 5),
    },
  ),
} satisfies Review;

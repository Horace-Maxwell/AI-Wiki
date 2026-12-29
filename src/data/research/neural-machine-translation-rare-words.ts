import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'neural-machine-translation-rare-words',
  edition: 'ACL, 2016',
  question: t(
    'How can a translator spell a name missing from its dictionary?',
    '词典里没有的名字，翻译器怎么拼出来？',
  ),
  baseline: t(
    'A word-level decoder can emit an unknown marker where a name should go. A dictionary lookup may copy that name but fail on a new spelling or compound. Smaller symbols let a decoder compose words it has never emitted whole.',
    '整词解码器可能在本该写名字的地方输出未知标记。查词典可以照抄某些名字，却未必处理得了新拼写或复合词。更小的符号让解码器能拼出从未整词生成过的词。',
  ),
  mechanism: t(
    'Start with characters and an end-of-word marker. Count adjacent pairs within each spelling, weighting by the word’s corpus frequency. Merge a most frequent pair into a new symbol, recount and repeat. At test time replay learned merges in order. Joint byte pair encoding (BPE) learns a shared list from both languages.',
    '从字符和词尾标记出发。在每种拼写内部数相邻对，按词在语料中的频次加权。把最高频的一对合成新符号，重新计数并重复。测试时按原顺序应用学到的合并规则。联合字节对编码（BPE）从两种语言共同学习一份规则表。',
  ),
  formula: String.raw`\begin{aligned}C(a,b)&=\sum_w f(w)\sum_{i=1}^{|w|-1}\mathbf1[(w_i,w_{i+1})=(a,b)]\\(a^*,b^*)&\in\arg\max_{a,b}C(a,b)\\F_1&=\frac{2PR}{P+R}\end{aligned}`,
  walk: t(
    'In a corpus with four copies of map and two of mat, the pair m a occurs six times. Merging it saves six token positions. The other pairs a p and a t have counts four and two before merging. A new word may reuse ma without being stored as a whole.',
    '语料有四个 map 和两个 mat，m a 出现六次。合并后省六个词元位置。合并前，a p 和 a t 分别出现四次和两次。新词能复用 ma 而无需整词入表。',
  ),
  experiment: t(
    'Table 2 measures English-to-German translation on newstest2015. The eight-model ensembles are scored on 2,900 rare reference words outside the top 50,000 training words. Unigram F1 balances precision P and recall R. Compare this with the separate column for words never seen in training.',
    '表 2 在 newstest2015 上评测英译德。八模型集成的罕见词评测包含训练词频前 50,000 名之外的 2,900 个参考词。一元 F1 平衡精确率 P 和召回率 R。还可与训练中从未出现的词那一列对照。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Which segmentation helps rare words most here?', '这里哪种切分最有利于罕见词？'),
    metric: t('Rare unigram F1', '罕见词一元 F1'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('WDict', 'WDict'), 36.8],
      [t('C2-50k', 'C2-50k'), 40.5],
      [t('BPE-60k', 'BPE-60k'), 40.9],
      [t('BPE-J90k', 'BPE-J90k'), 41.8],
    ],
    pair: [0, 3],
    at: t(
      'Table 2, English to German, rare column, ensembles of eight',
      '表 2，英译德，罕见词列，八模型集成',
    ),
  },
  interpretation: t(
    'Joint BPE gains 5 points over the dictionary on rare words, yet scores 33.6% against 36.8% for unseen words. Whole-sentence BLEU favors C2-50k at 25.3 over joint BPE at 24.7.',
    '罕见词上联合 BPE 比词典高 5 个百分点，未见词上却是 33.6% 对 36.8%。整句 BLEU 则是 C2-50k 的 25.3 高于联合 BPE 的 24.7。',
  ),
  caveat: t(
    'A merge can cross a meaningful morpheme boundary. Unseen characters still pose problems in this character-based setup. More pieces lengthen the sequence and can increase decoding work.',
    '合并可能跨过有意义的语素边界。这个基于字符的设置仍难处理未见字符。切出的片段越多，序列越长，解码工作量也可能增加。',
  ),
  next: {
    title: 'Enriching Word Vectors with Subword Information',
    url: 'https://aclanthology.org/Q17-1010.pdf',
    guide: 'enriching-word-vectors-subword-information',
    where: t('Subword word vectors, Section 3', '子词词向量，第 3 节'),
    lesson: t(
      'BPE segments a word into a sequence of pieces. The subword Skip-gram model instead adds overlapping fragment vectors. Trace which letters contribute twice in the latter.',
      'BPE 把词切成一串片段。子词 Skip-gram 则相加重叠片段的向量。可以追踪哪些字母在后者中重复贡献。',
    ),
  },
  checks: [
    [
      t(
        'Does each counted occurrence always save one position?',
        '计数中的每次出现都能省一个位置吗？',
      ),
      t(
        'The pair a a occurs twice in a a a, but both occurrences share the middle symbol. One nonoverlapping pass can merge only one.',
        'a a 在 a a a 中出现两次，但共用中间符号。一次无重叠替换只能合并一处。',
      ),
    ],
    [
      t('Why replay merges in learned order?', '为什么按学习顺序重放合并？'),
      t(
        'A later rule may need a symbol made by an earlier rule. Reordering can change segmentation even with the same list of available symbols.',
        '后续规则可能需要前一步产生的符号。即便可用符号相同，重排规则也可能改变切分。',
      ),
    ],
  ],
  locations: t(
    'Pair merging and Algorithm 1 on pp. 3–4, Section 4.2 and the Table 2 caption on p. 6.',
    '第 3–4 页的词对合并与算法 1、第 4.2 节和第 6 页表 2 图注。',
  ),
  model: trace(
    'experiment',
    t('How much space does a shared prefix save?', '共享前缀能省几个位置？'),
    t('Copies of mat', 'mat 的次数'),
    t(
      'Use four copies of map and vary the number of mat tokens. Each starts with three characters and a boundary. Apply only the m a merge.',
      'map 固定四次，改变 mat 次数。每个词起初含三个字符和一个边界。只合并 m a。',
    ),
    2,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0],
    { label: t('Pair count', '词对次数'), tex: String.raw`4+@x`, compute: (x) => 4 + x },
    { label: t('Before merge', '合并前'), tex: String.raw`4\cdot @a`, compute: (_x, a) => 4 * a },
    { label: t('After merge', '合并后'), tex: String.raw`@b-@a`, compute: (_x, a, b) => b - a },
  ),
} satisfies Review;

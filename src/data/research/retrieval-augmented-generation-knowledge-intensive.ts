import { t, type Review } from './review';

export default {
  id: 'retrieval-augmented-generation-knowledge-intensive',
  edition: 'Lewis et al. · arXiv 2005.11401v1 (2020)',
  question: t(
    'When two passages disagree, who gets to finish the answer?',
    '两份材料说法相反，回答该听谁的？',
  ),
  baseline: t(
    'A closed-book generator relies on its parameters. An extractive reader can point at words in a retrieved passage but has to find the answer as a span. RAG lets a generator produce a new string while accounting for uncertainty about which passage to trust. A wrong answer can start in retrieval or in generation.',
    '闭卷生成器靠参数里的记忆作答。抽取式阅读器能指出检索材料里的原话，但得找到一段可以直接当答案的文字。RAG 让生成器自己组织回答，同时考虑该信哪段材料还不确定。答错了，检索和生成都有可能出问题。',
  ),
  mechanism: t(
    'For question x, let wⱼ be normalized retrieval weights on a shortlist. Set aᵢⱼ to the probability of target token i given the question, passage j and the same preceding answer tokens. Sequence mixes the likelihoods of complete answers, each tied to one passage. Token mixes passage predictions at every position. The original implementation reuses a retrieved shortlist.',
    '对问题 x，先取回一小组候选段落，把检索权重归一化为 wⱼ。给定问题、段落 j 和相同的答案前缀，目标词元 i 的概率记作 aᵢⱼ。Sequence 先让一段材料负责一条完整答案，再把各条路径的概率加权。Token 每到一个位置就混合各段的预测。原版会复用已检索的候选集合。',
  ),
  formula: String.raw`p_{\rm seq}=\sum_j w_j\prod_i a_{ij},\qquad p_{\rm tok}=\prod_i\sum_j w_j a_{ij}`,
  walk: t(
    'Two passages each have weight 0.5. For the same two-token answer, A gives probabilities (0.9, 0.1) and B gives (0.1, 0.9). Sequence gives 0.5 × 0.09 + 0.5 × 0.09 = 0.09. Token gives 0.5 × 0.5 = 0.25. An answer can get a high score from local agreement even if neither document supports both parts well.',
    '两段材料各占 0.5。对同一个双词元答案，A 给出的概率依次为 (0.9, 0.1)，B 为 (0.1, 0.9)。Sequence 得到 0.5 × 0.09 + 0.5 × 0.09 = 0.09。Token 得到 0.5 × 0.5 = 0.25。即使没有一段材料同时支持两部分，局部支持拼起来也能给答案较高分。',
  ),
  experiment: t(
    'The researchers split the December 2018 Wikipedia dump into 21,015,324 non-overlapping 100-word passages. They fixed the DPR passage encoder and its index, and trained the query encoder and BART-large generator. Training considered 5 or 10 documents. For open-domain QA testing, Token used 15, while Sequence used 50 and rescored hypotheses across documents. The evaluation follows the DPR splits.',
    '研究者把 2018 年 12 月的维基百科切成 21,015,324 个互不重叠的百词段落。固定 DPR 段落编码器和索引，训练查询编码器与 BART-large 生成器。训练时考虑 5 或 10 篇材料。开放域问答测试时，Token 用 15 篇，Sequence 用 50 篇，还跨材料给候选答案重新打分。评测沿用 DPR 的数据划分。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How often did the answer match?', '多少回答与参考答案吻合？'),
    metric: t('Natural Questions exact match', 'Natural Questions 精确匹配分数'),
    unit: '',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('DPR', 'DPR'), 41.5],
      [t('RAG-Token', 'RAG-Token'), 44.1],
      [t('RAG-Sequence', 'RAG-Sequence'), 44.5],
    ],
    pair: [1, 2],
    at: t(
      'Table 1, NQ test column and the decoding settings on PDF p. 6.',
      '表 1 的 NQ 测试列与 PDF 第 6 页的解码设置。',
    ),
  },
  interpretation: t(
    'The 0.4-point gap between the two generators also includes different retrieval depths and decoding work. On WebQuestions, Token gets 45.5 and Sequence gets 45.2. A stricter test would hold the passage IDs, retrieval depth and decoding budget fixed, then change only the order of the sum and product.',
    '两个生成器相差 0.4 分，同时改变了检索深度和解码工作量。换到 WebQuestions，Token 得 45.5，Sequence 得 45.2。要更严格地比较，可固定段落编号、检索深度和解码预算，只改求和与连乘的顺序。',
  ),
  caveat: t(
    'In §4.7 the authors ask about 82 government positions whose holders changed between two snapshots. For the 2016 answers, accuracy falls from 70% with the 2016 index to 12% with the 2018 one. This narrow check demonstrates dependence on the index. Exact match alone cannot tell us whether a displayed citation supports the answer.',
    '第 4.7 节里，作者选了两个快照之间任职者发生变动的 82 个职位。按 2016 年的答案评分，用 2016 年索引时准确率是 70%，改用 2018 年索引后是 12%。这个小测试说明回答会随索引变化。仅看精确匹配分数，无法判断显示的引文能否支撑回答。',
  ),
  next: {
    title: 'Fusion-in-Decoder · Izacard & Grave (2021)',
    url: 'https://aclanthology.org/2021.eacl-main.74.pdf',
    where: t('Figure 2 and method description, PDF pp. 2–3', '图 2 和方法说明，PDF 第 2–3 页'),
    lesson: t(
      'FiD encodes each question–passage pair separately. The decoder can attend to their concatenated representations. That gives it a place to combine evidence before producing each token probability.',
      'FiD 分别编码每一组问题和段落。解码器可以关注拼接起来的表示，于是在给出各词元概率之前，就有机会合并证据。',
    ),
  },
  checks: [
    [
      t(
        'Can the two rules differ on a single-token answer?',
        '答案只有一个词元时，两条公式能有差别吗？',
      ),
      t(
        'For the same shortlist, weights and token scores, the product has one term. Both reduce to the same weighted sum.',
        '在候选集合、权重和词元分数都相同的条件下，乘积只含一项。两条公式都化成同一个加权和。',
      ),
    ],
    [
      t(
        'How would you separate missed retrieval from ignored evidence?',
        '怎样区分没找到证据和找到了却没用？',
      ),
      t(
        'Check whether a supporting passage occurs in the shortlist. Then supply a verified support passage and compare the generated answer. A persistent error points to a reader or decoding issue, but that single intervention cannot identify its precise cause.',
        '先检查候选里有没有支撑段落。再直接给一段已核实的证据，对比生成结果。仍出错时要查阅读或解码环节，单靠这次干预还不能确定具体原因。',
      ),
    ],
  ],
  locations: t(
    '§§2–3.1, Table 1 and §4.1, §4.7 and the QA split discussion in the appendix. PDF pp. 3–6, 10 and 17.',
    '第 2–3.1 节、表 1 与第 4.1 节、第 4.7 节及附录的数据划分说明，PDF 第 3–6、10、17 页。',
  ),
} satisfies Review;

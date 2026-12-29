import type { EvidenceCheck } from './types';
export default {
  'mathematics-statistical-machine-translation': {
    claim: {
      en: 'Several source positions can share posterior credit for a translated word.',
      zh: '一个译词的后验份额可以由多个源位置分摊。',
    },
    overreach: {
      en: 'The most likely link in Model 1 establishes the source sentence’s word order.',
      zh: '模型 1 中最可能的对齐关系确定了源句词序。',
    },
    why: {
      en: 'Shuffle the source positions. The lexical factors move with the words, and summing over positions loses their order. Placement needs more structure.',
      zh: '打乱源句位置，词汇项会跟着词移动。按位置求和时，顺序就丢了。要描述排列，还需要额外结构。',
    },
  },
  'bleu-method-automatic-evaluation-machine': {
    claim: {
      en: 'Corpus BLEU can summarize phrase overlap under a fixed evaluation setup.',
      zh: '在固定评测设置下，语料级 BLEU 能概括短语重合程度。',
    },
    overreach: {
      en: 'The higher corpus score identifies the faithful translation of a particular sentence.',
      zh: '语料分数较高，就能认出某一句的忠实译文。',
    },
    why: {
      en: 'Change just a number or a negation. Much of the phrase overlap survives even though the meaning may reverse. Review that sentence in context.',
      zh: '只改一个数字或否定词。大部分短语依然重合，意思却可能反转。具体那句话还要放回上下文检查。',
    },
  },
  'neural-probabilistic-language-model': {
    claim: {
      en: 'Lower perplexity on the same tokens means lower average log loss.',
      zh: '对相同词元序列，困惑度更低意味着平均对数损失更低。',
    },
    overreach: {
      en: 'Perplexities computed with different token units can be ranked directly.',
      zh: '采用不同词元单位计算的困惑度可以直接排名。',
    },
    why: {
      en: 'Segment a word into three pieces. The denominator of the average now counts three predictions in place of one. Compare on a common unit and test set.',
      zh: '把一个词拆成三段。原先只记一次预测，现在平均值的分母要记三次。应统一计量单位和测试集再比较。',
    },
  },
  'efficient-estimation-word-representations-vector': {
    claim: {
      en: 'A good analogy score shows that some word relationships are recoverable as vector offsets.',
      zh: '类比题成绩好，说明一些词语关系能从向量偏移中恢复。',
    },
    overreach: {
      en: 'A good analogy score shows that a word vector distinguishes its meanings in context.',
      zh: '类比题成绩好，说明一个词向量能根据上下文分辨词义。',
    },
    why: {
      en: 'Place the same word in two sentences with different senses. A static lookup returns the same row in both. An analogy test can succeed without resolving either sentence.',
      zh: '把同一个词放进两句含义不同的话。静态查表两次都返回同一行。类比题可以答对，却没有解决这两句的歧义。',
    },
  },
  'distributed-representations-words-phrases-their': {
    claim: {
      en: 'Negative sampling trains a discriminator for observed and sampled word pairs.',
      zh: '负采样训练的是区分观测词对和抽样词对的判别器。',
    },
    overreach: {
      en: 'The individual sigmoid scores sum to a next-word probability distribution.',
      zh: '这些独立的 sigmoid 分数相加就是归一化的下一词概率分布。',
    },
    why: {
      en: 'Two candidates can each get a score near one. Each binary decision has its own complement. There is no shared denominator across the vocabulary.',
      zh: '两个候选词都可能得到接近一的分数。每个二元判断各有自己的互补概率，词表中的所有词没有共用一个分母。',
    },
  },
  glove: {
    claim: {
      en: 'Observed co-occurrence counts determine which pairs enter this fitting loss.',
      zh: '观测到的共现计数决定哪些词对进入这项拟合损失。',
    },
    overreach: {
      en: 'An unobserved word pair receives the largest direct penalty.',
      zh: '没有观察到的词对会受到最大的直接惩罚。',
    },
    why: {
      en: 'Look at the summation over nonzero counts. An absent pair supplies no direct term. Its vectors can still move through interactions with other words.',
      zh: '看求和范围里的非零计数。没出现的词对没有自己的直接损失项，但两个向量仍会通过与其他词的关系发生变化。',
    },
  },
  'enriching-word-vectors-subword-information': {
    claim: {
      en: 'Character fragments can give an unseen spelling a usable vector.',
      zh: '字符片段可以为没见过的拼写拼出一个可用向量。',
    },
    overreach: {
      en: 'Words with a common suffix necessarily express similar meanings.',
      zh: '有相同后缀的词一定表达相近的含义。',
    },
    why: {
      en: 'A suffix may signal plural number or tense across unrelated nouns or verbs. Test whether the representation helps distinguish meanings as well as grammatical forms.',
      zh: '同一个后缀能给无关的名词或动词标出复数或时态。除了检验语法形式，还要看表示能不能帮忙区分词义。',
    },
  },
  'sequence-sequence-learning-neural-networks': {
    claim: {
      en: 'Reversing the source can shorten the path for an early aligned pair.',
      zh: '倒排源句可以缩短某些较早对齐词对的传递路径。',
    },
    overreach: {
      en: 'Reversing the source removes the fixed-vector bottleneck.',
      zh: '倒排源句消除了固定长度向量的瓶颈。',
    },
    why: {
      en: 'Count how far a word travels, then count the coordinates available to store the sentence. The order changes the first count and leaves the second intact.',
      zh: '先数一个词要传多少步，再数存放整句的向量有多少维。倒排改变了前者，后者没动。',
    },
  },
  'neural-machine-translation-jointly-learning': {
    claim: {
      en: 'The decoder can form a different weighted source summary for each output word.',
      zh: '解码器每生成一个词都能重新计算加权源句摘要。',
    },
    overreach: {
      en: 'Using a weighted summary makes the number of alignment scores independent of source length.',
      zh: '用了加权摘要，对齐分数的数量就与源句长度无关。',
    },
    why: {
      en: 'Each target step scores every source position in this model. Doubling the source length doubles that score count at a fixed output length, even though the summary has fixed width.',
      zh: '这个模型每生成一步都给所有源位置打分。固定输出长度，源句加倍，打分次数也加倍，尽管摘要本身维度固定。',
    },
  },
  'neural-machine-translation-rare-words': {
    claim: {
      en: 'Subword units can compose a rare word from familiar pieces.',
      zh: '子词单元可以用熟悉的片段拼出罕见词。',
    },
    overreach: {
      en: 'Every frequent pair merge recovers a meaningful linguistic boundary.',
      zh: '每次合并高频相邻符号都能找到有语言意义的边界。',
    },
    why: {
      en: 'The merge rule sees adjacent counts. A frequent pair can straddle a prefix and a stem. Compare the segmentation with a morphological analysis before assigning a meaning.',
      zh: '合并规则看到的是相邻计数。高频组合可能跨过前缀和词干的分界。给片段赋予含义前，先和形态分析对照。',
    },
  },
  'attention-all-you-need': {
    claim: {
      en: 'The head-count comparison holds model width fixed and changes the width of each head.',
      zh: '头数对照保持模型总宽度固定，同时改变了每个头的宽度。',
    },
    overreach: {
      en: 'Subtracting the base development score from the large test score isolates the effect of more heads.',
      zh: '用大模型测试分减去基础模型开发分，可以单独算出增加头数的效果。',
    },
    why: {
      en: 'Check the split, model size and checkpoint averaging before subtracting. The within-table comparison varies the division of a fixed width. The two headline scores change several conditions together.',
      zh: '相减前核对数据划分、模型大小和检查点平均方式。表内对照改变的是固定宽度怎样分配。两个醒目分数之间同时变了好几个条件。',
    },
  },
  'deep-contextualized-word-representations': {
    claim: {
      en: 'A probe can recover a particular linguistic signal from a selected layer.',
      zh: '探针能从指定层中读出某种语言信号。',
    },
    overreach: {
      en: 'A strong probe score proves that only that layer contains the signal.',
      zh: '探针分数高，证明只有这一层包含这种信号。',
    },
    why: {
      en: 'A probe tests what its own classifier can extract from the given features. Another layer may encode the same information in a form the probe cannot use.',
      zh: '探针测试的是它自己的分类器能从给定特征提取什么。另一层可能以这种探针读不出的方式，保存了同样的信息。',
    },
  },
  'improving-language-understanding-generative-pre': {
    claim: {
      en: 'Generative pretraining can improve a model that is later trained with task labels.',
      zh: '生成式预训练能帮助随后使用任务标签训练的模型。',
    },
    overreach: {
      en: 'The reported downstream results require no task-specific labeled training.',
      zh: '论文报告的下游结果完全不需要针对任务的有标签训练。',
    },
    why: {
      en: 'Follow the model past pretraining. The supervised objective still updates its parameters. Separate those updates from learning the initial representation on text.',
      zh: '沿流程看到预训练之后。监督目标仍在更新参数。要把这些更新和利用文本学习初始表示分开看。',
    },
  },
  'bert-pre-training-deep-bidirectional': {
    claim: {
      en: 'The context ablation can be read within a matched question-answering setup.',
      zh: '可以在匹配的问答设置内解读上下文消融。',
    },
    overreach: {
      en: 'The difference from the headline ensemble score measures the effect of next-sentence prediction.',
      zh: '与醒目的集成模型分数之差，衡量了下一句预测的效果。',
    },
    why: {
      en: 'The ensemble also uses extra question-answering data and a different evaluation split. Find the pair of rows that changes just the training objective of interest.',
      zh: '集成模型还用了额外问答数据，评测划分也变了。应该寻找只改变目标训练任务的那一对行。',
    },
  },
  'language-models-are-unsupervised-multitask': {
    claim: {
      en: 'A model can attempt a task through its input format while keeping its weights fixed.',
      zh: '保持权重不变，模型也能通过输入格式尝试一项任务。',
    },
    overreach: {
      en: 'A strong cloze result establishes reliable open-ended factual answering.',
      zh: '完形填空得分高，就说明开放式事实问答也可靠。',
    },
    why: {
      en: 'A passage gives the next-word prediction a great deal of context. A standalone question changes the available evidence. Compare the report’s separate question-answering result.',
      zh: '一段文章给下一词预测提供了大量上下文。单独一个问题能提供的证据不同。可以对照报告中另列的问答结果。',
    },
  },
  'exploring-limits-transfer-learning-unified': {
    claim: {
      en: 'The source and filtering of pretraining text can affect transfer.',
      zh: '预训练文本的来源和筛选方式会影响迁移。',
    },
    overreach: {
      en: 'The largest available archive determines the strongest transfer result.',
      zh: '可用语料库规模最大，就能确定它的迁移效果最强。',
    },
    why: {
      en: 'Count how often a training example repeats and compare its domain with the evaluation text. Two runs reading the same token budget can cover very different material.',
      zh: '数数训练样本重复了几遍，再看其领域和评测文本是否接近。相同的词元预算可以读到很不一样的内容。',
    },
  },
  squad: {
    claim: {
      en: 'The original span benchmark tests overlap with answers in the supplied passage.',
      zh: '最初的片段问答基准检验预测与文中答案的重合程度。',
    },
    overreach: {
      en: 'That score measures how reliably the model declines unanswerable questions.',
      zh: '这个分数衡量模型拒答无答案问题有多可靠。',
    },
    why: {
      en: 'The questions were written to have answers in their passages. To measure abstention, add questions lacking support and score whether the model declines them.',
      zh: '这些问题在编写时就要求能从文中找到答案。要测拒答能力，得加入文章不能支持的问题，再看模型是否拒答。',
    },
  },
} satisfies Record<string, EvidenceCheck>;

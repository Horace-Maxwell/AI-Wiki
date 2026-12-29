import type { Bilingual } from '../lib/types';

export interface ReadingStep {
  id: string;
  alias: Bilingual;
  goal: Bilingual;
}
export interface PaperSequence {
  id: string;
  label: Bilingual;
  title: Bilingual;
  mission: Bilingual;
  answer: Bilingual;
  reading: ReadingStep[];
  warmup?: string;
  warmupLabel?: Bilingual;
}
// Order follows the teaching questions. These are reading suggestions, not citation edges.
export const paperSequences: PaperSequence[] = [
  {
    id: 'context',
    label: {
      en: 'Attention & memory',
      zh: '注意力与记忆',
    },
    title: {
      en: 'How does a token find the words it needs?',
      zh: '一个词怎样找到需要的上下文？',
    },
    mission: {
      en: 'In “the key to the cabinets is here,” how could a model retrieve “key” while predicting the verb? What stops it from peeking at “is”?',
      zh: '在英语句子 “the key to the cabinets is here” 中，预测动词时，模型怎样找到主语 “key”？又靠什么防止偷看 “is”？',
    },
    answer: {
      en: 'At “cabinets,” form a query and score it against the keys for the prefix. A high score for “key” gives its value vector a large share of the mixture. A causal mask excludes “is” before normalization. That describes a possible route for information. Inspect the head before claiming it actually learned agreement.',
      zh: '在 “cabinets” 处生成查询，逐个给前缀中各词的键打分。若 “key” 的得分高，它的值向量在混合结果中就占得多。因果掩码在归一化前排除 “is”。这是一条可行的信息路径。要说某个头真学到了主谓一致，还得检查它的行为。',
    },
    reading: [
      {
        id: 'neural-networks-physical-systems-emergent',
        alias: {
          en: 'Hopfield networks',
          zh: '霍普菲尔德网络',
        },
        goal: {
          en: 'How can local updates recover a pattern from a partial memory?',
          zh: '只记得一部分，怎样靠局部更新找回完整模式？',
        },
      },
      {
        id: 'long-short-term-memory',
        alias: {
          en: 'LSTM',
          zh: '长短期记忆网络',
        },
        goal: {
          en: 'What happens to a distant learning signal after many small multiplications?',
          zh: '一条远处传来的学习信号，经过许多次微小的缩放，还剩多少？',
        },
      },
      {
        id: 'mathematics-statistical-machine-translation',
        alias: {
          en: 'Statistical translation',
          zh: '统计机器翻译',
        },
        goal: {
          en: 'Which source word most likely accounts for the word you just translated?',
          zh: '刚译出的这个词，最可能对应原文里的哪个词？',
        },
      },
      {
        id: 'sequence-sequence-learning-neural-networks',
        alias: {
          en: 'Sequence to sequence',
          zh: '序列到序列',
        },
        goal: {
          en: 'Why does reversing the input shorten some dependencies while lengthening others?',
          zh: '把输入倒过来，为什么有些依赖变短，有些反而变长？',
        },
      },
      {
        id: 'neural-machine-translation-jointly-learning',
        alias: {
          en: 'Learned alignment',
          zh: '可学习的对齐',
        },
        goal: {
          en: 'How can the decoder revisit a different source word at each step?',
          zh: '解码器怎样在每一步回看原文中不同的词？',
        },
      },
      {
        id: 'attention-all-you-need',
        alias: {
          en: 'Transformer attention',
          zh: 'Transformer 注意力',
        },
        goal: {
          en: 'Which vector asks, which ones match, and which ones actually get mixed?',
          zh: '哪个向量发起查询，哪些向量负责匹配，最后混合的又是哪些向量？',
        },
      },
      {
        id: 'roformer',
        alias: {
          en: 'Rotary positions',
          zh: '旋转位置编码',
        },
        goal: {
          en: 'Why does rotating two vectors make their dot product sensitive to relative position?',
          zh: '两个向量各自旋转后，点积为什么能反映相对位置？',
        },
      },
      {
        id: 'mamba',
        alias: {
          en: 'Mamba',
          zh: 'Mamba 选择性状态空间',
        },
        goal: {
          en: 'How can a state select what to remember without rescoring the prefix?',
          zh: '不逐个重算前文的分数，一个状态怎样选择要留下的信息？',
        },
      },
    ],
  },
  {
    id: 'serving',
    label: {
      en: 'Decoding & KV cache',
      zh: '推理与 KV 缓存',
    },
    title: {
      en: 'Where does the time go during decoding?',
      zh: '生成下一个词，时间花在哪儿？',
    },
    mission: {
      en: 'Many people send long prompts and ask for short replies. Would paging the KV cache fix every delay? Which timings would tell you?',
      zh: '许多人同时发来长提示，只要一句短答。把 KV 缓存分页就能消除所有延迟吗？该计哪些时间？',
    },
    answer: {
      en: 'Measure the wait in the queue, time spent processing the prompt and time per generated token separately. Paging reduces wasted cache capacity. FlashAttention cuts traffic while computing attention. Speculative decoding helps when a draft is cheap and many guesses survive verification. Also move a key fact through the prompt and check the answers.',
      zh: '分开测量排队时间、处理提示所花的时间和每个生成词元的耗时。分页能减少缓存空间浪费。FlashAttention 能减少计算注意力时的数据搬运。草稿便宜且多数猜测能通过验证，推测解码才有机会提速。还要把关键事实挪到提示的不同位置，看答案对不对。',
    },
    reading: [
      {
        id: 'flashattention',
        alias: {
          en: 'FlashAttention',
          zh: 'FlashAttention 分块注意力',
        },
        goal: {
          en: 'How can one head read scores in blocks and still produce the same weighted answer up to rounding?',
          zh: '一个头分块读取分数，怎样让加权结果只差一点舍入误差？',
        },
      },
      {
        id: 'efficient-memory-management-large-language',
        alias: {
          en: 'PagedAttention',
          zh: 'PagedAttention 与 KV 缓存',
        },
        goal: {
          en: 'When one more token spills into a fresh page, how many slots stay empty?',
          zh: '一个新词元挤进新分配的页，空着的槽位还有多少？',
        },
      },
      {
        id: 'fast-inference-transformers-speculative-decoding',
        alias: {
          en: 'Speculative decoding',
          zh: '推测解码',
        },
        goal: {
          en: 'Which guesses from the small model can the large model accept together?',
          zh: '小模型连续猜了几个词，大模型一次能接纳哪些？',
        },
      },
      {
        id: 'lost-middle',
        alias: {
          en: 'Lost in the Middle',
          zh: '长上下文中的位置',
        },
        goal: {
          en: 'If a fact fits in the cache, can the model use it equally well at any position?',
          zh: '一条事实能放进缓存，放在哪个位置都一样好用吗？',
        },
      },
    ],
    warmup: 'attention-all-you-need',
    warmupLabel: {
      en: 'First, trace a query, its keys and their values',
      zh: '先跟着图走一遍查询、键和值',
    },
  },
  {
    id: 'training',
    label: {
      en: 'Backprop & training',
      zh: '反向传播与训练',
    },
    title: {
      en: 'How does a gradient get through a deep net?',
      zh: '梯度怎样穿过深层网络？',
    },
    mission: {
      en: 'An early weight barely changes. Which measurements separate a broken derivative from a bad step size?',
      zh: '靠近输入的一个权重几乎没动。怎样分清是求导出了错，还是步长不合适？',
    },
    answer: {
      en: 'On a small fixed batch, compare a numerical slope with backpropagation away from corners. If they agree, trace gradient norms layer by layer. Check whether clipping or Adam changed the update scale. A residual shortcut contributes an identity path that you can trace separately.',
      zh: '固定一小批样本，避开不可导点，把数值斜率与反向传播结果对照。若两者吻合，逐层查看梯度范数。再检查裁剪或 Adam 是否改变了更新幅度。残差捷径还提供一条恒等路径，可以单独追踪。',
    },
    reading: [
      {
        id: 'approximation-superpositions-sigmoidal-function',
        alias: {
          en: 'Approximation',
          zh: '神经网络的函数逼近',
        },
        goal: {
          en: 'If a network can approximate a curve, what remains to be solved before it can learn it?',
          zh: '网络有能力逼近一条曲线，离真正学会还差哪一步？',
        },
      },
      {
        id: 'learning-representations-back-propagating-errors',
        alias: {
          en: 'Backpropagation',
          zh: '反向传播',
        },
        goal: {
          en: 'When a value feeds two branches, which derivatives must be added on the way back?',
          zh: '一个值分给两条支路，回传时哪几项导数要在这里会合？',
        },
      },
      {
        id: 'understanding-difficulty-training-deep-feedforward',
        alias: {
          en: 'Glorot initialization',
          zh: 'Glorot 初始化',
        },
        goal: {
          en: 'How do input and output widths pull the initial weight scale in different directions?',
          zh: '输入和输出的宽度怎样共同影响权重的初始尺度？',
        },
      },
      {
        id: 'delving-deep-rectifiers',
        alias: {
          en: 'Rectifier initialization',
          zh: '整流网络初始化',
        },
        goal: {
          en: 'If an activation drops half the signal, how should the weight variance compensate?',
          zh: '激活函数截掉一半信号，权重方差该怎么补偿？',
        },
      },
      {
        id: 'difficulty-training-recurrent-neural-networks',
        alias: {
          en: 'Recurrent gradients',
          zh: '循环网络的梯度',
        },
        goal: {
          en: 'Why can clipping tame a large gradient yet leave a tiny one just as small?',
          zh: '裁剪能压住过大的梯度，为什么却救不了过小的梯度？',
        },
      },
      {
        id: 'adam-method-stochastic-optimization',
        alias: {
          en: 'Adam',
          zh: 'Adam 优化器',
        },
        goal: {
          en: 'How do the two running averages change what the first update remembers about a gradient?',
          zh: '经过两种滑动平均，第一次更新保留了梯度的哪些信息？',
        },
      },
      {
        id: 'batch-normalization',
        alias: {
          en: 'Batch normalization',
          zh: '批归一化',
        },
        goal: {
          en: 'During training, how can a different example change this one’s output?',
          zh: '训练时，换掉另一个样本，怎么连当前样本的输出也变了？',
        },
      },
      {
        id: 'layer-normalization',
        alias: {
          en: 'Layer normalization',
          zh: '层归一化',
        },
        goal: {
          en: 'Which features share a mean when the calculation stays within one example?',
          zh: '计算限制在一个样本内，哪些特征共用一个均值？',
        },
      },
      {
        id: 'deep-residual-learning-image-recognition',
        alias: {
          en: 'Residual networks',
          zh: '残差网络',
        },
        goal: {
          en: 'If the learned branch goes quiet, what still travels along the shortcut?',
          zh: '学出来的分支没了信号，捷径上还有什么能通过？',
        },
      },
    ],
  },
  {
    id: 'agents',
    label: {
      en: 'Agents & coding',
      zh: '智能体与编程',
    },
    title: {
      en: 'Can an agent finish the job?',
      zh: '智能体能把事情办完吗？',
    },
    mission: {
      en: 'An assistant produces a patch that applies cleanly. What evidence would let you mark a bug as fixed?',
      zh: '编程助手交来一份能顺利应用的补丁。还要哪些证据才能把缺陷标为已修复？',
    },
    answer: {
      en: 'Recreate the failing case, apply the patch, and rerun it alongside tests for existing behavior. Check the issue’s requirements that tests miss. A passing candidate among many attempts says little about how often the first suggestion works. Record the attempt budget and the number of issues resolved.',
      zh: '先复现失败用例，应用补丁，再把这个用例和原有功能的测试一起跑一遍。对照问题描述补查测试没覆盖的要求。多次尝试中有一个方案能过，很难说明第一条建议有多可靠。记录每题能试几次、最终解决几题。',
    },
    reading: [
      {
        id: 'react',
        alias: {
          en: 'ReAct',
          zh: '推理与行动',
        },
        goal: {
          en: 'How does an observation after an action reveal a missing requirement?',
          zh: '执行动作后，怎样从观察结果发现还有一项要求没满足？',
        },
      },
      {
        id: 'toolformer',
        alias: {
          en: 'Toolformer',
          zh: '学习调用工具',
        },
        goal: {
          en: 'How can the next few words tell you whether a tool call helped?',
          zh: '怎样用接下来几个词的预测效果，判断调用工具有没有帮助？',
        },
      },
      {
        id: 'generative-agents',
        alias: {
          en: 'Generative agents',
          zh: '生成式智能体',
        },
        goal: {
          en: 'When should a relevant old promise outrank the latest observation in memory?',
          zh: '回忆时，什么时候一条相关的旧承诺该排在刚发生的事前面？',
        },
      },
      {
        id: 'evaluating-large-language-models-trained',
        alias: {
          en: 'HumanEval',
          zh: '代码生成评测',
        },
        goal: {
          en: 'Does finding one passing program in several tries tell you how good the first try was?',
          zh: '试好几次找到一个能通过的程序，能说明第一次写得多好吗？',
        },
      },
      {
        id: 'swe-bench',
        alias: {
          en: 'SWE-bench',
          zh: '真实仓库修复',
        },
        goal: {
          en: 'Which checks turn an applicable patch into a resolved repository issue?',
          zh: '补丁能打上去，接下来还得通过哪些检查才算解决了仓库里的问题？',
        },
      },
      {
        id: 'measuring-massive-multitask-language-understanding',
        alias: {
          en: 'MMLU',
          zh: '多学科知识评测',
        },
        goal: {
          en: 'Why might an agent’s exam score move while its coding ability stays unchanged?',
          zh: '智能体写代码的能力没变，综合考试分数为什么会变？',
        },
      },
    ],
  },
  {
    id: 'words',
    label: {
      en: 'Words & tokens',
      zh: '词向量与分词',
    },
    title: {
      en: 'How does a word become a vector?',
      zh: '词怎样变成向量？',
    },
    mission: {
      en: 'A new word has a familiar ending. How can two models use that ending in different ways?',
      zh: '一个生词有个眼熟的词尾。两种模型怎样用上这个词尾？',
    },
    answer: {
      en: 'A subword vector model can sum overlapping character fragments that recur in known words. A byte-pair tokenizer follows its learned merge order to cut the string into a sequence of pieces. Inspect which fragments overlap in one case and which pieces tile the word in the other.',
      zh: '子词向量模型可以把熟词里也出现过的字符片段向量相加，这些片段允许重叠。字节对编码则按学到的合并顺序切出一串词元。把两份结果写下来，看前者哪些片段重叠，后者怎样首尾相接拼回原词。',
    },
    reading: [
      {
        id: 'mathematical-theory-communication',
        alias: {
          en: 'Shannon entropy',
          zh: '香农熵',
        },
        goal: {
          en: 'If the names of two outcomes trade places, should the average surprise change?',
          zh: '交换两个结果的名字，平均意外程度会变吗？',
        },
      },
      {
        id: 'neural-probabilistic-language-model',
        alias: {
          en: 'Neural language models',
          zh: '神经语言模型',
        },
        goal: {
          en: 'How does a better guess on one word affect perplexity for a whole phrase?',
          zh: '只把一个词猜得更准，整段话的困惑度怎样变化？',
        },
      },
      {
        id: 'efficient-estimation-word-representations-vector',
        alias: {
          en: 'Word2vec',
          zh: 'Word2vec 词向量',
        },
        goal: {
          en: 'How can two neighbors vote for the word between them?',
          zh: '左右两个邻居怎样一起为中间那个词投票？',
        },
      },
      {
        id: 'distributed-representations-words-phrases-their',
        alias: {
          en: 'Negative sampling',
          zh: '负采样',
        },
        goal: {
          en: 'Which way does learning push a random word that scored far too well?',
          zh: '随机抽来的词拿了过高的分，学习会把它往哪个方向推？',
        },
      },
      {
        id: 'glove',
        alias: {
          en: 'GloVe',
          zh: 'GloVe 共现统计',
        },
        goal: {
          en: 'What should a word pair’s score track when its co-occurrence count doubles?',
          zh: '两个词共同出现的次数翻倍，模型要拟合的分数怎样变？',
        },
      },
      {
        id: 'enriching-word-vectors-subword-information',
        alias: {
          en: 'Character n-grams',
          zh: '字符片段',
        },
        goal: {
          en: 'How many overlapping fragments can a word share with its relatives?',
          zh: '一个词能和它的同根词共享多少个相互重叠的片段？',
        },
      },
      {
        id: 'neural-machine-translation-rare-words',
        alias: {
          en: 'Byte-pair encoding',
          zh: '字节对编码',
        },
        goal: {
          en: 'What changes throughout the corpus when a frequent neighboring pair becomes one token?',
          zh: '把一对常见的相邻符号合成一个词元，整个语料库会发生什么变化？',
        },
      },
    ],
  },
  {
    id: 'pretrain',
    label: {
      en: 'Pretraining',
      zh: '语言模型预训练',
    },
    title: {
      en: 'What does the training task teach?',
      zh: '训练任务教会了模型什么？',
    },
    mission: {
      en: 'You want to fill a blank in the middle of a sentence. Which reader can see the ending, and how would you give that clue to a next-token model?',
      zh: '要填句子中间的空，哪种模型能看到句尾？怎样把这条线索也交给预测下一个词的模型？',
    },
    answer: {
      en: 'A masked encoder can use the words to the right of the blank. A text-to-text model can encode a gap marker and generate the missing span. For a causal model, put the whole sentence with a marked blank before the answer prompt. Compare prompts on development examples before touching the test set.',
      zh: '掩码编码器能用空格右边的词。文本到文本模型可以编码带有缺口标记的句子，再生成缺失片段。给因果模型时，把标出空格的整句放在作答提示之前。先在开发集比较提示写法，再用测试集。',
    },
    reading: [
      {
        id: 'deep-contextualized-word-representations',
        alias: {
          en: 'ELMo',
          zh: 'ELMo 上下文词向量',
        },
        goal: {
          en: 'Can the same word draw on different layers for two different tasks?',
          zh: '同一个词用在两个任务上，能从不同层提取信息吗？',
        },
      },
      {
        id: 'bert-pre-training-deep-bidirectional',
        alias: {
          en: 'BERT',
          zh: 'BERT 双向编码',
        },
        goal: {
          en: 'What evidence disappears when the masked word moves to the end?',
          zh: '把遮住的词移到句末，哪些线索消失了？',
        },
      },
      {
        id: 'exploring-limits-transfer-learning-unified',
        alias: {
          en: 'T5',
          zh: 'T5 文本到文本',
        },
        goal: {
          en: 'Why does hiding six tokens in separate gaps cost more markers than hiding one span?',
          zh: '同样遮住六个词元，分散着遮为什么比连成一段需要更多标记？',
        },
      },
      {
        id: 'improving-language-understanding-generative-pre',
        alias: {
          en: 'Generative pretraining',
          zh: '生成式预训练',
        },
        goal: {
          en: 'Which prediction task still contributes to the loss during supervised adaptation?',
          zh: '做有监督微调时，哪项预测任务仍参与损失计算？',
        },
      },
      {
        id: 'language-models-are-unsupervised-multitask',
        alias: {
          en: 'GPT-2',
          zh: 'GPT-2',
        },
        goal: {
          en: 'How does a prefix narrow the set of likely continuations?',
          zh: '前缀怎样缩小可能的续写范围？',
        },
      },
      {
        id: 'language-models-are-few-shot',
        alias: {
          en: 'GPT-3',
          zh: 'GPT-3',
        },
        goal: {
          en: 'How could the less likely first token still begin the more likely complete answer?',
          zh: '开头那个词元概率更小，整条答案反而可能性更大，为什么？',
        },
      },
      {
        id: 'finetuned-language-models-are-zero',
        alias: {
          en: 'Instruction tuning',
          zh: '指令微调',
        },
        goal: {
          en: 'Would the reported gain survive a different wording of the instruction?',
          zh: '指令换一种说法，报告里的提升还在吗？',
        },
      },
    ],
  },
  {
    id: 'scaling',
    label: {
      en: 'Scaling models',
      zh: '规模与算力',
    },
    title: {
      en: 'What does a bigger model cost?',
      zh: '模型变大，账怎么算？',
    },
    mission: {
      en: 'A team doubles the parameters on the same training budget. Which quantities shrink, and what new bottleneck might appear?',
      zh: '训练预算没变，团队却把参数翻倍。哪些量会缩小？还可能出现什么瓶颈？',
    },
    answer: {
      en: 'In the simple dense compute estimate, doubling parameters halves the affordable token count. Sharding can reduce state memory per worker. Sparse experts change how much of the model runs per token, but skewed routing can fill one expert while others sit idle. Include failed trials in the energy bill.',
      zh: '按稠密模型的简化计算量估算，参数翻倍，能训练的词元数就减半。分片能减少每个节点存的模型状态。稀疏专家改变了每个词元实际调用的参数量，路由偏斜却会让一些专家爆满、另一些闲着。算能耗时，失败的试验也要记账。',
    },
    reading: [
      {
        id: 'scaling-laws-neural-language-models',
        alias: {
          en: 'Scaling laws',
          zh: '规模定律',
        },
        goal: {
          en: 'How does a fitted power law divide extra compute between more parameters and more text?',
          zh: '拟合出的幂律怎样把新增算力分给参数和文本？',
        },
      },
      {
        id: 'training-compute-optimal-large-language',
        alias: {
          en: 'Chinchilla',
          zh: '计算最优训练',
        },
        goal: {
          en: 'How much training data must you give up to fit a larger dense model into the same budget?',
          zh: '预算不变，换成更大的稠密模型，就得少读多少数据？',
        },
      },
      {
        id: 'zero-memory-optimizations-toward-training',
        alias: {
          en: 'ZeRO',
          zh: 'ZeRO 状态分片',
        },
        goal: {
          en: 'If each worker keeps just one shard, which copies of the training state disappear?',
          zh: '每个工作节点只留一片，哪些重复存储的训练状态就能省掉？',
        },
      },
      {
        id: 'outrageously-large-neural-networks',
        alias: {
          en: 'Sparse experts',
          zh: '稀疏混合专家',
        },
        goal: {
          en: 'Which expert outputs get mixed, and how much weight does the router give each one?',
          zh: '哪些专家的输出会混合？路由器各给多少权重？',
        },
      },
      {
        id: 'switch-transformers',
        alias: {
          en: 'Switch Transformers',
          zh: '单专家路由',
        },
        goal: {
          en: 'Why can one expert overflow while the whole layer still has room?',
          zh: '整层明明还有空位，为什么一个专家会接不下任务？',
        },
      },
      {
        id: 'energy-policy-considerations-deep-learning',
        alias: {
          en: 'Training energy',
          zh: '训练能耗',
        },
        goal: {
          en: 'Which runs disappear from the estimate if you count only the winning configuration?',
          zh: '只统计最后胜出的配置，哪些试验的消耗会从账上消失？',
        },
      },
    ],
  },
  {
    id: 'adapt',
    label: {
      en: 'Adapting a model',
      zh: '模型适配与压缩',
    },
    title: {
      en: 'Which weights really need to move?',
      zh: '到底哪些权重需要动？',
    },
    mission: {
      en: 'You can fit a frozen model in memory but cannot train a full copy. Where can you save space, and how would you check the cost in quality?',
      zh: '内存装得下冻结的模型，却放不下整套训练状态。哪些地方能省？怎么检查效果损失？',
    },
    answer: {
      en: 'LoRA trains two thin matrices per adapted weight matrix. Count both before choosing the rank. QLoRA also reduces storage for the frozen base, with some space still needed for scales. Measure peak training memory and test both the target task and a task you want to preserve.',
      zh: 'LoRA 为每个要调整的权重矩阵训练两个窄矩阵。选秩之前，两个矩阵的参数都要算。QLoRA 还压缩了冻结底座，量化尺度仍要占空间。量一下训练的峰值内存，再测试新任务和一项想保住的旧任务。',
    },
    reading: [
      {
        id: 'dropout',
        alias: {
          en: 'Dropout',
          zh: '随机失活',
        },
        goal: {
          en: 'How much does an activation fluctuate when you sometimes drop it during training?',
          zh: '训练时随机抹掉一个激活值，会带来多大波动？',
        },
      },
      {
        id: 'lottery-ticket-hypothesis',
        alias: {
          en: 'Lottery tickets',
          zh: '彩票假说',
        },
        goal: {
          en: 'After repeated pruning, what fraction of the original connections survives?',
          zh: '反复剪枝后，最初的连接还剩几成？',
        },
      },
      {
        id: 'distilling-knowledge-neural-network',
        alias: {
          en: 'Distillation',
          zh: '知识蒸馏',
        },
        goal: {
          en: 'How can a smaller student learn from the teacher’s second choice?',
          zh: '小模型能从老师排第二的答案里学到什么？',
        },
      },
      {
        id: 'model-agnostic-meta-learning-fast',
        alias: {
          en: 'MAML',
          zh: '模型无关元学习',
        },
        goal: {
          en: 'What makes a starting point useful after just one learning step?',
          zh: '只允许学一步，怎样的起点才算好？',
        },
      },
      {
        id: 'overcoming-catastrophic-forgetting-neural-networks',
        alias: {
          en: 'Elastic weight consolidation',
          zh: '弹性权重巩固',
        },
        goal: {
          en: 'How does a penalty for moving an old weight shift the new optimum?',
          zh: '偏离旧权重要付出代价，新的最优点会移向哪里？',
        },
      },
      {
        id: 'lora-low-rank-adaptation-large',
        alias: {
          en: 'LoRA',
          zh: '低秩适配',
        },
        goal: {
          en: 'When do the two adapter matrices together cost as much as a full update?',
          zh: '两个适配矩阵加起来，什么时候和完整更新一样大？',
        },
      },
      {
        id: 'qlora',
        alias: {
          en: 'QLoRA',
          zh: '量化低秩适配',
        },
        goal: {
          en: 'Once the base weights are compressed, how much storage goes to their scales?',
          zh: '底座权重压缩后，还得留多少空间存量化尺度？',
        },
      },
    ],
  },
  {
    id: 'reasoning',
    label: {
      en: 'Reasoning',
      zh: '推理与验证',
    },
    title: {
      en: 'Which line of reasoning should you trust?',
      zh: '哪条推理更可信？',
    },
    mission: {
      en: 'Five solutions agree on the answer. Four copied the same unit error. Which check would majority voting miss?',
      zh: '五份解答给出相同答案，其中四份照搬了同一个单位错误。多数表决会漏掉哪项检查？',
    },
    answer: {
      en: 'Agreement is weak evidence if errors travel together. Recompute each conversion and check that quantities being added have compatible units. A step verifier could flag the first bad conversion even when the final answers match. Its own judgments still need examples with known solutions.',
      zh: '错误会一起出现时，一致意见的说服力就弱了。逐步重算单位换算，检查相加的量能否用同一单位表示。即使最后答案相同，逐步验证器也有机会指出第一处换算错误。验证器本身还得用已知解的例题检验。',
    },
    reading: [
      {
        id: 'chain-thought-prompting-elicits-reasoning',
        alias: {
          en: 'Chain of thought',
          zh: '思维链',
        },
        goal: {
          en: 'Where does a count of crates turn into a count of boxes and then a mass?',
          zh: '哪一步把筐数换成盒数，又在哪一步换成质量？',
        },
      },
      {
        id: 'self-consistency-improves-chain-thought',
        alias: {
          en: 'Self-consistency',
          zh: '自洽性采样',
        },
        goal: {
          en: 'Which assumption makes a majority of independent answers more dependable?',
          zh: '独立作答后取多数，满足什么条件才更可靠？',
        },
      },
      {
        id: 'tree-thoughts',
        alias: {
          en: 'Tree of Thoughts',
          zh: '思维树',
        },
        goal: {
          en: 'How many new candidates must you inspect if one more path survives each round?',
          zh: '每一轮多留一条路径，就得多检查多少个新候选？',
        },
      },
      {
        id: 'let-s-verify-step-step',
        alias: {
          en: 'Step verification',
          zh: '逐步验证',
        },
        goal: {
          en: 'How much can one weak step pull down an otherwise strong solution?',
          zh: '解法其余步骤都扎实，一步没把握能把总分拉低多少？',
        },
      },
      {
        id: 'deepseek-r1',
        alias: {
          en: 'DeepSeek-R1',
          zh: 'DeepSeek-R1 相对奖励',
        },
        goal: {
          en: 'If every answer in a group earns the same reward, what comparison remains for learning?',
          zh: '同组答案的奖励完全相同，还能从组内比较学到什么？',
        },
      },
    ],
  },
  {
    id: 'alignment',
    label: {
      en: 'Preferences',
      zh: '偏好学习',
    },
    title: {
      en: 'Whose preference does the model learn?',
      zh: '模型学到的是谁的偏好？',
    },
    mission: {
      en: 'A shortcut earns more reward but leaves a mess. Would switching from human votes to an automated judge fix the problem?',
      zh: '走捷径能多拿奖励，却留下一片狼藉。把人类投票换成自动评委就能解决吗？',
    },
    answer: {
      en: 'First show the side effects in the comparison and see whether they change the chosen answer. A judge that sees only the finish time can repeat the same mistake. DPO can increase the odds of a preferred reply relative to a reference, even if the preference overlooks damage.',
      zh: '先把副作用展示给评判者，看看选择会不会变。只看到完成时间的自动评委可能照样犯错。即便偏好标签忽略了损害，DPO 也能让策略相对参考模型更倾向获选的回答。',
    },
    reading: [
      {
        id: 'deep-reinforcement-learning-human-preferences',
        alias: {
          en: 'Human comparisons',
          zh: '人类比较反馈',
        },
        goal: {
          en: 'What can a vote between two short clips teach a reward model?',
          zh: '两段短片二选一，能教给奖励模型什么？',
        },
      },
      {
        id: 'training-language-models-follow-instructions',
        alias: {
          en: 'InstructGPT',
          zh: '指令与人类反馈',
        },
        goal: {
          en: 'How much reward remains after charging for a reply’s departure from the reference policy?',
          zh: '回答偏离参考策略要付出代价，扣掉之后还剩多少奖励？',
        },
      },
      {
        id: 'constitutional-ai',
        alias: {
          en: 'Constitutional AI',
          zh: '原则指导的反馈',
        },
        goal: {
          en: 'If a judge sounds certain, how far should its confidence move the learner?',
          zh: '评委语气笃定，它的信心应该在多大程度上左右学习？',
        },
      },
      {
        id: 'direct-preference-optimization',
        alias: {
          en: 'DPO',
          zh: '直接偏好优化',
        },
        goal: {
          en: 'How does the loss compare two answers against a fixed reference model?',
          zh: '损失函数怎样借助固定的参考模型来比较两条回答？',
        },
      },
      {
        id: 'concrete-problems-ai-safety',
        alias: {
          en: 'Side effects',
          zh: '目标与副作用',
        },
        goal: {
          en: 'What damage can slip through when a score rewards speed alone?',
          zh: '只给速度打分，会漏掉哪些损害？',
        },
      },
    ],
  },
  {
    id: 'search',
    label: {
      en: 'Retrieval & RAG',
      zh: '检索与生成',
    },
    title: {
      en: 'Where did the answer come from?',
      zh: '答案从哪里来？',
    },
    mission: {
      en: 'Your search system returned the right paragraph, yet the answer is wrong. Which stages would you test separately?',
      zh: '搜索系统已经找到了正确段落，答案却错了。你会分开查哪些环节？',
    },
    answer: {
      en: 'First check the rank and weight of the useful passage among distractors. Feed just that passage to the reader to isolate answer selection. Score the returned words against a reference, then inspect whether the claim follows from the passage and whether it answers the question.',
      zh: '先看有用段落在干扰项中的名次和权重。只把这一段给阅读模型，单独检查它怎样挑答案。把返回的词与参考答案对照计分，再读一遍，核实段落能否支持这个说法，以及它有没有答到点上。',
    },
    reading: [
      {
        id: 'probabilistic-relevance-framework',
        alias: {
          en: 'BM25',
          zh: 'BM25 词项检索',
        },
        goal: {
          en: 'How does padding a document weaken evidence from a repeated term?',
          zh: '往文档里添无关文字，为什么会削弱重复关键词的分量？',
        },
      },
      {
        id: 'efficient-robust-approximate-nearest-neighbor',
        alias: {
          en: 'HNSW',
          zh: '分层近邻图',
        },
        goal: {
          en: 'How can a few long links lead you to the part of a graph worth searching closely?',
          zh: '几条远距离的边怎样把你引向值得细找的那片区域？',
        },
      },
      {
        id: 'dense-passage-retrieval-open-domain',
        alias: {
          en: 'Dense retrieval',
          zh: '稠密检索',
        },
        goal: {
          en: 'What should happen to a useful passage’s score relative to a tempting wrong one?',
          zh: '与看似相关的错误段落相比，正确段落的分数应该怎样变化？',
        },
      },
      {
        id: 'retrieval-augmented-generation-knowledge-intensive',
        alias: {
          en: 'RAG',
          zh: '检索增强生成',
        },
        goal: {
          en: 'How does a retrieved passage’s weight affect the answer the generator favors?',
          zh: '段落的检索权重会怎样影响生成器更偏爱的答案？',
        },
      },
      {
        id: 'squad',
        alias: {
          en: 'SQuAD',
          zh: '阅读理解评测',
        },
        goal: {
          en: 'How can an answer contain all the right words and still lose points?',
          zh: '正确的词一个没少，回答怎么还会丢分？',
        },
      },
      {
        id: 'truthfulqa',
        alias: {
          en: 'TruthfulQA',
          zh: '真实性问答',
        },
        goal: {
          en: 'Can a system score well for truth while offering very little help?',
          zh: '一个系统几乎帮不上忙，真实性得分还能很高吗？',
        },
      },
    ],
  },
  {
    id: 'denoise',
    label: {
      en: 'Diffusion & flow',
      zh: '扩散与流',
    },
    title: {
      en: 'How do you get from noise to a picture?',
      zh: '怎样从噪声走到图像？',
    },
    mission: {
      en: 'Two samplers start at the same noisy point and end in different places. What would you hold fixed to find out why?',
      zh: '两个采样器从同一个噪声点起步，终点却不同。你会先固定哪些条件来查原因？',
    },
    answer: {
      en: 'Fix the network, initial point and time grid. Check whether a step adds fresh noise or follows a deterministic update. Then keep the update rule fixed and refine the grid to measure numerical error. A learned velocity and the solver used to follow it are separate choices.',
      zh: '固定网络、起点和时间网格。先看每一步会不会再加噪声，还是按确定的规则更新。随后固定更新规则、加密时间网格，量一量数值误差。学习什么速度场和用什么求解器沿它前进，是两项不同的选择。',
    },
    reading: [
      {
        id: 'deep-unsupervised-learning-using-nonequilibrium',
        alias: {
          en: 'Forward diffusion',
          zh: '正向扩散',
        },
        goal: {
          en: 'When each step adds noise, how much can you still predict about the original pixel?',
          zh: '每一步都加噪声，原来的像素还剩多少信息可以预测？',
        },
      },
      {
        id: 'denoising-diffusion-probabilistic-models',
        alias: {
          en: 'DDPM',
          zh: 'DDPM 去噪扩散',
        },
        goal: {
          en: 'Which fraction of the noisy value comes from the clean pixel and which from the noise draw?',
          zh: '带噪值里，多少来自干净像素，多少来自抽到的噪声？',
        },
      },
      {
        id: 'denoising-diffusion-implicit-models',
        alias: {
          en: 'DDIM',
          zh: '隐式扩散采样',
        },
        goal: {
          en: 'If the noisy point stays put, how does a new noise estimate change the previous point?',
          zh: '当前噪声点不动，换一份噪声估计，上一步的位置怎么变？',
        },
      },
      {
        id: 'score-based-generative-modeling-through',
        alias: {
          en: 'Score-based models',
          zh: '基于分数的生成模型',
        },
        goal: {
          en: 'What direction does the gradient of log density suggest before adding random motion?',
          zh: '加上随机扰动前，对数密度的梯度指向哪里？',
        },
      },
      {
        id: 'neural-ordinary-differential-equations',
        alias: {
          en: 'Neural ODEs',
          zh: '神经常微分方程',
        },
        goal: {
          en: 'How much does a finite step miss when the true trajectory bends?',
          zh: '真实轨迹会弯，用有限步长前进会偏离多远？',
        },
      },
      {
        id: 'flow-matching-generative-modeling',
        alias: {
          en: 'Flow matching',
          zh: '流匹配',
        },
        goal: {
          en: 'Given a start, a target and a time, which velocity should the network learn to predict?',
          zh: '给定起点、终点和时间，网络该学着预测哪个速度？',
        },
      },
    ],
  },
  {
    id: 'control',
    label: {
      en: 'Image control',
      zh: '图像生成控制',
    },
    title: {
      en: 'How do you steer an image generator?',
      zh: '怎样控制生成的画面？',
    },
    mission: {
      en: 'You want a red bicycle in exactly the position of a sketch. Would raising the text guidance scale solve both requests?',
      zh: '想要一辆红色自行车，位置还得和草图完全一致。只调高文本引导强度就够了吗？',
    },
    answer: {
      en: 'Text guidance can amplify the difference made by the words “red bicycle.” A spatial condition carries the layout of the sketch. Fix the starting noise, vary one control at a time, and score color and outline separately. Stronger guidance alone gives no pixel-level guarantee.',
      zh: '文本引导可以放大“红色自行车”这几个字带来的预测差异。草图布局则由空间条件传递。固定初始噪声，每次只动一项，分开检查颜色和轮廓。把引导调强也不能保证逐像素对齐。',
    },
    reading: [
      {
        id: 'high-resolution-image-synthesis-latent',
        alias: {
          en: 'Latent diffusion',
          zh: '潜空间扩散',
        },
        goal: {
          en: 'How many image locations still need to consult every text slot after compression?',
          zh: '图像压缩后，还有多少个位置要逐一查询所有文本位置？',
        },
      },
      {
        id: 'classifier-free-diffusion-guidance',
        alias: {
          en: 'Classifier-free guidance',
          zh: '无分类器引导',
        },
        goal: {
          en: 'Which way does the prediction move when you amplify the effect of the prompt?',
          zh: '放大提示词带来的差异，预测会朝哪个方向移动？',
        },
      },
      {
        id: 'adding-conditional-control-text-image',
        alias: {
          en: 'ControlNet',
          zh: 'ControlNet 空间控制',
        },
        goal: {
          en: 'How can a branch that contributes zero at first learn to steer the result?',
          zh: '一开始贡献为零的分支，怎么学会控制结果？',
        },
      },
      {
        id: 'scalable-diffusion-models-transformers',
        alias: {
          en: 'Diffusion transformers',
          zh: '扩散 Transformer',
        },
        goal: {
          en: 'When patches get wider, how many image-to-image attention pairs disappear?',
          zh: '图块变大后，图像内部要计算的注意力配对少了多少？',
        },
      },
    ],
  },
  {
    id: 'generators',
    label: {
      en: 'Generative models',
      zh: '生成模型',
    },
    title: {
      en: 'How do you teach a model to draw?',
      zh: '怎样教模型画图？',
    },
    mission: {
      en: 'A generator makes sharp faces but repeats the same one. Which comparison would reveal the missing variety?',
      zh: '生成器画的人脸很清楚，可总是同一张。怎样对比才能发现它缺乏多样性？',
    },
    answer: {
      en: 'Hold the rendering settings fixed and draw many latent codes. Compare how often distinct kinds of examples appear in real and generated samples. A critic can use missing regions to distinguish distributions. Changing one style input checks control, while checking coverage requires many draws.',
      zh: '固定渲染设置，抽取许多潜在编码。比较真实样本与生成样本中不同类型各出现多少次。判别函数可以利用缺失的区域区分两种分布。改变一项风格输入能检查可控性，要看覆盖情况还得多次抽样。',
    },
    reading: [
      {
        id: 'auto-encoding-variational-bayes',
        alias: {
          en: 'Variational autoencoders',
          zh: '变分自编码器',
        },
        goal: {
          en: 'How can a random draw still carry a gradient back to the encoder?',
          zh: '抽样带有随机性，梯度怎样还能传回编码器？',
        },
      },
      {
        id: 'neural-discrete-representation-learning',
        alias: {
          en: 'VQ-VAE',
          zh: '向量量化自编码器',
        },
        goal: {
          en: 'Can the chosen code change abruptly while the distance penalty stays the same?',
          zh: '选中的编码能突然跳变，距离惩罚却保持不变吗？',
        },
      },
      {
        id: 'pixel-recurrent-neural-networks',
        alias: {
          en: 'PixelRNN',
          zh: '逐像素生成',
        },
        goal: {
          en: 'Which earlier color values are available when the model predicts blue?',
          zh: '模型预测蓝色通道时，已经知道哪些颜色值？',
        },
      },
      {
        id: 'generative-adversarial-nets',
        alias: {
          en: 'GAN',
          zh: '生成对抗网络',
        },
        goal: {
          en: 'If the generator keeps drawing the same thing, what does the discriminator see there?',
          zh: '生成器总画同一样东西，判别器会在那个区域看到什么？',
        },
      },
      {
        id: 'wasserstein-gan',
        alias: {
          en: 'Wasserstein GAN',
          zh: '基于搬运距离的生成对抗网络',
        },
        goal: {
          en: 'How far would probability mass need to travel to match the real examples?',
          zh: '概率质量要搬多远，才能和真实样本的分布对齐？',
        },
      },
      {
        id: 'style-based-generator-architecture-generative',
        alias: {
          en: 'StyleGAN',
          zh: '风格生成网络',
        },
        goal: {
          en: 'How can you change contrast while leaving a brightness offset alone?',
          zh: '怎样改变对比度，同时保持亮度偏置不动？',
        },
      },
    ],
  },
  {
    id: 'vision',
    label: {
      en: 'Image recognition',
      zh: '图像识别',
    },
    title: {
      en: 'How does a picture become a label?',
      zh: '图片怎样变成标签？',
    },
    mission: {
      en: 'You want a model to see more detail. Does cutting patch width in half have the same cost as adding convolution filters?',
      zh: '为了保留更多细节，把图块边长减半，和多加一些卷积核的开销一样吗？',
    },
    answer: {
      en: 'At fixed image size, halving the side gives four times as many square patches. The patch-to-patch score table grows sixteenfold under full attention. A convolution reuses weights at each location. Its work depends on kernel area and channel widths, so count those separately.',
      zh: '图像大小不变，正方形图块的边长减半，图块数就变成四倍。全注意力中，图块之间的分数表扩大到十六倍。卷积在各位置复用权重，运算量还取决于卷积核面积和通道数，得另算。',
    },
    reading: [
      {
        id: 'distinctive-image-features-scale-invariant',
        alias: {
          en: 'SIFT',
          zh: '尺度不变特征',
        },
        goal: {
          en: 'Why compare the nearest descriptor with the runner-up before accepting a match?',
          zh: '确定匹配前，为什么还要比较最近和次近的描述子？',
        },
      },
      {
        id: 'imagenet',
        alias: {
          en: 'ImageNet',
          zh: 'ImageNet 数据集',
        },
        goal: {
          en: 'What changes in an overall score when one category supplies many more images?',
          zh: '一类图片多了很多，总体分数会怎么变？',
        },
      },
      {
        id: 'gradient-based-learning-applied-document',
        alias: {
          en: 'LeNet',
          zh: 'LeNet 手写识别',
        },
        goal: {
          en: 'How often does a single learned filter get used on one image?',
          zh: '一张图上，同一个学出来的卷积核会用多少次？',
        },
      },
      {
        id: 'imagenet-classification-deep-convolutional-neural',
        alias: {
          en: 'AlexNet',
          zh: 'AlexNet 分类',
        },
        goal: {
          en: 'How far can the correct label fall before top-five scoring notices?',
          zh: '正确标签的名次掉到哪里，前五名错误率才会反映出来？',
        },
      },
      {
        id: 'very-deep-convolutional-networks-large',
        alias: {
          en: 'VGG',
          zh: 'VGG 深层卷积',
        },
        goal: {
          en: 'How can a stack of small filters cover the same area with fewer weights?',
          zh: '怎样叠几个小卷积核，用较少的权重看同样大的区域？',
        },
      },
      {
        id: 'going-deeper-convolutions',
        alias: {
          en: 'Inception',
          zh: 'Inception 多分支网络',
        },
        goal: {
          en: 'Why squeeze the channels before applying an expensive wide filter?',
          zh: '用大卷积核之前，为什么先压缩通道？',
        },
      },
      {
        id: 'image-worth-16x16-words',
        alias: {
          en: 'Vision Transformer',
          zh: '视觉 Transformer',
        },
        goal: {
          en: 'How does patch size change the number of pairs that one attention head scores?',
          zh: '图块大小变了，一个注意力头得给多少对图块打分？',
        },
      },
    ],
  },
  {
    id: 'detection',
    label: {
      en: 'Boxes & masks',
      zh: '目标检测与分割',
    },
    title: {
      en: 'Which pixels belong to the object?',
      zh: '哪些像素属于这个物体？',
    },
    mission: {
      en: 'A detector finds a boat, but a segmentation system labels the whole image as water. Can pixel accuracy still look good?',
      zh: '检测器找到了小船，分割系统却把整张图都标成水。像素准确率还能很高吗？',
    },
    answer: {
      en: 'If water covers most of the image, predicting water everywhere gets most pixels right. The boat’s intersection over union is zero. Report overlap per class, then inspect the mask edges. A well-placed box alone gives no guarantee about those edges.',
      zh: '如果画面大多是水，全部猜水也能猜对大多数像素。船这一类的交并比却是零。分开报告每类的重叠程度，再看掩码边缘。框的位置准，也不能保证边缘画得准。',
    },
    reading: [
      {
        id: 'rich-feature-hierarchies-accurate-object',
        alias: {
          en: 'R-CNN',
          zh: 'R-CNN 区域卷积网络',
        },
        goal: {
          en: 'How quickly does overlap fall when the proposed box slides sideways?',
          zh: '候选框横着滑动，重叠程度降得有多快？',
        },
      },
      {
        id: 'faster-r-cnn',
        alias: {
          en: 'Faster R-CNN',
          zh: 'Faster R-CNN 候选框',
        },
        goal: {
          en: 'How does a small predicted offset move a box measured in pixels?',
          zh: '一个很小的预测偏移量，实际会让框移动多少像素？',
        },
      },
      {
        id: 'you-only-look-once',
        alias: {
          en: 'YOLO',
          zh: 'YOLO 网格检测',
        },
        goal: {
          en: 'What must each grid cell output for another candidate box?',
          zh: '每多一个候选框，网格里的每个格子要多输出什么？',
        },
      },
      {
        id: 'end-end-object-detection-transformers',
        alias: {
          en: 'DETR',
          zh: 'DETR 集合预测',
        },
        goal: {
          en: 'Why can matching one box to a new target change a second match?',
          zh: '把一个框配给另一个目标，为什么还会影响第二个框？',
        },
      },
      {
        id: 'fully-convolutional-networks-semantic-segmentation',
        alias: {
          en: 'FCN',
          zh: '全卷积分割',
        },
        goal: {
          en: 'Which metric exposes a small class that vanishes in a sea of correct pixels?',
          zh: '大片像素都分对了，什么指标能揭示一个小类别彻底消失了？',
        },
      },
      {
        id: 'u-net',
        alias: {
          en: 'U-Net',
          zh: 'U-Net 边界权重',
        },
        goal: {
          en: 'Where should errors cost more if two neighboring objects tend to merge?',
          zh: '两个相邻物体总粘在一起，哪里判错该多罚一点？',
        },
      },
      {
        id: 'segment-anything',
        alias: {
          en: 'Segment Anything',
          zh: '提示式分割',
        },
        goal: {
          en: 'When a prompt yields several masks, how could a scoring error pick the wrong one?',
          zh: '一个提示产生多个掩码，评分出错会怎样选错结果？',
        },
      },
    ],
  },
  {
    id: 'self',
    label: {
      en: 'Views & features',
      zh: '视角与特征',
    },
    title: {
      en: 'What can a model learn from another view?',
      zh: '换个视角，模型能学到什么？',
    },
    mission: {
      en: 'You photograph a mug from both sides. When should a model ignore the difference, and when should it preserve it?',
      zh: '给杯子正反各拍一张照片。模型什么时候该忽略差异，什么时候又得保留？',
    },
    answer: {
      en: 'For recognizing the mug, contrastive training can reward similar features for two views treated as a pair. To render the mug, the handle must disappear when the body blocks it. Trace how foreground opacity limits the contribution from the back in a NeRF or a Gaussian renderer.',
      zh: '认杯子时，把两种视图配成正例，对比学习就能奖励相似的表示。要把杯子画出来，杯身挡住杯柄时，杯柄就得消失。顺着 NeRF 或高斯渲染的计算，看前景的不透明度怎样限制后方的贡献。',
    },
    reading: [
      {
        id: 'simple-framework-contrastive-learning-visual',
        alias: {
          en: 'SimCLR',
          zh: 'SimCLR 对比学习',
        },
        goal: {
          en: 'How can two crops of one image teach the encoder what to keep?',
          zh: '同一张图裁出两块，怎样教编码器保留重要信息？',
        },
      },
      {
        id: 'emerging-properties-self-supervised-vision',
        alias: {
          en: 'DINO',
          zh: 'DINO 自蒸馏',
        },
        goal: {
          en: 'Why does the teacher lag behind when the student changes rapidly?',
          zh: '学生变得很快，老师为什么总落后一点？',
        },
      },
      {
        id: 'masked-autoencoders-are-scalable-vision',
        alias: {
          en: 'Masked autoencoders',
          zh: '掩码自编码器',
        },
        goal: {
          en: 'How much attention work can the encoder skip when it sees only a few patches?',
          zh: '编码器只看到少数图块时，能省下多少注意力计算？',
        },
      },
      {
        id: 'learning-transferable-visual-models-natural',
        alias: {
          en: 'CLIP',
          zh: 'CLIP 图文配对',
        },
        goal: {
          en: 'What happens to a label’s probability when the image vector turns toward a rival description?',
          zh: '图像向量转向另一句描述，原标签的概率会怎样？',
        },
      },
      {
        id: 'pointnet',
        alias: {
          en: 'PointNet',
          zh: 'PointNet 点云',
        },
        goal: {
          en: 'If you shuffle a point cloud, which features survive max pooling unchanged?',
          zh: '打乱点云顺序，哪些特征经过最大池化后依然不变？',
        },
      },
      {
        id: 'nerf-representing-scenes-neural-radiance',
        alias: {
          en: 'NeRF',
          zh: '神经辐射场',
        },
        goal: {
          en: 'How much can a bright surface contribute through a dark foreground?',
          zh: '隔着一层暗色前景，后方的亮面还能贡献多少亮度？',
        },
      },
      {
        id: '3d-gaussian-splatting-real-time',
        alias: {
          en: 'Gaussian splatting',
          zh: '高斯泼溅',
        },
        goal: {
          en: 'Why does a second translucent layer block only part of the remaining light?',
          zh: '又叠一层半透明物体，为什么只能挡住剩余光线中的一部分？',
        },
      },
    ],
  },
  {
    id: 'voice',
    label: {
      en: 'Speech & sound',
      zh: '语音与声音',
    },
    title: {
      en: 'How does sound turn into words and back?',
      zh: '声音怎样变成词，再变回声音？',
    },
    mission: {
      en: 'The speaker said the same sound twice. A recognizer produced the letter A on two neighboring frames. Is the transcript necessarily AA?',
      zh: '说话人发了两次相同的音。识别器在相邻两帧都给出字母 A，转写就一定是 AA 吗？',
    },
    answer: {
      en: 'CTC collapses adjacent identical labels, so those two frames alone give A. The path A, blank, A gives AA. Sum over compatible paths to score the transcript, then check insertions, deletions and substitutions against a reference. Frame accuracy alone misses this distinction.',
      zh: 'CTC 会合并相邻的相同标签，单看这两帧只能得到 A。路径 A、空白、A 才能得到 AA。把所有兼容路径的概率加起来给转写打分，再对照参考文本检查插入、删除和替换。逐帧准确率看不出这个区别。',
    },
    reading: [
      {
        id: 'tutorial-hidden-markov-models-selected',
        alias: {
          en: 'Hidden Markov models',
          zh: '隐马尔可夫模型',
        },
        goal: {
          en: 'How do multiple unseen paths contribute to one observation’s probability?',
          zh: '多条看不见的路径怎样共同决定一项观测的概率？',
        },
      },
      {
        id: 'connectionist-temporal-classification',
        alias: {
          en: 'CTC',
          zh: '连接时序分类',
        },
        goal: {
          en: 'Which frame sequences collapse into the same written label?',
          zh: '哪些帧序列折叠后会写成同一个标签？',
        },
      },
      {
        id: 'wav2vec-2-0',
        alias: {
          en: 'wav2vec 2.0',
          zh: 'wav2vec 2.0 语音预训练',
        },
        goal: {
          en: 'How do other speech fragments make a missing segment harder to identify?',
          zh: '其他语音片段怎样增加辨认缺失片段的难度？',
        },
      },
      {
        id: 'robust-speech-recognition-large-scale',
        alias: {
          en: 'Whisper',
          zh: 'Whisper 语音识别',
        },
        goal: {
          en: 'How can a transcript contain more errors than the reference has words?',
          zh: '转写里的错误数怎么会比原文的词还多？',
        },
      },
      {
        id: 'bleu-method-automatic-evaluation-machine',
        alias: {
          en: 'BLEU',
          zh: 'BLEU 翻译评测',
        },
        goal: {
          en: 'After translation, how does a brevity penalty catch a suspiciously short answer?',
          zh: '翻译后，长度惩罚怎样识别过短的回答？',
        },
      },
      {
        id: 'wavenet',
        alias: {
          en: 'WaveNet',
          zh: 'WaveNet 波形生成',
        },
        goal: {
          en: 'How much past audio can a dilated filter hear before it predicts the next sample?',
          zh: '预测下一个采样点时，膨胀卷积能听到多长的历史音频？',
        },
      },
    ],
  },
  {
    id: 'learning',
    label: {
      en: 'Generalization',
      zh: '泛化能力',
    },
    title: {
      en: 'Will the rule work on new examples?',
      zh: '换一批样本，规律还管用吗？',
    },
    mission: {
      en: 'Two models both fit every training label. What can you still compare before picking one?',
      zh: '两个模型在训练集上全答对了。挑一个来用，还能比较什么？',
    },
    answer: {
      en: 'For a margin classifier, measure how close the nearest points come to the boundary at a fixed scale. For a linear interpolator, look for a large coefficient along a weakly observed direction. Tune on validation data, then compare on untouched examples drawn like the intended use case.',
      zh: '对间隔分类器，固定尺度，量一量最近的点离边界多远。对线性插值模型，检查数据支持很弱的方向上是否出现巨大系数。在验证集调参，再用从未参与选择、分布接近实际用途的样本比较表现。',
    },
    reading: [
      {
        id: 'perceptron',
        alias: {
          en: 'The perceptron',
          zh: '感知机',
        },
        goal: {
          en: 'How many output patterns do you need to tell your classes apart?',
          zh: '要区分这些类别，至少得能输出多少种不同的模式？',
        },
      },
      {
        id: 'theory-learnable',
        alias: {
          en: 'PAC learning',
          zh: 'PAC 学习',
        },
        goal: {
          en: 'What changes in a sample bound when the learner has more rules to choose from?',
          zh: '可选规则变多，所需样本量的界会怎么变？',
        },
      },
      {
        id: 'nearest-neighbor-pattern-classification',
        alias: {
          en: 'Nearest neighbor',
          zh: '最近邻',
        },
        goal: {
          en: 'Why can copying a very close neighbor still get a label wrong?',
          zh: '邻居已经贴得很近了，照抄它的标签为什么还会错？',
        },
      },
      {
        id: 'support-vector-networks',
        alias: {
          en: 'Support vectors',
          zh: '支持向量',
        },
        goal: {
          en: 'Which examples still incur hinge loss after the boundary classifies them correctly?',
          zh: '哪些样本已经分对了，却还要付出合页损失？',
        },
      },
      {
        id: 'regression-shrinkage-selection-lasso',
        alias: {
          en: 'The lasso',
          zh: '套索回归',
        },
        goal: {
          en: 'When does a penalty make a small coefficient vanish entirely?',
          zh: '什么情况下，惩罚项会让小系数恰好归零？',
        },
      },
      {
        id: 'random-search-hyper-parameter-optimization',
        alias: {
          en: 'Random search',
          zh: '随机搜索',
        },
        goal: {
          en: 'How many independent settings would give you a good chance of finding one that works?',
          zh: '独立尝试多少组参数，才有把握碰上一组好用的？',
        },
      },
      {
        id: 'reconciling-modern-machine-learning-practice',
        alias: {
          en: 'Double descent',
          zh: '双下降',
        },
        goal: {
          en: 'Why might fitting a tiny direction exactly require enormous weights?',
          zh: '要沿一个信号极弱的方向精确拟合，为什么可能需要极大的权重？',
        },
      },
    ],
  },
  {
    id: 'data',
    label: {
      en: 'Hidden structure',
      zh: '数据的潜在结构',
    },
    title: {
      en: 'What structure hides in a cloud of points?',
      zh: '一团点里藏着什么结构？',
    },
    mission: {
      en: 'A map of documents shows two islands. What would convince you that the original texts fall into two groups?',
      zh: '文档投影图上有两座小岛。怎样判断原来的文本也能分成两组？',
    },
    answer: {
      en: 'Check neighbors in the original representation and vary the radius in a density test. Inspect words and topic mixtures in borderline documents. A t-SNE view can help pick cases to inspect, but the gap on the screen has no direct unit of textual difference.',
      zh: '先回到原始表示里找邻居，改动密度判定的半径。再挑边界上的文档，看用词和主题占比。t-SNE 图能帮你挑出值得细看的样本，屏幕上两岛的距离却不能直接换算成文本差异。',
    },
    reading: [
      {
        id: 'lines-planes-closest-fit-systems',
        alias: {
          en: 'Closest fit',
          zh: '正交拟合',
        },
        goal: {
          en: 'What distance do you minimize when a point is free to slide onto a tilted line?',
          zh: '允许点沿任意方向投向一条斜线，最小化的是哪段距离？',
        },
      },
      {
        id: 'density-based-algorithm-discovering-clusters',
        alias: {
          en: 'DBSCAN',
          zh: '密度聚类',
        },
        goal: {
          en: 'At what radius does a sparse point acquire enough neighbors to become a core point?',
          zh: '半径扩大到多少，稀疏处的点才有足够的邻居成为核心点？',
        },
      },
      {
        id: 'maximum-likelihood-incomplete-data-em',
        alias: {
          en: 'Expectation maximization',
          zh: '期望最大化',
        },
        goal: {
          en: 'What can you count when group membership remains hidden?',
          zh: '看不到组别，还能怎样统计各组的人数？',
        },
      },
      {
        id: 'latent-dirichlet-allocation',
        alias: {
          en: 'Topic mixtures',
          zh: '主题混合',
        },
        goal: {
          en: 'How does the rest of a document affect which topic gets credit for a word?',
          zh: '同一个词归哪个主题，为什么要看文章的其他内容？',
        },
      },
      {
        id: 'visualizing-data-using-t-sne',
        alias: {
          en: 't-SNE',
          zh: 't-SNE 降维',
        },
        goal: {
          en: 'How can moving one dot affect the displayed affinity between two others?',
          zh: '只挪动一个点，另外两点的归一化相似度怎么也会变？',
        },
      },
      {
        id: 'reducing-dimensionality-data-neural-networks',
        alias: {
          en: 'Autoencoders',
          zh: '自编码器',
        },
        goal: {
          en: 'What can a curved reconstruction recover that a straight projection misses?',
          zh: '用一条曲线重建，能找回直线投影丢掉的什么信息？',
        },
      },
    ],
  },
  {
    id: 'trees',
    label: {
      en: 'Trees & ensembles',
      zh: '决策树与集成',
    },
    title: {
      en: 'Why grow more than one tree?',
      zh: '为什么要种一片决策树？',
    },
    mission: {
      en: 'Your trees keep making the same error. Would you train the next one in parallel or after inspecting those mistakes?',
      zh: '手里的树总犯同一种错。下一棵该同时训练，还是看过这些错例再训练？',
    },
    answer: {
      en: 'Bagging can average out fluctuations, but a shared error survives the vote. A random forest changes the available split features to encourage different trees. Boosting uses previous errors or gradients to shape the next fit. Check the gain on fresh examples since a stubborn error can also be noise.',
      zh: '装袋法能平抑波动，所有树都犯的错却会留下。随机森林改变分裂时可选的特征，让树长得不同。提升法用已有的错例或梯度来指导下一次拟合。顽固的错例也可能是噪声，得用新样本检查收益。',
    },
    reading: [
      {
        id: 'induction-decision-trees',
        alias: {
          en: 'ID3',
          zh: 'ID3 决策树',
        },
        goal: {
          en: 'Why can two splits send positives in opposite directions and earn the same gain?',
          zh: '两种切分把正例送往相反的方向，信息增益为何一样？',
        },
      },
      {
        id: 'bootstrap-methods',
        alias: {
          en: 'The bootstrap',
          zh: '自助抽样',
        },
        goal: {
          en: 'If you draw a full dataset with replacement, how many original records go unseen?',
          zh: '有放回地抽满一份数据，原始记录里有多少条一次也没被抽中？',
        },
      },
      {
        id: 'bagging-predictors',
        alias: {
          en: 'Bagging',
          zh: '装袋法',
        },
        goal: {
          en: 'Which part of the prediction error survives averaging over many samples?',
          zh: '把许多次抽样得到的预测取平均，哪部分误差还在？',
        },
      },
      {
        id: 'random-forests',
        alias: {
          en: 'Random forests',
          zh: '随机森林',
        },
        goal: {
          en: 'How can hiding a strong feature at some splits make the trees less alike?',
          zh: '有些节点不让用最强的特征，怎么就能让树之间的差异变大？',
        },
      },
      {
        id: 'decision-theoretic-generalization-line-learning',
        alias: {
          en: 'AdaBoost',
          zh: '自适应提升',
        },
        goal: {
          en: 'Which examples carry more weight after a weak classifier gets them wrong?',
          zh: '弱分类器判断出错后，哪些样本在下一轮分量更重？',
        },
      },
      {
        id: 'greedy-function-approximation',
        alias: {
          en: 'Gradient boosting',
          zh: '梯度提升',
        },
        goal: {
          en: 'For squared error, what number should a new leaf add to the old prediction?',
          zh: '用平方误差时，新叶子该给旧预测加上多少？',
        },
      },
      {
        id: 'xgboost',
        alias: {
          en: 'XGBoost',
          zh: 'XGBoost',
        },
        goal: {
          en: 'When does the gain from a split fail to cover the cost of the extra leaf?',
          zh: '分裂带来的收益什么时候还抵不上多长一片叶子的代价？',
        },
      },
    ],
  },
  {
    id: 'explaining',
    label: {
      en: 'Interpretability',
      zh: '可解释性与因果',
    },
    title: {
      en: 'What does an explanation explain?',
      zh: '模型解释到底解释了什么？',
    },
    mission: {
      en: 'A bird classifier highlights a tree branch and reports high confidence. Does the branch cause the prediction, and is the answer reliable?',
      zh: '鸟类分类器高亮了树枝，置信度还很高。是树枝让模型这么判断的吗？这个答案可靠吗？',
    },
    answer: {
      en: 'Grad-CAM locates a signal for the class. Try plausible edits to the branch and check how the score responds. The result depends on what else the edit changed. To test reliability, group similar confidence scores and compare them with observed accuracy on held-out images.',
      zh: 'Grad-CAM 能定位与该类别相关的信号。试着自然地改动树枝，检查分数怎样响应，并留意改图时还动了什么。检验可靠性则需要留出的图片，按置信度分组，再和各组实际答对的比例比较。',
    },
    reading: [
      {
        id: 'why-should-i-trust-you',
        alias: {
          en: 'LIME',
          zh: '局部解释',
        },
        goal: {
          en: 'Which nearby examples decide the slope of a local explanation?',
          zh: '哪些邻近样本决定了局部解释的斜率？',
        },
      },
      {
        id: 'unified-approach-interpreting-model-predictions',
        alias: {
          en: 'SHAP',
          zh: '沙普利值归因',
        },
        goal: {
          en: 'How should two features share credit for an effect they produce together?',
          zh: '一项效果要两个特征一起才有，贡献怎么分？',
        },
      },
      {
        id: 'grad-cam',
        alias: {
          en: 'Grad-CAM',
          zh: '梯度类激活图',
        },
        goal: {
          en: 'Which negative signals disappear before the colored overlay is drawn?',
          zh: '叠上彩色热图之前，哪些负信号已经消失了？',
        },
      },
      {
        id: 'calibration-modern-neural-networks',
        alias: {
          en: 'Calibration',
          zh: '置信度校准',
        },
        goal: {
          en: 'How can the overall calibration gap move even if each group’s gap stays fixed?',
          zh: '各组的校准差距都没变，总体差距怎么变了？',
        },
      },
      {
        id: 'causal-diagrams-empirical-research',
        alias: {
          en: 'Causal diagrams',
          zh: '因果图',
        },
        goal: {
          en: 'Which common cause could make the harder tasks land in one group more often?',
          zh: '哪一个共同原因可能让难题更多地落到某一组？',
        },
      },
    ],
  },
  {
    id: 'graph',
    label: {
      en: 'Graphs & recommenders',
      zh: '图与推荐',
    },
    title: {
      en: 'What can neighbors tell you?',
      zh: '邻居能告诉你什么？',
    },
    mission: {
      en: 'Two people have similar tastes, yet one consistently gives an extra star. How could you separate that habit from a recommendation based on neighbors?',
      zh: '两个人品味相近，其中一位打分总多一颗星。怎样把这个习惯从邻居带来的推荐信号里分出来？',
    },
    answer: {
      en: 'Estimate a viewer bias and an item bias before studying the remaining ratings. Compare similar films using deviations from those baselines. In a graph model, inspect which neighbors sent the largest messages and whether their weights changed when you removed the bias.',
      zh: '先估计观众和影片各自的打分偏置，再看剩下的评分。用相对基线的偏差比较相似影片。放到图模型里，还可以检查哪些邻居传来的信息最强，以及去掉偏置后它们的权重有没有变化。',
    },
    reading: [
      {
        id: 'item-based-collaborative-filtering-recommendation',
        alias: {
          en: 'Item similarity',
          zh: '物品相似度',
        },
        goal: {
          en: 'Which familiar film has the largest say in the predicted rating for a new one?',
          zh: '给一部没看过的电影估分，哪部看过的电影影响最大？',
        },
      },
      {
        id: 'matrix-factorization-techniques-recommender-systems',
        alias: {
          en: 'Matrix factorization',
          zh: '矩阵分解',
        },
        goal: {
          en: 'How do you separate a viewer’s generosity from their taste?',
          zh: '怎样把一个人打分宽松的习惯和他的品味分开？',
        },
      },
      {
        id: 'translating-embeddings-modeling-multi-relational',
        alias: {
          en: 'TransE',
          zh: '平移式知识表示',
        },
        goal: {
          en: 'How could a relation move one entity near another in a vector space?',
          zh: '一种关系怎样在向量空间里把一个实体移到另一个实体附近？',
        },
      },
      {
        id: 'neural-message-passing-quantum-chemistry',
        alias: {
          en: 'Message passing',
          zh: '消息传递',
        },
        goal: {
          en: 'How many rounds does a change need to travel across two edges?',
          zh: '一个变化要传过两条边，需要几轮消息传递？',
        },
      },
      {
        id: 'semi-supervised-classification-graph-convolutional',
        alias: {
          en: 'Graph convolution',
          zh: '图卷积',
        },
        goal: {
          en: 'How much of a node’s own feature remains when it averages information from neighbors?',
          zh: '汇总邻居的信息时，节点自己的特征还保留多少？',
        },
      },
      {
        id: 'graph-attention-networks',
        alias: {
          en: 'Graph attention',
          zh: '图注意力',
        },
        goal: {
          en: 'Which message gains influence when its attention score rises?',
          zh: '注意力分数升高后，哪条消息的话语权变大？',
        },
      },
    ],
  },
  {
    id: 'policy',
    label: {
      en: 'Learning a policy',
      zh: '强化学习与策略',
    },
    title: {
      en: 'Which action should I try next?',
      zh: '下一步该试哪个动作？',
    },
    mission: {
      en: 'An action earned a positive reward, yet its probability fell. Which numbers would you check before blaming a bug?',
      zh: '一个动作得了正奖励，入选概率却下降了。怀疑程序出错之前，该检查哪些数？',
    },
    answer: {
      en: 'Compare its return with the baseline. A positive return below the baseline gives a negative advantage in a simple policy update. For a value method, compare the new target with the old estimate. Even a positive target can revise an overoptimistic estimate downward.',
      zh: '把回报和基线比一比。在简单的策略更新里，回报虽为正却低于基线，优势就为负。用价值方法时，把新目标和旧估计比较。目标是正数，也可能让过于乐观的估计下调。',
    },
    reading: [
      {
        id: 'learning-predict-methods-temporal-differences',
        alias: {
          en: 'Temporal differences',
          zh: '时序差分',
        },
        goal: {
          en: 'How can a later forecast correct an earlier one before the final result arrives?',
          zh: '结果还没揭晓，后来的预测怎样纠正先前的预测？',
        },
      },
      {
        id: 'q-learning',
        alias: {
          en: 'Q-learning',
          zh: 'Q 学习',
        },
        goal: {
          en: 'Which next action supplies the target even if you choose another action to explore?',
          zh: '即使实际选了别的动作去探索，更新目标仍用下一个状态的哪个动作？',
        },
      },
      {
        id: 'human-level-control-through-deep',
        alias: {
          en: 'Deep Q-networks',
          zh: '深度 Q 网络',
        },
        goal: {
          en: 'When does improving a runner-up leave the network’s target unchanged?',
          zh: '第二名变好了，什么情况下网络的目标仍然不变？',
        },
      },
      {
        id: 'simple-statistical-gradient-following-algorithms',
        alias: {
          en: 'REINFORCE',
          zh: '策略梯度',
        },
        goal: {
          en: 'How can the baseline change the sign of a sampled update?',
          zh: '基线怎样改变这一次采样更新的正负号？',
        },
      },
      {
        id: 'continuous-control-deep-reinforcement-learning',
        alias: {
          en: 'DDPG',
          zh: '确定性策略梯度',
        },
        goal: {
          en: 'How does a critic’s slope guide the actor toward a better continuous action?',
          zh: '评价函数的斜率怎样引导策略网络选择更好的连续动作？',
        },
      },
      {
        id: 'proximal-policy-optimization-algorithms',
        alias: {
          en: 'PPO',
          zh: '近端策略优化',
        },
        goal: {
          en: 'At what probability ratio does the clipped objective stop rewarding this improvement?',
          zh: '概率比达到多少，裁剪后的目标就不再奖励这次改善？',
        },
      },
      {
        id: 'soft-actor-critic',
        alias: {
          en: 'Soft Actor-Critic',
          zh: '软演员–评论家算法',
        },
        goal: {
          en: 'When can an extra preference for the best-paying action cost too much in lost variety?',
          zh: '更多地选收益最高的动作，何时会因牺牲选择的多样性而得不偿失？',
        },
      },
      {
        id: 'recurrent-world-models-facilitate-policy',
        alias: {
          en: 'World models',
          zh: '世界模型',
        },
        goal: {
          en: 'If the learned world predicts several futures, what does their average leave out?',
          zh: '学出来的世界能预测好几种未来，求平均会漏掉什么？',
        },
      },
    ],
  },
  {
    id: 'motion',
    label: {
      en: 'Robots & planning',
      zh: '机器人与规划',
    },
    title: {
      en: 'How does a robot recover from a mistake?',
      zh: '机器人走偏后怎样补救？',
    },
    mission: {
      en: 'A robot follows demonstrations well until it drifts sideways. How would you collect better examples and make it react sooner?',
      zh: '跟着示范走时，机器人表现很好，一旦偏向一侧就不知所措。怎么补充样本，让它早点反应？',
    },
    answer: {
      en: 'Ask for demonstrations in states the learner actually visits, including recoveries near the edge. Test those states separately. Shorten the action sequence executed before replanning and measure the added compute. If the sensor is unreliable, also check how much it moves the state estimate.',
      zh: '在学习器实际到达的状态上补示范，尤其是从边缘回到正轨的动作。单独测试这些状态。缩短每次重新规划前执行的动作序列，再量一下多花的算力。传感器若不可靠，还要检查它能把状态估计拉动多远。',
    },
    reading: [
      {
        id: 'new-approach-linear-filtering-prediction',
        alias: {
          en: 'Kalman filtering',
          zh: '卡尔曼滤波',
        },
        goal: {
          en: 'When the sensor disagrees with the prediction, which one should move the estimate more?',
          zh: '传感器读数和预测不一致，估计值该更听谁的？',
        },
      },
      {
        id: 'alvinn',
        alias: {
          en: 'ALVINN',
          zh: 'ALVINN 转向学习',
        },
        goal: {
          en: 'How much credit does a steering choice get for being close to the demonstration?',
          zh: '转向动作跟示范很接近，能得到多少分？',
        },
      },
      {
        id: 'reduction-imitation-learning-structured-prediction',
        alias: {
          en: 'DAgger',
          zh: '数据集聚合',
        },
        goal: {
          en: 'Which states start appearing once a learner follows its own steering decisions?',
          zh: '学习器自己掌舵后，会遇到哪些先前没见过的状态？',
        },
      },
      {
        id: 'domain-randomization-transferring-deep-neural',
        alias: {
          en: 'Domain randomization',
          zh: '域随机化',
        },
        goal: {
          en: 'Would training with clutter help equally in a clean test scene and a busy one?',
          zh: '训练时多放些杂物，对干净场景和杂乱场景的帮助一样大吗？',
        },
      },
      {
        id: 'rapidly-exploring-random-trees',
        alias: {
          en: 'Rapidly exploring trees',
          zh: '快速扩展随机树',
        },
        goal: {
          en: 'Which vertex gets the largest share of space from which to grow a branch?',
          zh: '哪个顶点能分到最大的采样区域，因而更常长出新枝？',
        },
      },
      {
        id: 'flocks-herds-schools',
        alias: {
          en: 'Boids',
          zh: '群体运动',
        },
        goal: {
          en: 'How much turning capacity remains after avoiding a collision?',
          zh: '为了避开碰撞转向之后，还能再转多少？',
        },
      },
      {
        id: 'diffusion-policy',
        alias: {
          en: 'Diffusion Policy',
          zh: '扩散策略',
        },
        goal: {
          en: 'How many plans must you compute if you execute only part of each one?',
          zh: '每份计划只执行一部分就要重算，整项任务得算几次？',
        },
      },
      {
        id: 'rt-2-vision-language-action',
        alias: {
          en: 'RT-2',
          zh: 'RT-2 动作词元',
        },
        goal: {
          en: 'Can the action token change even if the size of the rounding error stays fixed?',
          zh: '舍入误差的大小没变，动作词元也会改变吗？',
        },
      },
    ],
  },
  {
    id: 'games',
    label: {
      en: 'Board games & search',
      zh: '博弈与搜索',
    },
    title: {
      en: 'Which move deserves another look?',
      zh: '哪一步棋值得再想想？',
    },
    mission: {
      en: 'A move has the best average outcome but a rival has barely been tried. Which one should you explore, and which should you play?',
      zh: '一个走法的平均结果最好，另一个几乎没试过。继续搜索时选哪个？真正落子时呢？',
    },
    answer: {
      en: 'UCT adds a bonus for uncertainty to the mean, so the unfamiliar move may earn another simulation. At the board, AlphaGo Zero can turn visit counts into move probabilities. Cooling that distribution favors the most visited move. A search bonus and a move probability serve different decisions.',
      zh: 'UCT 给平均收益加上探索奖励，冷门走法因此可能再获得一次模拟机会。轮到落子时，AlphaGo Zero 可以把访问次数转成走法概率。调低温度，概率就更集中于访问最多的走法。搜索奖励和落子概率各管一次决策。',
    },
    reading: [
      {
        id: 'programming-computer-playing-chess',
        alias: {
          en: 'Shannon’s chess program',
          zh: '香农的下棋方案',
        },
        goal: {
          en: 'How many extra boards must you score to look one ply further?',
          zh: '多往前看一手棋，要多评估多少个棋局？',
        },
      },
      {
        id: 'formal-basis-heuristic-determination-minimum',
        alias: {
          en: 'A* search',
          zh: 'A* 搜索',
        },
        goal: {
          en: 'On a path map, when is it safe to stop at the first goal taken off the queue?',
          zh: '换成路线图，什么条件下首次从队列取出终点就可以停？',
        },
      },
      {
        id: 'deep-blue',
        alias: {
          en: 'Deep Blue',
          zh: '深蓝',
        },
        goal: {
          en: 'Why can a speed measured in positions per second change during a single game?',
          zh: '同一盘棋里，引擎每秒能搜索的局面数为什么会变？',
        },
      },
      {
        id: 'finite-time-analysis-multiarmed-bandit',
        alias: {
          en: 'Upper confidence bounds',
          zh: '置信上界',
        },
        goal: {
          en: 'If two choices tie on average, which one has earned less of your confidence?',
          zh: '两个选项平均收益相同，你对哪个更没把握？',
        },
      },
      {
        id: 'bandit-based-monte-carlo-planning',
        alias: {
          en: 'UCT',
          zh: '树上的置信上界',
        },
        goal: {
          en: 'What happens if every branching point gets its own exploration budget?',
          zh: '如果在树的每个分叉点都要决定探索哪一支，会发生什么？',
        },
      },
      {
        id: 'mastering-game-go-deep-neural',
        alias: {
          en: 'AlphaGo',
          zh: 'AlphaGo',
        },
        goal: {
          en: 'How should a simulated loss change an optimistic network evaluation?',
          zh: '网络看好这一步，模拟却输了，估值该怎么变？',
        },
      },
      {
        id: 'mastering-game-go-without-human',
        alias: {
          en: 'AlphaGo Zero',
          zh: 'AlphaGo Zero',
        },
        goal: {
          en: 'How do search visits turn into targets for the next round of learning?',
          zh: '怎样把搜索的访问次数变成下一轮学习的目标？',
        },
      },
      {
        id: 'general-reinforcement-learning-algorithm-that',
        alias: {
          en: 'AlphaZero',
          zh: 'AlphaZero',
        },
        goal: {
          en: 'How do draws change the meaning of a match score across games?',
          zh: '不同棋类都有平局，比较比赛得分时该怎样算？',
        },
      },
      {
        id: 'mastering-atari-go-chess-shogi',
        alias: {
          en: 'MuZero',
          zh: 'MuZero',
        },
        goal: {
          en: 'What must a model predict to plan well without drawing the next board?',
          zh: '模型不画出下一个棋盘，也能做规划。它得预测哪些量？',
        },
      },
    ],
  },
  {
    id: 'logic',
    label: {
      en: 'Logic & planning',
      zh: '逻辑与规划',
    },
    title: {
      en: 'How does a machine make a plan?',
      zh: '机器怎样制定计划？',
    },
    mission: {
      en: 'A delivery robot thinks a door is open and plans to cross it. The handle sticks. Where did its reasoning go wrong?',
      zh: '送货机器人以为门开着，计划穿门而过。结果门把手卡住了。推理在哪一步出了问题？',
    },
    answer: {
      en: 'A frame can supply a default value for the door. Check that value against an observation before using it as a fact. In STRIPS, crossing needs an open door as a precondition. Update the state and find an action that can restore the missing condition, or choose another route.',
      zh: '框架可以给门的状态填一个默认值。把它当事实用之前，先用观察结果核实。在 STRIPS 中，门开着是穿门动作的前提。更新状态，再找能让前提成立的动作，也可以改道。',
    },
    reading: [
      {
        id: 'logical-calculus-ideas-immanent-nervous',
        alias: {
          en: 'Logical neurons',
          zh: '逻辑神经元',
        },
        goal: {
          en: 'When can one inhibitory signal overrule several active inputs?',
          zh: '在什么条件下，一路抑制信号就能压过多路兴奋信号？',
        },
      },
      {
        id: 'programs-common-sense',
        alias: {
          en: 'Common sense',
          zh: '常识推理',
        },
        goal: {
          en: 'Which facts and rules must you supply before a program can infer an everyday consequence?',
          zh: '一件日常小事，要告诉程序哪些事实和规则，它才能推出后果？',
        },
      },
      {
        id: 'framework-representing-knowledge',
        alias: {
          en: 'Frames',
          zh: '知识表示框架',
        },
        goal: {
          en: 'How would you keep a plausible default separate from an observed fact?',
          zh: '怎样区分一个合理的默认值和一项观察到的事实？',
        },
      },
      {
        id: 'recursive-functions-symbolic-expressions-their',
        alias: {
          en: 'Lisp',
          zh: 'Lisp 与递归',
        },
        goal: {
          en: 'How does a function take apart a nested symbolic expression and build a new one?',
          zh: '函数怎样拆开一层层嵌套的符号表达式，再拼出新的表达式？',
        },
      },
      {
        id: 'machine-oriented-logic-based-resolution',
        alias: {
          en: 'Resolution',
          zh: '归结原理',
        },
        goal: {
          en: 'Which pair of clauses can cancel a literal, and what would an empty clause prove?',
          zh: '哪两个子句可以消去一个文字？推出空子句又说明什么？',
        },
      },
      {
        id: 'strips',
        alias: {
          en: 'STRIPS',
          zh: 'STRIPS 规划',
        },
        goal: {
          en: 'After a single action, which facts become true, and which must be removed?',
          zh: '只执行一个动作后，哪些事实成立了，哪些得删掉？',
        },
      },
    ],
  },
  {
    id: 'mind',
    label: {
      en: 'What is intelligence?',
      zh: '什么是智能',
    },
    title: {
      en: 'What counts as intelligence?',
      zh: '怎样判断机器有智能？',
    },
    mission: {
      en: 'A chat program gives a convincing reply. Which question could a panel of judges settle, and which one would still be open?',
      zh: '聊天程序答得很像人。请一组评委来，能回答什么问题？又有什么问题依然悬而未决？',
    },
    answer: {
      en: 'Give the judges a time limit, hide the speakers and measure how often they identify each one. ELIZA shows how a rule can produce a sympathetic reply. Searle asks whether following such rules suffices for understanding. The judges’ score alone cannot settle his objection.',
      zh: '限定时间，隐去对话者身份，统计评委辨认各方的正确率。ELIZA 让人看到，一条规则也能生成体贴的答复。塞尔追问，照规则办事就算理解了吗？只凭评委的得分，无法回应这个质疑。',
    },
    reading: [
      {
        id: 'computable-numbers-application-entscheidungsproblem',
        alias: {
          en: 'Computable numbers',
          zh: '可计算数',
        },
        goal: {
          en: 'What would a single machine need in order to simulate another one?',
          zh: '一台机器要模拟另一台机器，需要拿到哪些信息？',
        },
      },
      {
        id: 'computing-machinery-intelligence',
        alias: {
          en: 'The imitation game',
          zh: '模仿游戏',
        },
        goal: {
          en: 'Who sees the conversation, and how would you score the judge?',
          zh: '谁能看到对话？你会怎么给评委打分？',
        },
      },
      {
        id: 'eliza-computer-program-study-natural',
        alias: {
          en: 'ELIZA',
          zh: 'ELIZA 对话程序',
        },
        goal: {
          en: 'Which words could trigger the same reply in two quite different conversations?',
          zh: '两段意思相去甚远的对话里，哪些词能触发同一句回复？',
        },
      },
      {
        id: 'minds-brains-programs',
        alias: {
          en: 'The Chinese room',
          zh: '中文房间',
        },
        goal: {
          en: 'If every reply fits, what can an outsider infer about the person following the rules?',
          zh: '如果句句都对，旁观者对屋里那个照章办事的人能下什么结论？',
        },
      },
      {
        id: 'computer-science-empirical-inquiry',
        alias: {
          en: 'Physical symbol systems',
          zh: '物理符号系统',
        },
        goal: {
          en: 'What evidence would support a claim about how intelligence works inside a machine?',
          zh: '要说明机器内部怎样产生智能，需要什么证据？',
        },
      },
      {
        id: 'intelligence-without-representation',
        alias: {
          en: 'Situated intelligence',
          zh: '身处环境中的智能',
        },
        goal: {
          en: 'How can a robot dodge an obstacle before it finishes building a map?',
          zh: '地图还没画完，机器人怎么先绕开障碍物？',
        },
      },
    ],
  },
  {
    id: 'scientific',
    label: {
      en: 'Scientific models',
      zh: '科学预测',
    },
    title: {
      en: 'When is a scientific prediction close enough?',
      zh: '科学预测怎样才算够准？',
    },
    mission: {
      en: 'A forecast has low average error and satisfies an equation at a few sampled points. What could still be wrong?',
      zh: '一个预测的平均误差很小，在几个抽查点也满足方程。还有哪里可能出错？',
    },
    answer: {
      en: 'Map the residuals to see whether a few large misses hide inside the average. Compare with a reference at the same locations and forecast horizon. Check the equation between sample points and test boundary conditions separately. A small residual at one location says little about the rest of the field.',
      zh: '画出残差分布，看看平均值有没有掩盖局部大错。选相同地点和预报时长与基准比较。在抽样点之间检查方程，再单独检验边界条件。一个位置残差小，说明不了整个场的情况。',
    },
    reading: [
      {
        id: 'highly-accurate-protein-structure-prediction',
        alias: {
          en: 'AlphaFold and structure error',
          zh: 'AlphaFold 与结构误差',
        },
        goal: {
          en: 'How much does one badly placed point change a distance averaged over a whole shape?',
          zh: '形状里有一个点偏离很远，整体距离指标会变多少？',
        },
      },
      {
        id: 'graphcast',
        alias: {
          en: 'GraphCast',
          zh: 'GraphCast 天气预报',
        },
        goal: {
          en: 'What makes an error smaller than a reference forecast on the same set of locations?',
          zh: '同一组地点上，怎样判断预报误差小于参照预报？',
        },
      },
      {
        id: 'physics-informed-deep-learning-part',
        alias: {
          en: 'Physics-informed learning',
          zh: '物理信息学习',
        },
        goal: {
          en: 'Can opposite violations of an equation have exactly the same squared residual?',
          zh: '朝相反方向偏离方程，残差平方可以完全相同吗？',
        },
      },
    ],
  },
  {
    id: 'reliability',
    label: {
      en: 'Reliable systems',
      zh: '系统可靠性',
    },
    title: {
      en: 'Will the guarantee survive deployment?',
      zh: '上线后，保证还成立吗？',
    },
    mission: {
      en: 'A team reports stable rankings and fewer failures. Why might the review queue still overflow?',
      zh: '团队说排序稳定，失败案例也变少了。为什么待复核队列仍可能爆满？',
    },
    answer: {
      en: 'An offset can preserve every rank yet move many scores across a fixed cutoff. Count the items above the actual cutoff and break errors down by group. Deduplicate overlapping incident lists, then check that the conditions covered by any formal bound match the live inputs.',
      zh: '给分数加一个常数可以保留所有名次，却让大量分数跨过固定阈值。按实际阈值统计入队量，并分组检查错误。合并重复的事件记录，再核实形式化界限的适用条件是否覆盖线上输入。',
    },
    reading: [
      {
        id: 'intriguing-properties-neural-networks',
        alias: {
          en: 'Local robustness',
          zh: '局部保证',
        },
        goal: {
          en: 'What does a bound still guarantee if you ask it to cover a larger neighborhood?',
          zh: '要求覆盖更大范围的邻域，原来的界还能保证什么？',
        },
      },
      {
        id: 'explaining-harnessing-adversarial-examples',
        alias: {
          en: 'Robustness audits',
          zh: '稳健性审计',
        },
        goal: {
          en: 'How can a shift in the test population change the error rate of a frozen system?',
          zh: '系统没更新，测试人群的变化怎样改变错误率？',
        },
      },
      {
        id: 'universal-transferable-adversarial-attacks-aligned',
        alias: {
          en: 'Overlapping reports',
          zh: '重叠的评测报告',
        },
        goal: {
          en: 'How many distinct failures do two reports describe if their examples overlap?',
          zh: '两份报告有些例子重复，合起来记录了多少个不同的失败案例？',
        },
      },
      {
        id: 'hidden-technical-debt-machine-learning',
        alias: {
          en: 'Technical debt',
          zh: '机器学习技术债',
        },
        goal: {
          en: 'How can stable rankings conceal a downstream change in workload?',
          zh: '排名丝毫没动，为什么下游工作量却变了？',
        },
      },
    ],
  },
  {
    id: 'fair',
    label: {
      en: 'Measuring fairness',
      zh: '公平性评估',
    },
    title: {
      en: 'Who disappears inside an average?',
      zh: '谁被平均数遮住了？',
    },
    mission: {
      en: 'A classifier’s reported accuracy rose, yet no group improved. What would you ask to see before accepting the claim?',
      zh: '分类器报告的准确率提高了，可每个群体的表现都没变。认可这项进步之前，你想看什么？',
    },
    answer: {
      en: 'Ask for counts and error rates by group in both test sets. Reweight the groups to the same mix and compare again. Check which records have labels, how the threshold was chosen and which use cases the model card covers. Uneven sampling can explain the entire change.',
      zh: '要两套测试集里各组的样本数和错误率。把两边重加权成相同的群体比例，再比一次。检查哪些记录有标签、阈值是怎么选的、模型卡列出了哪些用途。光是抽样比例不同，就可能解释全部变化。',
    },
    reading: [
      {
        id: 'fairness-through-awareness',
        alias: {
          en: 'Individual fairness',
          zh: '个体公平',
        },
        goal: {
          en: 'How similar should decisions be for two people judged similar for this task?',
          zh: '在这项任务中被视为相近的两个人，决策结果该多相似？',
        },
      },
      {
        id: 'equality-opportunity-supervised-learning',
        alias: {
          en: 'Equal opportunity',
          zh: '机会均等',
        },
        goal: {
          en: 'Which people belong in the denominator when comparing true positive rates?',
          zh: '比较真阳性率时，分母里应该包含哪些人？',
        },
      },
      {
        id: 'inherent-trade-offs-fair-determination',
        alias: {
          en: 'Fairness trade-offs',
          zh: '公平指标的取舍',
        },
        goal: {
          en: 'Why can different base rates make two reasonable fairness tests disagree?',
          zh: '基础发生率不同，为什么会使两项看似合理的公平检验意见相左？',
        },
      },
      {
        id: 'gender-shades',
        alias: {
          en: 'Gender Shades',
          zh: '交叉群体评测',
        },
        goal: {
          en: 'Which errors become visible when you break down the test set along two dimensions?',
          zh: '按两个维度交叉拆分测试集，能看到哪些原先藏着的错误？',
        },
      },
      {
        id: 'model-cards-model-reporting',
        alias: {
          en: 'Model cards',
          zh: '模型卡',
        },
        goal: {
          en: 'What should readers know about a decision threshold before comparing two results?',
          zh: '比较两个结果之前，读者需要知道哪些阈值信息？',
        },
      },
      {
        id: 'datasheets-datasets',
        alias: {
          en: 'Datasheets',
          zh: '数据集说明书',
        },
        goal: {
          en: 'How much uncertainty remains if only part of the dataset has checked labels?',
          zh: '只有一部分标签核实过，整体结果还有多大的不确定性？',
        },
      },
    ],
  },
  {
    id: 'privacy',
    label: {
      en: 'Privacy audits',
      zh: '隐私审计',
    },
    title: {
      en: 'What does a privacy audit measure?',
      zh: '隐私审计在量什么？',
    },
    mission: {
      en: 'The data stayed on personal devices and an audit found few distinct matches. What privacy claim can you responsibly make?',
      zh: '数据留在个人设备上，一次审计也只发现少量不同的匹配项。由此能负责任地做出什么隐私声明？',
    },
    answer: {
      en: 'Describe what stayed local and what updates were shared. Report the audit population, repeated matches and false flags. A formal privacy guarantee would need its own mechanism, assumptions and accounting across training steps. A low observed count alone cannot supply that guarantee.',
      zh: '说明哪些数据留在本地，以及共享了哪些更新。报告审计人群、重复匹配和误报。正式的隐私保证还需要相应机制、假设和覆盖各训练步骤的隐私核算。单靠观察到的低计数无法给出这种保证。',
    },
    reading: [
      {
        id: 'k-anonymity',
        alias: {
          en: 'Group anonymity',
          zh: '分组匿名性',
        },
        goal: {
          en: 'Which rows still belong to groups smaller than the stated minimum?',
          zh: '哪些记录所在的组仍小于规定的最低人数？',
        },
      },
      {
        id: 'robust-de-anonymization-large-datasets',
        alias: {
          en: 'Audit base rates',
          zh: '审计中的基础发生率',
        },
        goal: {
          en: 'What fraction of alerts are trustworthy when genuine cases are rare?',
          zh: '真实情况很少见时，警报中有多大比例可信？',
        },
      },
      {
        id: 'communication-efficient-learning-deep-networks',
        alias: {
          en: 'Federated averaging',
          zh: '联邦平均',
        },
        goal: {
          en: 'Which clients have the most influence when updates are weighted by data volume?',
          zh: '按数据量给更新加权，哪些客户端的影响最大？',
        },
      },
      {
        id: 'deep-learning-differential-privacy',
        alias: {
          en: 'Private training',
          zh: '差分隐私训练',
        },
        goal: {
          en: 'How does clipping limit a single example’s contribution before noise is added?',
          zh: '加噪声之前，裁剪怎样限制单个样本能贡献多少？',
        },
      },
      {
        id: 'membership-inference-attacks-against-machine',
        alias: {
          en: 'Membership audits',
          zh: '成员隐私审计',
        },
        goal: {
          en: 'Why must an audit report false positives alongside confirmed flags?',
          zh: '审计为什么要把误报和核实的警报一起列出？',
        },
      },
      {
        id: 'extracting-training-data-large-language',
        alias: {
          en: 'Distinct matches',
          zh: '去重后的匹配数',
        },
        goal: {
          en: 'How many distinct incidents remain after repeated findings are counted once?',
          zh: '重复发现只算一次，还剩多少个不同事件？',
        },
      },
    ],
  },
];
export const sequenceFor = new Map(
  paperSequences.flatMap((sequence) =>
    sequence.reading.map((step, index) => [step.id, { sequence, step, index }] as const),
  ),
);

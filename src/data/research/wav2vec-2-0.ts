import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'wav2vec-2-0',
  edition: 'NeurIPS 2020',
  question: t(
    'How can hours of speech help when nobody wrote down the words?',
    '没人写下内容的录音，怎么帮系统学认字？',
  ),
  baseline: t(
    'A short transcript budget leaves many accents and acoustic conditions unexplained. wav2vec 2.0 gets a different training signal from untranscribed audio. Hide part of an encoded recording, use the surrounding context and identify which sound representation belongs in the gap.',
    '少量转写难以覆盖各种口音与声学环境。wav2vec 2.0 从未转写录音中取得另一种训练信号。遮住一段编码后的录音，根据上下文辨认缺口中应该出现哪份声音表示。',
  ),
  mechanism: t(
    'A convolutional encoder turns the waveform into latent frames z. Mask spans on the path to a Transformer producing context c. On a separate path quantize the original frame into target q using learned codebooks. Compare c with the true q and distractors by temperature-scaled cosine similarity. A diversity term encourages codebook use. Later fine-tune with labeled transcripts and CTC.',
    '卷积编码器将波形变为潜在帧 z。在通往 Transformer 的路径上遮住若干片段，得到语境 c。另一条路径用可学习码本将原始帧量化为目标 q。按温度缩放的余弦相似度将 c 与真实 q 及干扰项比较。多样性项鼓励使用码本。之后用标注转写与 CTC 微调。',
  ),
  formula: String.raw`\begin{aligned}s(c,q)&=\frac{c^\top q}{\|c\|\|q\|}\\L_t&=-\log\frac{\exp(s(c_t,q_t)/\kappa)}{\sum_{q\in Q_t}\exp(s(c_t,q)/\kappa)}\\L&=L_{\rm contrast}+\alpha L_{\rm diversity}\end{aligned}`,
  walk: t(
    'Suppose the positive similarity is 0.6 and three distractors score 0.2 each. At temperature 0.2 the odds against each are exp(2). The positive gets probability about 0.711. Tying all four would give 0.25. The example isolates one contrastive term.',
    '假设正例相似度为 0.6，三个干扰项各为 0.2。温度 0.2 时，对每个干扰项的赔率为 exp(2)。正例概率约 0.711。若四项打平则只有 0.25。这里单看一项对比损失。',
  ),
  experiment: t(
    'The LV-60k pretraining source yields about 53,200 hours after processing. With ten labeled minutes and a Transformer language model for decoding, the large model reports 4.8% word error rate on LibriSpeech test-clean and 8.2% on test-other. With 960 labeled hours these become 1.8% and 3.3%.',
    'LV-60k 预训练来源处理后约有 53,200 小时。用十分钟标注与 Transformer 语言模型解码，大模型在 LibriSpeech 的 test-clean 上词错误率为 4.8%，test-other 为 8.2%。用 960 小时标注后分别变为 1.8% 和 3.3%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What changes as labeled audio grows?', '增加有标注音频，结果如何变化？'),
    metric: t('LibriSpeech test-clean word error', 'LibriSpeech test-clean 词错误率'),
    unit: '%',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('10 min', '10 分钟'), 4.8],
      [t('1 h', '1 小时'), 2.9],
      [t('10 h', '10 小时'), 2.6],
      [t('100 h', '100 小时'), 2.0],
      [t('960 h', '960 小时'), 1.8],
    ],
    pair: [0, 4],
    at: t(
      'Tables 1 and 2, LARGE, LV-60k pretraining, Transformer language model, test-clean',
      '表 1 与表 2，LARGE、LV-60k 预训练、Transformer 语言模型、test-clean',
    ),
  },
  interpretation: t(
    'Increasing labeled data from ten minutes to an hour lowers the error by 1.9 percentage points. The change from 100 hours to 960 is 0.2. The first point already includes large-scale pretraining and language-model information.',
    '从十分钟标注增至一小时，错误率降 1.9 个百分点。100 小时增到 960 小时只降 0.2 个点。第一个点已经包含大规模预训练与语言模型的信息。',
  ),
  caveat: t(
    'The benchmark is English audiobook speech. Noise, languages and conversational overlap can differ elsewhere. The pretraining cost, including the reported 128 V100 GPUs for the large setup, belongs in any claim about efficiency.',
    '基准是英语有声书语音。其他环境的噪声、语种和多人重叠讲话可能不同。谈效率时还需计入预训练成本，包括大规模设置报告的 128 张 V100 显卡。',
  ),
  next: {
    title:
      'Connectionist Temporal Classification: Labelling Unsegmented Sequence Data with Recurrent Neural Networks',
    url: 'https://www.cs.toronto.edu/~graves/icml_2006.pdf',
    guide: 'connectionist-temporal-classification',
    where: t('CTC, path probabilities and prefix search', 'CTC，路径概率与前缀搜索'),
    lesson: t(
      'During pretraining the missing target is a speech code. During supervised fine-tuning CTC sums possible frame alignments for a written transcript. Identify which stage needs human text.',
      '预训练中缺失目标是语音编码。监督微调时 CTC 对文字转写可能的逐帧对齐求和。可以找出哪个阶段需要人工文本。',
    ),
  },
  checks: [
    [
      t(
        'Why not feed the true target code directly to the context model?',
        '为什么不把真实目标编码直接给上下文模型？',
      ),
      t(
        'It would expose the answer at that position. Masking forces the prediction to use evidence from the context.',
        '这会泄露该位置答案。遮盖迫使预测使用上下文证据。',
      ),
    ],
    [
      t(
        'Is 4.8% a result obtained with just ten minutes of total audio?',
        '4.8% 是总共只听十分钟录音的成绩吗？',
      ),
      t(
        'Ten minutes measures labeled fine-tuning data. Pretraining uses a much larger untranscribed collection and decoding uses a language model.',
        '十分钟指带标签的微调数据。预训练使用规模大得多的未转写语料，解码还用到语言模型。',
      ),
    ],
  ],
  locations: t(
    'Sections 2–3, pretraining data on p. 4 and the test columns of Tables 1–2 on pp. 6–7.',
    '第 2–3 节、第 4 页预训练数据与第 6–7 页表 1–2 的测试列。',
  ),
  model: trace(
    'experiment',
    t('How hard is it to identify the masked frame?', '辨认遮住的一帧有多难？'),
    t('Distractors', '干扰项个数'),
    t(
      'Keep positive and negative similarities at 0.6 and 0.2 and temperature at 0.2. Vary the number of equally scored distractors.',
      '正负相似度固定为 0.6 与 0.2，温度为 0.2。改变同分干扰项的数量。',
    ),
    2,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 20.0, 30.0, 50.0, 100.0],
    {
      label: t('Relative distractor mass', '相对干扰质量'),
      tex: String.raw`@x e^{-2}`,
      compute: (x) => x * Math.exp(-2),
    },
    {
      label: t('Target probability', '目标概率'),
      tex: String.raw`1/(1+@a)`,
      compute: (_x, a) => 1 / (1 + a),
    },
    {
      label: t('Contrastive loss', '对比损失'),
      tex: String.raw`-\ln(@b)`,
      compute: (_x, _a, b) => -Math.log(b),
    },
  ),
} satisfies Review;

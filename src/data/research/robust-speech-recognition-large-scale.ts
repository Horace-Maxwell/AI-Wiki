import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'robust-speech-recognition-large-scale',
  edition: 'ICML 2023',
  question: t(
    'What happens when the microphone leaves the audiobook studio?',
    '麦克风一离开有声书录音室，结果会怎样？',
  ),
  baseline: t(
    'Two recognizers can tie on clean read speech and disagree sharply on interviews or spontaneous conversation. Whisper investigates how far an encoder–decoder trained on varied, weakly supervised recordings can travel without being tuned separately on every evaluation set.',
    '两个识别器在清晰朗读上可能打平，到了访谈或自然对话却相差很远。Whisper 研究的是，用来源多样、弱监督的录音训练编码器和解码器，能否不逐个评测集微调就适应新环境。',
  ),
  mechanism: t(
    'Encode a log-Mel spectrogram. The autoregressive decoder receives task and language tokens so it can transcribe or translate, optionally emitting timestamps. It predicts the next token from the audio and previous tokens. For transcription align normalized words by edit distance. Count substitutions S, deletions D and insertions I against N reference words.',
    '先编码对数梅尔频谱。自回归解码器接收任务与语言词元，从而可以转写或翻译，还可输出时间戳。它根据音频和先前词元预测下一项。评测转写时按编辑距离对齐规范化后的词。相对 N 个参考词，统计替换 S、删除 D 与插入 I。',
  ),
  formula: String.raw`\begin{aligned}p(y\mid x,c)&=\prod_t p(y_t\mid y_{<t},E(x),c)\\{\rm WER}&=(S+D+I)/N\\{\rm RER}&=1-{\rm WER}_{\rm new}/{\rm WER}_{\rm base}\end{aligned}`,
  walk: t(
    'A ten-word reference with one substitution, one deletion and two insertions gives 40% word error rate (WER). Reducing this to two errors gives 20% WER. The absolute change is 20 percentage points and the relative error reduction is 50%.',
    '十词参考中一次替换、一次删除、两次插入，词错误率（WER）为 40%。若减少到两个错误，WER 为 20%。绝对变化是 20 个百分点，相对错误降幅为 50%。',
  ),
  experiment: t(
    'Training spans 680,000 hours of multilingual and multitask supervision. Table 1 compares a zero-shot Whisper model with a wav2vec 2.0 system. Both reach 2.7% WER on LibriSpeech Clean. The same table reports 6.2% and 5.2% respectively for wav2vec 2.0 and Whisper on LibriSpeech Other.',
    '训练覆盖 680,000 小时多语言、多任务监督。表 1 比较零样本 Whisper 与一个 wav2vec 2.0 系统。两者在 LibriSpeech Clean 上 WER 都为 2.7%。同表的 LibriSpeech Other 上，wav2vec 2.0 为 6.2%，Whisper 为 5.2%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What does the broader English comparison reveal?', '更广的英语评测显示什么？'),
    metric: t('Reported average WER', '报告的平均词错误率'),
    unit: '%',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('wav2vec 2.0', 'wav2vec 2.0'), 29.3],
      [t('Whisper', 'Whisper'), 12.8],
    ],
    pair: [0, 1],
    at: t(
      'Table 1, Average row for the compared systems, English recognition',
      '表 1，两系统的平均行，英语识别',
    ),
  },
  interpretation: t(
    'The difference of means is 16.5 points. Dividing by 29.3 gives about 56.3% relative reduction. The table’s separately averaged relative-reduction column reads 55.2%. Averaging ratios and dividing averages use different weights.',
    '均值相差 16.5 个百分点。除以 29.3 得相对下降约 56.3%。表中单独平均的相对降幅列为 55.2%。平均各比率与用均值相除采用了不同权重。',
  ),
  caveat: t(
    'Text normalization affects which words count as edits. A broad average can hide weaker settings. Table 3’s 29.1 versus 25.2 for Maestro is a BLEU comparison on CoVoST2 translation into English, a different task and metric.',
    '文字规范化影响哪些词被算作编辑。总体平均也会掩盖弱项。表 3 的 29.1 对 Maestro 的 25.2 是 CoVoST2 译入英语的 BLEU 比较，任务和指标均不同。',
  ),
  next: {
    title: 'wav2vec 2.0: A Framework for Self-Supervised Learning of Speech Representations',
    url: 'https://papers.nips.cc/paper_files/paper/2020/file/92d1e1eb1cd6f9fba3227870bb6d7f07-Paper.pdf',
    guide: 'wav2vec-2-0',
    where: t('wav2vec 2.0, data regimes and Tables 1–2', 'wav2vec 2.0，数据设置与表 1–2'),
    lesson: t(
      'Compare learning from untranscribed speech followed by supervised adaptation with learning directly from large collections of paired audio and text. Report both the training source and downstream tuning when discussing transfer.',
      '比较先从未转写语音学习再监督适配，与直接从大量音频文字对学习。讨论迁移时要同时交代训练来源与下游调参。',
    ),
  },
  checks: [
    [
      t('Can WER exceed 100%?', '词错误率能超过 100% 吗？'),
      t(
        'Yes. Insertions can produce more edits than the number of reference words. WER is an edit ratio.',
        '可以。插入可能让编辑次数超过参考词数。WER 衡量编辑次数的比率。',
      ),
    ],
    [
      t('Could punctuation rules alter the ranking?', '标点规则会改变排名吗？'),
      t(
        'If the two systems format transcripts differently, normalization changes which discrepancies count. Apply and publish the same scoring policy for both.',
        '若两系统的转写格式不同，规范化会改变哪些差异被计入。应对两者使用并公开相同评分规则。',
      ),
    ],
  ],
  locations: t(
    'Figure 1, Sections 2–3, Table 1 on p. 6 and CoVoST2 Table 3 on p. 7.',
    '图 1、第 2–3 节、第 6 页表 1 与第 7 页 CoVoST2 表 3。',
  ),
  model: trace(
    'experiment',
    t('How many extra words push WER over 100%?', '多输出几个词会让 WER 超过 100%？'),
    t('Inserted words', '插入词数'),
    t(
      'Use ten reference words, one substitution and one deletion. Treat the counts as the output of a minimum-edit alignment and vary insertions.',
      '参考共十个词，替换一次、删除一次。将计数看作最少编辑对齐的结果，只调插入次数。',
    ),
    2,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0],
    { label: t('Total edits', '总编辑数'), tex: String.raw`1+1+@x`, compute: (x) => 1 + 1 + x },
    { label: t('Edit ratio', '编辑比'), tex: String.raw`@a/10`, compute: (_x, a) => a / 10 },
    {
      label: t('WER (%)', '词错误率（%）'),
      tex: String.raw`100\cdot @b`,
      compute: (_x, _a, b) => 100 * b,
    },
  ),
} satisfies Review;

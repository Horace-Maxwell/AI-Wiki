import type { EvidenceCheck } from './types';
export default {
  'tutorial-hidden-markov-models-selected': {
    claim: {
      en: 'The forward calculation sums probability over compatible hidden paths.',
      zh: '前向计算会把相容隐藏路径的概率加起来。',
    },
    overreach: {
      en: 'The likelihood of an observation sequence equals the probability of its single best hidden path.',
      zh: '观测序列的似然等于最佳单条隐藏路径的概率。',
    },
    why: {
      en: 'Give the same observation two possible paths with positive mass. The sum includes both contributions. A decoding procedure that keeps only the larger one answers a different question.',
      zh: '让同一观测有两条概率为正的可能路径。求和会计入两条路径。只保留较大者的解码过程回答的是另一个问题。',
    },
  },
  'connectionist-temporal-classification': {
    claim: {
      en: 'Several frame paths can collapse to the same transcript.',
      zh: '多条逐帧路径可以折叠为同一转写结果。',
    },
    overreach: {
      en: 'Choosing each frame’s most likely label guarantees the most probable transcript.',
      zh: '每帧都选最可能的标签，就保证得到概率最高的转写。',
    },
    why: {
      en: 'A transcript supported by several slightly weaker paths can beat the transcript from the single strongest path. Group the paths by decoded text before comparing their total mass.',
      zh: '几条稍弱路径共同支持的转写，可能胜过最强单条路径的转写。先按解码文字把路径分组，再比较各组的概率总和。',
    },
  },
  wavenet: {
    claim: {
      en: 'Known earlier samples allow many waveform training targets to be scored together.',
      zh: '前面的采样值已知时，可以一起计算许多波形训练目标的得分。',
    },
    overreach: {
      en: 'The same training parallelism produces fresh waveform samples independently.',
      zh: '训练时的并行性也让新波形的采样点可以独立生成。',
    },
    why: {
      en: 'At generation time the previous sample may still be missing. A causal layer must wait for it. Receptive field and generation speed describe different properties.',
      zh: '生成时，上一个采样点可能还不存在。因果层必须等它。感受野大小和生成速度描述的是两种性质。',
    },
  },
  'wav2vec-2-0': {
    claim: {
      en: 'Self-supervised pretraining can reduce the amount of transcribed speech needed for fine-tuning.',
      zh: '自监督预训练能减少微调所需的带转写语音量。',
    },
    overreach: {
      en: 'The labeled hours alone describe the full training cost.',
      zh: '只要知道带标签的小时数，就能说明全部训练成本。',
    },
    why: {
      en: 'Separate the hours of audio with transcripts from unlabeled audio and the compute used before fine-tuning. A small labeled set can sit on top of a large pretraining run.',
      zh: '把有转写的时长、无标签语音和微调前的计算开销分开记。很少的标注数据背后，可能有一次规模很大的预训练。',
    },
  },
  'robust-speech-recognition-large-scale': {
    claim: {
      en: 'Word error rate can exceed one hundred percent when insertions accumulate.',
      zh: '插入错误足够多时，词错误率可以超过百分之百。',
    },
    overreach: {
      en: 'Word error rate is the fraction of reference words recognized incorrectly and cannot exceed one hundred percent.',
      zh: '词错误率就是识别错的参考词比例，因此不会超过百分之百。',
    },
    why: {
      en: 'Every inserted word adds an edit. The denominator still counts only the reference words. A long extra phrase can add more edits than the reference contains words.',
      zh: '每多插入一个词就多一次编辑，分母仍只数参考文本中的词。额外的一长串词可以让编辑次数超过参考词数。',
    },
  },
} satisfies Record<string, EvidenceCheck>;

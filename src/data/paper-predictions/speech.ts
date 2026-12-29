import type { PredictionPrompt } from '../../lib/paper-prediction';
export default {
  'tutorial-hidden-markov-models-selected': {
    a: 0.2,
    b: 0.8,
    prompt: {
      en: 'State B can receive probability from A and from itself. Make the route from A more likely. What happens to B’s forward mass after the observation?',
      zh: '状态 B 可以从 A 或自身收到概率。提高从 A 转入的概率，读完观测后 B 的前向概率怎样变？',
    },
    why: {
      en: 'The contribution from B stays fixed. More of A’s forward mass enters B, then the same emission probability halves the combined amount. Both routes still contribute.',
      zh: '来自 B 的那一份不变。A 有更多前向概率流入 B，两路相加后再乘同一个发射概率，取总和的一半。两条路都算在内。',
    },
  },
  'connectionist-temporal-classification': {
    a: 0.5,
    b: 1,
    prompt: {
      en: 'There are only two frames, each either A or blank. Make both frames certain to emit A. What happens to the probability of the one-letter transcript A?',
      zh: '只有两帧，每帧只能输出 A 或空白。让两帧都确定输出 A，转写为单个字母 A 的概率怎样变？',
    },
    why: {
      en: 'Adjacent identical labels merge. The repeated path AA therefore counts toward A. Only the all-blank path fails to yield A, and its probability now vanishes.',
      zh: '相邻的相同标签会合并，所以路径 AA 也计入单个 A。只有全空白的路径得不到 A，现在这条路径的概率变成了零。',
    },
  },
  wavenet: {
    a: 8,
    b: 9,
    prompt: {
      en: 'Add one more width-two filter and double the spacing again. At the same sample rate, what happens to the duration covered by the receptive field?',
      zh: '多加一层宽度为二的滤波器，采样间隔再翻倍。采样率不变，感受野覆盖的时长怎样变？',
    },
    why: {
      en: 'The new layer reaches back by the entire previous field. The sample count doubles. Dividing by the same number of samples per millisecond turns that into twice the duration.',
      zh: '新层向前多看了整整一个旧感受野。覆盖的采样点数翻倍，除以相同的每毫秒采样点数，时长也翻倍。',
    },
  },
  'wav2vec-2-0': {
    a: 1,
    b: 10,
    prompt: {
      en: 'Keep the similarity of each candidate to the query fixed. Give the correct speech segment more distractors. What happens to the loss?',
      zh: '正确语音片段和每个干扰片段与查询的相似度各自不变。加入更多干扰片段，损失怎样变？',
    },
    why: {
      en: 'Each new distractor adds the same positive amount to the softmax denominator. The numerator stays fixed. The correct segment gets less probability and costs more in negative log probability.',
      zh: '每个新干扰项都给 softmax 分母增加相同的正数。分子固定，正确片段分到的概率变小，负对数损失就变大。',
    },
  },
  'robust-speech-recognition-large-scale': {
    a: 8,
    b: 10,
    prompt: {
      en: 'An alignment already has as many errors as reference words. It reports two more insertions. How does word error rate change?',
      zh: '对齐得到的错误数已经和参考词数一样多。再多两处插入，词错误率怎样变？',
    },
    why: {
      en: 'Insertions add to the numerator. The ten reference words still form the denominator. Twelve edits divided by ten yield 120%, so a word error rate can exceed 100%.',
      zh: '插入次数只加进分子，分母仍是十个参考词。十二次编辑除以十得到 120%，因此词错误率可以超过 100%。',
    },
  },
} satisfies Record<string, PredictionPrompt>;

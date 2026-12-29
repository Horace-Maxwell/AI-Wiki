import type { StepSolution } from './types';
export default {
  'tutorial-hidden-markov-models-selected': {
    answer: {
      en: 'Collect probability mass arriving from every previous state, weighted by transition probability. Multiply that sum by the probability of the current observation at the destination. Summing keeps the contributions of all compatible paths.',
      zh: '把每个前一状态的概率质量乘相应的转移概率，汇总到目的状态。再乘目的状态产生当前观测的概率。求和才能保留所有兼容路径的贡献。',
    },
    math: '\\alpha_t(j)=b_j(o_t)\\sum_i\\alpha_{t-1}(i)a_{ij}',
    to: 'model',
  },
  'connectionist-temporal-classification': {
    answer: {
      en: 'With two frames, the paths A then blank, blank then A, and A then A all collapse to A. Only the all-blank path fails. Subtract its probability from one under the frame model.',
      zh: '两帧时，A 后接空白、空白后接 A、连续两个 A，折叠后都是 A。只有两个空白不符合。按这个帧模型，用一减去两个空白的概率即可。',
    },
    math: 'P(A)=2p(1-p)+p^2=1-(1-p)^2',
    to: 'model',
  },
  wavenet: {
    answer: {
      en: 'A causal filter of width two extends the covered window by its dilation. With one doubling cycle and L layers, the added samples form a geometric sum. Divide the window length in samples by the sample rate for the duration.',
      zh: '宽度为二的因果卷积每层把窗口扩展一个膨胀间距。一轮连续翻倍、共 L 层时，新增采样点数构成等比数列。用窗口里的采样点总数除以采样率就得到时长。',
    },
    math: 'R=1+\\sum_{i=0}^{L-1}2^i=2^L',
    to: 'model',
  },
  'wav2vec-2-0': {
    answer: {
      en: 'Every competing fragment adds positive mass to the softmax denominator. Keeping the score gap fixed, the correct segment gets a smaller share as the number of distractors rises. The negative log probability then grows.',
      zh: '每个干扰片段都给 softmax 分母添一份正数。分数差不变，干扰项越多，正确片段分到的概率越少。负对数概率于是增大。',
    },
    math: 'L=\\ln(1+K e^{-2})',
    to: 'model',
  },
  'robust-speech-recognition-large-scale': {
    answer: {
      en: 'Count substitutions, deletions and insertions. Divide by the reference length, which stays fixed even when a recognizer keeps inserting words. The numerator can exceed the denominator, so word error rate can exceed 100%.',
      zh: '把替换、删除和插入都计入错误。分母用参考文本长度，识别器不断插词也不会改变它。分子可以比分母大，词错误率因此可以超过 100%。',
    },
    math: '\\mathrm{WER}=\\frac{S+D+I}{N}',
    to: 'model',
  },
} satisfies Record<string, StepSolution>;

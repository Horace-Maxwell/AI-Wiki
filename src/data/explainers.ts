import type { Locale } from '../lib/types';

/** Full-page interactive explainers, and the articles that link to each one. */
export const explainers: {
  id: string;
  title: Record<Locale, string>;
  description: Record<Locale, string>;
  topics: string[];
}[] = [
  {
    id: 'transformer',
    title: { en: 'Inside a Transformer', zh: '走进 Transformer' },
    description: {
      en: 'Type a sentence into a small real model and follow every token through attention to the next-token prediction.',
      zh: '在一个真实的小模型里输入句子，跟着每个 token 穿过注意力层，看它怎样预测下一个 token。',
    },
    topics: [
      'transformer',
      'self-attention',
      'multihead-attention',
      'attention',
      'causal-masking',
      'tokenization',
      'positional-encoding',
      'next-token-prediction',
      'softmax',
      'sampling-temperature',
      'top-k-top-p',
      'embedding-layers',
      'residual-connections',
    ],
  },
];

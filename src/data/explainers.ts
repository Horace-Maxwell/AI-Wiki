import type { Locale } from '../lib/types';

/** Full-page interactive explainers, and the articles that link to each one. */
export const explainers: {
  id: string;
  title: Record<Locale, string>;
  description: Record<Locale, string>;
  topics: string[];
  /** Lessons that link to it under “Going further”. */
  lessons: string[];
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
    lessons: ['qkv', 'no-peeking', 'transformer-block', 'train-tiny-gpt', 'sampling'],
  },
  {
    id: 'backpropagation',
    title: { en: 'Backpropagation, step by step', zh: '一步步看反向传播' },
    description: {
      en: 'Walk a small network forward to its loss and back again, see how every weight gets its slope, then let it learn.',
      zh: '跟着一个小网络前向算到损失，再往回走，看每个权重怎样得到斜率，然后让它学起来。',
    },
    topics: [
      'backpropagation',
      'chain-rule',
      'computational-graphs',
      'automatic-differentiation',
      'forward-pass',
      'artificial-neuron',
      'multilayer-perceptron',
      'activation-functions',
      'relu',
      'sigmoid-tanh',
      'binary-cross-entropy',
      'gradient-descent',
      'gradient-checking',
      'vanishing-gradients',
      'initialization',
    ],
    lessons: ['chain-rule', 'neuron', 'activation', 'layers', 'backprop', 'training-loop'],
  },
  {
    id: 'convolution',
    title: { en: 'Convolution on your own drawing', zh: '用你的画看懂卷积' },
    description: {
      en: 'Draw a shape, follow it through every filter of a small trained network, and change how the window moves.',
      zh: '画一个图形，跟着它穿过一个小网络的每个滤波器，再改变窗口的移动方式。',
    },
    topics: [
      'convolution',
      'pooling',
      'receptive-fields',
      'parameter-sharing',
      'image-filtering',
      'image-classification',
      'lenet',
    ],
    lessons: ['images'],
  },
  {
    id: 'memory',
    title: { en: 'How networks remember', zh: '看网络怎样记住' },
    description: {
      en: 'Ask an RNN, a GRU and an LSTM to hold on to one number, open their gates, and see why slopes fade over many steps.',
      zh: '让 RNN、GRU 和 LSTM 记住同一个数，打开它们的门，再看斜率为什么走远了就会消失。',
    },
    topics: ['rnn', 'lstm', 'gru', 'bptt', 'exploding-gradients', 'gradient-clipping'],
    lessons: ['sequences'],
  },
];

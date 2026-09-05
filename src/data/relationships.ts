import type { Bilingual } from '../lib/types';

// Editorial learning dependencies, not claims about historical priority.
export const prerequisites: Record<string, string[]> = {
  'matrix-multiplication': ['scalars-vectors'],
  'vector-spaces': ['scalars-vectors'],
  'basis-rank': ['vector-spaces', 'matrix-multiplication'],
  'linear-systems': ['basis-rank', 'matrix-multiplication'],
  'linear-transformations': ['matrix-multiplication'],
  'inner-products': ['scalars-vectors'],
  norms: ['inner-products'],
  'orthogonal-projection': ['inner-products', 'norms', 'linear-transformations'],
  'partial-derivatives': ['derivatives', 'inner-products'],
  'chain-rule': ['derivatives', 'partial-derivatives'],
  'computational-graphs': ['chain-rule'],
  'automatic-differentiation': ['computational-graphs'],
  'conditional-probability': ['probability-axioms'],
  'bayes-theorem': ['conditional-probability'],
  gaussian: ['probability-axioms'],
  entropy: ['probability-axioms'],
  'heuristic-search': ['state-spaces'],
  'a-star': ['state-spaces', 'heuristic-search'],
  'decision-trees': ['supervised-learning', 'entropy'],
  backpropagation: ['chain-rule', 'computational-graphs'],
  convolution: ['matrix-multiplication', 'linear-transformations'],
  softmax: ['scalars-vectors'],
  transformer: ['attention', 'matrix-multiplication', 'softmax'],
  attention: ['matrix-multiplication', 'softmax'],
  'self-attention': ['attention'],
  'diffusion-models': ['gaussian', 'backpropagation'],
  ddpm: ['diffusion-models'],
  'markov-decision-processes': ['conditional-probability'],
  'bellman-equations': ['markov-decision-processes'],
  'q-learning': ['markov-decision-processes', 'bellman-equations'],
  'model-evaluation': ['train-test-splits', 'hypothesis-testing'],
  'gradient-descent': ['partial-derivatives'],
  'linear-regression': ['matrix-multiplication', 'mean-squared-error'],
};

export const relatedPairs: [string, string][] = [
  ['vector-spaces', 'basis-rank'],
  ['basis-rank', 'linear-systems'],
  ['linear-systems', 'orthogonal-projection'],
  ['derivatives', 'partial-derivatives'],
  ['partial-derivatives', 'gradient-descent'],
  ['chain-rule', 'computational-graphs'],
  ['computational-graphs', 'automatic-differentiation'],
  ['automatic-differentiation', 'backpropagation'],
  ['scalars-vectors', 'matrix-multiplication'],
  ['matrix-multiplication', 'linear-transformations'],
  ['inner-products', 'norms'],
  ['inner-products', 'orthogonal-projection'],
  ['probability-axioms', 'conditional-probability'],
  ['ai-origins', 'dartmouth'],
  ['ai-origins', 'turing-test'],
  ['bayes-theorem', 'model-evaluation'],
  ['bayes-theorem', 'conditional-probability'],
  ['a-star', 'heuristic-search'],
  ['a-star', 'q-learning'],
  ['decision-trees', 'random-forests'],
  ['decision-trees', 'model-evaluation'],
  ['backpropagation', 'gradient-descent'],
  ['backpropagation', 'convolution'],
  ['convolution', 'transformer'],
  ['transformer', 'encoder-decoder'],
  ['transformer', 'self-attention'],
  ['diffusion-models', 'ddpm'],
  ['diffusion-models', 'score-matching'],
  ['q-learning', 'bellman-equations'],
  ['model-evaluation', 'train-test-splits'],
];

export interface HistoricalInfluence {
  from: string;
  to: string;
  source: string;
  note: Bilingual;
}
export const historicalInfluences: HistoricalInfluence[] = [
  {
    from: 'attention',
    to: 'transformer',
    source: 'attention-2017',
    note: {
      zh: '2017 年论文回顾此前用于序列转换的注意力方法，并提出主要依靠注意力的架构。此连线表示方法的承接，不是学习顺序。',
      en: 'The 2017 paper discusses earlier attention methods for sequence transduction and proposes an architecture built primarily around attention. This records a methodological connection, not a learning order.',
    },
  },
  {
    from: 'diffusion-models',
    to: 'ddpm',
    source: 'ddpm-2020',
    note: {
      zh: '2020 年 DDPM 论文承接此前的扩散概率模型，并研究去噪目标与图像生成。它没有首次提出整个扩散建模范式。',
      en: 'The 2020 DDPM paper builds on earlier diffusion probabilistic models and studies denoising objectives for image generation. It did not introduce the entire diffusion modeling paradigm.',
    },
  },
];

import { lessonOrder } from '../data/lessons';
import { labs } from '../data/labs';
import { explainers } from '../data/explainers';
import type { Locale } from './types';

// A short exercise that uses an idea from the course. The link is our recommendation,
// independent of the original teacher. Every course also has a topic-specific visual.
const activities: Record<string, string> = {
  'mit-18-06': 'labs/projection',
  'mit-18-s096': 'learn/chain-rule',
  'mit-6-041sc': 'learn/probability',
  'stanford-cs109': 'labs/bayes',
  'cmu-10-725': 'explainers/optimizers',
  'stanford-cs221': 'explainers/search',
  'berkeley-cs188': 'labs/search',
  'cmu-15-281': 'labs/constraints',
  'mit-6-034': 'labs/minimax',
  'harvard-cs50-ai': 'labs/minimax',
  'stanford-cs229': 'learn/fit-a-line',
  'cmu-10-601': 'labs/decision-tree',
  'mit-6-390': 'learn/gradient-descent',
  'cornell-cs4780': 'labs/knn',
  'google-mlcc': 'labs/overfitting',
  'cmu-11-785': 'learn/layers',
  'mit-6-s191': 'explainers/memory',
  'nyu-deep-learning': 'learn/backprop',
  'unige-deep-learning': 'labs/backprop',
  'fastai-practical-dl': 'learn/images',
  'karpathy-zero-to-hero': 'explainers/backpropagation',
  'd2l-zh-course': 'labs/convolution',
  'stanford-cs224n': 'learn/embeddings',
  'stanford-cs336': 'explainers/train-gpt',
  'cmu-11-711': 'learn/next-word',
  'stanford-cme295': 'explainers/transformer',
  'ut-austin-cs388': 'labs/embeddings',
  'huggingface-llm-course': 'learn/tokens',
  'berkeley-agentic-ai': 'explainers/retrieval',
  'ntu-hylee-ml-2026': 'explainers/kv-cache',
  'stanford-cs231n': 'explainers/convolution',
  'cmu-16-385': 'labs/convolution',
  'columbia-fpcv': 'explainers/convolution',
  'stanford-cs234': 'explainers/rewards',
  'stanford-cs224r': 'labs/qlearning',
  'berkeley-cs285': 'explainers/rewards',
  'deepmind-ucl-rl-2021': 'labs/bandits',
  'westlake-math-rl': 'explainers/rewards',
  'stanford-cs236': 'explainers/generate',
  'berkeley-cs294-158': 'explainers/generate',
  'mit-6-s184': 'labs/diffusion',
  'ntu-hylee-genai-ml-2025': 'explainers/generate',
  'cmu-10-414': 'explainers/backpropagation',
  'cmu-11-868': 'explainers/kv-cache',
  'stanford-cs120': 'learn/chat-assistant',
  'cais-ml-safety': 'learn/limits',
};

export function companion(id: string, locale: Locale) {
  const path = activities[id];
  if (!path) return;
  const [kind, slug] = path.split('/');
  const titles =
    kind === 'learn'
      ? lessonOrder.map(({ lesson }) => lesson)
      : kind === 'labs'
        ? labs
        : explainers;
  const item = titles.find((v) => v.id === slug);
  if (!item) throw Error(`Unknown activity for ${id}: ${path}`);
  return { href: `/${locale}/${path}/`, title: item.title[locale] };
}

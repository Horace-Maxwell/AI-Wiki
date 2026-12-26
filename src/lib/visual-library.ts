import { readFileSync } from 'node:fs';
import { localizedArticles } from './content';
import { topicById } from './catalogue';
import type { Locale } from './types';
import runnable from '../data/runnable.json';

export interface Visual {
  id: string;
  topic: string;
  title: string;
  description: string;
  url: string;
  image: string;
  name: string;
  alt: string;
  w: number;
  h: number;
  count: number;
  search: string;
  volume: string;
  level: string;
  code: boolean;
  anchor: string;
}

const picks = [
  'backpropagation',
  'transformer',
  'matrix-multiplication',
  'gradient-descent',
  'bayes-theorem',
  'a-star',
  'convolution',
  'kv-cache',
  'word2vec',
  'rnn',
  'decision-trees',
  'q-learning',
  'diffusion-models',
  'rag',
  'ai-origins',
  'python-ai',
  'audio-signals',
  'pid-control',
  'agent-planning',
  'confounding',
  'precision-recall',
  'fairness-definitions',
  'demand-forecasting',
  'genetic-algorithms',
];

export async function visualLibrary(locale: Locale) {
  const articles = await localizedArticles(locale);
  const entries: Visual[] = [];
  for (const article of articles) {
    const topic = topicById.get(article.data.topic)!;
    const figures = (article.body ?? '').matchAll(
      /<figure data-anim="([^"]+)"[^>]*>\s*<img src="([^"]+)" alt="([^"]*)"/g,
    );
    let i = 0;
    for (const [, url, image, alt] of figures) {
      i++;
      const scene = JSON.parse(readFileSync('public' + url, 'utf8'));
      entries.push({
        id: topic.id + '-' + i,
        topic: topic.id,
        title: topic.title[locale],
        description: article.data.description,
        url: url!,
        image: image!,
        name: scene.title[locale],
        alt: alt!
          .replace(/&#x27;/g, "'")
          .replace(/&quot;/g, '"')
          .replace(/&amp;/g, '&'),
        w: scene.w,
        h: scene.h,
        count: scene.steps.length,
        search: [
          topic.title.en,
          topic.title.zh,
          ...topic.aliases,
          scene.title.en,
          scene.title.zh,
          topic.id,
        ]
          .join(' ')
          .toLowerCase(),
        volume: topic.volume,
        level: article.data.level,
        code: Object.hasOwn(runnable, topic.id),
        anchor: i === 1 ? 'diagram' : 'diagram-' + i,
      });
    }
    if (!i) throw Error('No figure for ' + article.id);
  }
  const rank = (v: Visual) => {
    const index = picks.indexOf(v.topic);
    return index < 0 || v.anchor !== 'diagram' ? 999 : index;
  };
  return entries.sort((a, b) => rank(a) - rank(b) || a.id.localeCompare(b.id, 'en'));
}

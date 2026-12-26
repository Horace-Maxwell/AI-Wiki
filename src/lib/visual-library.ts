import { readFileSync } from 'node:fs';
import { localizedArticles } from './content';
import { topicById } from './catalogue';
import type { Locale } from './types';
import { explainers } from '../data/explainers';
import runnable from '../data/runnable.json';

export interface Visual {
  id: string;
  topic: string;
  title: string;
  description: string;
  url: string;
  image: string;
  cover: { volume: string; index: number; length: number };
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
  demo?: { id: string; title: string };
}

const questions: Record<string, [string, string]> = {
  backpropagation: ['Why add both gradients?', '两条路的梯度为什么相加？'],
  transformer: ['Why hide the next word?', '为什么遮住下一个词？'],
  'matrix-multiplication': ['What does one entry mean?', '矩阵里的一个数代表什么？'],
  'gradient-descent': ['Can a downhill step take you uphill?', '明明往下走，怎么反而更高了？'],
  'bayes-theorem': ['Why are most alarms false?', '为什么多数警报是误报？'],
  'a-star': ['Why does A* visit a node twice?', 'A* 为什么会重访同一个点？'],
  convolution: ['How far can the filter slide?', '卷积核能滑多远？'],
  'kv-cache': ['How do we save 30 K/V pairs?', '怎样省掉 30 次键值投影？'],
  word2vec: ['Why are “red” and “blue” close?', '为什么“红”和“蓝”挨得近？'],
  rnn: ['What survives a break in a sequence?', '序列断开了，记忆怎么传下去？'],
  'decision-trees': ['Which split looks better than it is?', '哪次分裂的收益被高估了？'],
  'q-learning': ['Why stop halfway to the target?', '为什么向目标只走一半？'],
};
const visualQuestion = (id: string, n: number, locale: Locale) =>
  n === 1 ? questions[id]?.[locale === 'zh' ? 1 : 0] : undefined;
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
      const demo =
        explainers.find((e) => e.id === topic.id) ??
        explainers.find((e) => e.topics.includes(topic.id));
      entries.push({
        ...(demo ? { demo: { id: demo.id, title: demo.title[locale] } } : {}),
        id: topic.id + '-' + i,
        topic: topic.id,
        title: topic.title[locale],
        description: article.data.description,
        url: url!,
        image: image!,
        cover: { volume: topic.volume, index: 0, length: 0 },
        name: visualQuestion(topic.id, i, locale) ?? scene.title[locale],
        alt: alt!
          .replace(/&#x27;/g, "'")
          .replace(/&quot;/g, '"')
          .replace(/&lt;/g, '<')
          .replace(/&gt;/g, '>')
          .replace(/&amp;/g, '&'),
        w: scene.w,
        h: scene.h,
        count: scene.steps.length,
        search: [
          topic.title.en,
          topic.title.zh,
          ...topic.aliases,
          visualQuestion(topic.id, i, 'en') ?? '',
          visualQuestion(topic.id, i, 'zh') ?? '',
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
  entries.sort((a, b) => rank(a) - rank(b) || a.id.localeCompare(b.id, 'en'));
  for (const group of Object.values(Object.groupBy(entries, (v) => v.volume))) {
    group!.forEach((v, index) => {
      v.cover = { volume: v.volume, index, length: group!.length };
    });
  }
  return entries;
}

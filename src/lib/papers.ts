import { getCollection } from 'astro:content';
import data from '../data/papers.json';
import type { Locale, PaperGuide } from './types';

export const papers = data as unknown as PaperGuide[];
export const paperById = new Map(papers.map((p) => [p.id, p]));

export { placeIn } from './paper-location';

/** The first stepped animation in the article of the first of these topics that has one. */
export async function animationOf(topics: string[], locale: Locale) {
  const articles = await getCollection('articles', (a) => a.data.locale === locale);
  for (const topic of topics) {
    const body = articles.find((a) => a.data.topic === topic)?.body ?? '';
    const figure =
      /<figure data-anim="([^"]+)"[^>]*>\s*<img src="([^"]+)" alt="([^"]*)" width="(\d+)" height="([\d.]+)"/.exec(
        body,
      );
    if (!figure) continue;
    const [, scene, image, alt, width, height] = figure as unknown as string[];
    return { topic, scene, image, alt, width, height };
  }
  return undefined;
}

import { getCollection } from 'astro:content';
import { topics } from './catalogue';
import type { Locale } from './types';
export async function contentIndex() {
  const articles = await getCollection('articles');
  const available = new Set(articles.map((a) => `${a.data.locale}/${a.data.topic}`));
  const bilingual = topics.filter(
    (t) => available.has(`zh/${t.id}`) && available.has(`en/${t.id}`),
  );
  const checked = topics.filter((t) =>
    ['zh', 'en'].every((locale) =>
      articles.some(
        (a) => a.data.topic === t.id && a.data.locale === locale && a.data.review === 'checked',
      ),
    ),
  );
  return { articles, available, bilingual, checked };
}
export async function localizedArticles(locale: Locale) {
  return (await getCollection('articles')).filter((a) => a.data.locale === locale);
}

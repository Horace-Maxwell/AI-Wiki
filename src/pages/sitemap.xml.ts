import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import { stages } from '../data/study';
import { explainers } from '../data/explainers';
import { labs } from '../data/labs';
import { papers } from '../lib/papers';
import { projects } from '../lib/projects';

/** Every page in both languages, each pointing at its translation. */
export const GET: APIRoute = async ({ site }) => {
  const articles = (await getCollection('articles')).filter((a) => a.data.locale === 'en');
  const lessons = (await getCollection('lessons')).filter((l) => l.id.startsWith('en/'));
  const paths = [
    '',
    'learn/',
    ...lessons.map((l) => `learn/${l.id.slice(3)}/`),
    'explainers/',
    ...explainers.map((e) => `explainers/${e.id}/`),
    ...labs.map((l) => `labs/${l.id}/`),
    'catalogue/',
    'visuals/',
    'words/',
    'papers/',
    ...papers.map((p) => `papers/${p.id}/`),
    ...projects.map((p) => `projects/${p.id}/`),
    'history/',
    'paths/',
    ...stages.map((s) => `study/${s.id}/`),
    'courses/',
    ...articles.map((a) => `wiki/${a.data.topic}/`),
  ];
  const url = (locale: string, path: string) => new URL(`/${locale}/${path}`, site).href;
  const links = (path: string) =>
    (
      [
        ['en', 'en'],
        ['zh', 'zh'],
        ['x-default', 'en'],
      ] as const
    )
      .map(
        ([lang, locale]) =>
          `<xhtml:link rel="alternate" hreflang="${lang}" href="${url(locale, path)}"/>`,
      )
      .join('');
  const body = paths
    .flatMap((path) =>
      ['en', 'zh'].map((locale) => `<url><loc>${url(locale, path)}</loc>${links(path)}</url>`),
    )
    .join('\n');
  return new Response(
    `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n${body}\n</urlset>\n`,
    { headers: { 'Content-Type': 'application/xml' } },
  );
};

import type { APIRoute } from 'astro';
import { topics } from '../../lib/catalogue';
import { plainWords } from '../../lib/plain-words';
import type { Locale } from '../../lib/types';

/** Title and one plain sentence for every topic, fetched when a reader first points at a link. */
export function getStaticPaths() {
  return ['zh', 'en'].map((locale) => ({ params: { locale } }));
}
export const GET: APIRoute = ({ params }) => {
  const locale = params.locale as Locale;
  const entries = topics
    .filter((t) => plainWords[t.id])
    .map((t) => [t.id, [t.title[locale], plainWords[t.id]![locale].what]]);
  return new Response(JSON.stringify(Object.fromEntries(entries)), {
    headers: { 'Content-Type': 'application/json' },
  });
};

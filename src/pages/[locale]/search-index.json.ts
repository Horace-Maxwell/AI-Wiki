import type { GetStaticPaths } from 'astro';
import { topics } from '../../lib/catalogue';
import { volumes } from '../../data/volumes';
import { contentIndex } from '../../lib/content';
import { plainWords } from '../../lib/plain-words';
import type { Locale } from '../../lib/types';
export const getStaticPaths: GetStaticPaths = () => [
  { params: { locale: 'zh' } },
  { params: { locale: 'en' } },
];
export async function GET({ params }: { params: { locale: string } }) {
  const locale = params.locale as Locale;
  const { available, articles } = await contentIndex();
  return new Response(
    JSON.stringify(
      topics.map((t) => ({
        id: t.id,
        title: t.title[locale],
        otherTitle: t.title[locale === 'zh' ? 'en' : 'zh'],
        aliases: t.aliases,
        volume: t.volume,
        volumeTitle: volumes.find((v) => v.id === t.volume)!.title[locale],
        level:
          articles.find((a) => a.data.topic === t.id && a.data.locale === locale)?.data.level ??
          t.level,
        available: available.has(`${locale}/${t.id}`),
        href: available.has(`${locale}/${t.id}`)
          ? `/${locale}/wiki/${t.id}/`
          : `/${locale}/catalogue/?volume=${t.volume}#${t.id}`,
        description:
          plainWords[t.id]?.[locale].what ??
          articles.find((a) => a.data.topic === t.id && a.data.locale === locale)?.data
            .description ??
          '',
      })),
    ),
    { headers: { 'Content-Type': 'application/json' } },
  );
}

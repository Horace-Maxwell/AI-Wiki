import { papers, paperById } from '../../../../lib/papers';
import { paperNotebook } from '../../../../lib/paper-notebook';
import type { Locale } from '../../../../lib/types';

export function getStaticPaths() {
  return ['en', 'zh'].flatMap((locale) => papers.map((p) => ({ params: { locale, id: p.id } })));
}
export async function GET({ params }: { params: { locale: Locale; id: string } }) {
  const notebook = await paperNotebook(paperById.get(params.id)!, params.locale);
  return new Response(JSON.stringify(notebook, null, 1) + '\n', {
    headers: { 'Content-Type': 'application/x-ipynb+json; charset=utf-8' },
  });
}

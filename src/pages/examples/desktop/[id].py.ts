import { readFileSync } from 'node:fs';
import { desktopExamples } from '../../../lib/desktop-examples';

export function getStaticPaths() {
  return Object.keys(desktopExamples).map((id) => ({ params: { id } }));
}

export function GET({ params: { id } }: { params: { id: string } }) {
  if (!Object.hasOwn(desktopExamples, id)) return new Response(null, { status: 404 });
  const [en, zh] = ['en', 'zh'].map((locale) => {
    const article = readFileSync(`src/content/articles/${locale}/${id}.mdx`, 'utf8');
    const listings = [...article.matchAll(/^```python[^\n]*\n([\s\S]*?)^```/gm)];
    if (listings.length !== 1) throw Error(`Expected one Python script in ${locale}/${id}`);
    return listings[0]![1]!;
  });
  if (!en || en !== zh) throw Error(`Check bilingual code for ${id}`);
  return new Response(en, {
    headers: {
      'Content-Type': 'text/plain; charset=utf-8',
      'Content-Disposition': `attachment; filename="${id}.py"`,
    },
  });
}

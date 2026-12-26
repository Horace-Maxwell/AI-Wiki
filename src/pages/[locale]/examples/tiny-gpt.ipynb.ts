import { readFileSync } from 'node:fs';
import { trainingNotebook } from '../../../lib/training-notebook';
import type { Locale } from '../../../lib/types';
export function getStaticPaths() {
  return ['en', 'zh'].map((locale) => ({ params: { locale } }));
}
export function GET({ params }: { params: { locale: Locale } }) {
  const code = readFileSync('public/examples/tiny-gpt.py', 'utf8');
  const book = trainingNotebook(code, params.locale);
  return new Response(JSON.stringify(book, null, 1) + '\n', {
    headers: { 'Content-Type': 'application/x-ipynb+json; charset=utf-8' },
  });
}

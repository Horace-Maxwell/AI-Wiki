import type { APIRoute } from 'astro';
import { lessonQuestions } from '../../lib/lesson-questions';
import type { Locale } from '../../lib/types';

export function getStaticPaths() {
  return ['zh', 'en'].map((locale) => ({ params: { locale } }));
}
export const GET: APIRoute = async ({ params }) =>
  new Response(JSON.stringify(await lessonQuestions(params.locale as Locale)), {
    headers: { 'Content-Type': 'application/json' },
  });

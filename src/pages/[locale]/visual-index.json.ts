import { visualLibrary } from '../../lib/visual-library';
import type { Locale } from '../../lib/types';
export function getStaticPaths() {
  return ['en', 'zh'].map((locale) => ({ params: { locale } }));
}
export async function GET({ params }: { params: { locale: Locale } }) {
  return Response.json(await visualLibrary(params.locale));
}

import { volumes } from '../../../data/volumes';
import type { Locale } from '../../../lib/types';
import { atlasVolume } from '../../../lib/atlas-data';
export function getStaticPaths() {
  return ['zh', 'en'].flatMap((locale) =>
    volumes.map(({ id: volume }) => ({ params: { locale, volume } })),
  );
}
export async function GET({ params }: { params: { locale: Locale; volume: string } }) {
  return Response.json(atlasVolume(params.volume, params.locale));
}

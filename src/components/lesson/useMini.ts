import { useEffect, useState } from 'react';
import { MiniTransformer, type MiniManifest } from '../../lib/mini-transformer';

let loading: Promise<MiniTransformer> | undefined;
const load = () =>
  (loading ??= Promise.all(
    ['model.json', 'weights.bin'].map(async (name) => {
      const response = await fetch(`/models/mini/${name}`);
      if (!response.ok) throw new Error(String(response.status));
      return response;
    }),
  )
    .then(async ([manifest, weights]) => {
      const [m, w] = await Promise.all([
        manifest!.json() as Promise<MiniManifest>,
        weights!.arrayBuffer(),
      ]);
      return new MiniTransformer(m, w);
    })
    .catch((error) => {
      loading = undefined;
      throw error;
    }));

/** The site's own small language model, downloaded once per page (about 1 MB) and only when wanted. */
export function useMini(wanted = true) {
  const [model, setModel] = useState<MiniTransformer>();
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    if (wanted) load().then(setModel, () => setFailed(true));
  }, [wanted]);
  return { model, failed };
}

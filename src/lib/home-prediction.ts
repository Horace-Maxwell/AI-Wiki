import { nextTokens, type MiniTransformer } from './mini-transformer';

/** The same calculation supplies the initial static page and later reader choices.
 * Keep just the visible corner of each head, not the whole trace, in HTML. */
export function homePrediction(model: MiniTransformer, tokens: number[]) {
  const ids = tokens.slice(-model.manifest.config.context);
  if (!ids.length) return null;
  const trace = model.run(ids);
  const round = (v: number) => Number(v.toFixed(6));
  return {
    ids,
    pieces: ids.map((id) => model.token(id)),
    guesses: nextTokens(trace.logits, 0.8, 5).map(({ id, p }) => ({
      id,
      text: model.token(id),
      p: round(p),
    })),
    layers: trace.layers.map((layer) =>
      layer.heads.map(({ weights }) => weights.slice(-7).map((row) => row.slice(-7).map(round))),
    ),
  };
}

export type HomePrediction = NonNullable<ReturnType<typeof homePrediction>>;

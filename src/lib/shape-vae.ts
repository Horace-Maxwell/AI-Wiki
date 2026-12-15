/** Runs the small picture map trained by scripts/interactive/train_vae.py. */
import model from '../data/shape-vae.json';

export const SIZE = model.size;
export const places = model.places as [number, number, number][];
export const facts = { trained: model.trained, params: model.params };
type Layer = { w: number[]; b: number[] };
const layer = ({ w, b }: Layer, x: readonly number[]) =>
  b.map((bias, j) => x.reduce((s, v, i) => s + v * w[j * x.length + i]!, bias));
const bend = (x: number[]) => x.map(Math.tanh);
/** Where a picture lands on the map, and how far around that place it may be drawn from. */
export function encode(picture: readonly number[]) {
  const out = layer(model.e2, bend(layer(model.e1, picture)));
  return {
    middle: [out[0]!, out[1]!] as [number, number],
    spread: [Math.exp(out[2]! / 2), Math.exp(out[3]! / 2)] as [number, number],
  };
}
/** The picture that belongs to a place on the map. */
export const decode = (place: readonly number[]) =>
  layer(model.d3, bend(layer(model.d2, bend(layer(model.d1, place))))).map(
    (v) => 1 / (1 + Math.exp(-v)),
  );
/** The two parts of the training loss for one picture. */
export const redrawLoss = (picture: readonly number[], made: readonly number[]) =>
  -picture.reduce((s, x, i) => {
    const p = Math.min(1 - 1e-12, Math.max(1e-12, made[i]!));
    return s + x * Math.log(p) + (1 - x) * Math.log(1 - p);
  }, 0);
export const tidyLoss = (middle: readonly number[], spread: readonly number[]) =>
  middle.reduce((s, m, i) => s + 0.5 * (m * m + spread[i]! ** 2 - 1 - 2 * Math.log(spread[i]!)), 0);
export type Filled = 'circle' | 'square' | 'triangle';
/** The same filled shapes as the training script. */
export function filled(kind: Filled, r: number) {
  const fine = 4;
  return Array.from({ length: SIZE * SIZE }, (_, i) => {
    let hit = 0;
    for (let k = 0; k < fine * fine; k++) {
      const x = (i % SIZE) + ((k % fine) + 0.5) / fine - SIZE / 2;
      const y = Math.floor(i / SIZE) + (Math.floor(k / fine) + 0.5) / fine - SIZE / 2;
      if (
        kind === 'circle'
          ? Math.hypot(x, y) < r
          : kind === 'square'
            ? Math.max(Math.abs(x), Math.abs(y)) < 0.88 * r
            : y < 0.8 * r && y > (2 * Math.abs(x)) / 1.05 - r
      )
        hit++;
    }
    return hit / (fine * fine);
  });
}

/** The first lesson's model: cups sold = knob × temperature. */
export const days = [
  { temp: 10, cups: 32 },
  { temp: 15, cups: 43 },
  { temp: 20, cups: 62 },
  { temp: 25, cups: 74 },
  { temp: 30, cups: 91 },
];
export const guess = (knob: number, temp: number) => knob * temp;
/** Average distance between guess and truth, in cups. */
export const averageMiss = (knob: number) =>
  days.reduce((sum, d) => sum + Math.abs(guess(knob, d.temp) - d.cups), 0) / days.length;
/** The training and the three displayed comparisons use the same discrete grid. */
export type DialStep = 0.1 | 0.01;
export function snapDial(k: number, size: DialStep) {
  const scale = size === 0.1 ? 10 : 100;
  return Math.round(k * scale) / scale;
}
export function turns(k: number, size: DialStep = 0.1) {
  return [-1, 0, 1].map((i) => snapDial(k + i * size, size));
}
/** Try both available neighbors, breaking ties in favor of the current value. */
export function turn(knob: number, size: DialStep = 0.1) {
  return turns(knob, size)
    .filter((n) => n >= 0 && n <= 4)
    .reduce((best, k) => (averageMiss(k) < averageMiss(best) - 1e-9 ? k : best), knob);
}

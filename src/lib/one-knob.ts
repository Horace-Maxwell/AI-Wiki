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
/** Try one small turn each way and keep whichever misses less. */
export function turn(knob: number, size = 0.1) {
  const round = (k: number) => Math.round(k * 10) / 10;
  return [round(knob - size), round(knob + size)].reduce(
    (best, k) => (averageMiss(k) < averageMiss(best) - 1e-9 ? k : best),
    knob,
  );
}

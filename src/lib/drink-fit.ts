import { days } from './one-knob';

export const leastSquares = { w: 2.98, b: 0.8 };
/** One of two tied minima on the w (0.02), b (0.2) input grid. */
export const leastAbsolute = { w: 2.96, b: 2.2 };

export function sales(w: number, b = 0) {
  const rows = days.map(({ temp, cups }) => {
    const guess = temp * w + b;
    const error = guess - cups;
    return { temp, cups, guess, error, miss: Math.abs(error), square: error * error };
  });
  const absSum = rows.reduce((n, d) => n + d.miss, 0);
  const squareSum = rows.reduce((n, d) => n + d.square, 0);
  return { rows, absSum, squareSum, mae: absSum / rows.length, mse: squareSum / rows.length };
}

/** At fixed y scale, each square has area proportional to its squared residual.
 * Draw inward to keep even the biggest miss within the graph, at every setting. */
export function residualBox(
  x: number,
  predicted: number,
  actual: number,
  left: number,
  width: number,
) {
  const side = Math.abs(predicted - actual);
  return {
    x: x > left + width / 2 ? x - side : x,
    y: Math.min(predicted, actual),
    width: side,
    height: side,
  };
}
export function closestDay(temperature: number) {
  return days.reduce(
    (best, d, i) =>
      Math.abs(d.temp - temperature) < Math.abs(days[best]!.temp - temperature) ? i : best,
    0,
  );
}
export function turnOptions(k: number) {
  return [-1, 0, 1].map((amount) => {
    const knob = Math.round(k * 10 + amount) / 10;
    return { knob, miss: sales(knob).mae };
  });
}

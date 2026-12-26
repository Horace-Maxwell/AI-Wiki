import { days } from './one-knob';

/** Two-parameter extension of the drink stand in lesson one. The data stay
 * fixed so testing the controls never changes the question under the reader. */
export function standFit(w: number, b: number) {
  const predicted = (x: number) => w * x + b;
  const average = days.reduce((s, d) => s + d.cups, 0) / days.length;
  const sst = days.reduce((s, d) => s + (d.cups - average) ** 2, 0);
  const sse = days.reduce((s, d) => s + (d.cups - predicted(d.temp)) ** 2, 0);
  return { predicted, average, sse, sst, mse: sse / days.length, r2: 1 - sse / sst };
}

export function standPython(w: number, b: number) {
  return `days = ${JSON.stringify(days.map(({ temp, cups }) => [temp, cups]))}
w, b = ${w}, ${b}
mean = sum(y for x, y in days) / len(days)
squared_error = sum((w * x + b - y) ** 2 for x, y in days)
spread = sum((y - mean) ** 2 for x, y in days)
print(f"MSE = {squared_error / len(days):.2f}")
print(f"R² = {1 - squared_error / spread:.3f}")
print(f"28 °C → {w * 28 + b:.1f}")`;
}

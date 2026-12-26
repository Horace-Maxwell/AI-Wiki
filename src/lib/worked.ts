import { texRounded, texProbability } from './tex-number';

/** Use authored expressions only. Values must come from a validated model.
 * Short aligned steps keep the substitution readable at narrow widths. */
export const pair = (rule: string, value: string) => ({ rule, value });
export const aligned = (...rows: string[]) =>
  String.raw`\begin{aligned}${rows.join('\\\\')}\end{aligned}`;
export const number = (x: number, precision = 5, bracket = false) => {
  if (!Number.isFinite(x)) throw Error('Expected a finite number');
  if (Math.abs(x) < 10000) return texRounded(x, precision, bracket);
  const [mantissa, exponent] = x.toExponential(3).split('e');
  const text = String.raw`${Number(mantissa)}\cdot10^{${Number(exponent)}}`;
  return bracket && x < 0 ? '(' + text + ')' : text;
};
export const par = (x: number, precision = 4) => number(x, precision, true);
export const plus = (x: number, precision = 4) =>
  (x < 0 ? '-' : '+') + number(Math.abs(x), precision);
export const probability = (x: number, precision = 5, group = false) => {
  const value = texProbability(x, precision);
  return group && value.startsWith('1-') ? '(' + value + ')' : value;
};
export const signedPower = (x: number, precision = 4) => '(' + number(x, precision) + ')^2';
export const matrix = (rows: readonly (readonly number[])[], precision = 3) =>
  String.raw`\begin{bmatrix}${rows.map((row) => row.map((x) => number(x, precision)).join('&')).join('\\\\')}\end{bmatrix}`;

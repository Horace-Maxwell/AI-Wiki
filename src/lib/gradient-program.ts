import type { Mlp, Parameter } from './backprop-net';
/** Capture numbers, never arbitrary strings typed in the editor. */
export function gradientProgram(
  template: string,
  net: Mlp,
  x: readonly number[],
  y: number,
  p: Parameter,
  h: number,
  rate: number,
) {
  const snapshot = [
    ...net.w.map(
      (rows, i) =>
        (i === 0 ? 'W = [' : '     ') +
        JSON.stringify(rows).replaceAll(',', ', ') +
        (i === 2 ? ']' : ','),
    ),
    'B = ' + JSON.stringify(net.b).replaceAll(',', ', '),
    'x, y = ' + JSON.stringify(x).replaceAll(',', ', ') + ', ' + y,
    'activation = ' + JSON.stringify(net.bend),
    `parameter = (${p.l}, ${p.j}, ${p.i ?? -1})`,
    `h, rate = ${h}, ${rate}`,
  ].join('\n');
  return template.replace(/W = \[[\s\S]*?(?=\n# End snapshot)/, snapshot);
}

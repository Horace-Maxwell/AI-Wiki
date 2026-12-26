import { runningTotals } from './lesson-code';

/** Every program in this part starts with the same invented five shop days. */
export const temperatures = [10, 15, 20, 25, 30] as const;
export const sales = [32, 43, 62, 74, 91] as const;

export function drinkLoop(knob: number, inside: boolean, turn: number) {
  const rows = runningTotals(temperatures, sales, knob, inside);
  const current = rows[turn - 1];
  const total = current?.total ?? 0;
  const previous = rows[turn - 2]?.total ?? 0;
  const all = rows.reduce((sum, r) => sum + r.miss, 0);
  const kept = rows.slice(inside ? Math.max(0, turn - 1) : 0, turn);
  const largest = Math.max(1, ...rows.map((r) => r.miss));
  return { rows, current, total, previous, all, kept, largest };
}
export function drinkCode(knob: number, inside: boolean) {
  const index = 'for i in range(5):',
    start = 'total = 0';
  return [
    ...(inside ? [index, '    ' + start] : [start, index]),
    `    miss = abs(${knob} * temps[i] - sold[i])`,
    '    total = total + miss',
  ];
}
export function testKnobs() {
  return [1, 2, 3, 4, 5].map((knob) => {
    const { rows, all } = drinkLoop(knob, false, sales.length);
    return { knob, miss: all / sales.length, rows, all };
  });
}

import { execFileSync } from 'node:child_process';
import assert from 'node:assert/strict';
import { labs } from '../src/data/labs';
import { experiments } from '../src/data/experiment-guides';
import { runLab } from '../src/lib/lab-engine';
import { labPython } from '../src/lib/experiment-python';
const checks: { id: string; code: string; want: number[] }[] = [];
for (const { id, a, b } of labs) {
  const vals = (c: typeof a) =>
    Array.from(
      { length: Math.round((c.max - c.min) / c.step) + 1 },
      (_, n) => +(c.min + n * c.step).toFixed(5),
    );
  // Vary one control at a time, plus all corners and the two worked experiments.
  const pairs = new Set(
    [
      ...[a.min, a.max].flatMap((m) => [b.min, b.max].map((n) => [m, n])),
      ...vals(a).map((x) => [x, b.value]),
      ...vals(b).map((x) => [a.value, x]),
      ...experiments[id]!.trials,
    ].map((pair) => pair.join(',')),
  );
  for (const part of pairs) {
    const [x, y] = part.split(',').map(Number) as [number, number];
    const r = runLab(id, x, y);
    const want = r.stats.map((v) =>
      v.value === 'yes'
        ? 1
        : v.value === 'no'
          ? 0
          : v.value === 'unreachable'
            ? -1
            : Number(v.value),
    );
    if (id === 'diffusion')
      want.unshift(...[0, 90].flatMap((i) => [r.points![i]!.x, r.points![i]!.y]));
    if (id === 'convolution') want.unshift(...r.matrix!.flat());
    if (id === 'embeddings')
      want.unshift(...r.points!.slice(0, y).map((p) => Number(p.label!.slice(1))));
    for (const code of new Set([labPython(id, x, y), labPython(id, x, y, true)]))
      checks.push({ id: id + ' ' + part, code, want });
  }
}
const actual = JSON.parse(
  execFileSync(
    'python3',
    [
      '-c',
      `import io,contextlib,json,sys
results=[]
for code in json.load(sys.stdin):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        exec(code,{})
    results.append(list(map(float, out.getvalue().split())))
print(json.dumps(results))`,
    ],
    { input: JSON.stringify(checks.map((c) => c.code)), encoding: 'utf8', maxBuffer: 1e7 },
  ),
) as number[][];
let count = 0,
  worst = 0;
checks.forEach(({ id, want }, i) => {
  const have = actual[i]!;
  assert.equal(have.length, want.length, id);
  want.forEach((v, j) => {
    const diff = Math.abs(have[j]! - v);
    assert(
      diff < (id.startsWith('overfitting') ? 2e-8 : 2e-9),
      `${id} [${j}] python = ${have[j]}, browser = ${v}`,
    );
    count++;
    worst = Math.max(worst, diff);
  });
});
console.log(
  labs.length +
    ' experiments · ' +
    checks.length +
    ' Python runs · ' +
    count +
    ' values · max absolute difference ' +
    worst.toExponential(3),
);

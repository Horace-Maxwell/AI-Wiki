/** Exercise the actual downloadable program and all 25 selectable parameters.
 * PyTorch autograd fixtures are checked separately in tests/explainers.test.ts. */
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import {
  checkParameter,
  changeWeight,
  lossOf,
  makeMlp,
  readWeight,
  singleStep,
  type Parameter,
} from '../src/lib/backprop-net';
import { gradientProgram } from '../src/lib/gradient-program';
import { dots } from '../src/lib/lesson-nets';

const template = readFileSync('public/examples/check-gradient.py', 'utf8');
const start = execFileSync('python3', ['-I', 'public/examples/check-gradient.py'], {
  encoding: 'utf8',
});
assert.match(start, /backprop = 0\.09159157\s+central = 0\.09159157/);
const expected: number[][] = [],
  programs: string[] = [];
for (const activation of ['tanh', 'sigmoid', 'relu'] as const) {
  let net = makeMlp(activation, 3);
  const data = dots('xor', 60);
  for (const count of [0, 21]) {
    for (let s = 0; s < count; s++) net = singleStep(net, data, 0.5)!;
    const input = count === 0 ? [0.6, -0.4] : [-0.9, -0.71],
      target = count === 0 ? 1 : 0;
    const params: Parameter[] = net.w.flatMap((rows, l) =>
      rows.flatMap((row, j) => [...row.map((_, i) => ({ l, j, i })), { l, j }]),
    );
    assert.equal(params.length, 25);
    params.forEach((p, k) => {
      const h = [0.1, 0.01, 0.001, 0.0001][k % 4]!,
        rate = 0.15;
      const c = checkParameter(net, input, target, p, h);
      const update = changeWeight(net, p, readWeight(net, p) - rate * c.analytic);
      expected.push([c.mid, c.analytic, c.center, lossOf(update, input, target)]);
      programs.push(gradientProgram(template, net, input, target, p, h, rate));
    });
  }
}
const py = String.raw`
import sys,json,contextlib,io
results=[]
for code in json.load(sys.stdin):
    with contextlib.redirect_stdout(io.StringIO()):
        data={}
        exec(code,data)
    results.append([data["loss"], data["g"], data["estimate"], data["loss_at"](-data["rate"]*data["g"])])
print(json.dumps(results,allow_nan=False))
`;
const results: number[][] = JSON.parse(
  execFileSync('python3', ['-I', '-c', py], { encoding: 'utf8', input: JSON.stringify(programs) }),
);
assert.equal(results.length, expected.length);
let max = 0;
expected.forEach((row, n) =>
  row.forEach((v, i) => {
    const delta = Math.abs(results[n]![i]! - v);
    assert.ok(delta < 2e-10, `snapshot ${n}, value ${i}, error ${delta}`);
    max = Math.max(max, delta);
  }),
);
console.log(
  `${programs.length} gradient snapshots · ${programs.length * 4} values · max abs error ${max.toExponential(3)}`,
);

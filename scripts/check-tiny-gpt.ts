/** Execute the actual downloadable program, then compare independently written
 * JS and NumPy implementations on every scalar, including a custom snapshot. */
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { advance, promptFor, start } from '../src/components/studio/train-state';
import { corpora, forward, meanLoss, promptTokens } from '../src/lib/tiny-gpt';
import { pythonSnapshot } from '../src/lib/tiny-snapshot';
const base = readFileSync('public/examples/tiny-gpt.py', 'utf8');
const input = [
  ...corpora,
  { train: 'say "hi"\\ ↪\n↪\t"hi"\\\nsay say "hi"\\ ↪', test: 'say\u2028↪\n"hi"\\ "hi"\\ say' },
];
const report = `
import json
def inspect():
    w = fit(initial(), rates, verbose=False)
    grad = [np.zeros_like(x) for x in w]
    a = batch(w, sentences(train), grad)
    b = batch(w, sentences(held_out))
    probs = run(w, encode(prompt))
    return [float(a), float(b), *probs.tolist(), *np.concatenate([x.ravel() for x in w+grad]).tolist()]
print(json.dumps(inspect(),allow_nan=False))
`;
let comparisons = 0,
  maxError = 0;
input.forEach((lines, i) => {
  const run = start(lines);
  const query = promptFor(run.data);
  const schedule = i === 0 ? Array<number>(40).fill(0.03) : [0.03, 0.01, 0.01, 0.003, 0.1, 0.003];
  for (const n of schedule) advance(run, n);
  const snapshot = pythonSnapshot(base, run.data, query, schedule);
  const program = (i === 0 ? base : snapshot) + report;
  const output = execFileSync('python3', ['-I', '-'], {
    input: program,
    encoding: 'utf8',
    timeout: 30000,
  });
  const expected = JSON.parse(output.trimEnd().split('\n').at(-1)!) as number[];
  const w = Object.values(run.model.weights);
  const numbers = [
    meanLoss(run.model, run.data.train, true),
    meanLoss(run.model, run.data.test),
    ...forward(run.model, promptTokens(run.data, query)!).probabilities.at(-1)!,
    ...w.flatMap((x) => Array.from(x.x)),
    ...w.flatMap((x) => Array.from(x.g)),
  ];
  assert.equal(expected.length, numbers.length);
  numbers.forEach((n, k) => {
    const difference = Math.abs(expected[k]! - n);
    assert(difference < 1e-7, `corpus ${i}, scalar ${k} expected ${expected[k]}, got ${n}`);
    maxError = Math.max(maxError, difference);
    comparisons++;
  });
});
console.log(
  `NumPy agrees with the browser on ${comparisons} weights, gradients, losses and probabilities in ${input.length} runs. Max absolute difference ${maxError.toExponential(3)}.`,
);

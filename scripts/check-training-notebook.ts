/** Exercise the actual notebook cells with the same Python environment used by
 * the trainer. Jupyter itself is optional. Run after building to compare assets. */
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { advance, promptFor, start } from '../src/components/studio/train-state';
import { corpora, forward, meanLoss, promptTokens } from '../src/lib/tiny-gpt';
import { pythonSnapshot } from '../src/lib/tiny-snapshot';
import { trainingNotebook } from '../src/lib/training-notebook';
const base = readFileSync('public/examples/tiny-gpt.py', 'utf8');
const compare = process.argv.includes('--dist');
const checks = [
  ...corpora,
  { train: 'same same same\nsame x x\nx y z\nsame y a\nb x', test: 'x x y\nz z' },
  { train: 'say "hi"\\ ↪\n↪\t"hi"\\\nsay say "hi"\\ ↪', test: 'say\u2028↪\n"hi"\\ "hi"\\ say' },
  { train: 'x x\nx x x', test: 'x x x x' },
];
const python = String.raw`
import contextlib, json, sys, io
cells=json.load(sys.stdin)
scope={}
with contextlib.redirect_stdout(io.StringIO()):
    for cell in cells:
        if cell['cell_type']=='code':
            exec(compile(cell['source'],cell['id'],'exec'),scope)
w=scope['trained']
batch=scope['batch']
p=scope['p_final']
print(json.dumps([batch(w,scope['examples']),batch(w,scope['checks']),*p.tolist(),
                  *(n for mat in w+scope['grads'] for n in mat.flatten().tolist())],allow_nan=False))
`;
let total = 0,
  largest = 0;
for (const [i, corpus] of checks.entries()) {
  const run = start(corpus);
  const query = i === 5 ? '' : promptFor(run.data);
  const schedule =
    i === 0 ? Array<number>(40).fill(0.03) : i === 3 ? [] : [0.03, 0.01, 0.003, 0.1, 0.003, 0.2];
  meanLoss(run.model, run.data.train, true);
  const first = Object.values(run.model.weights).flatMap((t) => Array.from(t.g));
  for (const rate of schedule) advance(run, rate);
  const expected = [
    meanLoss(run.model, run.data.train),
    meanLoss(run.model, run.data.test),
    ...forward(run.model, promptTokens(run.data, query)!).probabilities.at(-1)!,
    ...Object.values(run.model.weights).flatMap((t) => Array.from(t.x)),
    ...first,
  ];
  const program = i === 0 ? base : pythonSnapshot(base, run.data, query, schedule);
  for (const lang of ['en', 'zh'] as const) {
    const notebook = trainingNotebook(program, lang);
    if (i === 0 && compare)
      assert.deepEqual(
        JSON.parse(readFileSync(`dist/${lang}/examples/tiny-gpt.ipynb`, 'utf8')),
        notebook,
      );
    const actual = JSON.parse(
      execFileSync('python3', ['-I', '-c', python], {
        encoding: 'utf8',
        timeout: 30000,
        input: JSON.stringify(notebook.cells),
      }),
    ) as number[];
    assert.equal(actual.length, expected.length);
    actual.forEach((x, j) => {
      const d = Math.abs(x - expected[j]!);
      assert(d < 1e-7, `${lang} case ${i}, ${j}: ${x} vs ${expected[j]}`);
      largest = Math.max(largest, d);
      total++;
    });
  }
}
console.log(
  `${checks.length * 2} notebooks · ${total} values · max abs error ${largest.toExponential(3)}`,
);

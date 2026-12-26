/** Execute the shipped Python for every setting, inspect its own variables
 * and compare them with the values used in the 14 browser visualizations. */
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { demos } from '../src/data/demos';
import { demoPython } from '../src/lib/demo-python';
import * as run from '../src/lib/demo-calculations';

const base = readFileSync('public/examples/tiny-gpt.py', 'utf8');
const cats = run.catExample();
function result(id: string, i: number): [string, number[]] {
  switch (id) {
    case 'train-gpt': {
      const e = cats.epochs[i]!;
      return [
        `w = fit(initial(), rates, verbose=False)
out = [float(batch(w, sentences(train))), *run(w,encode(prompt)).tolist()]`,
        [e.train, ...e.tokens],
      ];
    }
    case 'kv-cache': {
      const h = run.sharedHeads(i);
      return ['out=[payload,*groups]', [h.bytes, ...h.map]];
    }
    case 'code-review': {
      const dot = run.dotTrial(i);
      return [
        `try:
    out=[sum(u*v for u,v in zip(a,b)),1,checked_dot(a,b)]
except ValueError:
    out=[sum(u*v for u,v in zip(a,b)),0]`,
        [dot.dot, +dot.valid, ...(dot.valid ? [dot.dot] : [])],
      ];
    }
    case 'transformer': {
      const q = run.queryTrial(i);
      return ['out=[*scores,*weights,*output]', [...q.scaled, ...q.weights, ...q.out]];
    }
    case 'backpropagation': {
      const { old, next, after } = run.weightTrial(i);
      return [
        'out=[*lines,new_w]',
        [old.h, old.out, old.loss, old.dOut, old.dW1, after.loss, next],
      ];
    }
    case 'convolution': {
      const v = run.filterTrial(i);
      return ['out=[*sum(cut,[]),value]', [...v.cut.flat(), v.out]];
    }
    case 'memory': {
      const { a, b } = run.recallTrial(i);
      return ['out=[remember(.5),remember(.9)]', [a, b]];
    }
    case 'classic': {
      const v = run.voteTrial(i);
      return [
        'out=[blue,k-blue,(near[k-1][0]**2+near[k-1][1]**2)**.5]',
        [v.blue, v.gold, v.radius],
      ];
    }
    case 'search':
      return ['out=[score]', [run.gameTrial(i).value]];
    case 'rewards':
      return ['out=[now,later]', [4, run.returnTrial(i).later]];
    case 'generate': {
      const r = run.ringTrial(i);
      return [
        'out=[strength,noise,*sum(points,[])]',
        [r.strength, r.noise, ...r.points.flatMap((p) => [p.x, p.y])],
      ];
    }
    case 'retrieval': {
      const r = run.noteTrial(i);
      return [
        'out=[*scores,best,int(best==support)]',
        [...r.rows.map((x) => x.score), r.best!.i, +r.hasEvidence],
      ];
    }
    case 'chance': {
      const r = run.filterMail(i);
      return ['out=[flagged_spam,false_alarms,after]', [r.flaggedSpam, r.falseAlarms, r.after]];
    }
    case 'optimizers': {
      const { a, b } = run.rateTrial(i);
      return ['out=[*descend(.12),*descend(1.02)]', [a.x, a.loss, b.x, b.loss]];
    }
    default:
      throw new Error(id);
  }
}
const samples = demos.flatMap((d) =>
  Array.from({ length: d.end + 1 }, (_, i) => {
    const [probe, expected] = result(d.id, i);
    return {
      name: d.id + ' ' + i,
      expected,
      source: demoPython(d.id, i, cats, base) + '\n' + probe,
    };
  }),
);
const check = `import contextlib, io, json, sys
for line in json.load(sys.stdin):
    scope = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(line, scope)
    print(json.dumps(scope["out"],allow_nan=False))
`;
const output = execFileSync('python3', ['-c', check], {
  input: JSON.stringify(samples.map((x) => x.source)),
  encoding: 'utf8',
  timeout: 90000,
  maxBuffer: 2 ** 20,
})
  .trim()
  .split('\n');
assert.equal(output.length, samples.length);
let largest = 0,
  count = 0;
samples.forEach(({ name, expected }, k) => {
  const actual = JSON.parse(output[k]!) as number[];
  assert.equal(actual.length, expected.length, name);
  expected.forEach((v, i) => {
    const gap = Math.abs(actual[i]! - v);
    count++;
    assert(gap < 1e-8, `${name} [${i}] expected ${v}, got ${actual[i]}`);
    largest = Math.max(gap, largest);
  });
});
console.log(
  `${demos.length} previews · ${samples.length} Python settings · ${count} scalars · max abs error ${largest.toExponential(3)}`,
);

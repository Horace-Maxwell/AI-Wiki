/** Runs the exact code offered next to the interactive diagrams. */
import { execFileSync } from 'node:child_process';
import assert from 'node:assert/strict';
import { miniQuestions, type ExperimentId } from '../src/data/experiments';
import { questionPython } from '../src/lib/question-python';
import { bendyFit } from '../src/lib/lesson-nets';
import * as m from '../src/lib/question-math';

type Values = (string | number)[];
function expected(id: ExperimentId, n: number): Values {
  switch (id) {
    case 'loop':
      return [[0, 2, 5, 10, 14, 20][n]!];
    case 'matrix':
      return [...m.shear(n)];
    case 'slope':
      return [2 * n];
    case 'base': {
      const { tp, fp, posterior } = m.flags(n);
      return [tp, fp, posterior];
    }
    case 'momentum': {
      const v = m.velocity(n).speeds.at(-1)!;
      return [v, -0.1 * v];
    }
    case 'boxes': {
      const r = m.suppress(n);
      return [r.intersection, r.union, r.iou, Number(r.suppressed)];
    }
    case 'smooth':
      return m.smoothed(n);
    case 'cutoff': {
      const { hits, falseAlarm, missed, precision, recall } = m.cut(n);
      return [hits, falseAlarm, missed, precision, recall];
    }
    case 'network': {
      const { p, loss, gradient } = m.smallNetwork(n);
      return [p, loss, gradient];
    }
    case 'overshoot':
      return [3, m.walkSlope(n, 3)[3]!];
    case 'fit':
      return [bendyFit(n).test];
    case 'tree':
      return [n < 20 ? 40 : 80];
    case 'memory':
      return [5, n ** 5];
    case 'retrieve': {
      const { precision, recall } = m.retrievalAt(n);
      return [precision, recall];
    }
    case 'edge':
      return [m.edgeSignal(n).response];
    case 'sample-wave':
      return [m.alias(n)];
    case 'noise':
      return [m.noisy(n)[40]!];
    case 'distance':
      return ['ABC'[m.nearestAngle(n).which]!];
    case 'route':
      return [Math.min(2 + n, 7)];
    case 'reward':
      return [4, 8 * n ** 3];
    case 'control':
      return [m.feedback(n).at(-1)!];
    case 'gene':
      return [m.child(n), m.child(n).split('1').length - 1];
    case 'tool':
      return [m.attempts(n).success, m.attempts(n).expected];
    case 'batch':
      return [4 + n, m.capacity(n).throughput];
    case 'budget':
      return [128 / n];
    case 'forecast':
      return [m.forecast(n), Math.abs(20 - m.forecast(n))];
    case 'confound':
      return [m.mixedRate(n).a, m.mixedRate(n).b];
    case 'fair':
    case 'cache':
    case 'logic':
    case 'attention':
    case 'sample':
      return m.questionValue(id, n);
  }
}
const cases = miniQuestions.flatMap((q) =>
  Array.from({ length: Math.round((q.max - q.min) / q.step) + 1 }, (_, i) => {
    const n = Number((q.min + i * q.step).toFixed(6));
    return { id: q.id, n, source: questionPython(q.id, n) };
  }),
);
const checker = `import json,sys
out=[]
for item in json.load(sys.stdin):
    lines=[]
    def record(*args):
        lines.append(args)
    exec(compile(item["source"],item["id"],"exec"),{"print":record})
    if item["id"] in ("logic","cache","fair"):
        out.append([a[-1] for a in lines])
    elif item["id"] in ("sample","attention"):
        out.append(lines[-1][0])
    else:
        out.append(lines[-1])
print(json.dumps(out))`;
const result: Values[] = JSON.parse(
  execFileSync('python3', ['-c', checker], { input: JSON.stringify(cases), encoding: 'utf8' }),
);
assert.equal(result.length, cases.length);
cases.forEach(({ id, n }, i) => {
  const want = expected(id, n),
    got = result[i]!;
  assert.equal(got.length, want.length, id);
  want.forEach((value, k) => {
    const other = got[k]!;
    if (typeof value === 'number' && typeof other === 'number')
      assert(Math.abs(value - other) < 1e-7, `${id}(${n}) expected ${value}, got ${other}`);
    else assert.equal(other, value, `${id}(${n})`);
  });
});
console.log(
  `Verified ${cases.length} slider positions in ${miniQuestions.length} Python examples against the browser calculations.`,
);

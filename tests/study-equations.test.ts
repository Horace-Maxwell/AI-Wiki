import { expect, it } from 'vitest';
import { renderToString } from 'katex';
import { miniQuestions } from '../src/data/experiments';
import { isExample } from '../src/lib/study-frames';
import { studyEquations, exampleEquation } from '../src/lib/study-equations';

it('typesets the short calculation and every step at every slider position', () => {
  let prompts = 0,
    steps = 0;
  for (const { id, min, max, step } of miniQuestions) {
    for (let k = 0; k <= Math.round((max - min) / step); k++) {
      const n = Number((min + step * k).toFixed(5)),
        trace = isExample(id) ? studyEquations(id, n) : [];
      for (const { rule, value } of [exampleEquation(id, n), ...trace]) {
        for (const tex of [rule, value]) {
          if (!tex || /NaN|Infinity|undefined|\\\\max\b|null/.test(tex))
            throw Error(`${id}/${n}: ${tex}`);
          const markup = renderToString(tex, {
            throwOnError: true,
            strict: 'error',
            trust: false,
            maxSize: 15,
            maxExpand: 300,
          });
          if (!markup.includes('application/x-tex')) throw Error(tex);
        }
      }
      prompts++;
      steps += trace.length;
    }
  }
  expect(prompts).toBe(727);
  expect(steps).toBe(1492);
});

it('matches empty slices, the ReLU convention, a tree boundary, a softmax tie and one MiB', () => {
  expect(studyEquations('loop', 0)[2].rule).toContain('\\varnothing');
  expect(studyEquations('network', -0.1)[3].rule).not.toContain('\\partial');
  expect(studyEquations('network', -0.1)[3].value).toBe('g_w=0');
  expect(studyEquations('tree', 20)[3].value).toBe('f(20)=80');
  expect(studyEquations('attention', 1)[1].value).toContain('1-1=0');
  expect(studyEquations('cache', 8)[3].value).toContain('=1\\,\\mathrm{MiB}');
  expect(exampleEquation('sample', 0.1).value).not.toBe('p_1\\approx 1');
  expect(exampleEquation('memory', 0.05).value).toContain('\\times10');
  expect(exampleEquation('overshoot', 0.5).value).toMatch(/=0$/);
});

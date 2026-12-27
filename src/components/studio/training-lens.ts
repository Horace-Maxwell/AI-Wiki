import { useState, useEffect } from 'react';
import { flushSync } from 'react-dom';
import type { Data, Parameter } from '../../lib/tiny-gpt';
import { CONTEXT, HEADS, SIZE, WIDTH, countTargets } from '../../lib/tiny-gpt';
import { integer, useBoardState } from '../lesson/useBoardState';
import type { Experiment } from './train-state';

/** Token positions refer to the word on the left of each prediction (starting at ↵).
 * A held-out position has no offset in the gradient batch. */
export function targetAt(data: Data, line: number, pos: number) {
  const held = line >= data.train.length;
  const sentence = held ? data.test[line - data.train.length] : data.train[line];
  if (
    !sentence ||
    !Number.isInteger(line) ||
    !Number.isInteger(pos) ||
    pos < 0 ||
    pos >= sentence.length - 1
  )
    throw RangeError('prediction');
  return {
    held,
    sentence,
    target: sentence[pos + 1]!,
    offset: held ? null : countTargets(data.train.slice(0, line)) + pos,
  };
}

type Point = { which: number; pos: number };
type Lens = {
  project?: import('../../lib/projection').Projection;
  projectionMath?: boolean;
  creditMath?: boolean;
  head: number;
  key: number;
  dim: number;
  mix: number;
  component: number;
  matrix?: Parameter;
  cell: number;
  ledger?: number;
  expand: boolean;
};
const initial: Lens = { head: 0, key: 1, dim: 0, mix: 0, component: 0, cell: 0, expand: false };
const first = (data: Data) => ({ which: 0, pos: data.train[0]!.length - 3 });

/** The restored corpus may arrive one render after the initial example. Keep
 * a language handoff (or a specific click) only for the matching sentences. */
export function useTrainingLens(exp: Experiment) {
  const { lines, data, model } = exp.run;
  const [selection, set] = useState<{ lines: typeof lines; point: Point; lens: Lens } | null>(null);
  const matching =
    selection && selection.lines.train === lines.train && selection.lines.test === lines.test;
  const point = matching ? selection.point : first(data);
  const lens = matching ? selection.lens : initial;
  const { which, pos } = point;
  const target = targetAt(data, which, pos);
  const matrix = lens.matrix ?? 'output';
  const cell =
    lens.matrix === undefined
      ? lens.component * model.weights.output.cols + target.target
      : lens.cell;
  const cursor = lens.ledger ?? target.offset ?? 0;

  // Only positions and optional selectors cross languages. The trainer already
  // stores the applied lines separately. Revalidate after the run is restored.
  const [pending, hold] = useState<unknown>(null);
  useBoardState('training', { point, lens }, (s) => hold(s));
  useEffect(() => {
    if (pending && typeof pending === 'object') {
      hold(null);
      const handoff = pending as { point?: Partial<Point>; lens?: Partial<Lens> };
      const p = handoff.point,
        l = handoff.lens;
      const sent =
        p && integer(p.which, data.train.length + data.test.length - 1)
          ? (data.train[p.which] ?? data.test[p.which - data.train.length])
          : undefined;
      if (
        p &&
        sent &&
        integer(p.which, data.train.length + data.test.length - 1) &&
        integer(p.pos, sent.length - 2) &&
        l &&
        integer(l.head, HEADS - 1) &&
        integer(l.key, CONTEXT - 1) &&
        integer(l.dim, SIZE - 1) &&
        integer(l.mix, 5) &&
        integer(l.component, WIDTH - 1) &&
        typeof l.expand === 'boolean' &&
        typeof l.cell === 'number' &&
        (l.ledger === undefined || integer(l.ledger, countTargets(data.train) - 1)) &&
        (l.matrix === undefined
          ? l.cell === 0
          : typeof l.matrix === 'string' &&
            Object.hasOwn(model.weights, l.matrix) &&
            integer(l.cell, model.weights[l.matrix].x.length - 1))
      ) {
        set({
          lines,
          point: { which: p.which, pos: p.pos },
          lens: {
            project: l.project === 'key' || l.project === 'value' ? l.project : 'query',
            projectionMath: l.projectionMath === true,
            creditMath: l.creditMath === true,
            head: l.head,
            key: l.key,
            dim: l.dim,
            mix: l.mix,
            component: l.component,
            expand: l.expand,
            matrix: l.matrix,
            cell: l.cell,
            ledger: l.ledger,
          },
        });
      }
    }
  }, [pending, data, lines, model]);
  const patch = (next: Partial<Lens>) => set({ lines, point, lens: { ...lens, ...next } });
  const follow = (candidate: Point) =>
    set({
      lines,
      point: candidate,
      lens: { ...lens, cell: 0, matrix: undefined, ledger: undefined, expand: false },
    });
  const setWhich = (i: number) =>
    follow({ which: i, pos: (data.train[i] ?? data.test[i - data.train.length]!).length - 3 });
  return {
    which,
    pos,
    ...target,
    lens,
    matrix,
    cell,
    cursor,
    patch,
    follow,
    setWhich,
    setPos: (p: number, key = lens.key) =>
      set({
        lines,
        point: { which, pos: p },
        lens: { ...lens, key, cell: 0, matrix: undefined, ledger: undefined, expand: false },
      }),
  };
}
export type TrainingLens = ReturnType<typeof useTrainingLens>;

/** Jump directly between the matching forward and backward calculations.
 * Mount the new section before moving focus. An in-flight page scroll can
 * otherwise send the very next tap to a different head on small screens. */
export function followAttention(go: (i: number) => void, destination: 'forward' | 'backward') {
  const back = destination === 'backward';
  flushSync(() => go(back ? 4 : 2));
  const heading = document.getElementById(back ? 'ac-title' : 'pg-title');
  heading?.focus({ preventScroll: true });
  heading?.scrollIntoView({ behavior: 'instant', block: 'start' });
}

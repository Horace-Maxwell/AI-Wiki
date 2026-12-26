import { useEffect, useRef, useState } from 'react';
import {
  promptTokens,
  forward,
  corpora,
  createModel,
  measure,
  readData,
  trainOne,
  LIMIT_STEPS,
  type Data,
  type Corpus,
  type Measurement,
  type TinyModel,
} from '../../lib/tiny-gpt';

type Run = {
  model: TinyModel;
  lines: Corpus;
  data: Data;
  history: Measurement[];
  rates: number[];
  frames: Float64Array[];
};

/** At most 401 sets of weight values (under 3.6 MiB at maximum vocabulary).
 * A view is read-only. To resume optimization, reconstruct Adam's state from
 * the learning-rate schedule rather than storing moments, tapes or activations.
 */
export function captureWeights(net: TinyModel) {
  const tables = Object.values(net.weights);
  const frame = new Float64Array(tables.reduce((n, t) => n + t.x.length, 0));
  let offset = 0;
  for (const { x } of tables) {
    frame.set(x, offset);
    offset += x.length;
  }
  return frame;
}

export function previewAt(run: Run, step: number) {
  if (!Number.isInteger(step) || step < 0 || step >= run.frames.length)
    throw new RangeError('step');
  if (step === run.model.steps) return run.model;
  const view = createModel(run.data.vocab.length);
  view.steps = step;
  let offset = 0;
  for (const param of Object.values(view.weights)) {
    param.x.set(run.frames[step]!.subarray(offset, offset + param.x.length));
    offset += param.x.length;
  }
  return view;
}

/** Which held-out target is most expensive at this exact checkpoint? */
export function hardestGuess(net: TinyModel, data: Data) {
  let best = { index: 0, pos: 0, loss: -Infinity, prob: 0, target: 0 };
  data.test.forEach((line, i) => {
    const pass = forward(net, line.slice(0, -1), line.slice(1));
    pass.losses.forEach((loss, pos) => {
      if (loss <= best.loss) return;
      const target = line[pos + 1]!;
      best = { index: i, pos, loss, prob: pass.probabilities[pos]![target]!, target };
    });
  });
  return best;
}

export function start(lines: Corpus) {
  const data = readData(lines);
  if (typeof data === 'string') throw new Error(data);
  const model = createModel(data.vocab.length);
  return {
    model,
    lines,
    data,
    history: [measure(model, data)],
    rates: [],
    frames: [captureWeights(model)],
  } as Run;
}
export function advance(run: Run, rate: number) {
  if (run.model.steps === LIMIT_STEPS) return;
  trainOne(run.model, run.data.train, rate);
  run.history.push(measure(run.model, run.data));
  run.rates.push(rate);
  run.frames.push(captureWeights(run.model));
}
export const rates = [0.003, 0.01, 0.03, 0.1, 0.2];
const sessionKey = 'ai-wiki:tiny-gpt:1';
function restore(key: string) {
  try {
    const value = sessionStorage.getItem(key);
    if (!value || value.length > 12000) return;
    const { lines, rate, schedule, query } = JSON.parse(value);
    if (
      typeof lines.train !== 'string' ||
      typeof lines.test !== 'string' ||
      !rates.includes(rate) ||
      !Array.isArray(schedule) ||
      schedule.length > LIMIT_STEPS ||
      !schedule.every((r) => rates.includes(r))
    )
      return;
    const run = start(lines);
    for (const r of schedule) advance(run, r);
    return {
      run,
      rate,
      query:
        typeof query === 'string' && query.length <= 250 && promptTokens(run.data, query)
          ? query
          : undefined,
    };
  } catch {
    /* A restrictive browser still gets the complete experiment. */
  }
}

export function lineText(data: Data, ids: number[]) {
  return ids.map((id) => data.vocab[id]!).join(' ');
}
export function promptFor(data: Data, ids = data.train[0]!) {
  return lineText(data, ids.slice(1, -2));
}
export function useRun() {
  // The model is mutable, never React state. Each tick publishes new measurements.
  const [initial] = useState(() => start(corpora[0]!));
  const ref = useRef(initial);
  const [history, setHistory] = useState(initial.history.slice());
  const [rate, setRate] = useState(0.03);
  const [query, setQuery] = useState(promptFor(initial.data));
  const [remaining, setRemaining] = useState(0);
  const ready = useRef(false);
  const storage = useRef(sessionKey);
  const [catMode, setCatMode] = useState(false);
  const [version, setVersion] = useState(0);
  function publish() {
    setHistory([...ref.current.history]);
  }
  function replace(run: Run) {
    ref.current = run;
    publish();
    setVersion((x) => x + 1);
    setRemaining(0);
    setQuery(promptFor(run.data));
  }
  useEffect(() => {
    const url = new URL(location.href);
    const cat = url.searchParams.get('example') === 'cat';
    setCatMode(cat);
    storage.current = cat ? sessionKey + ':cat' : sessionKey;
    const count = url.searchParams.get('updates');
    if (cat && count !== null && /^\d{1,2}$/.test(count) && +count <= 24) {
      // A handoff from the gallery always replays exactly its 0–24 updates.
      // Later language switches restore this sandbox, leaving the main run alone.
      const next = start(corpora[2]!);
      for (let i = 0; i < +count; i++) advance(next, 0.03);
      replace(next);
      url.searchParams.delete('updates');
      window.history.replaceState(window.history.state, '', url);
      return;
    }
    const saved = restore(storage.current);
    if (saved) {
      replace(saved.run);
      setRate(saved.rate);
      if (saved.query !== undefined) setQuery(saved.query);
    } else if (cat) replace(start(corpora[2]!));
  }, []);
  useEffect(() => {
    if (!ready.current) {
      ready.current = true;
      return;
    }
    const { lines, rates: schedule } = ref.current;
    try {
      sessionStorage.setItem(storage.current, JSON.stringify({ lines, schedule, rate, query }));
    } catch {}
  }, [history, rate, query]);
  useEffect(() => {
    if (!remaining) return;
    const id = window.setTimeout(() => {
      if (ref.current.model.steps < LIMIT_STEPS) {
        advance(ref.current, rate);
        publish();
        setRemaining((n) => Math.max(0, n - 1));
      } else setRemaining(0);
    }, 45);
    return () => window.clearTimeout(id);
  }, [remaining, rate]);
  function train(steps: number) {
    if (steps === 1) {
      advance(ref.current, rate);
      publish();
    } else setRemaining(Math.min(steps, LIMIT_STEPS - ref.current.model.steps));
  }
  function rewind(step: number) {
    const run = start(ref.current.lines);
    for (const r of ref.current.rates.slice(0, step)) advance(run, r);
    ref.current = run;
    publish();
    setRemaining(0);
  }
  return {
    run: ref.current,
    catMode,
    history,
    rate,
    setRate,
    train,
    rewind,
    query,
    setQuery,
    remaining,
    version,
    pause: () => setRemaining(0),
    reset: () => rewind(0),
    apply: (lines: Corpus) => replace(start(lines)),
  };
}
export type Experiment = ReturnType<typeof useRun>;

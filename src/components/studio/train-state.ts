import { useEffect, useRef, useState } from 'react';
import {
  promptTokens,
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

type Run = { model: TinyModel; lines: Corpus; data: Data; history: Measurement[]; rates: number[] };
export function start(lines: Corpus) {
  const data = readData(lines);
  if (typeof data === 'string') throw new Error(data);
  const model = createModel(data.vocab.length);
  return { model, lines, data, history: [measure(model, data)], rates: [] } as Run;
}
export function advance(run: Run, rate: number) {
  if (run.model.steps === LIMIT_STEPS) return;
  trainOne(run.model, run.data.train, rate);
  run.history.push(measure(run.model, run.data));
  run.rates.push(rate);
}
export const rates = [0.003, 0.01, 0.03, 0.1, 0.2];
const sessionKey = 'ai-wiki:tiny-gpt:1';
function restore() {
  try {
    const value = sessionStorage.getItem(sessionKey);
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
    const saved = restore();
    if (saved) {
      replace(saved.run);
      setRate(saved.rate);
      if (saved.query !== undefined) setQuery(saved.query);
    }
  }, []);
  useEffect(() => {
    if (!ready.current) {
      ready.current = true;
      return;
    }
    const { lines, rates: schedule } = ref.current;
    try {
      sessionStorage.setItem(sessionKey, JSON.stringify({ lines, schedule, rate, query }));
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

/** Three small trained recurrent networks, with every gate kept for inspection. */
import model from '../data/memory-nets.json';
import { sigmoid } from './lesson-nets';

export type Kind = 'rnn' | 'gru' | 'lstm';
export type Item = { value: number; mark: boolean };
export const UNITS = model.size;
export const LONGEST = model.longest;
export const misses = (kind: Kind | 'wide') => model[kind].miss;

/** Weights that turn the memory into the answer. */
export const reader = (kind: Kind) => ({ w: model[kind].out, b: model[kind].bias });

/** One weighted sum inside a cell and what it becomes after its bend. */
export type Sum = {
  /** Weights for the value and the mark. */
  x: number[];
  /** Weights for the old memory. */
  h: number[];
  b: number;
  /** Second bias; only the GRU proposal keeps it apart, inside the part its reset gate scales. */
  b2: number;
  z: number;
  out: number;
};
export type Part = 'new' | 'keep' | 'reset' | 'write' | 'show';
export type Step = {
  parts: Partial<Record<Part, Sum[]>>;
  /** Memory carried to the next step: c for the LSTM, h for the others. */
  memory: number[];
  h: number[];
  answer: number;
};
/** Row block of each part inside the PyTorch weight matrices. */
const blocks: Record<Kind, Part[]> = {
  rnn: ['new'],
  gru: ['reset', 'keep', 'new'],
  lstm: ['write', 'keep', 'new', 'show'],
};

/** Teaching intervention after the sigmoid, only at one position and unit. */
export interface GateEdit {
  step: number;
  unit: number;
  gate: Exclude<Part, 'new'>;
  value: number;
}
export function run(kind: Kind, items: readonly Item[], edit?: GateEdit): Step[] {
  const net = model[kind];
  let h = Array<number>(UNITS).fill(0);
  let memory = h;
  return items.map(({ value, mark }, step) => {
    const input = [value, mark ? 1 : 0];
    const parts: Step['parts'] = {};
    blocks[kind].forEach((part, block) => {
      parts[part] = h.map((_, j) => {
        const row = block * UNITS + j;
        const x = net.x[row]!;
        const back = net.h[row]!;
        const split = kind === 'gru' && part === 'new';
        const b = split ? net.b[row]! : net.b[row]! + net.b2[row]!;
        const b2 = split ? net.b2[row]! : 0;
        const fromMemory = back.reduce((s, w, i) => s + w * h[i]!, b2);
        const z =
          x.reduce((s, w, i) => s + w * input[i]!, b) +
          (split ? parts.reset![j]!.out : 1) * fromMemory;
        const native = part === 'new' ? Math.tanh(z) : sigmoid(z);
        const out =
          edit && edit.step === step && edit.unit === j && edit.gate === part ? edit.value : native;
        return { x, h: back, b, b2, z, out };
      });
    });
    const fresh = parts.new!.map((p) => p.out);
    if (kind === 'rnn') memory = fresh;
    else
      memory = memory.map((old, j) => {
        const keep = parts.keep![j]!.out;
        return keep * old + (kind === 'gru' ? 1 - keep : parts.write![j]!.out) * fresh[j]!;
      });
    h = kind === 'lstm' ? memory.map((c, j) => parts.show![j]!.out * Math.tanh(c)) : memory;
    return { parts, memory, h, answer: net.out.reduce((s, w, i) => s + w * h[i]!, net.bias) };
  });
}

/** The right answer after every step: the last marked number, or 0 before any mark. */
export function truth(items: readonly Item[]) {
  let held = 0;
  return items.map((i) => (held = i.mark ? i.value : held));
}
/** How much the last answer moves per unit of each number, found by nudging it both ways. */
export function listens(kind: Kind, items: readonly Item[], nudge = 1e-4) {
  const last = (t: number, by: number) =>
    run(
      kind,
      items.map((item, i) => (i === t ? { ...item, value: item.value + by } : item)),
    ).at(-1)!.answer;
  return items.map((_, t) => (last(t, nudge) - last(t, -nudge)) / (2 * nudge));
}

/** One memory number fed back n times: its value, and the slope of the end with respect to each step. */
export function chain(w: number, steps: number, bent: boolean, start = 0.5) {
  const values = [start];
  const links: number[] = [];
  for (let t = 0; t < steps; t++) {
    const z = w * values[t]!;
    values.push(bent ? Math.tanh(z) : z);
    links.push(bent ? w * (1 - Math.tanh(z) ** 2) : w);
  }
  const slopes = [1];
  for (let t = steps - 1; t >= 0; t--) slopes.unshift(slopes[0]! * links[t]!);
  return { values, links, slopes };
}

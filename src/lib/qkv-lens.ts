import { softmax } from './lesson-nets';

export const tokens = ['The', 'robot', 'moves', 'it'] as const;
export const roles = ['Q', 'K', 'V'] as const;
export type Role = (typeof roles)[number];
export type Pair = [number, number];
export type Matrix = [Pair, Pair, Pair, Pair];
export type Cell = { query: number; source: number };
export type Lens = Cell & {
  matrices: Record<Role, Matrix>;
  causal: boolean;
  role: Role;
  axis: 0 | 1;
  stage: number;
  scaled: boolean;
  detail: boolean;
  challenge: number | null;
  answer: boolean | null;
};

// Each of the four inputs is a different row of I₄. XW therefore selects
// the matching row of W. These are made-up weights, never checkpoint data.
export function initialLens(): Lens {
  return {
    query: 3,
    source: 1,
    role: 'K',
    axis: 0,
    stage: 2,
    causal: true,
    scaled: true,
    detail: false,
    challenge: null,
    answer: null,
    matrices: {
      Q: [
        [1, -1],
        [0, 1],
        [-1, 1],
        [1, 1],
      ],
      K: [
        [1, 0],
        [2, 2],
        [0, 1],
        [0, 0],
      ],
      V: [
        [2, 0],
        [0, 2],
        [1, 1],
        [0, 1],
      ],
    },
  };
}

const index = (x: unknown) => typeof x === 'number' && Number.isInteger(x) && x >= 0 && x < 4;
const coordinate = (x: unknown) =>
  typeof x === 'number' && Math.abs(x) <= 3 && Number.isInteger(x * 4);
const validMatrix = (m: unknown) =>
  Array.isArray(m) &&
  m.length === 4 &&
  m.every((v) => Array.isArray(v) && v.length === 2 && v.every(coordinate));
export function validLens(data: unknown): data is Lens {
  if (!data || typeof data !== 'object') return false;
  const v = data as Lens;
  return (
    index(v.query) &&
    index(v.source) &&
    index(v.stage) &&
    roles.includes(v.role) &&
    (v.axis === 0 || v.axis === 1) &&
    typeof v.causal === 'boolean' &&
    typeof v.scaled === 'boolean' &&
    typeof v.detail === 'boolean' &&
    (v.challenge === null || [0, 1, 2].includes(v.challenge)) &&
    (v.answer === null || typeof v.answer === 'boolean') &&
    !!v.matrices &&
    roles.every((k) => validMatrix(v.matrices[k]))
  );
}

export const editIndex = ({ role, query, source }: Lens) => (role === 'Q' ? query : source);
export const readCoordinate = (v: Lens) => v.matrices[v.role][editIndex(v)][v.axis];
export function writeCoordinate(v: Lens, n: number): Lens {
  if (!coordinate(n)) return v;
  const matrix = v.matrices[v.role].slice() as Matrix;
  const i = editIndex(v);
  matrix[i] = [...matrix[i]];
  matrix[i][v.axis] = n;
  return { ...v, matrices: { ...v.matrices, [v.role]: matrix } };
}

export function readHead({ matrices: { Q, K, V }, causal, scaled }: Lens) {
  const divisor = scaled ? Math.sqrt(2) : 1;
  return Q.map((q, i) => {
    const dots = K.map(([x, y]) => q[0] * x + q[1] * y);
    const scores = dots.map((s, j) => (causal && j > i ? -Infinity : s / divisor));
    const weights = softmax(scores);
    const terms = V.map(([x, y], j): Pair => [weights[j] * x, weights[j] * y]);
    const out = terms.reduce<Pair>((s, v) => [s[0] + v[0], s[1] + v[1]], [0, 0]);
    return { dots, scores, weights, terms, out };
  });
}

// The prediction is tested on a known input. Keep the controls live afterwards.
export function example(n: number): Lens {
  const v = initialLens();
  v.challenge = n;
  if (n === 0) return { ...v, role: 'V', stage: 3 };
  if (n === 1) return { ...v, role: 'K', query: 1, source: 3, axis: 1, stage: 1 };
  return { ...v, role: 'Q', stage: 2 };
}
export function solve(n: number): Lens {
  const v = example(n);
  if (n === 2) return writeCoordinate({ ...writeCoordinate(v, 0), axis: 1 }, 0);
  return writeCoordinate(v, 3);
}

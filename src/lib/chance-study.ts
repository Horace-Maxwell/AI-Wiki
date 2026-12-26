import { showFine } from './lesson-math';
import {
  bestStory,
  beliefs,
  follow,
  garden,
  move,
  see,
  update,
  type Item,
  type Chain,
  type Check,
  type Seen,
} from './chance-lab';
/** Keep small, nonzero results legible even after several updates. */
export function displayChance(v: number, digits: number) {
  if (v > 0 && v < 1e-5) return v.toExponential(2);
  if (v < 1 && v > 1 - 0.5 * 10 ** -digits) return '> ' + (1 - 10 ** -digits).toFixed(digits);
  return showFine(v, digits);
}
export const scenarios = ['test', 'network', 'weather'];
export function cohort(check: Check, positive: boolean) {
  const { before, hit, alarm } = check;
  const ill = Math.round(before * 1000);
  const a = Math.round(ill * hit);
  const b = Math.round((1000 - ill) * alarm);
  const groups = [a, ill - a, b, 1000 - ill - b];
  const counts = Array.from({ length: 1000 }, (_, i) =>
    i < a ? 0 : i < ill ? 1 : i < ill + b ? 2 : 3,
  );
  const live = groups.map((_, i) => (i % 2 === 0) === positive);
  const positiveIll = positive ? a : ill - a,
    positiveWell = positive ? b : 1000 - ill - b;
  const selected = positiveIll + positiveWell;
  const exact = update(check, positive);
  const expected = [1000 * exact.yes, 1000 * exact.no];
  return { groups, counts, live, positiveIll, positiveWell, selected, exact, expected };
}
export function gardenChanges(net: Item[], seen: Seen, ask: number) {
  const initial = beliefs(net, []);
  const at = beliefs(net, seen);
  const alt = seen.map((_, j) => {
    const rest = seen.map((s, i) => (i === j ? undefined : s));
    const absent = beliefs(net, rest).yes[ask];
    return {
      absent,
      delta: absent === undefined || at.yes[ask] === undefined ? undefined : at.yes[ask]! - absent,
    };
  });
  return { base: initial.yes[ask]!, now: at.yes[ask], alt };
}
export function weatherTrace(chain: Chain, days: Seen) {
  const f = follow(chain, days);
  const path = bestStory(chain, days);
  const match = days.reduce(
    (s, x, i) => s * (f.guess[i]![0] * see(chain, 0, x) + f.guess[i]![1] * see(chain, 1, x)),
    1,
  );
  const modes = f.later.map((x) => (x[1] > x[0] ? 1 : 0));
  const mass = (seq: number[]) =>
    seq.reduce(
      (p, v, i) =>
        p *
        (i ? move(chain, seq[i - 1]!, v) : v ? chain.first : 1 - chain.first) *
        see(chain, v as 0 | 1, days[i]),
      1,
    );
  return { match, path, modes, posterior: path.chance / match, local: mass(modes) / match };
}
export interface ProbabilitySession {
  part: number;
  before: number;
  hit: number;
  alarm: number;
  positive: boolean;
  tests: number;
  stage: number;
  net: Item[];
  seen: Seen;
  ask: number;
  draws: number;
  seed: number;
  chain: Chain;
  days: Seen;
  day: number;
  filter: boolean;
}
export function readSession(x: unknown): ProbabilitySession | undefined {
  const v = x as ProbabilitySession;
  const num = (n: number, low = 0, high = 1) => Number.isFinite(n) && n >= low && n <= high;
  const whole = (n: number, lo: number, hi: number) => Number.isInteger(n) && num(n, lo, hi);
  const valid = (a: Seen, n: number) =>
    Array.isArray(a) && a.length === n && a.every((i) => i == null || typeof i === 'boolean');
  const schema = garden();
  if (
    !v ||
    !whole(v.part, 0, 2) ||
    !whole(v.stage, 0, 2) ||
    !num(v.before) ||
    !num(v.hit) ||
    !num(v.alarm) ||
    typeof v.positive !== 'boolean' ||
    !whole(v.tests, 0, 1e6) ||
    typeof v.filter !== 'boolean' ||
    !whole(v.ask, 0, 3) ||
    !whole(v.day, 0, 6) ||
    !whole(v.seed, 0, 0xffffffff) ||
    ![20, 200, 2000, 20000].includes(v.draws) ||
    !valid(v.seen, 4) ||
    !valid(v.days, 7) ||
    !Array.isArray(v.net) ||
    v.net.length !== 4 ||
    !v.net.every(
      (it, i) =>
        it &&
        it.id === schema[i]!.id &&
        Array.isArray(it.table) &&
        it.table.length === schema[i]!.table.length &&
        it.table.every((n) => num(n)),
    ) ||
    !v.chain ||
    !num(v.chain.first, 0.05, 0.95) ||
    !num(v.chain.stay, 0.05, 0.95) ||
    !Array.isArray(v.chain.umbrella) ||
    v.chain.umbrella.length !== 2 ||
    !v.chain.umbrella.every((n) => num(n, 0.05, 0.95))
  )
    return;
  return {
    ...v,
    net: schema.map((item, i) => ({ ...item, table: v.net[i]!.table })),
    seen: v.seen.map((i) => i ?? undefined),
    days: v.days.map((i) => i ?? undefined),
  };
}

import { pair, aligned as rows, number as n, probability as p } from './worked';
import {
  total,
  type ProjectData,
  type spam,
  type forecast,
  type recommend,
  type classify,
  type generateNames,
  type retrieve,
  type trainRobot,
  type fruit,
  type school,
  type faces,
  type matchStats,
  type service,
} from './project-lab';

const t = String.raw;
type Step = ReturnType<typeof pair>;
const box = (rule: Step, extra?: Step) => ({ rule, extra });
export type Calculation = ReturnType<typeof box>;

/** User-supplied tokens, letters and film titles stay outside the TeX source. */
export function wordMath(result: ReturnType<typeof spam>, i: number) {
  const row = result.rows[i];
  if (!row) return box(pair(t`P_0=\prod_{j\in\emptyset}r_j`, 'P_0=1'));
  const before = result.rows[i - 1]?.product ?? 1;
  return box(
    pair(
      rows(t`r_i&=\frac{J_i+1}{N_i+1}`, t`P_i&=P_{i-1}\,r_i`),
      rows(
        t`r_i&=\frac{${row.junk}+1}{${row.normal}+1}`,
        t`&\approx ${n(row.ratio)}`,
        t`P_{i-1}&\approx ${n(before)}`,
        t`P_i&\approx ${n(row.product)}`,
      ),
    ),
    pair(
      t`P_m=\prod_{j=1}^m r_j`,
      rows(t`m&=${result.rows.length}`, t`P_m&\approx ${n(result.product)}`),
    ),
  );
}

export function weekMath(
  result: ReturnType<typeof forecast>,
  sales: readonly number[],
  a: number,
  i: number,
) {
  const day = result.week[i]!,
    base = a === 0 ? 27 : 21 + i,
    offset = day.day + 1;
  const predicted = a === 0 ? 'y_{28}' : a === 1 ? 'y_{t-7}' : t`\mathrm{round}_1(y_{t-7}+d)`;
  return box(
    pair(
      rows(t`\hat y_t&=${predicted}`, t`e_t&=|\hat y_t-y_t|`),
      rows(
        t`t&=${offset}`,
        t`y_{${base + 1}}&=${sales[base]}`,
        ...(a === 2 ? [t`d&\approx ${n(result.rise)}`] : []),
        t`\hat y_t&=${day.predicted}`,
        t`e_t&=|${day.predicted}-${day.actual}|`,
        t`&\approx ${n(day.miss)}`,
      ),
    ),
    pair(
      rows(
        ...(a === 2 ? [t`d&=\frac1{21}\sum_{j=8}^{28}\delta_j`, t`\delta_j&=y_j-y_{j-7}`] : []),
        t`\mathrm{MAE}&=\frac17\sum_{j=29}^{35}e_j`,
      ),
      rows(
        t`\sum e_j&\approx ${n(total(result.week.map((d) => d.miss)))}`,
        t`\mathrm{MAE}&\approx ${n(result.future)}`,
      ),
    ),
  );
}

export function filmMath(f: ReturnType<typeof recommend>) {
  const a = f.rows[0]!,
    b = f.rows[1]!;
  if (f.estimate === null) return box(pair(t`C_i=R_0\cap R_i`, t`|C_i|=0`));
  return box(
    pair(
      rows(t`d_i&=\frac1{|C_i|}\sum_{j\in C_i}e_{ij}`, t`e_{ij}&=|r_{0j}-r_{ij}|`),
      rows(
        t`d_1&=\frac{${total(a.diffs)}}{${a.diffs.length}}\approx ${n(a.gap!)}`,
        t`d_2&=\frac{${total(b.diffs)}}{${b.diffs.length}}\approx ${n(b.gap!)}`,
      ),
    ),
    pair(t`\hat r=\frac{r_1+r_2}2`, t`\hat r=\frac{${a.stars}+${b.stars}}{2}=${f.estimate}`),
  );
}

export function digitMath(v: ReturnType<typeof classify>) {
  const k = v.best,
    ties = v.distance.filter((d) => d === v.distance[k]).length;
  const byRow = Array.from(
    { length: 7 },
    (_, j) => v.pixels.slice(5 * j, 5 * j + 5).filter((x, c) => x !== v.winner[5 * j + c]).length,
  );
  return box(
    pair(
      rows(t`d_k&=\sum_{i=1}^{35}[x_i\ne t_{ki}]`, t`k^*&=\min\arg\min_k d_k`),
      rows(
        t`k^*&=${k}`,
        t`d_{${k}}&=${byRow.slice(0, 4).join('+')}`,
        t`&\quad+${byRow.slice(4).join('+')}`,
        t`&=${v.distance[k]}`,
      ),
    ),
    pair(
      t`T=\{k:d_k=d_{k^*}\}`,
      rows(t`|T|&=${ties}`, t`\frac{d_{k^*}}{35}&\approx ${p(v.distance[k]! / 35)}`),
    ),
  );
}

export function characterMath(row: ReturnType<typeof generateNames>[number]['trace'][number]) {
  const earlier = row.options.slice(
    0,
    row.options.findIndex(([c]) => c === row.pick),
  );
  const start = total(earlier.map(([_, v]) => v)),
    end = start + row.count;
  return box(
    pair(
      t`P(c\mid h)=\frac{n(h,c)}{\sum_j n(h,j)}`,
      rows(t`P(c\mid h)&=\frac{${row.count}}{${row.sum}}`, t`&\approx ${p(row.count / row.sum)}`),
    ),
    pair(
      rows(t`L&=\sum_{j<c}n(h,j)`, t`U&=L+n(h,c)`, t`L&\le uN<U`),
      rows(
        t`u&\approx ${p(row.u, 6)}`,
        t`N&=${row.sum}`,
        t`uN&\approx ${n(row.u * row.sum, 6)}`,
        t`{}[L,U)&=[${start},${end})`,
      ),
    ),
  );
}

export function noteMath(
  v: ReturnType<typeof retrieve>,
  i: number,
  weighted: boolean,
  cut: number,
) {
  const selected = v.rows[i]!,
    first = selected.hits[0];
  const w = weighted ? t`\ln\frac N{f_j}` : '1';
  return box(
    pair(
      rows(t`w_j&=${w}`, t`s_i&=\sum_{j\in H_i}w_j`),
      rows(
        t`N&=${v.rows.length}`,
        ...(first ? [t`f_1&=${first.docs}`, t`w_1&\approx ${n(first.value)}`] : []),
        t`|H_i|&=${selected.hits.length}`,
        t`s_i&\approx ${n(selected.score)}`,
      ),
    ),
    pair(
      t`s_*=\max_i s_i`,
      rows(t`s_*&\approx ${n(v.first.score)}`, t`s_*&${v.accepted ? t`\ge` : '<'}${n(cut)}`),
    ),
  );
}

export function robotMath(v: ReturnType<typeof trainRobot>, pos: number) {
  const d = v.policy[pos]!,
    entry = v.last[pos]![d],
    exit = v.board[pos] === 'E',
    chosen = v.table[pos]![d]!;
  const live = exit
    ? pair(t`V(s_{\rm exit})=0`, t`s_{\rm exit}=${pos}`)
    : pair(
        rows(t`V(s)&=\max_a Q(s,a)`, t`a^*&=\min\arg\max_a Q(s,a)`),
        rows(t`s&=${pos}`, t`a^*&=${d}`, t`V(s)&\approx ${n(chosen)}`),
      );
  if (!entry || exit) return box(live);
  const y = entry.reward + 0.9 * entry.future;
  return box(
    live,
    pair(
      rows(
        t`y&=r+0.9 V_{\rm old}(s')`,
        t`\delta&=y-Q_{\rm old}`,
        t`Q_{\rm new}&=Q_{\rm old}+0.2\delta`,
      ),
      rows(
        t`r&=${entry.reward}`,
        t`V_{\rm old}(s')&\approx ${n(entry.future)}`,
        t`y&\approx ${n(y)}`,
        t`Q_{\rm old}&\approx ${n(entry.old)}`,
        t`\delta&\approx ${n(y - entry.old)}`,
        t`Q_{\rm new}&\approx ${n(entry.value)}`,
      ),
    ),
  );
}

export function mangoMath(f: ReturnType<typeof fruit>, x: number, y: number) {
  const z = f.w * x + f.v * y + f.b,
    last = f.last;
  return box(
    pair(
      rows(t`z&=w x+v y+b`, t`p&=\frac1{1+e^{-z}}`),
      rows(
        t`wx&\approx ${n(f.w, 4)}\cdot ${x}`,
        t`vy&\approx ${n(f.v, 4)}\cdot ${y}`,
        t`b&\approx ${n(f.b)}`,
        t`z&\approx ${n(z)}`,
        t`p&\approx ${p(f.chance(x, y))}`,
      ),
    ),
    last
      ? pair(
          rows(t`e&=y_{\rm true}-p_{\rm old}`, t`w'&=w+0.02ex`),
          rows(
            t`x&=${last.x}`,
            t`y_{\rm true}&=${last.target}`,
            t`p_{\rm old}&\approx ${p(last.p)}`,
            t`w&\approx ${n(last.before)}`,
            t`w'&\approx ${n(f.w)}`,
          ),
        )
      : undefined,
  );
}

export function schoolMath(row: ReturnType<typeof school>[number], effect: number) {
  const a = row.a,
    b = row.b;
  return box(
    pair(
      rows(t`\bar t_g&=\frac1{n_g}\sum_{i\in g}t_i`, t`G&=\bar t_0-\bar t_1`),
      rows(
        t`n_0&=${a.n}`,
        t`n_1&=${b.n}`,
        t`G&\approx ${n(a.avg!, 4)}-${n(b.avg!, 4)}`,
        t`&\approx ${n(row.gap!)}`,
      ),
    ),
    pair(t`E=G-\tau`, rows(t`\tau&=${n(effect)}`, t`E&\approx ${n(row.gap! - effect)}`)),
  );
}

export function faceMath(
  ds: ProjectData<'generative'>,
  r: ReturnType<typeof faces>,
  seed: number,
  i: number,
  col: number,
) {
  const k = r.freqs[i]![col]!,
    u = ds.cellTape[seed]![7 * i + col]!;
  const ids = r.eligible[i]!,
    chosen = ids[ds.rowTape[seed]![i]!]!;
  const matches = ids.filter((j) => ds.faces[j]![i]![col] === '#').length;
  return box(
    pair(
      rows(t`p&=\frac k8`, t`X&=[u<p]`),
      rows(t`k&=${k}`, t`p&=${p(k / 8)}`, t`u&\approx ${p(u, 6)}`, t`X&=${Number(u < k / 8)}`),
    ),
    pair(
      rows(t`p_C&=\frac{m}{|C|}`, t`Y&=x_{j}`),
      rows(
        t`p_C&=\frac{${matches}}{${ids.length}}`,
        t`&\approx ${p(matches / ids.length)}`,
        t`j&=${chosen + 1}`,
        t`Y&=${Number(r.conditional[i]![col] === '#')}`,
      ),
    ),
  );
}

export function matchMath(v: ReturnType<typeof matchStats>, i: number) {
  const m = v.a + v.b,
    gap = Math.abs(v.a - v.b),
    bar = v.distribution[i]!,
    s = 2 * i - m;
  return box(
    pair(
      rows(t`B_k&=\binom Hk\binom{40-H}{20-k}`, t`P(X=k)&=\frac{B_k}{\binom{40}{20}}`),
      rows(t`H&=${m}`, t`k&=${i}`, t`P(X=k)&\approx ${p(bar.p, 6)}`),
    ),
    pair(
      rows(t`D&=|A-B|`, t`T&=\{k:|2k-H|\ge D\}`, t`p&=\sum_{k\in T}P(X=k)`),
      rows(t`D&=${gap}`, t`|2k-H|&=${Math.abs(s)}`, t`p&\approx ${p(Math.min(v.tail, 1), 6)}`),
    ),
  );
}

export function serviceMath(result: ReturnType<typeof service>) {
  if (!result.ok) return;
  return box(
    pair(
      rows(t`z&=0.6x+0.8y-7`, t`p&=\frac1{1+e^{-z}}`),
      rows(
        t`x&\approx ${n(result.soft)}`,
        t`y&\approx ${n(result.smell)}`,
        t`z&\approx ${n(result.score)}`,
        t`p&\approx ${p(result.rawP, 8)}`,
      ),
    ),
    pair(
      rows(t`q&=\mathrm{round}_2(p)`, t`\hat y&=[q\ge0.5]`),
      rows(t`q&=${result.p.toFixed(2)}`, t`\hat y&=${Number(result.p >= 0.5)}`),
    ),
  );
}

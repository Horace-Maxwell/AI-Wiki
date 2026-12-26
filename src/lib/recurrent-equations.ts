import type { Kind, Step, Part, Item } from './memory-nets';
import { reader } from './memory-nets';
import { splitCell } from './memory-trace';
import { texRounded as v, texProbability as prob } from './tex-number';

const par = (n: number) => v(n, 4, true);
const signed = (n: number) => (n < 0 ? '-' : '+') + v(Math.abs(n), 4);
const gateValue = (n: number) => {
  const a = prob(n, 4);
  return a.startsWith('1-') ? '(' + a + ')' : a;
};
const eq = (rule: string, value: string) => ({ rule, value });
const stack = (...rows: string[]) => String.raw`\begin{aligned}${rows.join('\\\\')}\end{aligned}`;
const times = (a: number, b: number) => String.raw`${v(a, 4)}\cdot ${par(b)}`;
export function memorySymbol(kind: Kind, part: Part) {
  if (part === 'new') return kind === 'gru' ? 'n' : kind === 'lstm' ? String.raw`\tilde c` : 'h';
  if (part === 'keep') return kind === 'gru' ? 'z' : 'f';
  return { reset: 'r', write: 'i', show: 'o' }[part];
}
/** One scalar row of a selected cell. The GRU candidate gates the hidden
 * affine term *after* the hidden bias. Other rows store the combined bias. */
export function gateMath(
  kind: Kind,
  now: Step,
  old: Step | undefined,
  item: Item,
  unit: number,
  part: Part,
) {
  const g = now.parts[part]![unit]!;
  const split = kind === 'gru' && part === 'new';
  const previous = old?.h ?? [0, 0];
  const mark = Number(item.mark);
  const x = g.x[0]! * item.value + g.x[1]! * mark + g.b;
  const h = g.h.reduce((a, w, j) => a + w * previous[j]!, g.b2);
  const r = split ? now.parts.reset![unit]!.out : 1;
  const out = memorySymbol(kind, part) + '_t';
  const activation = part === 'new' ? String.raw`\tanh` : String.raw`\sigma`;
  return {
    x,
    h,
    r,
    input: eq(
      String.raw`A=w_x x_t+w_m m_t+${split ? 'b_x' : 'b'}`,
      stack(
        String.raw`A&\approx${times(g.x[0]!, item.value)}`,
        String.raw`&\quad${signed(g.x[1]!)}\cdot${mark}${signed(g.b)}`,
        String.raw`&\approx${v(x, 5)}`,
      ),
    ),
    history: eq(
      String.raw`B=\sum_{j=1}^2 u_j h_{t-1,j}${split ? '+b_h' : ''}`,
      stack(
        String.raw`B&\approx${times(g.h[0]!, previous[0]!)}`,
        String.raw`&\quad${signed(g.h[1]!)}\cdot${par(previous[1]!)}`,
        ...(split ? [String.raw`&\quad${signed(g.b2)}`] : []),
        String.raw`&\approx${v(h, 5)}`,
      ),
    ),
    combine: eq(
      split ? String.raw`a=A+r_t[B]` : 'a=A+B',
      split
        ? stack(
            String.raw`a&\approx${v(x, 5)}`,
            String.raw`&\quad+${gateValue(r)}\cdot ${par(h)}`,
            String.raw`&\approx ${v(g.z, 5)}`,
          )
        : stack(String.raw`a&\approx${v(x, 4)}${signed(h)}`, String.raw`&\approx${v(g.z, 5)}`),
    ),
    activate: eq(
      String.raw`${out}=${activation}(a)`,
      stack(
        String.raw`${out}&\approx${activation}(${v(g.z, 5)})`,
        String.raw`&\approx ${part === 'new' ? v(g.out, 6) : prob(g.out, 6)}`,
      ),
    ),
  };
}

export function recurrentMath(kind: Kind, now: Step, old: Step | undefined, unit: number) {
  const { keep, write, prior, fresh, retained, proposal, memory, show, h } = splitCell(
    now,
    old,
    unit,
    kind,
  );
  const state = kind === 'lstm' ? 'c_t' : 'h_t';
  const update =
    kind === 'rnn'
      ? eq(
          String.raw`h_t=\tanh(a)`,
          String.raw`\tanh(${v(now.parts.new![unit]!.z, 4)})\approx ${v(h, 5)}`,
        )
      : eq(
          kind === 'lstm'
            ? String.raw`c_t=f_tc_{t-1}+i_t\tilde c_t`
            : String.raw`h_t=z_th_{t-1}+(1-z_t)n_t`,
          stack(
            String.raw`${state}&\approx ${gateValue(keep)}\cdot${par(prior)}`,
            String.raw`&\quad+${gateValue(write)}\cdot${par(fresh)}`,
            String.raw`&\approx${v(retained, 4)}${signed(proposal)}`,
            String.raw`&\approx${v(memory, 6)}`,
          ),
        );
  const output =
    kind === 'lstm'
      ? eq(
          String.raw`h_t=o_t\tanh(c_t)`,
          stack(
            String.raw`h_t&\approx ${gateValue(show!)}\tanh(${v(memory, 5)})`,
            String.raw`&\approx${v(h, 6)}`,
          ),
        )
      : undefined;
  const { w, b } = reader(kind);
  const answer = eq(
    String.raw`\hat y_t=b_y+\sum_{j=1}^2 v_jh_{t,j}`,
    stack(
      String.raw`\hat y_t&\approx${times(w[0]!, now.h[0]!)}`,
      String.raw`&\quad${signed(w[1]!)}\cdot ${par(now.h[1]!)}`,
      String.raw`&\quad${signed(b)}\approx${v(now.answer, 6)}`,
    ),
  );
  return { update, output, answer };
}

export function feedbackSlope(w: number, t: number, bent: boolean, reached: number) {
  return eq(
    bent
      ? stack(
          String.raw`h_j&=\tanh(w h_{j-1})`,
          String.raw`\frac{\partial h_T}{\partial h_0}&=\prod_{j=1}^{T} w(1-h_j^2)`,
        )
      : stack(String.raw`h_j&=w h_{j-1}`, String.raw`\frac{\partial h_T}{\partial h_0}&=w^T`),
    stack(
      'w&=' + v(w) + ',\\ T=' + t,
      String.raw`\dfrac{\partial h_{${t}}}{\partial h_0}&\approx${v(reached, 6)}`,
    ),
  );
}

import { useState } from 'react';
import type { Locale } from '../../lib/types';
import { traceValue } from '../../lib/paper-trace';
import { Picture } from './PaperVisual';
import type { Lens } from '../../lib/paper-picture';
import { ArrowRight, Minus, Plus } from 'lucide-react';
import { withReadyControls } from '../withReadyControls';
import '../../styles/paper-trace.css';

type Preview = {
  id: string;
  short: string;
  year: number;
  lens: Lens;
  title: string;
  rows: number[][];
  start: number;
  output: string;
  input: string;
};
function Spotlight({ items, locale }: { items: Preview[]; locale: Locale }) {
  const zh = locale === 'zh';
  const [active, setActive] = useState(0);
  const [choices, choose] = useState(() => items.map((item) => item.start));
  const sample = items[active]!;
  const { id, short, title, year, input, lens, rows } = sample;
  const index = choices[active]!;
  function move(to: number) {
    choose((c) => c.map((n, i) => (i === active ? Math.min(rows.length - 1, Math.max(0, to)) : n)));
  }
  const x = traceValue(rows[index]![0]!);
  // Every preview is self-contained. The full walkthrough adds the other terms.
  const tip =
    short === 'Switch'
      ? zh
        ? '16 个词元分给 A 和 B，各有 8 个位置。@c 个词元没排上，仍可沿残差路径继续。'
        : 'Split 16 tokens between two experts with 8 slots each. @c skip the expert computation and continue along the residual path.'
      : short === 'LSTM'
        ? zh
          ? '从 1 出发，每步乘 @x，连乘 100 步得到 @c。试试把乘数调到 1。'
          : 'Start at 1 and multiply by @x at each step. After 100 steps the gradient on this path is @c. Try a multiplier of 1.'
        : zh
          ? '经 A 的最短路只花 7。若估计从 A 出发还要花 @x，总估价就是 @a。平局先取终点，实际返回代价 @c。'
          : 'The route via A costs 7. Estimating @x more at A puts its priority at @a. Ties favor the direct route. Search returns cost @c.';
  const intro: Lens = { kind: lens.kind, notes: [lens.notes[0], lens.notes[1], tip] };
  return (
    <div className="paper-spot">
      <div className="spot-picker" role="group" aria-label={zh ? '选择示例' : 'Choose an example'}>
        {items.map((item, i) => (
          <button
            type="button"
            aria-pressed={i === active}
            key={item.id}
            onClick={() => setActive(i)}
          >
            {item.short}
          </button>
        ))}
      </div>
      <strong className="spot-title">{title}</strong>
      <Picture lens={intro} locale={locale} step={2} row={rows[index]!} />
      <span className="sr-only" role="status">
        {sample.output} {traceValue(rows[index]![3]!)}
      </span>
      <div className="spot-control">
        <label htmlFor="spot-value">{input}</label>
        <strong>{x}</strong>
        <button
          type="button"
          aria-label={zh ? '上个输入' : 'Previous input'}
          disabled={!index}
          onClick={() => move(index - 1)}
        >
          <Minus size={16} aria-hidden />
        </button>
        <input
          type="range"
          id="spot-value"
          min={0}
          max={rows.length - 1}
          step={1}
          value={index}
          aria-valuetext={x}
          onChange={(e) => move(Number(e.target.value))}
        />
        <button
          type="button"
          aria-label={zh ? '下个输入' : 'Next input'}
          disabled={index === rows.length - 1}
          onClick={() => move(index + 1)}
        >
          <Plus size={16} aria-hidden />
        </button>
      </div>
      <a className="spot-open" href={`/${locale}/papers/${id}/?case=${index + 1}&part=3#model`}>
        {zh ? '打开完整算例' : 'See the three steps'} · {short} ({year}){' '}
        <ArrowRight size={16} aria-hidden />
      </a>
    </div>
  );
}
export default withReadyControls(Spotlight);

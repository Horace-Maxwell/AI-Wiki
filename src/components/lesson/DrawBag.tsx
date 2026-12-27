import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula from './Formula';
import { Play, ChevronsRight, RotateCcw } from 'lucide-react';
import { drawMarbles, bag, type Draw, probabilityLabel } from '../../lib/sampling-strip';
import type { Locale } from '../../lib/types';
import { percent } from './kit';
import ChanceStrip from './ChanceStrip';

const chances = bag.map((n) => n / 10);
const color = (slot: number) => (slot < 5 ? 0 : slot < 8 ? 1 : 2);
// Four staggered shelves. Each physical slot is presented exactly once,
// irrespective of order, so a draw can highlight its actual ball.
const rows = [
  [0, 5],
  [6, 1, 8],
  [2, 9, 3],
  [7, 4],
];
function Marbles({ item, total, zh }: { item: Draw | undefined; total: number; zh: boolean }) {
  return (
    <div
      className="lottery"
      role="img"
      aria-label={
        zh
          ? '袋中有十个球，1 到 5 号红色，6 到 8 号蓝色，9 和 10 号绿色。'
          : 'Ten balls. Numbers 1–5 are red, 6–8 blue, and 9–10 green.'
      }
    >
      <div className="glass-orb">
        <div className="globe-neck" />
        <div className="globe-balls">
          {rows.map((row, i) => (
            <div key={i}>
              {row.map((n) => (
                <span
                  key={n}
                  data-swatch={color(n)}
                  className="lotto-ball"
                  data-drawn={item?.slot === n}
                >
                  <i key={total}>{n + 1}</i>
                </span>
              ))}
            </div>
          ))}
        </div>
      </div>
      <div className="globe-base" />
    </div>
  );
}
function DrawBag({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [counts, setCounts] = useState([0, 0, 0]);
  const [history, setHistory] = useState<Draw[]>([]);
  const [condition, only] = useState(false);
  const total = counts.reduce((a, b) => a + b, 0);
  const names = zh ? ['红', '蓝', '绿'] : ['Red', 'Blue', 'Green'];
  const recent = history.at(-1);
  function draw(n: number) {
    const next = drawMarbles(n);
    setCounts((values) => values.map((v, i) => v + next.counts[i]!));
    setHistory((h) => [...h, ...next.recent].slice(-10));
  }
  const clear = () => {
    setCounts([0, 0, 0]);
    setHistory([]);
    only(false);
  };
  const record = recent
    ? zh
      ? `第 ${total} 次摸到 ${recent.slot + 1} 号${names[recent.color]}球，已放回。`
      : `Draw ${total} picked ball ${recent.slot + 1}, ${names[recent.color]!.toLowerCase()}. It went back in.`
    : zh
      ? '每次记录颜色，再把球放回。'
      : 'Record the colour, then put the ball back.';
  return (
    <div className="knob draws-view">
      <div className="draw-lab">
        <Marbles item={recent} total={total} zh={zh} />
        <div className="draw-info">
          <div className="draw-status" aria-live="polite">
            <span>{record}</span>
            {recent && (
              <span className="lotto-ball" key={total} data-swatch={recent.color} aria-hidden>
                <i>{recent.slot + 1}</i>
              </span>
            )}
          </div>
          <ChanceStrip
            locale={locale}
            caption={zh ? '下一次的概率' : 'Chance on the next draw'}
            weights={bag}
            names={names}
            draw={recent?.u ?? 0}
            hidden={!recent}
          />
          <div className="mark-help">
            {zh
              ? '指针记录最近一次抽到的随机数。小于 0.5 是红球，达到 0.8 是绿球，中间一段是蓝球。'
              : 'The pointer records the last random number. Below 0.5 gives red. From 0.5 up to 0.8 gives blue. At 0.8 or above you get green.'}
          </div>
          <div className="recent-title">{zh ? '最近十次' : 'Last ten draws'}</div>
          <div className="recent-marbles">
            {Array.from({ length: 10 }, (_, i) => {
              const current = history[i];
              return current ? (
                <span
                  key={i + total - history.length}
                  className="lotto-ball"
                  data-swatch={current.color}
                  title={names[current.color]}
                >
                  <i aria-hidden>{current.slot + 1}</i>
                  <small className="sr-only">
                    {names[current.color]} {current.slot + 1}
                  </small>
                </span>
              ) : (
                <span className="empty-marble" key={'empty' + i} />
              );
            })}
          </div>
        </div>
      </div>
      <div className="draw-actions">
        <span>
          {zh ? '总次数' : 'Total draws'} <b>{total}</b>
        </span>
        {[1, 10, 1000].map((n) => (
          <button
            key={n}
            type="button"
            className={n === 1 ? 'is-main' : ''}
            onClick={() => draw(n)}
          >
            {n === 1 ? <Play size={17} fill="currentColor" /> : <ChevronsRight size={19} />}
            {zh ? `摸 ${n} 次` : n === 1 ? 'Draw once' : `Draw ${n} times`}
          </button>
        ))}
        <button type="button" onClick={clear}>
          <RotateCcw size={18} />
          {zh ? '清空' : 'Clear'}
        </button>
      </div>
      <table className="draw-table">
        <thead>
          <tr>
            <th>{zh ? '颜色' : 'Colour'}</th>
            <th>{zh ? '理论概率' : 'Expected'}</th>
            <th>{zh ? '次数' : 'Drawn'}</th>
            <th>{zh ? '实际占比' : 'Actual share'}</th>
          </tr>
        </thead>
        <tbody>
          {names.map((name, i) => {
            const share = total ? counts[i]! / total : 0;
            return (
              <tr key={i} data-swatch={i}>
                <td>
                  <span className="draw-key" /> {name}
                </td>
                <td>{chances[i]}</td>
                <td>{counts[i]}</td>
                <td>
                  <div className="draw-observed">
                    <b>{total ? probabilityLabel(share) : '—'}</b>
                    <span className="knob-share">
                      <i style={{ width: percent(share) }} />
                      <i style={{ left: percent(chances[i]!) }} />
                    </span>
                  </div>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <div className="condition-draw">
        <button type="button" aria-pressed={condition} onClick={() => only(!condition)}>
          {zh ? '如果不是红球呢？' : 'What if we rule out red?'}
        </button>
        <span>
          {condition
            ? zh
              ? '剩下 3 个蓝球和 2 个绿球。蓝球的条件概率 = 3 ÷ 5 = 0.6。上面的摸球记录保持原样。'
              : 'That leaves three blue and two green. The conditional chance of blue is 3 ÷ 5 = 0.6. The draws above still use all ten balls.'
            : zh
              ? '白刻线是理论概率。看一看实际占比会不会暂时离它更远。'
              : 'The white ticks mark expected shares. Watch for draws that move a bar farther from its tick.'}
        </span>
      </div>
      <div className="lesson-math-read">
        <Formula
          tex={
            condition ? String.raw`P(B\mid R^c)=\frac{3}{5}=0.6` : String.raw`P(B)=\frac{3}{10}=0.3`
          }
        />
      </div>
      {condition && (
        <div className="condition-balls" aria-hidden>
          {[5, 6, 7, 8, 9].map((slot) => (
            <span key={slot} className="lotto-ball" data-swatch={color(slot)}>
              <i>{slot + 1}</i>
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

export default withReadyControls(DrawBag);

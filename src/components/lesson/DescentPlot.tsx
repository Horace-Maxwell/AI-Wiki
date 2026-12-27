import { withReadyControls } from '../withReadyControls';
import Formula, { texNumber as num } from './Formula';
import { useEffect, useState } from 'react';
import { Play, Pause, Undo2, RotateCcw, StepForward } from 'lucide-react';
import { oneWeight } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import { sales } from '../../lib/drink-fit';
import type { Locale } from '../../lib/types';
import { Choice } from './kit';
import { GraphPaper } from './GraphPaper';
import { useMotionValue } from './useMotionValue';
import './curve-fit.css';

const wide = {
  x: [-2, 8],
  y: [0, 12000],
  ticks: [
    [-2, 0, 2, 4, 6, 8],
    [0, 4000, 8000, 12000],
  ],
} as const;
const full = {
  x: [-3, 9],
  y: [0, 17000],
  ticks: [
    [-3, -1, 1, 3, 5, 7, 9],
    [0, 4000, 8000, 12000, 16000],
  ],
} as const;
const detail = {
  x: [2.7, 3.3],
  y: [0, 50],
  ticks: [
    [2.7, 2.8, 2.9, 3, 3.1, 3.2, 3.3],
    [0, 10, 20, 30, 40, 50],
  ],
} as const;
const inside = (v: number, x: readonly [number, number]) => v >= x[0] && v <= x[1];

function DescentPlot({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [playing, play] = useState(false);
  const [path, setPath] = useState([0]);
  const [rate, setRate] = useState(0.001);
  const [zoom, focus] = useState(false);
  const w = path.at(-1)!;
  const slope = oneWeight.slope(w);
  const loss = oneWeight.loss(w);
  const next = w - rate * slope;
  const out = !inside(w, wide.x);
  const there = Math.abs(slope) < 0.5;
  const showFull = out || !inside(next, wide.x);
  const inset = !showFull && inside(w, detail.x);
  const chart = zoom ? (showFull ? full : inset ? detail : wide) : wide;
  const [lo, hi] = chart.x;
  const u = useMotionValue(w, 550);
  const running = Math.abs(u - w) > 1e-6;
  const steps = path.length - 1;
  const canMove = !there && !out;
  const step = () => {
    if (canMove) setPath([...path, next]);
  };
  useEffect(() => {
    if (!playing) return;
    if (!canMove) {
      play(false);
      return;
    }
    const id = setTimeout(() => (document.hidden ? play(false) : step()), 1150);
    return () => clearTimeout(id);
  }, [playing, w, rate, canMove]);
  const reset = (newRate: number) => {
    play(false);
    setRate(newRate);
    setPath([0]);
    focus(false);
  };
  const base = zh
    ? `第 ${steps} 步，w = ${show(w, 5)}，损失 ${show(loss, 4)}，斜率 ${show(slope, 3)}。`
    : `Step ${steps}. w = ${show(w, 5)}, loss ${show(loss, 4)}, slope ${show(slope, 3)}.`;
  const info = out
    ? zh
      ? '步子太大，从谷底上方跳了过去，损失反而变大了。'
      : 'The step overshot the bottom and left us with a larger loss.'
    : there
      ? zh
        ? `走了 ${steps} 步，斜率的绝对值小于 0.5。按这个停止条件，离谷底已足够近。`
        : `After ${steps} steps the absolute slope is below 0.5. That’s our rule for stopping near the bottom.`
      : showFull
        ? zh
          ? '下一步会跳出原图。试着把图缩小，比较新旧两处的高度。'
          : 'The next jump leaves the original chart. Zoom out to compare the two heights.'
        : zh
          ? '蓝点是当前位置，金圈是下一步。每个 1k 代表 1,000。'
          : 'Blue marks the current weight. The gold ring shows the next one. Each 1k on the scale means 1,000.';
  return (
    <div className="knob math-view descent-demo">
      <div className="math-split">
        <div className="math-plane">
          <GraphPaper
            {...chart}
            label={base}
            yTick={(v) => (v >= 1000 ? v / 1000 + 'k' : show(v))}
            horizontal={zh ? '旋钮 w' : 'Weight w'}
            vertical={zh ? '损失（越低越好）' : 'Loss (lower is better)'}
            f={oneWeight.loss}
          >
            {({ X, Y }) => {
              const point = (v: number) => `${X(v)} ${Y(oneWeight.loss(v))}`;
              const visible = path.slice(0, -1).filter((v) => inside(v, chart.x));
              return (
                <>
                  {visible.length > 1 && (
                    <path d={'M' + visible.map(point).join('L')} className="fit-trace" />
                  )}
                  {visible.map((v, i) => (
                    <circle
                      key={i}
                      className="descent-past"
                      cx={X(v)}
                      cy={Y(oneWeight.loss(v))}
                      r={4}
                    />
                  ))}
                  {inside(u, chart.x) && (
                    <g>
                      {canMove && !running && (
                        <g key={steps} className="descent-peek">
                          <path
                            d={`M${point(w)}L${point(Math.max(lo, Math.min(hi, next)))}`}
                            stroke="#ffcf6c"
                            strokeWidth="2.2"
                            fill="none"
                            strokeDasharray="6 6"
                          />
                          {inside(next, chart.x) && (
                            <circle
                              className="descent-next"
                              cx={X(next)}
                              cy={Y(oneWeight.loss(next))}
                              r={10}
                            />
                          )}
                        </g>
                      )}
                      <circle className="descent-now" cx={X(u)} cy={Y(oneWeight.loss(u))} r={7.5} />
                    </g>
                  )}
                </>
              );
            }}
          </GraphPaper>
          {(inset || showFull) && (
            <button
              type="button"
              className="fit-focus"
              aria-pressed={zoom}
              onClick={() => focus(!zoom)}
            >
              {zoom
                ? zh
                  ? '返回原图'
                  : 'Original scale'
                : showFull
                  ? zh
                    ? '缩小看落点'
                    : 'Zoom out to see the landing'
                  : zh
                    ? '放大谷底'
                    : 'Zoom into the bottom'}
            </button>
          )}
        </div>
        <div className="math-inspect">
          <div className="descent-step">{zh ? '第 ' + steps + ' 步' : 'Step ' + steps}</div>
          <dl className="fit-stats">
            <div>
              <dt>{zh ? '当前权重' : 'Weight'} w</dt>
              <dd>{show(w, 5)}</dd>
            </div>
            <div>
              <dt>{zh ? '斜率' : 'Slope'}</dt>
              <dd>{show(slope, 4)}</dd>
            </div>
            <div>
              <dt>{zh ? '损失' : 'Loss'}</dt>
              <dd>{show(loss, 5)}</dd>
            </div>
            {canMove && (
              <>
                <div>
                  <dt>{zh ? '下一步的 w' : 'Next w'}</dt>
                  <dd>{show(next, 5)}</dd>
                </div>
                <div>
                  <dt>{zh ? '下一步的损失' : 'Next loss'}</dt>
                  <dd>{show(oneWeight.loss(next), 5)}</dd>
                </div>
              </>
            )}
          </dl>
          <div className="step-equation">
            {canMove ? (
              <>
                {show(w, 5)} − {rate} × ({show(slope, 4)}) <b>≈ {show(next, 5)}</b>
              </>
            ) : out ? (
              zh ? (
                '超出原图'
              ) : (
                'Outside the original view'
              )
            ) : zh ? (
              '已满足停止条件'
            ) : (
              'Stopping rule reached'
            )}
          </div>
          <div className="knob-note" role="status">
            <span className="sr-only">{base}</span>
            {info}
          </div>
        </div>
      </div>
      <Choice
        name={zh ? '学习率' : 'Learning rate'}
        options={[0.0002, 0.001, 0.003].map(
          (r) => [r, `${zh ? '学习率' : 'Learning rate'} ${r}`] as const,
        )}
        value={rate}
        onChange={reset}
      />
      <div className="fit-actions">
        <button
          className="is-main"
          type="button"
          disabled={!canMove}
          onClick={() => {
            play(false);
            step();
          }}
        >
          <StepForward />
          {zh ? '走一步' : 'Take a step'}
        </button>
        <button type="button" disabled={!canMove} onClick={() => play(!playing)}>
          {playing ? <Pause /> : <Play />}
          {playing ? (zh ? '暂停' : 'Pause') : zh ? '连续走' : 'Keep stepping'}
        </button>
        <button
          type="button"
          disabled={steps === 0}
          onClick={() => {
            play(false);
            focus(false);
            setPath(path.slice(0, -1));
          }}
        >
          <Undo2 />
          {zh ? '退一步' : 'Undo step'}
        </button>
        <button type="button" onClick={() => reset(rate)}>
          <RotateCcw />
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
      <div className="lesson-math-read">
        <Formula tex={String.raw`L'(w)=900w-2714\approx ${num(slope, 4)}`} />
        <Formula tex={String.raw`1-900\eta=${num(1 - 900 * rate, 3)}`} />
      </div>
      <details className="fit-detail">
        <summary>{zh ? '把五天的斜率加起来' : 'Where did that slope come from?'}</summary>
        <p>
          {zh
            ? '每一行先算带符号的差 e = w × t − 实售。损失 e² 对 w 的斜率是 2 × e × t。下表只在显示时舍入。'
            : 'For each day let e = w × t − sales. The slope of e² with respect to w is 2 × e × t. Only the displayed values are rounded.'}
        </p>
        <table>
          <thead>
            <tr>
              <th>t (°C)</th>
              <th>{zh ? '实售' : 'Sold'}</th>
              <th>e</th>
              <th>2 × e × t</th>
            </tr>
          </thead>
          <tbody>
            {sales(w).rows.map((r) => (
              <tr key={r.temp}>
                <td>{r.temp}</td>
                <td>{r.cups}</td>
                <td>{show(r.error, 3)}</td>
                <td>{show(2 * r.error * r.temp, 3)}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {zh ? '最后一列的平均值' : 'Mean of the last column'} ≈ {show(slope * 5, 4)} ÷ 5 ≈{' '}
        <b>{show(slope, 4)}</b>.
      </details>
    </div>
  );
}

export default withReadyControls(DescentPlot);

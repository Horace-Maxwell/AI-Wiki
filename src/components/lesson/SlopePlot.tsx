import { withReadyControls } from '../withReadyControls';
import { useId, useState } from 'react';
import { show } from '../../lib/lesson-math';
import Formula, { texNumber as num } from './Formula';
import { chord, curveSteps, microscope, sampleLine } from '../../lib/plot-geometry';
import type { Locale } from '../../lib/types';
import { graphFrame, GraphPaper, PlotHandle, EquationPlate } from './GraphPaper';
import { Choice, Slider } from './kit';
import Playback from './Playback';
import { useMotionValue } from './useMotionValue';
import { RotateCcw } from 'lucide-react';

type Chord = ReturnType<typeof chord>;

function Lens({ data, curve, locale }: { data: Chord; curve: boolean; locale: Locale }) {
  const zh = locale === 'zh';
  const clip = useId();
  const { x, next, step, rise, f, first, last, exact } = data;
  const sx = graphFrame.w / (curve ? 5 : 4),
    sy = graphFrame.h / (curve ? 25 : 24);
  const { zoom, ax, ay, bx, by } = microscope(step * sx, -rise * sy, 127);
  const center = (next + x) / 2;
  const X = (v: number) => +(sx * zoom * (v - center)).toFixed(3);
  const Y = (v: number) => +(-sy * zoom * (v - (first + last) / 2)).toFixed(3);
  const start = center - 97 / (sx * zoom),
    end = center + 97 / (sx * zoom);
  const tangent = (v: number) => first + (v - x) * exact;
  const high = by <= 0;
  return (
    <svg
      viewBox="0 0 302 196"
      className="plot-lens"
      role="img"
      aria-label={
        zh
          ? `放大这一步。横走 ${show(step)}，高度变化 ${show(rise, 4)}。`
          : `Close-up of this step. Run ${show(step)}, rise ${show(rise, 4)}.`
      }
    >
      <defs>
        <clipPath id={clip}>
          <circle r="88" />
        </clipPath>
        <radialGradient id={clip + 'bg'}>
          <stop stopColor="#0e2048" />
          <stop offset=".86" stopColor="#122a54" />
          <stop offset="1" stopColor="#1a4269" />
        </radialGradient>
      </defs>
      <g transform="translate(96 98)">
        <circle r="89" className="lens-rim" style={{ fill: `url(#${clip}bg)` }} />
        <g clipPath={`url(#${clip})`}>
          {[-66, -44, -22, 0, 22, 44, 66].map((z) => (
            <path key={z} d={`M-90 ${z}h180M${z} -90v180`} className="paper-grid" />
          ))}
          {curve && <path className="paper-tangent" d={sampleLine(start, end, tangent, X, Y, 2)} />}
          <path className="paper-curve" d={sampleLine(start, end, f, X, Y, 96)} />
          <path className="paper-triangle" d={`M${ax} ${ay}H${bx}V${by}Z`} />
          <path className="paper-run" d={`M${ax} ${ay}H${bx}`} />
          <path className="paper-rise" d={`M${bx} ${ay}V${by}`} />
          {Math.abs(rise) > 0 && (
            <path className="paper-corner" d={`M${bx - 8} ${ay}v${high ? -8 : 8}h8`} />
          )}
          <path className="paper-chord" d={`M${ax} ${ay}L${bx} ${by}`} />
          <PlotHandle cx={ax} cy={ay} />
          <PlotHandle cx={bx} cy={by} />
        </g>
      </g>
      <g transform="translate(246 60)" textAnchor="middle">
        <text className="paper-key">{zh ? '横走' : 'Run'}</text>
        <text y="23" className="lens-value">
          {show(step)}
        </text>
        <text y="61" className="paper-key">
          {zh ? '高度变化' : 'Rise'}
        </text>
        <text y="84" className="lens-value gold">
          {show(rise, 4)}
        </text>
      </g>
    </svg>
  );
}

function SlopePlot({
  locale,
  mode = 'line',
}: {
  locale: Locale;
  mode?: 'line' | 'curve';
}) {
  const zh = locale === 'zh',
    curve = mode === 'curve';
  const [steep, setSteep] = useState(3);
  const [x, setX] = useState(curve ? 3 : 1);
  const [at, seek] = useState(0);
  const [revision, restart] = useState(0);
  const step = curveSteps[at]!;
  const currentStep = useMotionValue(step, 470, true);
  const data = chord(x, currentStep, curve, steep);
  const chosen = chord(x, step, curve, steep);
  const { next, first, last, rise, exact, slope, error, f } = data;
  const domain = curve
    ? ({ x: [0, 5], y: [0, 25] } as const)
    : ({ x: [0, 4], y: [-12, 12] } as const);
  const max = curve ? 4 : 3;
  const key = useId();
  const describe = zh
    ? `横走 ${show(step)}，高度变化 ${show(chosen.rise, 4)}，斜率 ${show(chosen.slope, 2)}。`
    : `Run ${show(step)}. Rise ${show(chosen.rise, 4)}. Slope ${show(chosen.slope, 2)}.`;
  const setStart = (v: number) => {
    restart((i) => i + 1);
    setX(Math.min(max, v));
  };
  const reset = () => {
    setStart(curve ? 3 : 1);
    setSteep(3);
    seek(0);
  };
  const choose = (i: number) => {
    restart((r) => r + 1);
    seek(i);
  };
  const tangent = (v: number) => first + (v - x) * exact;
  const guide = (v: number) => first + (v - x) * slope;
  const end = curve ? 5 : 4;
  return (
    <div className="knob math-view slope-view">
      <div className="math-split">
        <div className="math-plane">
          <GraphPaper
            {...domain}
            label={describe}
            horizontal="x"
            vertical={curve ? 'y' : zh ? '高度' : 'height'}
            ticks={
              curve
                ? [
                    [0, 1, 2, 3, 4, 5],
                    [0, 5, 10, 15, 20, 25],
                  ]
                : [
                    [0, 1, 2, 3, 4],
                    [-12, -6, 0, 6, 12],
                  ]
            }
            onInput={setStart}
            resolution={0.5}
            f={f}
          >
            {({ X, Y }) => (
              <>
                <defs>
                  <clipPath id={key}>
                    <rect
                      x={graphFrame.left}
                      y={graphFrame.top}
                      width={graphFrame.w}
                      height={graphFrame.h}
                    />
                  </clipPath>
                </defs>
                <g clipPath={`url(#${key})`}>
                  {curve && (
                    <>
                      <path d={sampleLine(0, end, guide, X, Y, 1)} className="paper-extension" />
                      <path d={sampleLine(0, end, tangent, X, Y, 1)} className="paper-tangent" />
                    </>
                  )}
                  <path
                    d={`M${X(x)} ${Y(first)}H${X(next)}V${Y(last)}Z`}
                    className="paper-triangle"
                  />
                  <path d={`M${X(x)} ${Y(first)}H${X(next)}`} className="paper-run" />
                  <path d={`M${X(next)} ${Y(first)}V${Y(last)}`} className="paper-rise" />
                  <path d={`M${X(x)} ${Y(first)}L${X(next)} ${Y(last)}`} className="paper-chord" />
                </g>
                <PlotHandle cx={X(x)} cy={Y(first)} />
                <PlotHandle cx={X(next)} cy={Y(last)} selected />
                <EquationPlate
                  at={[X(0.15), Y(domain.y[1]) + 7]}
                  label={curve ? 'y = x²' : `y = ${show(steep)}x`}
                />
              </>
            )}
          </GraphPaper>
          <div className="math-legend">
            <span>
              {zh ? '起点' : 'Start'}{' '}
              <b>
                ({show(x)}, {show(first, 4)})
              </b>
            </span>
            <span>
              {zh ? '终点' : 'End'}{' '}
              <b>
                ({show(next)}, {show(last, 4)})
              </b>
            </span>
          </div>
        </div>
        <div className="math-inspect">
          <Lens data={data} locale={locale} curve={curve} />
          <div className="slope-details">
            <span>{zh ? '两点间的斜率' : 'Slope between the two points'}</span>
            <strong>
              {show(rise, 4)} ÷ {show(currentStep, 4)} {currentStep === step ? '=' : '≈'}{' '}
              {show(slope, 3)}
            </strong>
            {curve ? (
              <>
                <span>
                  {zh ? `在 x = ${show(x)} 处的切线斜率` : `Tangent slope at x = ${show(x)}`}
                </span>
                <strong className="violet">
                  2 × {show(x)} = {show(exact)}
                </strong>
              </>
            ) : (
              <span>
                {steep === 0
                  ? zh
                    ? '没有高度变化，线是平的。'
                    : 'No change in height. The line is flat.'
                  : steep < 0
                    ? zh
                      ? '向右走，高度下降。'
                      : 'The line falls as x increases.'
                    : zh
                      ? '向右走，高度上升。'
                      : 'The line rises as x increases.'}
              </span>
            )}
          </div>
        </div>
      </div>
      <div className="math-controls">
        <Slider
          name={zh ? '站在 x =' : 'Stand at x ='}
          value={x}
          min={0}
          max={max}
          step={0.5}
          onChange={setStart}
        />
        {curve ? (
          <Choice
            name={zh ? '横走多远' : 'How far across'}
            options={curveSteps.map((s, i) => [i, `${zh ? '横走' : 'Across'} ${s}`] as const)}
            value={at}
            onChange={choose}
          />
        ) : (
          <Slider
            name={zh ? '把线变陡或变平' : 'Make the line steeper or flatter'}
            value={steep}
            min={-3}
            max={3}
            step={0.5}
            onChange={setSteep}
          />
        )}
      </div>
      <div className="lesson-math-read">
        <Formula
          tex={
            curve ? String.raw`\frac{(x+h)^2-x^2}h=2x+h` : String.raw`m=\frac{\Delta y}{\Delta x}`
          }
        />
        <Formula
          tex={
            curve
              ? String.raw`2\cdot ${num(x, 2, true)}+${num(step)}=${num(chosen.slope)}`
              : String.raw`m=\frac{${num(chosen.rise)}}{${num(step)}}=${num(chosen.slope)}`
          }
        />
      </div>
      <div className="slope-note">
        <span className="sr-only" aria-live="polite">
          {describe}
        </span>
        <span>
          {curve
            ? zh
              ? `两种斜率相差 ${show(error, 4)}。放大镜中两点始终隔得一样远，留意橙色线段的方向。`
              : `Gap between slopes = ${show(error, 4)}. The lens holds the two points a fixed distance apart. Watch the angle of the gold line.`
            : zh
              ? '移动起点试试。直线上的斜率处处相同。'
              : 'Move the starting point. The slope stays the same along a straight line.'}
        </span>
        <button type="button" onClick={reset}>
          <RotateCcw size={16} />
          {zh ? '重置' : 'Reset'}
        </button>
      </div>
      {curve && (
        <Playback
          locale={locale}
          at={at}
          last={3}
          revision={revision}
          seek={seek}
          delay={2300}
          nextLabel={zh ? '缩短一步' : 'Shorten the step'}
          names={curveSteps.map((v) => (zh ? `横走 ${v}，看斜率` : `Run ${v} and inspect slope`))}
        />
      )}
    </div>
  );
}

export default withReadyControls(SlopePlot);

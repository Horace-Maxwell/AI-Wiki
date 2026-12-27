import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import Formula, { texNumber } from './Formula';
import { ArrowRight, RotateCcw, ArrowUpDown } from 'lucide-react';
import { curves, show, type CurveId } from '../../lib/lesson-math';
import { snapToCurve } from '../../lib/plot-geometry';
import type { Locale } from '../../lib/types';
import { Choice, Slider } from './kit';
import { GraphPaper, PlotHandle } from './GraphPaper';

const ticks: Record<CurveId, [number[], number[]]> = {
  triple: [
    [0, 1, 2, 3, 4, 5],
    [0, 5, 10, 15],
  ],
  line: [
    [0, 1, 2, 3, 4, 5],
    [0, 5, 10, 15],
  ],
  square: [
    [0, 1, 2, 3, 4],
    [0, 4, 8, 12, 16],
  ],
  exp: [
    [-2, -1, 0, 1, 2, 3],
    [0, 5, 10, 15, 20],
  ],
  log: [
    [1, 2, 4, 6, 8, 10],
    [-3, -2, -1, 0, 1, 2, 3],
  ],
};

const symbolic: Record<CurveId, string> = {
  line: '2x+1',
  triple: '3x',
  square: 'x^2',
  exp: String.raw`\exp(x)`,
  log: String.raw`\log(x)`,
};
const visual = (id: CurveId, v: number) => {
  const p = texNumber(v);
  switch (id) {
    case 'line':
      return String.raw`2\times ${p}+1`;
    case 'triple':
      return String.raw`3\times ${p}`;
    case 'square':
      return String.raw`${p}\times ${p}`;
    case 'exp':
      return String.raw`e^{${p}}`;
    case 'log':
      return String.raw`\ln(${p})`;
  }
};

function FunctionPlot({
  locale,
  show: ids = ['triple', 'line', 'square'],
}: {
  locale: Locale;
  show?: CurveId[];
}) {
  const zh = locale === 'zh';
  const [id, setId] = useState<CurveId>(ids[0]!);
  const [x, setX] = useState(1);
  const c = curves[id];
  const out = c.f(x);
  const fine = id === 'exp' || id === 'log';
  const inverse = id === 'exp' ? 'log' : 'exp';
  const rounded = snapToCurve(inverse, out);
  const fits =
    out <= curves[inverse].x[1] && out >= (inverse === 'log' ? 0.1 : curves[inverse].x[0]);
  const min = id === 'log' ? 0.1 : c.x[0],
    increment = fine ? 0.1 : 0.5;
  const first = curveWindow(x, min, c.x[1], increment);
  const input = zh ? '输入' : 'Input',
    output = zh ? '输出' : 'Output';
  const label = zh
    ? `${c.text} 的图。放进 ${show(x)}，出来 ${show(out, 3)}。`
    : `Graph of ${c.text}. In ${show(x)}, out ${show(out, 3)}.`;
  return (
    <div className="knob math-view function-view">
      <Choice
        name={zh ? '选一台机器' : 'Choose a machine'}
        options={ids.map((k) => [k, <Formula tex={symbolic[k]} />, curves[k].text] as const)}
        value={id}
        onChange={(next) => {
          setId(next);
          setX((v) => snapToCurve(next, v));
        }}
      />
      <div className="math-split">
        <div className="math-plane">
          <GraphPaper
            x={c.x}
            y={c.y}
            f={c.f}
            label={label}
            vertical={output}
            horizontal={input + ' x'}
            ticks={ticks[id]}
            resolution={increment}
            onInput={(v) => setX(snapToCurve(id, v))}
          >
            {({ X, Y }) => (
              <>
                <path className="paper-run" d={`M${X(x)} ${Y(0)}V${Y(out)}`} />
                <path className="paper-rise" d={`M${X(x)} ${Y(out)}H${X(c.x[0])}`} />
                <PlotHandle cx={X(x)} cy={Y(out)} selected />
              </>
            )}
          </GraphPaper>
          <div className="math-legend" aria-live="polite">
            <span>
              {input} <b>{show(x)}</b>
            </span>
            <ArrowRight aria-hidden />
            <span>
              {output} <b>{show(out, 3)}</b>
            </span>
          </div>
        </div>
        <div className="math-inspect">
          <div className="machine-calc">
            <Formula tex={visual(id, x)} />
            <strong>
              {out === Number(out.toFixed(3)) ? '=' : '≈'} {show(out, 3)}
            </strong>
          </div>
          <table className="machine-rows">
            <thead>
              <tr>
                <th>x</th>
                <th>
                  <Formula tex={symbolic[id]} />
                </th>
              </tr>
            </thead>
            <tbody>
              {Array.from({ length: 5 }, (_, i) => {
                const v = Number((first + i * increment).toFixed(2));
                return (
                  <tr key={v} data-active={x === v}>
                    <td>
                      <button type="button" aria-pressed={x === v} onClick={() => setX(v)}>
                        x = {show(v)}
                      </button>
                    </td>
                    <td>{show(c.f(v), 3)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
      <Slider
        name={zh ? '放进去的数 x' : 'Number in, x'}
        value={x}
        min={min}
        max={c.x[1]}
        step={increment}
        onChange={setX}
      />
      <div className="slope-note">
        {fine ? (
          fits ? (
            <button
              className="flip-curve"
              type="button"
              onClick={() => {
                setId(inverse);
                setX(rounded);
              }}
            >
              <ArrowUpDown size={17} />
              {zh ? `把 ${show(rounded)} 送进 ${inverse}` : `Feed ${show(rounded)} into ${inverse}`}
            </button>
          ) : (
            <span>
              {zh
                ? `输出超出了 ${inverse} 在此图的输入范围。换个更靠近 1 的输入。`
                : `The result is outside this ${inverse} slider’s range. Try an input closer to 1.`}
            </span>
          )
        ) : (
          <span>
            {zh
              ? '选表中的另一行，或直接点图上的横坐标，看看输出怎样变。'
              : 'Choose another row or press a point on the graph to change the input.'}
          </span>
        )}
        <button
          type="button"
          onClick={() => {
            setId(ids[0]!);
            setX(1);
          }}
        >
          <RotateCcw size={16} />
          {zh ? '重置' : 'Reset'}
        </button>
      </div>
      {fine && fits && (
        <small className="machine-hint">
          {zh
            ? `反向试算把输入保留一位小数。${inverse}(${show(rounded)}) ≈ ${show(curves[inverse].f(rounded), 3)}。`
            : `The reverse calculation takes a one-decimal input. ${inverse}(${show(rounded)}) ≈ ${show(curves[inverse].f(rounded), 3)}.`}
        </small>
      )}
    </div>
  );
}
function curveWindow(x: number, min: number, max: number, step: number) {
  return Math.min(max - 4 * step, Math.max(min, x - 2 * step));
}

export default withReadyControls(FunctionPlot);

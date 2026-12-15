import { useState } from 'react';
import { bowl, show, type Pair } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Plot, Slider } from './kit';

const middles = (size: number) => Array.from({ length: size * 8 }, (_, i) => -size + (i + 0.5) / 4);
const across = middles(4);
const upward = middles(3);

/** Two knobs, one height. The arrow points the way that climbs fastest. */
export default function TwoKnobMap({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [path, setPath] = useState<Pair[]>([[2, 1]]);
  const [a, b] = path.at(-1)!;
  const [ga, gb] = bowl.gradient(a, b);
  const height = bowl.height(a, b);
  return (
    <div className="knob">
      <Plot
        even
        x={[-4, 4]}
        y={[-3, 3]}
        xTicks={[-4, -3, -2, -1, 0, 1, 2, 3, 4]}
        yTicks={[-3, -2, -1, 0, 1, 2, 3]}
        xLabel={zh ? '旋钮 a' : 'knob a'}
        yLabel={zh ? '旋钮 b（颜色越深，位置越高）' : 'knob b (darker is higher)'}
        label={
          zh
            ? `a = ${show(a)}，b = ${show(b)}，高度 ${show(height)}，梯度 (${show(ga)}, ${show(gb)})。`
            : `a = ${show(a)}, b = ${show(b)}, height ${show(height)}, gradient (${show(ga)}, ${show(gb)}).`
        }
      >
        {(X, Y) => (
          <>
            {across.flatMap((u) =>
              upward.map((v) => (
                <rect
                  key={`${u},${v}`}
                  x={X(u - 0.125)}
                  y={Y(v + 0.125)}
                  width={X(0.25) - X(0)}
                  height={Y(0) - Y(0.25)}
                  className="knob-heat"
                  fillOpacity={(bowl.height(u, v) / 34).toFixed(3)}
                />
              )),
            )}
            <path
              d={`M${path.map(([u, v]) => `${X(u)} ${Y(v)}`).join('L')}`}
              className="knob-line"
            />
            <path
              d={`M${X(a)} ${Y(b)}L${X(a + ga / 6)} ${Y(b + gb / 6)}`}
              className="knob-miss"
              markerEnd="url(#two-knob-tip)"
            />
            <defs>
              <marker
                id="two-knob-tip"
                viewBox="0 0 8 8"
                refX="5"
                refY="4"
                markerWidth="4"
                markerHeight="4"
                orient="auto"
              >
                <path d="M0 0L8 4L0 8Z" className="knob-tip" />
              </marker>
            </defs>
            {path.slice(0, -1).map(([u, v], i) => (
              <circle key={i} cx={X(u)} cy={Y(v)} r="3" />
            ))}
            <circle cx={X(a)} cy={Y(b)} r="8" />
          </>
        )}
      </Plot>
      <Slider
        name="a ="
        value={a}
        min={-2.5}
        max={2.5}
        step={0.1}
        digits={2}
        onChange={(v) => setPath([[v, b]])}
      />
      <Slider
        name="b ="
        value={b}
        min={-2.5}
        max={2.5}
        step={0.1}
        digits={2}
        onChange={(v) => setPath([[a, v]])}
      />
      <p className="knob-score">
        {zh ? '高度' : 'Height'} = a² + b² = <b>{show(height)}</b>
        <br />
        <span className="is-up">
          {zh ? '梯度（橙色箭头）' : 'Gradient (orange arrow)'} = ({show(ga)}, {show(gb)})
        </span>
      </p>
      <div className="pycell-bar">
        <button
          type="button"
          className="is-main"
          disabled={height < 0.001}
          onClick={() => setPath([...path, bowl.down(a, b)])}
        >
          {zh ? '反着箭头走一步' : 'Step against the arrow'}
        </button>
        <button type="button" onClick={() => setPath([[2, 1]])}>
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
    </div>
  );
}

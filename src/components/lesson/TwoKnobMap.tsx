import { withReadyControls } from '../withReadyControls';
import { memo, useEffect, useId, useState } from 'react';
import { Pause, Play, Undo2, RotateCcw } from 'lucide-react';
import { bowl, showFine as show, type Pair } from '../../lib/lesson-math';
import { projectBowl, floorGrid, bowlSection, px } from '../../lib/plot-geometry';
import type { Locale } from '../../lib/types';
import { useMotionValue } from './useMotionValue';
import { Slider } from './kit';
import './bowl.css';
import Formula, { texNumber } from './Formula';

const circles = Array.from({ length: 17 }, (_, i) => 3.85 - i * 0.225);
const wires = Array.from({ length: 35 }, (_, i) => (i - 17) * 0.22);
const coordinates = (a: number, b: number) => `(${show(a)}, ${show(b)})`;
const Surface = memo(function Surface({ yaw, locale }: { yaw: number; locale: Locale }) {
  const id = useId();
  const [x0, y0] = projectBowl(0, 0, yaw);
  const axisPairs: Pair[] = [
    [4, 0],
    [0, 4],
  ];
  const rim = projectBowl(0, 0, 0, 3.85 ** 2)[1];
  return (
    <>
      <defs>
        <linearGradient id={id + 'water'} x1="0" y1="1" x2="0" y2="0">
          <stop stopColor="#0cfff2" stopOpacity=".7" />
          <stop offset=".39" stopColor="#0f91da" stopOpacity=".27" />
          <stop offset=".7" stopColor="#1564c9" stopOpacity=".13" />
          <stop offset="1" stopColor="#673fea" stopOpacity=".32" />
        </linearGradient>
        <linearGradient
          id={id + 'grid'}
          x1="0"
          y1="0"
          x2="0"
          y2="1"
          gradientUnits="userSpaceOnUse"
          gradientTransform="translate(0 42) scale(1 270)"
        >
          <stop stopColor="#c28bff" />
          <stop offset=".42" stopColor="#3685ff" />
          <stop offset=".85" stopColor="#22cfff" />
          <stop offset="1" stopColor="#9ffdf7" />
        </linearGradient>
        <linearGradient id={id + 'rim'}>
          <stop stopColor="#ca78ff" />
          <stop offset=".22" stopColor="#5fe8ff" />
          <stop offset=".73" stopColor="#50bcff" />
          <stop offset="1" stopColor="#e586ff" />
        </linearGradient>
        <radialGradient id={id + 'light'}>
          <stop stopColor="#23fff1" stopOpacity=".8" />
          <stop offset="1" stopColor="#00a6aa" stopOpacity="0" />
        </radialGradient>
      </defs>
      <g className="bowl-floor">
        <ellipse cx={x0} cy={y0} rx="224" ry="68" />
        {floorGrid(yaw).map((d, i) => (
          <path key={i} d={d} />
        ))}
      </g>
      <ellipse cx={x0} cy={y0} rx="124" ry="38" fill={`url(#${id}light)`} opacity=".45" />
      {axisPairs.map(([a, b], i) => {
        const end = projectBowl(a, b, yaw, 0);
        const old = projectBowl(-a, -b, yaw, 0);
        return (
          <g key={i} className="bowl-axis">
            <path d={`M${old}L${end}`} />
          </g>
        );
      })}
      <path d={`M${x0} ${y0}V25m-6 10 6 -10 6 10`} className="bowl-height" />
      <text x={x0 + 13} y="20">
        {locale === 'zh' ? '高度 z' : 'Height z'}
      </text>
      {[4, 8, 12, 16].map((t) => (
        <g key={t} className="bowl-units">
          <path d={`M236 ${projectBowl(0, 0, 0, t)[1]}h12`} />
          <text x={231} y={projectBowl(0, 0, 0, t)[1] + 5} textAnchor="end">
            {t}
          </text>
        </g>
      ))}
      <ellipse
        cx={x0}
        cy={rim}
        rx={3.85 * 56}
        ry={3.85 * 17}
        fill="#301a7630"
        stroke="#b499fd"
        strokeOpacity=".55"
        strokeWidth="1.2"
      />
      <path
        d={`M${x0 - 3.85 * 56} ${rim}Q${x0} ${2 * y0 - rim + 11} ${x0 + 3.85 * 56} ${rim}A${3.85 * 56} ${3.85 * 17} 0 0 1 ${x0 - 3.85 * 56} ${rim}Z`}
        fill={`url(#${id}water)`}
      />
      <g stroke={`url(#${id}grid)`} strokeWidth=".8" opacity=".6" fill="none">
        {wires.flatMap((d) =>
          [yaw, yaw + 90].map((v, i) => <polyline key={i + ':' + d} points={bowlSection(d, v)} />),
        )}
      </g>
      {circles.map((r, i) => (
        <ellipse
          key={i}
          cx={x0}
          cy={projectBowl(0, 0, 0, r * r)[1]}
          rx={px(56 * r)}
          ry={px(17 * r)}
          fill="none"
          stroke={i === 0 ? `url(#${id}rim)` : i < 4 ? '#9f79ff' : i < 8 ? '#42b0ff' : '#61f8ff'}
          className={i === 0 ? 'bowl-rim' : undefined}
          strokeWidth={i === 0 ? 2.2 : i % 4 === 0 ? 1.3 : 0.9}
          opacity={i === 0 ? 1 : i % 4 === 0 ? 0.68 : 0.28}
        />
      ))}
      <ellipse cx={x0} cy={y0 - 8} rx="91" ry="34" fill={`url(#${id}light)`} opacity=".58" />
      {axisPairs.map(([a, b], i) => {
        const [x, y] = projectBowl(a * 1.015, b * 1.015, yaw, 0);
        return (
          <g key={i} className="bowl-axis" transform={`translate(${x} ${y})`}>
            <circle className="axis-sticker" r="11" />
            <text x="0" y="5" textAnchor="middle">
              {i === 0 ? 'a' : 'b'}
            </text>
          </g>
        );
      })}
      <g className="bowl-rule" transform="translate(7 2)">
        <rect width="141" height="33" rx="8" />
        <text x="71" y="23" textAnchor="middle">
          z = a² + b²
        </text>
      </g>
    </>
  );
});

const plan = (a: number, b: number): Pair => [px(148 + 32 * a), px(133 - 32 * b)];
function Contours({ a, b, path, locale }: { a: number; b: number; path: Pair[]; locale: Locale }) {
  const id = useId();
  const p = plan(a, b),
    q = plan(...bowl.down(a, b)),
    g = plan(1.43 * a, 1.43 * b);
  const nonzero = bowl.height(a, b) > 0.0001;
  return (
    <svg
      viewBox="0 0 296 268"
      className="contour-map"
      role="img"
      aria-label={
        locale === 'zh'
          ? `俯视图。当前位置 ${coordinates(a, b)}，越暗越高`
          : `View from above. Now at ${coordinates(a, b)}. Darker means higher.`
      }
    >
      <defs>
        <radialGradient id={id + 'c'}>
          <stop stopColor="#13978f" />
          <stop offset=".4" stopColor="#13598c" />
          <stop offset=".72" stopColor="#232959" />
          <stop offset="1" stopColor="#070f26" />
        </radialGradient>
        <marker
          id={id + 'arrow'}
          viewBox="0 0 10 10"
          refX="9"
          refY="5"
          markerWidth="5"
          markerHeight="5"
          orient="auto-start-reverse"
        >
          <path d="M0 0L10 5L0 10 2 5Z" fill="#ffab47" />
        </marker>
      </defs>
      <rect x="12" y="9" width="272" height="250" rx="17" fill={`url(#${id}c)`} stroke="#375787" />
      {[0.5, 1, 1.5, 2, 2.5, 3, 3.5].map((r) => (
        <circle
          className="contour-ring"
          key={r}
          cx={148}
          cy={133}
          r={r * 32}
          stroke={r < 1.6 ? '#78fff2' : r <= 2.5 ? '#5fd3ff' : '#bc83ff'}
        />
      ))}
      <path className="bowl-height" d="M28 133H267m-6 -4 6 4 -6 4M148 244V18m-4 7 4 -7 4 7" />
      {[-2, -1, 1, 2].map((n) => (
        <g className="contour-ticks" key={n}>
          <text x={plan(n, 0)[0]} y="151" textAnchor="middle">
            {show(n)}
          </text>
          <text x="140" y={plan(0, n)[1] + 4} textAnchor="end">
            {show(n)}
          </text>
        </g>
      ))}
      <text x="263" y="124">
        a
      </text>
      <text x="156" y="26">
        b
      </text>
      {path.length > 1 && (
        <polyline
          className="journey"
          points={[...path.slice(0, -1).map((v) => plan(...v).join(',')), p.join(',')].join(' ')}
        />
      )}
      {nonzero && <path d={`M${p}L${g}`} className="slope-arrow" markerEnd={`url(#${id}arrow)`} />}
      {nonzero && <path d={`M${p}L${q}`} className="next-hop" />}
      {nonzero && <circle cx={q[0]} cy={q[1]} r="4.5" className="next-point" />}
      <circle cx={p[0]} cy={p[1]} r="6" className="bowl-dot" />
    </svg>
  );
}

function TwoKnobMap({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [path, save] = useState<Pair[]>([[2, 1]]);
  const [playing, play] = useState(false);
  const [yaw, rotate] = useState(29);
  const [a, b] = path.at(-1)!;
  const u = useMotionValue(a, 420),
    v = useMotionValue(b, 420);
  const id = useId();
  const [ga, gb] = bowl.gradient(a, b);
  const height = bowl.height(a, b);
  const done = height < 0.001;
  const next = bowl.down(a, b);
  const at = projectBowl(u, v, yaw);
  const trail = [...path.slice(0, -1), [u, v] as Pair].map((r) => projectBowl(...r, yaw));
  // The tangent vector is (λa,λb,2λz). Scale it into the visible frame.
  const amount = Math.min(
    0.32,
    Math.max(0.09, 0.29 / Math.sqrt(Math.max(0.01, bowl.height(u, v) / 5))),
  );
  const arrow = projectBowl(
    u * (1 + amount),
    v * (1 + amount),
    yaw,
    bowl.height(u, v) * (1 + 2 * amount),
  );
  const update = (points: Pair[]) => {
    play(false);
    save(points);
  };
  useEffect(() => {
    if (!playing) return;
    if (done) {
      play(false);
      return;
    }
    const id = setTimeout(() => save([...path, next]), 970);
    const hidden = () => {
      if (document.hidden) play(false);
    };
    document.addEventListener('visibilitychange', hidden);
    return () => {
      clearTimeout(id);
      document.removeEventListener('visibilitychange', hidden);
    };
  }, [playing, done, path]);
  const detail = zh
    ? `当前位置 ${coordinates(a, b)}，高度 ${show(height)}，梯度 ${coordinates(ga, gb)}。`
    : `At ${coordinates(a, b)}, height ${show(height)}, gradient ${coordinates(ga, gb)}.`;
  return (
    <div className="knob bowl-demo">
      <div className="bowl-scene">
        <div className="bowl-view">
          <svg viewBox="0 0 484 390" role="img" aria-label={detail}>
            <defs>
              <radialGradient id={id + 'orb'} cx="32%" cy="24%" r="75%">
                <stop stopColor="#ffffed" />
                <stop offset=".34" stopColor="#fff387" />
                <stop offset="1" stopColor="#ff8d00" />
              </radialGradient>
              <marker
                id={id + 'tip'}
                viewBox="0 0 10 10"
                refX="9"
                refY="5"
                markerWidth="5"
                markerHeight="5"
                orient="auto"
              >
                <path d="M0 0L10 5L0 10 2 5Z" fill="#ffbc57" />
              </marker>
            </defs>
            <Surface yaw={yaw} locale={locale} />
            <path d={`M${at}L${projectBowl(u, v, yaw, 0)}`} className="bowl-drop" />
            {trail.length > 1 && (
              <polyline className="journey" points={trail.map((p) => p.join(',')).join(' ')} />
            )}
            {trail.slice(0, -1).map(([x, y], i) => (
              <circle key={i} cx={x} cy={y} r="3.5" className="bowl-past" />
            ))}
            {!done && (
              <path d={`M${at}L${arrow}`} className="slope-arrow" markerEnd={`url(#${id}tip)`} />
            )}
            <circle
              className="bowl-dot"
              cx={at[0]}
              cy={at[1]}
              r={9}
              style={{ fill: `url(#${id}orb)` }}
            />
          </svg>
          <Slider
            name={zh ? '旋转视角 (°)' : 'Rotate view (°)'}
            value={yaw}
            min={-180}
            max={180}
            step={1}
            onChange={rotate}
          />
        </div>
        <div className="bowl-aside">
          <Contours a={u} b={v} locale={locale} path={path} />
          <dl aria-live="polite">
            <div>
              <dt>{zh ? '高度' : 'Height'}</dt>
              <dd>{show(height)}</dd>
            </div>
            <div>
              <dt>{zh ? '梯度' : 'Gradient'}</dt>
              <dd>{coordinates(ga, gb)}</dd>
            </div>
            <div>
              <dt>{zh ? '下一步' : 'Next'}</dt>
              <dd>{done ? (zh ? '停止' : 'Stop') : coordinates(...next)}</dd>
            </div>
          </dl>
        </div>
      </div>
      <div className="lesson-math-read">
        <Formula tex={String.raw`H(a,b)=a^2+b^2`} />
        <Formula
          tex={String.raw`\nabla H=(2a,2b)\approx(${texNumber(ga, 3)},${texNumber(gb, 3)})`}
        />
      </div>
      <div className="bowl-tune">
        <Slider
          name="a ="
          value={a}
          min={-2.5}
          max={2.5}
          step={0.1}
          digits={3}
          onChange={(n) => update([[n, b]])}
        />
        <Slider
          name="b ="
          value={b}
          min={-2.5}
          max={2.5}
          step={0.1}
          digits={3}
          onChange={(n) => update([[a, n]])}
        />
      </div>
      <div className="pycell-bar bowl-controls">
        <button
          className="is-main"
          type="button"
          disabled={done}
          onClick={() => update([...path, next])}
        >
          {zh ? '反着箭头走一步' : 'Step against the arrow'}
        </button>
        <button type="button" disabled={done} onClick={() => play(!playing)}>
          {playing ? <Pause /> : <Play />}
          {playing ? (zh ? '暂停' : 'Pause') : zh ? '连续走' : 'Keep stepping'}
        </button>
        <button
          type="button"
          disabled={path.length === 1}
          onClick={() => update(path.slice(0, -1))}
        >
          <Undo2 />
          {zh ? '撤回' : 'Back'}
        </button>
        <button
          type="button"
          onClick={() => {
            update([[2, 1]]);
            rotate(29);
          }}
        >
          <RotateCcw />
          {zh ? '重新开始' : 'Start over'}
        </button>
      </div>
      <p className="knob-note">
        {done
          ? zh
            ? '离谷底已经很近了。演示在高度小于 0.001 时停下。'
            : 'Close to the minimum. This demo stops below a height of 0.001.'
          : zh
            ? `橙色箭头指向上坡，长度已缩放。用当前位置减去梯度的 0.1 倍，下一步的高度约为 ${show(bowl.height(...next))}。`
            : `The orange arrows point uphill. Their lengths are scaled for visibility. Subtract 0.1 times the gradient. The next height is about ${show(bowl.height(...next))}.`}
      </p>
    </div>
  );
}

export default withReadyControls(TwoKnobMap);

import { memo, useEffect, useMemo, useRef } from 'react';
import { Box, View, RotateCw, RotateCcw, ChartSpline } from 'lucide-react';
import Plane from '../Plane';
import { type LandName, type Point, type Walker, type Land, walkers } from '../../lib/descent-lab';
import {
  type Project,
  type Paths,
  perspective,
  swatches,
  formula,
  plotH,
  plotW,
  overhead,
  readAt,
  trail,
  inside,
  STEPS,
  gap,
} from '../../lib/descent-study';
import { showFine } from '../../lib/lesson-math';
import { Playback } from './ExperimentSteps';
const samples = Array.from({ length: STEPS + 1 }, (_, i) => String(i));
const palette = [
  [255, 192, 28],
  [65, 191, 118],
  [0, 142, 163],
  [0, 97, 174],
  [9, 66, 149],
  [37, 164, 243],
];
const paint = (n: number) => {
  const z = Math.min(0.99999, Math.max(0, n)) * (palette.length - 1),
    i = Math.floor(z);
  return (
    'rgb(' +
    palette[i]!.map((v, k) => Math.round(v + (palette[i + 1]![k]! - v) * (z - i))).join(',') +
    ')'
  );
};
const Mesh = memo(function Mesh({
  land,
  angle,
  flat,
}: {
  land: Land;
  angle: number;
  flat: boolean;
}) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const ctx = ref.current?.getContext('2d');
    if (!ctx) return;
    const width = flat ? 500 : plotW,
      height = flat ? 500 : plotH;
    const pr = perspective(land, angle);
    const { project } = pr;
    ctx.setTransform(2, 0, 0, 2, 0, 0);
    ctx.clearRect(0, 0, width, height);
    if (flat) {
      for (let x = 0; x < 500; x += 2)
        for (let y = 0; y < 500; y += 2) {
          const z = pr.scale(
            land.f([((x + 1) / 250 - 1) * land.reach, (1 - (y + 1) / 250) * land.reach]),
          );
          ctx.fillStyle = paint(z);
          ctx.fillRect(x, y, 2, 2);
        }
      ctx.strokeStyle = '#ebfaff60';
      ctx.lineWidth = 0.8;
      for (let i = 0; i <= 500; i += 25) {
        ctx.beginPath();
        ctx.moveTo(i, 0);
        ctx.lineTo(i, 500);
        ctx.moveTo(0, i);
        ctx.lineTo(500, i);
        ctx.stroke();
      }
      return;
    }
    const n = 40;
    const point = (i: number, j: number): Point => [
      ((2 * i) / n - 1) * land.reach,
      ((2 * j) / n - 1) * land.reach,
    ];
    const points = Array.from({ length: n + 1 }, (_, i) =>
      Array.from({ length: n + 1 }, (_, j) => project(point(i, j))),
    );
    const cells = [];
    for (let i = 0; i < n; i++)
      for (let j = 0; j < n; j++) {
        const a = points[i]![j]!,
          b = points[i + 1]![j]!,
          c = points[i + 1]![j + 1]!,
          d = points[i]![j + 1]!;
        cells.push({
          p: [a, b, c, d],
          z: (a.elevation + b.elevation + c.elevation + d.elevation) / 4,
          depth: (a.depth + c.depth) / 2,
        });
      }
    const line = (p: ReturnType<typeof project>[]) => {
      ctx.beginPath();
      p.forEach(({ x, y }, i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
    };
    for (let k = 0; k <= n; k += 3) {
      ctx.lineWidth = 0.9;
      ctx.strokeStyle = '#385ba274';
      for (const ends of [
        [point(k, 0), point(k, n)],
        [point(0, k), point(n, k)],
      ]) {
        line(ends.map((e) => pr.position(e, -0.04)));
        ctx.stroke();
      }
    }
    for (const { p, z } of cells.sort((a, b) => b.depth - a.depth)) {
      line(p);
      ctx.closePath();
      ctx.fillStyle = paint(z);
      ctx.strokeStyle = ctx.fillStyle;
      ctx.lineWidth = 1.1;
      ctx.fill();
      ctx.stroke();
      ctx.strokeStyle = z < 0.18 ? '#ffff9bcd' : '#74ebffad';
      ctx.lineWidth = 0.83;
      ctx.stroke();
    }
  }, [angle, land, flat]);
  return (
    <canvas
      ref={ref}
      width={(flat ? 500 : plotW) * 2}
      height={(flat ? 500 : plotH) * 2}
      aria-hidden="true"
    />
  );
});
type TraceProps = {
  land: Land;
  start: Point;
  paths: Paths;
  step: number;
  look: Walker;
  visible: Walker[];
  flat: boolean;
};
function Markers({
  land,
  start,
  paths,
  step,
  look,
  visible,
  project,
  flat,
}: TraceProps & { project: Project }) {
  const initial = project(start);
  const choose = [...visible.filter((w) => w !== look), look];
  return (
    <>
      <defs>
        {walkers.map((w) => (
          <radialGradient key={w} id={'roll-' + w} cx=".35" cy=".27" r=".69">
            <stop stopColor="white" />
            <stop offset=".47" stopColor={swatches[w]} />
            <stop offset="1" stopColor={swatches[w]} stopOpacity=".74" />
          </radialGradient>
        ))}
        <linearGradient id="roll-star" x2="0" y2="1">
          <stop stopColor="#fffec4" />
          <stop offset=".55" stopColor="#ffdc29" />
          <stop offset="1" stopColor="#ff9b09" />
        </linearGradient>
      </defs>
      {choose.map((w, index) => {
        const active = w === look,
          path = paths[w],
          d = trail(land, path, step, project, !flat);
        const end = readAt(path, step, start),
          e = project(end);
        return (
          <g key={w}>
            <path d={d} fill="none" stroke="#001c4385" strokeWidth={active ? 7 : 5} />
            <path
              d={d}
              fill="none"
              stroke={swatches[w]}
              strokeWidth={active ? 4 : 2.8}
              strokeDasharray={active ? undefined : ['9 4', '4 3', '1 4', '11 4 2 4', '5 6'][index]}
              strokeLinecap="round"
            />
            {path.slice(0, Math.max(step - 1, 0)).map(({ to }, i) => {
              if (!inside(land, to) || (!active && i % 4 !== 0)) return null;
              const a = project(to);
              return (
                <circle
                  key={i}
                  cx={a.x}
                  cy={a.y}
                  r={active ? 3.8 : 2.6}
                  fill={'url(#roll-' + w + ')'}
                  stroke="#00224889"
                />
              );
            })}
            {inside(land, end) && step > 0 && step <= path.length && (
              <g className="op-dot">
                <circle
                  cx={e.x}
                  cy={e.y}
                  r={active ? 12 : 8}
                  fill={'url(#roll-' + w + ')'}
                  stroke="#fff"
                  strokeWidth={active ? 2.8 : 1.5}
                />
                {active && (
                  <circle
                    cx={e.x}
                    cy={e.y}
                    r="18"
                    fill="none"
                    stroke={swatches[w]}
                    strokeWidth="2"
                  />
                )}
              </g>
            )}
          </g>
        );
      })}
      {land.best.map((b, i) => {
        const a = project(b);
        return (
          <path
            key={i}
            transform={`translate(${a.x} ${a.y}) scale(${flat ? 1.05 : 1.32})`}
            d="M0 -12L3 -3L12 -3L5 3L7 11L0 6L-7 11L-5 3L-12 -3L-3 -3Z"
            className="op-dot"
            fill="url(#roll-star)"
            stroke="#fff8ba"
            strokeWidth="1.3"
          />
        );
      })}
      <circle
        cx={initial.x}
        cy={initial.y}
        r="7.5"
        fill="white"
        stroke="#071e46"
        strokeWidth="3.2"
      />
    </>
  );
}
function Axes({ land, angle, zh }: { land: Land; angle: number; zh: boolean }) {
  const { position, minimum, peak } = perspective(land, angle);
  const r = land.reach;
  const corners = (
    [
      [-r, -r],
      [r, -r],
      [r, r],
      [-r, r],
    ] as Point[]
  )
    .map((p) => ({ ...position(p, 0), p }))
    .sort((a, b) => a.depth - b.depth);
  const front = corners[0]!;
  return (
    <g fill="#d2e7ff" fontSize="20" fontWeight="630">
      <defs>
        <marker
          id="op-arrow"
          viewBox="0 0 10 10"
          refX="10"
          refY="5"
          markerWidth="9"
          markerHeight="9"
          orient="auto"
        >
          <path d="M0 0L10 5L0 10Z" fill="#bde2ff" />
        </marker>
      </defs>
      {(['x', 'y'] as const).map((axis, i) => {
        const start = position([i ? front.p[0] : -r, i ? -r : front.p[1]], 0);
        const end = position([i ? front.p[0] : r, i ? r : front.p[1]], 0);
        const dx = (start.x + end.x) / 2 > 380 ? 14 : -14;
        return (
          <g key={axis} transform={`translate(${dx} 11)`}>
            <path
              markerEnd="url(#op-arrow)"
              d={`M${start.x} ${start.y}L${end.x} ${end.y}`}
              stroke="#bde2ff"
              fill="none"
              strokeWidth="1.5"
            />
            <text x={(start.x + end.x) / 2 + dx} y={(start.y + end.y) / 2 + 18} textAnchor="middle">
              {axis}
            </text>
          </g>
        );
      })}
      <text x="23" y="32">
        {zh ? '损失' : 'Loss'} {showFine(minimum, 3)} – {showFine(peak, 2)}
      </text>
      <g transform="translate(568,25)">
        <circle cx="0" cy="0" r="6" fill="#fff" />
        <text x="12" y="7">
          {zh ? '起点' : 'Start'}
        </text>
        <text x="86" y="7" fill="#ffdf58">
          ★
        </text>
        <text x="111" y="7">
          {zh ? '最低' : 'Min'}
        </text>
      </g>
    </g>
  );
}
export function Landscape({
  name,
  angle,
  turn,
  setFlat,
  go,
  playing,
  play,
  speed,
  setSpeed,
  place,
  zh,
  ...trace
}: TraceProps & {
  name: LandName;
  angle: number;
  turn: (v: number) => void;
  setFlat: (v: boolean) => void;
  go: (i: number) => void;
  playing: boolean;
  play: (v: boolean) => void;
  speed: number;
  setSpeed: (n: number) => void;
  place: (p: Point) => void;
  zh: boolean;
}) {
  const { flat, land, step } = trace;
  const tr = (en: string, cn: string) => (zh ? cn : en);
  const pr = useMemo(() => perspective(land, angle), [land, angle]);
  const label = tr(
    'Loss landscape. Loss and distances are in the method table.',
    '损失地形。损失和距离在方法表内。',
  );
  const a = tr('Top view', '俯视');
  return (
    <div
      className="op-canvas"
      data-running={playing}
      style={{ '--travel': 120 / speed + 'ms' } as React.CSSProperties}
    >
      <header>
        <div>
          <button type="button" aria-pressed={!flat} onClick={() => setFlat(false)}>
            <Box />
            3D
          </button>
          <button type="button" aria-pressed={flat} onClick={() => setFlat(true)}>
            <View />
            {a}
          </button>
        </div>
        {flat ? (
          <span>{tr('Choose a new start', '点击更换起点')}</span>
        ) : (
          <div>
            {[-30, 30].map((deg) => (
              <button
                type="button"
                key={deg}
                aria-label={
                  deg > 0 ? tr('Rotate right', '向右旋转') : tr('Rotate left', '向左旋转')
                }
                onClick={() => turn((angle + deg + 360) % 360)}
              >
                {deg > 0 ? <RotateCw /> : <RotateCcw />}
              </button>
            ))}
          </div>
        )}
      </header>
      <div className="op-viewport">
        <div className={'op-space' + (flat ? ' is-flat' : '')}>
          <Mesh land={land} angle={angle} flat={flat} />
          {flat ? (
            <Plane
              width={500}
              height={500}
              steps={[41, 41]}
              className="op-over"
              locale={zh ? 'zh' : 'en'}
              label={tr('Choose a starting point', '选起点')}
              onPress={(x, y) => {
                const round = (v: number) => Math.round(v * 100) / 100;
                place([round((2 * x - 1) * land.reach), round((1 - 2 * y) * land.reach)]);
              }}
            >
              <Markers {...trace} project={(p) => overhead(p, land)} />
            </Plane>
          ) : (
            <svg viewBox={`0 0 ${plotW} ${plotH}`} role="img" aria-label={label}>
              <Axes land={land} zh={zh} angle={angle} />
              <Markers {...trace} project={pr.project} />
            </svg>
          )}
        </div>
      </div>
      <div className="op-metrics">
        <div>
          <b>L(x, y) = {formula[name]}</b>
          <span>
            {tr('Start', '起点')} ({trace.start.join(', ')})
          </span>
        </div>
        <select
          aria-label={tr('Playback speed', '播放速度')}
          onChange={(e) => setSpeed(+e.target.value)}
          value={speed}
        >
          {[0.5, 1, 2].map((v) => (
            <option key={v} value={v}>
              {v}×
            </option>
          ))}
        </select>
      </div>
      <Playback
        zh={zh}
        go={go}
        at={step}
        playing={playing}
        play={play}
        names={samples}
        duration={175 / speed}
        zeroBased
        scrub={tr('Step', '步数')}
      />
    </div>
  );
}
export function History({
  land,
  start,
  paths,
  step,
  look,
  visible,
  go,
  zh,
}: {
  land: Land;
  start: Point;
  paths: Paths;
  step: number;
  look: Walker;
  visible: Walker[];
  go: (n: number) => void;
  zh: boolean;
}) {
  const caption = zh ? '离最低损失还有多远？' : 'How much loss is left?';
  const choose = [...visible.filter((w) => w !== look), look];
  const lines = choose.map((w) => ({
    w,
    values: [gap(land, start), ...paths[w].map((s) => gap(land, s.to))],
  }));
  const bottom = -6,
    top = Math.max(0, Math.ceil(Math.log10(Math.max(1, ...lines.flatMap((r) => r.values)))));
  const y = (v: number) => 24 + (168 * (top - Math.max(bottom, Math.log10(v)))) / (top - bottom);
  const x = (i: number) => 78 + 5.25 * i;
  return (
    <div className="op-history">
      <h3>
        <ChartSpline />
        {caption}
      </h3>
      <Plane
        width={730}
        height={236}
        steps={[121, 1]}
        className="op-history-chart"
        locale={zh ? 'zh' : 'en'}
        label={zh ? '对数纵轴，点击选步数' : 'Log scale. Select an update'}
        onPress={(u) => go(Math.min(120, Math.max(0, Math.round((730 * u - 78) / 5.25))))}
      >
        {Array.from({ length: 5 }, (_, i) => {
          const exp = top - Math.round(((top - bottom) * i) / 4);
          const Y = y(10 ** exp);
          return (
            <g key={i}>
              <path d={`M78 ${Y}H708`} stroke="#29517a" />
              <text x="66" y={Y + 7} textAnchor="end" fill="#c1dbff" fontSize="19">
                10
                <tspan baselineShift="super" fontSize="15">
                  {exp}
                </tspan>
              </text>
            </g>
          );
        })}
        {[0, 20, 40, 60, 80, 100, 120].map((i) => (
          <text x={x(i)} y="222" key={i} textAnchor="middle" fontSize="19" fill="#c7dcff">
            {i}
          </text>
        ))}
        <path d={`M${x(step)} 17V197`} stroke="#fff" strokeDasharray="5 5" strokeWidth="2.5" />
        {lines.map(({ w, values }) => {
          const active = w === look,
            stop = Math.min(step, values.length - 1);
          return (
            <g key={w}>
              <path
                d={'M' + values.map((v, i) => x(i) + ' ' + y(v).toFixed(2)).join('L')}
                stroke={swatches[w]}
                fill="none"
                strokeWidth={active ? 3.6 : 2}
                opacity={active ? 1 : 0.8}
              />
              {step === stop && (
                <circle
                  cx={x(step)}
                  cy={y(values[step]!).toFixed(2)}
                  r={active ? 8 : 4}
                  fill={swatches[w]}
                  stroke="#fff"
                  strokeWidth={active ? 2.5 : 1}
                />
              )}
            </g>
          );
        })}
      </Plane>
      <p>
        {zh
          ? '横轴是更新步数。纵轴是损失减去最低值，低于 10⁻⁶ 的部分画在底线上。点击图表可跳到某一步。'
          : 'The horizontal axis counts updates. The vertical axis shows loss minus its minimum. Gaps below 10⁻⁶ sit on the bottom line. Select any step.'}
      </p>
    </div>
  );
}

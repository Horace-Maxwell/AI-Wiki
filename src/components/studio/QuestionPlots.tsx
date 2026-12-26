import type { ReactNode } from 'react';
import type { ExperimentId } from '../../data/experiments';
import { bendy, bendyFit } from '../../lib/lesson-nets';
import { formatBytes, formatNumber } from '../../lib/kv-lab';
import {
  cases,
  cut,
  smoothed,
  suppress,
  velocity,
  actual,
  alias,
  attempts,
  candidates,
  capacity,
  child,
  cos,
  edgeSignal,
  feedback,
  flags,
  forecast,
  historyDemand,
  inputs,
  links,
  mixedRate,
  nearestAngle,
  negatives,
  noisy,
  parents,
  questionValue,
  range,
  retrieval,
  retrievalAt,
  shape,
  shear,
  smallNetwork,
  walkSlope,
  wave,
  weights,
} from '../../lib/question-math';
import { pct } from './StudioSteps';

const blue = 'var(--blue)',
  peach = 'var(--orange)',
  ink = 'var(--ink)',
  bg = 'var(--paper)',
  line = 'var(--line-strong)',
  ice = 'var(--blue-soft)',
  warm = 'var(--orange-soft)';
const f = (x: number, digits = 2) => Number(x.toFixed(digits));
const L = ({
  path,
  c = ink,
  w = 2,
  dash = false,
}: {
  path: string;
  c?: string;
  w?: number;
  dash?: boolean;
}) => (
  <path
    d={path}
    stroke={c}
    fill="none"
    strokeWidth={w}
    strokeLinecap="round"
    strokeLinejoin="round"
    strokeDasharray={dash ? '5 6' : undefined}
  />
);
const label = (x: number, y: number, text: ReactNode, c = ink, size = 19) => (
  <text x={x} y={y} textAnchor="middle" fill={c} fontSize={size} fontWeight="570">
    {text}
  </text>
);
const dot = (x: number, y: number, c = blue, r = 6) => (
  <circle cx={x} cy={y} fill={c} r={r} stroke={bg} strokeWidth="1.6" />
);
const chip = (x: number, y: number, text: ReactNode, selected = false, width = 100, c = blue) => (
  <g>
    <rect
      x={x - width / 2}
      y={y - 23}
      rx="8"
      width={width}
      height="46"
      fill={selected ? (c === peach ? warm : ice) : bg}
      stroke={selected ? c : line}
      strokeWidth="2"
    />
    {label(
      x,
      y + 7,
      text,
      selected ? (c === peach ? 'var(--orange-text)' : 'var(--blue-strong)') : ink,
    )}
  </g>
);
const curve = (n: number, x: (i: number) => number, y: (i: number) => number) =>
  range(n)
    .map((i) => `${i ? 'L' : 'M'}${f(x(i))} ${f(y(i))}`)
    .join(' ');
function Bars({
  data,
  max = 1,
  labels,
  fmt = pct,
  winner = -1,
}: {
  data: number[];
  max?: number;
  labels: string[];
  fmt?: (n: number) => string;
  winner?: number;
}) {
  return (
    <>
      {data.map((v, i) => {
        const y = 115 + (i - (data.length - 1) / 2) * 53;
        return (
          <g key={i}>
            {label(88, y + 6, labels[i])}
            <rect x="166" y={y - 10} height="20" width="319" rx="5" fill="var(--soft)" />
            <rect
              x="166"
              y={y - 10}
              height="20"
              width={Math.min(319, (319 * v) / max)}
              rx="5"
              fill={i === winner ? peach : blue}
            />
            {label(563, y + 6, fmt(v))}
          </g>
        );
      })}
    </>
  );
}
export type ExampleProps = { id: ExperimentId; n: number; zh: boolean };

function Network({ n, zh }: { n: number; zh: boolean }) {
  const { hidden, p, loss } = smallNetwork(n);
  return (
    <>
      {label(57, 21, zh ? '输入' : 'Inputs')}
      {label(268, 21, zh ? '隐藏层' : 'ReLU')}
      {label(448, 21, zh ? '预测' : 'Prediction')}
      {inputs.map((_, i) => (
        <g key={i}>
          {hidden.map((_, j) => (
            <L
              key={j}
              path={`M59 ${75 + i * 98}L266 ${59 + j * 67}`}
              c={!i && !j ? peach : 'var(--blue-mid)'}
              w={!i && !j ? 4 : 2.2}
            />
          ))}
        </g>
      ))}
      {hidden.map((v, j) => (
        <g key={j}>
          <L path={`M266 ${59 + j * 67}L444 124`} c={!j ? peach : blue} w={v ? 3.5 : 1.1} />
          <circle
            cx={266}
            cy={59 + j * 67}
            r={28}
            fill={v ? ice : bg}
            stroke={ink}
            strokeWidth="2"
          />
          {label(266, 65 + j * 67, f(v), ink, 18)}
          {label(356, 48 + j * 64, links[j], ink, 17)}
        </g>
      ))}
      {inputs.map((v, i) => (
        <g key={i}>{chip(59, 75 + 98 * i, `x${i ? '₂' : '₁'} = ${v}`, false, 94)}</g>
      ))}
      {label(157, 48, `w = ${f(n)}`, 'var(--orange-text)', 18)}
      <L path="M480 124H521m-10-8 10 8-10 8" c={blue} w={3} />
      <circle cx="444" cy="124" r="37" stroke={ink} fill={ice} strokeWidth="2" />
      {label(444, 130, f(p, 3))}
      {label(577, 84, zh ? '损失' : 'Loss')}
      {chip(577, 124, f(loss, 4), true, 99, peach)}
      {label(573, 179, zh ? '目标 1' : 'Target 1')}
    </>
  );
}
function Bowl({ rate, tangent }: { rate?: number; tangent?: number }) {
  const points = walkSlope(rate ?? 0, 3);
  const span = tangent !== undefined ? 2.3 : Math.max(1.28, ...points.map(Math.abs)) * 1.1;
  const x = (u: number) => 305 + (240 * u) / span,
    y = (u: number) => 197 - 162 * (u / span) ** 2;
  return (
    <>
      <L path="M41 197H593m-9-6 9 6-9 6 M305 12V204" c={line} />
      <L
        path={curve(
          101,
          (i) => x((i / 50 - 1) * span),
          (i) => y((i / 50 - 1) * span),
        )}
        c={blue}
        w={4}
      />
      {tangent !== undefined ? (
        <g>
          <L
            path={[-0.52, 0.52]
              .map(
                (z, i) =>
                  (i ? 'L' : 'M') +
                  x(tangent + z) +
                  ' ' +
                  (y(tangent) - (2 * 162 * tangent * z) / span ** 2),
              )
              .join(' ')}
            c={peach}
            w={4}
          />
          {dot(x(tangent), y(tangent), peach, 8)}
          {label(183, 25, 'y = x²')}
          {label(443, 25, tangent === 0 ? '0' : `2x = ${f(2 * tangent)}`, 'var(--orange-text)')}
        </g>
      ) : (
        <>
          <L
            path={curve(
              points.length,
              (i) => x(points[i]!),
              (i) => y(points[i]!),
            )}
            c={peach}
            w={3}
            dash
          />
          {points.map((p, i) => (
            <g key={i}>{dot(x(p), y(p), i === 0 ? ink : peach, 7)}</g>
          ))}
          {label(206, 24, 'w₀ = −1')}
          {label(409, 24, 'w₃ = ' + f(points[3]!, 3), 'var(--orange-text)')}
        </>
      )}
    </>
  );
}
function Heat({
  values,
  x,
  y,
  cell = 19,
  window,
}: {
  values: number[];
  x: number;
  y: number;
  cell?: number;
  window?: number;
}) {
  const width = values.length === 81 ? 9 : 7;
  return (
    <g transform={`translate(${x} ${y})`}>
      {values.map((v, i) => (
        <rect
          key={i}
          x={cell * (i % width)}
          y={cell * Math.floor(i / width)}
          width={cell - 1}
          height={cell - 1}
          rx={1}
          fill={blue}
          opacity={f(Math.max(0, Math.min(1, 0.52 + 0.42 * v)), 3)}
        />
      ))}
      {window !== undefined && (
        <rect
          x={cell * window - 2}
          y={cell - 2}
          width={3 * cell + 3}
          height={3 * cell + 3}
          fill="none"
          stroke={peach}
          strokeWidth={4}
        />
      )}
    </g>
  );
}
function Panel({ id, n, zh }: ExampleProps) {
  const data = questionValue(id, n);
  switch (id) {
    case 'momentum': {
      const { gradients, speeds } = velocity(n);
      const point = (i: number) => 109 + 104 * i,
        high = (v: number) => 115 - v * 20;
      return (
        <>
          <L path="M43 115H596" c={line} />
          {gradients.map((g, i) => (
            <g key={i}>
              <rect
                x={point(i) - 22}
                y={Math.min(115, high(g))}
                width="44"
                height={Math.abs(20 * g)}
                rx="3"
                fill="var(--blue-mid)"
              />
              {label(point(i), 207, i + 1)}
            </g>
          ))}
          <L path={curve(5, point, (i) => high(speeds[i]!))} c={peach} w={3} />
          {speeds.map((v, i) => (
            <g key={i}>
              {dot(point(i), high(v), peach)}
              {label(point(i), f(high(v) - 13), f(v), 'var(--orange-text)', 16)}
            </g>
          ))}
        </>
      );
    }
    case 'boxes': {
      const r = suppress(n);
      return (
        <>
          <rect x={56} y={58} width={216} height={144} fill={ice} stroke={blue} strokeWidth={3} />
          <rect
            x={56 + 18 * n}
            y={58}
            width={216}
            height={144}
            fill={peach}
            fillOpacity={0.15}
            stroke={peach}
            strokeDasharray={r.suppressed ? '7 5' : 'none'}
            strokeWidth={3}
          />
          {label(111, 86, 'A · 0.9', 'var(--blue-strong)')}
          {label(211 + 18 * n, 181, 'B · 0.7', 'var(--orange-text)')}
          {label(
            320,
            29,
            (zh ? '交并比' : 'IoU') +
              ' = ' +
              pct(r.iou) +
              '   ·   ' +
              (r.suppressed ? (zh ? '抑制 B' : 'Drop B') : zh ? '保留两个框' : 'Keep both'),
          )}
        </>
      );
    }
    case 'smooth':
      return <Bars data={smoothed(n)} labels={['ball · 5', 'car · 3', 'hat · 0']} winner={2} />;
    case 'cutoff': {
      const r = cut(n);
      return (
        <>
          {cases.map((v, i) => (
            <g key={i}>
              {label(79 + i * 60, 42, i + 1)}
              {chip(79 + i * 60, 88, v ? '✓' : '×', i + 1 >= n, 53, v ? blue : peach)}
            </g>
          ))}
          <L path={`M${48 + (n - 1) * 60} 20v110`} c={ink} w={3} />
          {label(
            166,
            176,
            (zh ? '精确率 ' : 'Precision ') + pct(r.precision),
            'var(--blue-strong)',
          )}
          {label(472, 176, (zh ? '召回率 ' : 'Recall ') + pct(r.recall), 'var(--blue-strong)')}
        </>
      );
    }
    case 'network':
      return <Network n={n} zh={zh} />;
    case 'overshoot':
      return <Bowl rate={n} />;
    case 'slope':
      return <Bowl tangent={n} />;
    case 'loop': {
      const items = [2, 3, 5, 4, 6];
      const partial = range(6).map((i) => items.slice(0, i).reduce((a, b) => a + b, 0));
      return (
        <>
          {label(171, 39, 'total = 0')}
          {label(171, 87, 'for x in [2, 3, 5, 4, 6]:', 'var(--blue-strong)')}
          {label(184, 134, 'total += x')}
          {label(171, 196, 'total = ' + partial[n], 'var(--orange-text)', 24)}
          <L path="M328 14V216" c={line} />
          {items.map((v, i) => (
            <g key={i}>
              <rect
                x={361 + 52 * i}
                y={186 - v * 25}
                width="37"
                rx={4}
                height={v * 25}
                fill={i < n ? (i === n - 1 ? peach : blue) : 'var(--line)'}
              />
              {label(379 + 52 * i, 212, v)}
            </g>
          ))}
        </>
      );
    }
    case 'matrix': {
      const path = [
        [0, 0],
        [1, 0],
        [1, 1],
        [0, 1],
        [0, 0],
      ]
        .map(([a, b], i) => {
          const [x, y] = shear(n, a, b);
          return (i ? 'L' : 'M') + (392 + x * 65) + ' ' + (164 - 92 * y);
        })
        .join(' ');
      return (
        <>
          <L path="M229 164H615M392 11V206" c={line} />
          <L path="M392 164V72H457V164" c={ink} dash />
          <path d={path} stroke={blue} fill={blue} fillOpacity=".12" strokeWidth={3} />
          {dot(392 + 65 * (1 + n), 72, peach, 7)}
          {label(101, 60, `[ 1    ${n} ]`, blue, 25)}
          {label(101, 98, '[ 0    1 ]', blue, 25)}
          {label(120, 165, '(1, 1) → (' + f(1 + n) + ', 1)')}
        </>
      );
    }
    case 'base': {
      const { tp, fp } = flags(n);
      return (
        <>
          <g>
            {chip(82, 110, '1,000', true, 111)}
            <L path="M138 108L223 57M138 112L223 170" c={blue} />
            {chip(287, 57, String(10 * n), true, 125)}
            {chip(287, 170, String(1000 - 10 * n), true, 125)}
            {label(287, 23, zh ? '匹配' : 'Matches')}
            {label(287, 218, zh ? '不匹配' : 'Other')}
            <L path="M350 57H449M350 170H449" c={peach} />
            {chip(511, 57, tp, true, 115, peach)}
            {chip(511, 170, fp, true, 115, peach)}
            {label(511, 23, zh ? '报对' : 'True flags')}
            {label(511, 218, zh ? '误报' : 'False flags')}
          </g>
        </>
      );
    }
    case 'fit': {
      const { f: predict } = bendyFit(n);
      const x = (t: number) => 45 + (t - 8) * 16,
        y = (v: number) => 231 - 1.96 * v;
      return (
        <>
          <L path="M35 10V206H445" c={line} />
          <L
            path={curve(
              121,
              (i) => x(8 + i * 0.2),
              (i) => y(predict(8 + i * 0.2)),
            )}
            c={blue}
            w={3.2}
          />
          {[...bendy.train, ...bendy.test].map(([t, v], i) => (
            <g key={i}>{dot(x(t), y(v), i < 7 ? blue : peach, 6.8)}</g>
          ))}
          {label(539, 39, zh ? '平均误差' : 'Mean miss')}
          {label(539, 97, (zh ? '训练 ' : 'Train ') + f(data[0]!), blue)}
          {label(539, 150, (zh ? '验证 ' : 'Held out ') + f(data[1]!), 'var(--orange-text)')}
        </>
      );
    }
    case 'tree':
      return (
        <>
          <L path="M315 71L166 166M315 71L464 166" c={line} w={2} />
          <L path={n < 20 ? 'M315 71L166 166' : 'M315 71L464 166'} c={blue} w={4} />
          {chip(315, 52, `${n}°C < 20°C ?`, true, 200)}
          {label(171, 113, zh ? '是' : 'Yes')}
          {label(465, 113, zh ? '否' : 'No')}
          {chip(166, 179, zh ? '备 40 杯' : 'Stock 40 cups', n < 20, 190)}
          {chip(464, 179, zh ? '备 80 杯' : 'Stock 80 cups', n >= 20, 190)}
        </>
      );
    case 'attention':
      return (
        <>
          {['the', 'cat', 'sat', 'here'].map((s, i) => (
            <g key={i}>
              <L
                path={`M539 148 Q${319 + i * 71} ${3 + i * 21} ${98 + i * 147} 148`}
                c={i === 1 ? peach : blue}
                w={1 + 7 * data[i]!}
              />
              {chip(98 + i * 147, 168, s, i === 1, 115, i === 1 ? peach : blue)}
              {label(98 + i * 147, 218, pct(data[i]!))}
            </g>
          ))}
          {label(255, 36, zh ? '当前查询来自 here' : 'Query from “here”')}
        </>
      );
    case 'memory':
      return (
        <>
          {range(6).map((i) => (
            <g key={i}>
              {i > 0 && <L path={`M${100 * i - 6} 116h28m-7-6 7 6-7 6`} c={blue} />}
              <circle cx={59 + i * 100} cy={116} r="35" fill={ice} stroke={blue} strokeWidth={2} />
              <circle cx={59 + i * 100} cy={116} r={34 * Math.sqrt(n ** i)} fill={blue} />
              {label(59 + i * 100, 187, pct(n ** i), ink, 17)}
              {label(59 + i * 100, 51, `t${i}`)}
            </g>
          ))}
        </>
      );
    case 'sample':
      return <Bars data={data} labels={['away', 'back', 'right', 'left']} />;
    case 'retrieve':
      return (
        <>
          {retrieval.map((v, i) => (
            <g key={i} opacity={i < n ? 1 : 0.32}>
              {chip(67 + 84 * i, 75, v ? '✓' : '×', !!v, 66, v ? blue : peach)}
              {label(67 + 84 * i, 121, i + 1)}
            </g>
          ))}
          {label(
            318,
            189,
            (zh ? '选中相关文档 ' : 'Relevant in selection ') + retrievalAt(n).relevant + ' / ' + n,
            'var(--blue-strong)',
            23,
          )}
        </>
      );
    case 'edge': {
      const { lum, response } = edgeSignal(n);
      return (
        <>
          <Heat
            values={range(35).map((i) => 2 * lum[i % 7]! - 1)}
            cell={34}
            x={18}
            y={23}
            window={n}
          />
          {label(291, 116, '×', ink, 29)}
          {range(9).map((i) => (
            <g key={i}>
              {chip(342 + 47 * (i % 3), 63 + 47 * Math.floor(i / 3), (i % 3) - 1, i % 3 !== 1, 46)}
            </g>
          ))}
          {label(486, 116, '=', ink, 28)}
          {chip(560, 110, response, true, 82, peach)}
        </>
      );
    }
    case 'sample-wave': {
      const path = (freq: number) =>
        curve(
          241,
          (i) => 34 + i * 2.4,
          (i) => 111 - 72 * wave(freq, i / 240),
        );
      return (
        <>
          <L path="M34 111H614" c={line} />
          <L path={path(5)} c={blue} w={3.5} />
          <L path={path(alias(n))} c={peach} w={3} dash />
          {range(n + 1).map((i) => (
            <g key={i}>{dot(34 + (i / n) * 576, 111 - 72 * wave(5, i / n), ink, 5.8)}</g>
          ))}
          {label(201, 219, '5 Hz', blue)}
          {label(415, 219, `${alias(n)} Hz`, 'var(--orange-text)')}
        </>
      );
    }
    case 'noise':
      return (
        <>
          <Heat values={shape} x={74} y={14} />
          <L path="M274 100h76m-12-10 12 10-12 10" c={peach} w={4} />
          <Heat values={noisy(n)} x={386} y={14} />
          {label(157, 217, zh ? '原图' : 'Signal')}
          {label(472, 217, zh ? '加噪结果' : 'Noisy sample')}
        </>
      );
    case 'distance': {
      const { scores, which } = nearestAngle(n);
      return (
        <>
          <L path="M67 9V208H287" c={line} />
          {candidates.concat(n).map((u, i) => {
            const x = 67 + 178 * cos(u),
              y = 208 - 178 * cos(90 - u);
            return (
              <g key={i}>
                <L path={`M67 208L${x} ${y}`} c={i === 3 ? peach : blue} w={i === 3 ? 4 : 1.8} />
                {dot(x, y, i === 3 ? peach : blue, i === which ? 10 : 6)}
                {i < 3 && label(x + 21, y + 2, 'ABC'[i])}
              </g>
            );
          })}
          {scores.map((s, i) => (
            <g key={i}>{chip(463, 51 + 62 * i, 'ABC'[i] + '   ' + f(s, 3), which === i, 176)}</g>
          ))}
        </>
      );
    }
    case 'route':
      return (
        <>
          <L path="M101 114L319 45 537 114" c={n + 2 <= 7 ? blue : line} w={4} />
          <L path="M101 114L319 187 537 114" c={n + 2 >= 7 ? blue : line} w={4} />
          {chip(101, 114, zh ? '起点' : 'Start', true, 112)}
          {chip(537, 114, zh ? '终点' : 'Goal', true, 112, peach)}
          {chip(319, 45, 'A', n + 2 <= 7, 65)}
          {chip(319, 187, 'B', n + 2 >= 7, 65)}
          {label(204, 62, n)}
          {label(429, 62, 2)}
          {label(204, 182, 3)}
          {label(429, 182, 4)}
        </>
      );
    case 'reward':
      return (
        <Bars
          data={[4, 8 * n ** 3]}
          labels={zh ? ['立刻拿 4', '三步后拿 8'] : ['4 now', '8 later']}
          max={8}
          winner={8 * n ** 3 > 4 ? 1 : 0}
          fmt={(s) => String(f(s, 3))}
        />
      );
    case 'control': {
      const p = feedback(n);
      return (
        <>
          <L path="M35 115H587" c={peach} dash w={3} />
          <L
            path={curve(
              9,
              (i) => 40 + 68 * i,
              (i) => 202 - p[i]! * 87,
            )}
            c={blue}
            w={3}
          />
          {p.map((v, i) => (
            <g key={i}>{dot(40 + 68 * i, 202 - v * 87, blue, 5.8)}</g>
          ))}
          {label(612, 121, 1)}
          {label(612, 207, 0)}
        </>
      );
    }
    case 'gene':
      return (
        <>
          {[...parents, child(n)].map((bits, i) => (
            <g key={i}>
              {label(75, 45 + 75 * i, i < 2 ? 'AB'[i] : zh ? '子代' : 'Child')}
              {[...bits].map((bit, j) => (
                <g key={j}>
                  {chip(
                    175 + 57 * j,
                    39 + 75 * i,
                    bit,
                    true,
                    47,
                    (i === 2 ? j < n : i === 0) ? blue : peach,
                  )}
                </g>
              ))}
            </g>
          ))}
          <L path={`M${146 + n * 57} 8v213`} c={ink} dash />
        </>
      );
    case 'cache':
      return (
        <Bars
          labels={['MHA · 8', 'GQA · 2', 'MQA · 1']}
          data={data}
          max={data[0]}
          fmt={formatBytes}
        />
      );
    case 'tool':
      return (
        <>
          {range(6).map((i) => (
            <g key={i} opacity={i < n ? 1 : 0.28}>
              <rect
                x={35 + 99 * i}
                y={188 - 153 * 0.5 ** i}
                width={78}
                height={153 * 0.5 ** i}
                rx={3}
                fill={blue}
              />
              {label(74 + 99 * i, 175 - 153 * 0.5 ** i, pct(0.5 ** i), ink, 16)}
              {label(74 + 99 * i, 215, i + 1)}
            </g>
          ))}
        </>
      );
    case 'batch':
      return (
        <>
          {label(
            316,
            32,
            zh ? '假设固定开销 4 ms，每项再花 1 ms' : '4 ms setup, then 1 ms per item',
          )}
          <rect x={25} y={81} height={58} width={190} rx={5} fill={peach} />
          {label(120, 116, '4 ms', 'var(--panel)')}
          {range(8).map((i) => (
            <g key={i}>
              <rect
                x={222 + i * 49}
                y={81}
                height={58}
                width={44}
                rx={5}
                fill={i < n ? blue : ice}
              />
              {i < n && label(244 + i * 49, 116, i + 1, 'var(--on-fill)')}
            </g>
          ))}
          {label(
            319,
            191,
            `${capacity(n).duration} ms  →  ${f(capacity(n).throughput, 1)} ${zh ? '项/秒' : 'items/s'}`,
            ink,
            24,
          )}
        </>
      );
    case 'budget':
      return (
        <>
          <L path="M45 17V198H585" c={line} />
          <L
            path={curve(
              150,
              (i) => 60 + i * 3.36,
              (i) => 198 - 170 / (1 + (i * 15) / 149),
            )}
            c={blue}
            w={4}
          />
          {dot(60 + (((n - 1) * 149) / 15) * 3.36, 198 - 170 / n, peach, 9)}
          {label(361, 65, `${n}B × ${f(128 / n, 1)}B`, ink, 26)}
          {label(360, 101, zh ? '参数量 × 词元数' : 'parameters × tokens')}
          {label(301, 221, zh ? '参数量增加 →' : 'More parameters →', ink, 17)}
        </>
      );
    case 'logic':
      return (
        <>
          {['0 + 0', '0 + 1', '1 + 0', '1 + 1'].map((s, i) => (
            <g key={i}>
              {chip(99 + i * 147, 45, s, false, 114)}
              <L path={`M${99 + i * 147} 70v33`} c={line} />
              {label(99 + i * 147, 127, `≥ ${n} ?`)}
              {chip(99 + i * 147, 178, data[i], !!data[i], 80)}
            </g>
          ))}
        </>
      );
    case 'forecast':
      return (
        <>
          {historyDemand.concat(actual).map((s, i) => (
            <g key={i}>
              <rect
                x={33 + i * 100}
                y={197 - s * 7}
                height={s * 7}
                width={65}
                rx={5}
                fill={i === 5 ? peach : i >= 5 - n ? blue : 'var(--blue-mid)'}
              />
              {label(65 + i * 100, 185 - s * 7, s)}
              {label(65 + i * 100, 220, zh ? '第' + (i + 1) + '天' : 'Day ' + (i + 1), ink, 16)}
            </g>
          ))}
          <L path={`M${533 - n * 100} ${197 - forecast(n) * 7}H611`} c={ink} dash w={3} />
        </>
      );
    case 'confound': {
      const { a, b } = mixedRate(n);
      return <Bars data={[a, b]} labels={['A', 'B']} winner={b > a ? 1 : 0} />;
    }
    case 'fair':
      return (
        <>
          {negatives.map((set, i) => (
            <g key={i}>
              {label(42, 74 + 85 * i, 'AB'[i])}
              {set.map((s, j) => (
                <g key={j}>{chip(95 + 46 * j, 68 + 85 * i, s, s >= n, 40, peach)}</g>
              ))}
              {label(578, 74 + 85 * i, pct(data[i]!))}
            </g>
          ))}
        </>
      );
  }
}
export function QuestionPlot(props: ExampleProps & { detailed?: boolean }) {
  if (props.id === 'network' && props.detailed) return <Forward {...props} />;
  return (
    <svg viewBox="0 0 640 230" aria-hidden="true" className="sample-plot">
      <Panel {...props} />
    </svg>
  );
}

export function MiniCaption({ id, n, zh }: ExampleProps) {
  const say = (en: string, cn: string) => (zh ? cn : en);
  switch (id) {
    case 'momentum': {
      const v = velocity(n).speeds.at(-1)!;
      return say(
        `Read left to right. Each bar is the new gradient. The orange line keeps β times the previous velocity and adds the gradient. Starting at zero, the last velocity is ${f(v, 4)}. A rate of 0.1 moves the weight by ${f(-0.1 * v, 5)}.`,
        `从左到右，柱子是新梯度，橙线是速度。保留上次速度的 β 倍，再加上新梯度。从 0 开始，末次速度为 ${f(v, 4)}，学习率 0.1 时权重改变 ${f(-0.1 * v, 5)}。`,
      );
    }
    case 'boxes': {
      const r = suppress(n);
      return say(
        `Intersection over union is ${r.intersection} / ${r.union} = ${pct(r.iou)}. Both detections have the same class. Drop the weaker one only above 50% overlap by this measure. Try offset 4. A crowded scene could hide two real objects.`,
        `交集面积除以并集面积为 ${r.intersection} / ${r.union} = ${pct(r.iou)}。两个框预测同一类别。这里严格超过 50% 才删除低分框。试试偏移 4。在拥挤场景中，两个框也可能各自圈住一个真实物体。`,
      );
    }
    case 'smooth':
      return say(
        `After “red” we saw ball five times, car three times and hat zero times. Add ${n} to each count. The probability of hat becomes ${n} / ${f(8 + 3 * n)} = ${pct(smoothed(n)[2]!)}. Its share has to come from somewhere.`,
        `red 后接 ball 有 5 次，car 有 3 次，hat 有 0 次。各加 ${n} 次，hat 的概率变为 ${n} / ${f(8 + 3 * n)} = ${pct(smoothed(n)[2]!)}。试着找出它的份额是从哪里来的。`,
      );
    case 'cutoff': {
      const r = cut(n);
      return say(
        `Flag everything to the right of the line. A check mark means a true match. You catch ${r.hits}, miss ${r.missed} and raise ${r.falseAlarm} false alarms. Precision counts hits among flags, recall counts hits among all five matches.`,
        `提示线右侧的全部样本，勾表示真正匹配。命中 ${r.hits} 个，漏掉 ${r.missed} 个，误报 ${r.falseAlarm} 个。精确率看命中占所有提示的比例，召回率看命中占全部 5 个匹配的比例。`,
      );
    }
    case 'network': {
      const { gradient, p, loss } = smallNetwork(n);
      return say(
        `With a target of 1, the prediction is ${f(p, 3)} and the squared error divided by two is ${f(loss, 4)}. The loss slope for w is ${f(gradient, 4)}. ${gradient < 0 ? 'Nudge w up to reduce the error.' : 'The top ReLU is off or at its corner. Its chosen slope is zero.'}`,
        `目标为 1，预测为 ${f(p, 3)}，误差平方的一半是 ${f(loss, 4)}。损失对 w 的斜率为 ${f(gradient, 4)}。${gradient < 0 ? '把 w 往上调一点，损失会减小。' : '最上面的 ReLU 已关闭或恰在拐点，这里取斜率为 0。'}`,
      );
    }
    case 'overshoot':
      return say(
        `For loss w² each update multiplies w by 1 − 2 × ${n}. Three steps take −1 to ${f(walkSlope(n, 3).at(-1)!, 3)}. Try 0.5, then 1 and 1.1. Crossing zero and diverging are different things.`,
        `损失为 w²，每次更新把 w 乘以 1 − 2 × ${n}。三步后从 −1 走到 ${f(walkSlope(n, 3).at(-1)!, 3)}。试试 0.5、1 和 1.1。跨过零点后，距离可能缩小，也可能越走越远。`,
      );
    case 'loop': {
      const arr = [2, 3, 5, 4, 6].slice(0, n);
      return say(
        `After ${n} turns, total = ${arr.join(' + ') || 0} = ${arr.reduce((a, b) => a + b, 0)}. Each pass adds the current item exactly once.`,
        `走过 ${n} 轮，total = ${arr.join(' + ') || 0} = ${arr.reduce((a, b) => a + b, 0)}。每轮只加上当前那一项。`,
      );
    }
    case 'matrix':
      return say(
        `The top row adds ${n} times the height to x. The point (1, 1) lands at (${f(1 + n)}, 1). Points at height zero stay put.`,
        `第一行让横坐标加上纵坐标的 ${n} 倍。(1, 1) 移到 (${f(1 + n)}, 1)。高度为零的点留在原地。`,
      );
    case 'slope':
      return say(
        `The blue curve is y = x². Near x = ${n}, a tiny step right changes y by about ${f(2 * n)} times the step. That multiplier is the derivative.`,
        `蓝线是 y = x²。在 x = ${n} 附近向右挪一小步，y 的改变量约为步长的 ${f(2 * n)} 倍。这个倍数就是导数。`,
      );
    case 'base': {
      const { tp, fp, posterior } = flags(n);
      return say(
        `A filter finds 90% of matching files and flags 10% of other files. Of ${tp + fp} flags, ${tp} are real matches (${pct(posterior)}). The mix of files changes the answer.`,
        `筛选器能找到 90% 的匹配文件，也会误报 10% 的其他文件。${tp + fp} 次提示中有 ${tp} 次真匹配，占 ${pct(posterior)}。文件构成会影响这个比例。`,
      );
    }
    case 'fit': {
      const fit = bendyFit(n);
      return say(
        `Fit daily cup sales to temperature. The curve misses by ${f(fit.train)} cups on blue training days and ${f(fit.test)} on orange held-out days, on average. Compare degrees 1 and 6.`,
        `用气温预测销量。蓝色训练日平均差 ${f(fit.train)} 杯，橙色验证日平均差 ${f(fit.test)} 杯。把次数从 1 调到 6 看看。`,
      );
    }
    case 'tree':
      return say(
        `A drink stand uses one rule. Below 20°C stock 40 cups, otherwise stock 80. Today’s answer is ${n < 20 ? 40 : 80}. At exactly 20°C, which branch wins?`,
        `冷饮摊的规则是低于 20°C 备 40 杯，否则备 80 杯。今天备 ${n < 20 ? 40 : 80} 杯。恰好 20°C 走哪条路？`,
      );
    case 'attention':
      return say(
        `The last word mixes all four values. Softmax turns scores [0, ${n}, 0.5, 1] into shares. “cat” gets ${pct(questionValue(id, n)[1]!)}. Its gain comes out of the other three shares.`,
        `最后一个词把四份内容混在一起。softmax 把 [0, ${n}, 0.5, 1] 变成比例，cat 占 ${pct(questionValue(id, n)[1]!)}。它多拿一份，其他词就要少分一点。`,
      );
    case 'memory':
      return say(
        `Start with a signal of 1. Keeping ${pct(n)} at each step leaves ${pct(n ** 5)} after five steps. This one-number recurrence isolates the effect of repeated multiplication.`,
        `初始信号为 1，每一步保留 ${pct(n)}，五步后只剩 ${pct(n ** 5)}。这个单数值循环演示的是反复相乘的效果。`,
      );
    case 'sample':
      return say(
        `Divide scores [2, 1, 0.5, 0] by ${n}, then apply softmax. “away” now gets ${pct(questionValue(id, n)[0]!)}. Turn up the temperature to spread probability to other endings.`,
        `将分数 [2, 1, 0.5, 0] 除以 ${n} 再做 softmax，away 占 ${pct(questionValue(id, n)[0]!)}。提高温度，其他结尾的机会也会上升。`,
      );
    case 'retrieve': {
      const r = retrievalAt(n);
      return say(
        `Of ${n} results, ${r.relevant} are relevant. Precision is ${pct(r.precision)}. You recovered ${pct(r.recall)} of the three relevant documents. Watch the two numbers move at different rates.`,
        `前 ${n} 条里有 ${r.relevant} 条相关，精确率 ${pct(r.precision)}。全部 3 条相关文档里找回了 ${pct(r.recall)}。注意两个比例的变化。`,
      );
    }
    case 'edge':
      return say(
        `Add the right column and subtract the left, using blue = 1 and pale = 0. The response is ${edgeSignal(n).response}. A uniform patch gives zero.`,
        `蓝色记 1，浅色记 0。右列求和减去左列求和，结果是 ${edgeSignal(n).response}。颜色一致的地方结果为零。`,
      );
    case 'sample-wave':
      return say(
        `The dots sample a 5 Hz cosine ${n} times a second. The lowest matching frequency is ${alias(n)} Hz. Try rates below and above 10. This ambiguity is aliasing.`,
        `每秒取 ${n} 个点记录 5 Hz 余弦波。穿过全部采样点的最低非负余弦频率是 ${alias(n)} Hz。把采样率调到 10 以下，再调到 10 以上，观察混叠。`,
      );
    case 'noise':
      return say(
        `Keep the same noise pattern. Mix the shape with weights √${f(1 - n)} for the image and √${n} for the noise. This shows the forward corruption step. A generator still needs a learned reverse process.`,
        `固定噪声图样。原图乘 √${f(1 - n)}，噪声乘 √${n}，再相加。这里演示前向加噪。要生成图像，还得学会逆向去噪。`,
      );
    case 'distance':
      return say(
        `Represent each picture as a unit arrow. The orange query points closest to ${'ABC'[nearestAngle(n).which]} by cosine similarity. Changing direction can change the nearest match.`,
        `把每张图表示成单位箭头。按余弦相似度，橙色查询最接近 ${'ABC'[nearestAngle(n).which]}。转动方向，最近邻也可能换人。`,
      );
    case 'route':
      return say(
        `The upper route costs ${n} + 2. The lower route costs 3 + 4. The cheapest cost is ${Math.min(n + 2, 7)}. A search algorithm has to discover that route as it explores.`,
        `上路代价 ${n} + 2，下路代价 3 + 4。最低代价为 ${Math.min(n + 2, 7)}。搜索算法要边探索边找出这条路。`,
      );
    case 'reward':
      return say(
        `Compare 4 now with 8 three steps later. At this discount the delayed reward is worth 8 × ${n}³ = ${f(8 * n ** 3, 3)} today.`,
        `现在拿 4，或三步后拿 8。按这个折扣，后者折到今天值 8 × ${n}³ = ${f(8 * n ** 3, 3)}。`,
      );
    case 'control':
      return say(
        `The target is 1. Each step moves ${n} times the remaining error. At step 8 the position is ${f(feedback(n).at(-1)!, 4)}. This idealized controller has no delay or inertia.`,
        `目标是 1。每一步移动剩余误差的 ${n} 倍，第 8 步的位置是 ${f(feedback(n).at(-1)!, 4)}。这个简化模型忽略了延迟和惯性。`,
      );
    case 'gene':
      return say(
        `Take the first ${n} bits from A and the rest from B. Score one point per 1. Both parents scored 4, the child scores ${child(n).split('1').length - 1}. Try a cut after bit four.`,
        `前 ${n} 位来自 A，其余来自 B。每个 1 得一分。双亲各得 4 分，子代得 ${child(n).split('1').length - 1} 分。试试在第 4 位后切开。`,
      );
    case 'cache':
      return say(
        `At ${formatNumber(2 ** n)} tokens with eight layers, 64 numbers per head and two bytes per number, two shared KV heads use ${formatBytes(questionValue(id, n)[1]!)}. Doubling context doubles this payload.`,
        `${formatNumber(2 ** n)} 个词元，8 层，每头 64 个数，每个数占 2 字节。用两组键值头占 ${formatBytes(questionValue(id, n)[1]!)}。上下文翻倍，缓存也会翻倍。`,
      );
    case 'tool':
      return say(
        `Each independent read has a 50% chance of working. Stop on success or after ${n} tries. Success reaches ${pct(attempts(n).success)} with ${f(attempts(n).expected, 3)} attempts on average. Bars show the chance of reaching each try.`,
        `假定每次只读请求相互独立，各有一半机会成功。成功就停，最多 ${n} 次。成功率 ${pct(attempts(n).success)}，平均尝试 ${f(attempts(n).expected, 3)} 次。柱高是走到这次尝试的概率。`,
      );
    case 'batch':
      return say(
        `Here ${n} items share one setup. Processing takes ${capacity(n).duration} ms. Larger batches can raise throughput while requests wait longer to be collected. This example excludes that wait.`,
        `${n} 项共用一次准备工作，处理耗时 ${capacity(n).duration} 毫秒。批量变大可能提高吞吐量，也可能要等更久才能凑齐。图中没算这段等待。`,
      );
    case 'budget':
      return say(
        `Hold a toy compute budget proportional to parameters × training tokens fixed. At ${n} billion parameters you get about ${f(128 / n, 1)} billion tokens. The curve shows what fits. Choosing a winner takes experiments.`,
        `假定计算预算与参数量乘训练词元数成正比。预算固定，${n * 10} 亿个参数可配约 ${f(1280 / n, 1)} 亿个词元。这条曲线只表示负担得起的组合。`,
      );
    case 'logic':
      return say(
        `Add the two bits. Fire when their sum reaches ${n}. A threshold of 2 fires only for two ones. Try 1 to turn this simplified threshold unit into OR.`,
        `两个输入相加，总和达到 ${n} 就触发。阈值为 2 时，只有两个输入都是 1 才触发。调到 1，这个简化单元就变成逻辑或。`,
      );
    case 'forecast':
      return say(
        `Average the last ${n} blue days. The forecast is ${f(forecast(n))}, missing day six by ${f(Math.abs(actual - forecast(n)))}. Keep day six out of the average when scoring it.`,
        `取前 ${n} 个蓝色日子的平均值，预测为 ${f(forecast(n))}，与第六天差 ${f(Math.abs(actual - forecast(n)))}。预测第六天时不能把当天销量算进去。`,
      );
    case 'confound':
      return say(
        `B scores 95% on easy cases and 55% on hard ones. A scores 90% and 50% with 40% hard cases. At ${n}% hard cases B scores ${pct(mixedRate(n).b)} overall. Compare both at 40%.`,
        `B 在简单题和难题上分别答对 95% 和 55%。A 为 90% 和 50%，难题占 40%。B 的难题占 ${n}% 时，总分是 ${pct(mixedRate(n).b)}。把两组难题都调到 40% 再比较。`,
      );
    case 'fair':
      return say(
        `Both groups have ten actual negatives. Flag scores ≥ ${n}. The false alarm rates are ${pct(dataPair(n)[0]!)} and ${pct(dataPair(n)[1]!)}. These rows alone tell us nothing about missed positives.`,
        `两组各有 10 个真实负例。分数达到 ${n} 就报警，误报率分别为 ${pct(dataPair(n)[0]!)} 和 ${pct(dataPair(n)[1]!)}。仅凭这些行无法知道漏掉了多少正例。`,
      );
  }
}
function dataPair(n: number) {
  return questionValue('fair', n);
}

// The same 2 → 3 → 1 calculation at a larger scale, with all nine weights.
function Forward({ n, zh }: ExampleProps) {
  const { hidden, p } = smallNetwork(n);
  const point = (x: number, y: number, r: number, name: string, v: number) => (
    <g>
      <circle cx={x} cy={y} r={r} fill={bg} stroke={blue} strokeWidth={1.6} />
      {label(x, y - 4, name, ink, 18)}
      {label(x, y + 16, f(v, 3), ink, 16)}
    </g>
  );
  const edge = (
    x: number,
    y: number,
    X: number,
    Y: number,
    w: number,
    k: string,
    important = false,
  ) => {
    const a = Math.atan2(Y - y, X - x),
      end = X === 680 ? 40 : 33;
    const x1 = f(X - end * Math.cos(a)),
      y1 = f(Y - end * Math.sin(a));
    const color = w >= 0 ? blue : peach;
    const dx = X - x,
      dy = Y - y;
    const t = x === 88 ? 0.267 : 0.52;
    const tx = f(x + t * dx),
      ty = f(y + t * dy);
    return (
      <g key={k}>
        <L path={`M${x} ${y}L${x1} ${y1}`} c={color} w={important ? 4.2 : 1.7} />
        <path
          transform={`translate(${x1} ${y1}) rotate(${f((a * 180) / Math.PI)})`}
          d="M1 0L-10 5V-5Z"
          fill={color}
        />
        <rect
          x={tx - (important ? 51 : 23)}
          y={ty - 9.8}
          width={important ? 102 : 46}
          height="19.6"
          fill={bg}
          rx={5}
        />
        {label(
          tx,
          ty + 5.6,
          (important ? 'w = ' : '') + f(w),
          w >= 0 ? 'var(--blue-strong)' : 'var(--orange-text)',
          important ? 18 : 16,
        )}
      </g>
    );
  };
  return (
    <svg viewBox="0 0 772 252" className="sample-plot forward-plot" aria-hidden="true">
      {inputs.map((_, i) =>
        hidden.map((_, j) =>
          edge(
            88,
            62 + i * 128,
            364,
            42 + j * 84,
            !i && !j ? n : weights[j]![i]!,
            i + '-' + j,
            !i && !j,
          ),
        ),
      )}
      {links.map((w, j) => edge(364, 42 + j * 84, 680, 126, w, 'y' + j))}
      {inputs.map((v, i) => (
        <g key={i}>{point(88, 62 + i * 128, 33, 'x' + '₁₂'[i]!, v)}</g>
      ))}
      {hidden.map((v, i) => (
        <g key={i}>{point(364, 42 + i * 84, 33, 'h' + '₁₂₃'[i]!, v)}</g>
      ))}
      {point(680, 126, 40, zh ? '预测' : 'ŷ', p)}
      {label(680, 196, zh ? '目标 1' : 'Target 1', 'var(--muted)', 16)}
    </svg>
  );
}

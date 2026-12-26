import { memo, useId, type CSSProperties } from 'react';
import type { Grid, Seen } from '../../lib/shape-cnn';
import { stages, stageTop, type Pick } from '../../lib/vision-study';

const tones = ['#79b9ff', '#15dcff', '#af83ff', '#32ffd9', '#ffb341'];
const geometry = [
  { mid: 88, w: 128, spread: 0 },
  { mid: 284, w: 113, spread: 10.2 },
  { mid: 477, w: 91, spread: 10 },
  { mid: 645, w: 72, spread: 7 },
  { mid: 786, w: 54, spread: 6.8 },
];
const fields = (i: number, n: number) => {
  const { w, mid, spread } = geometry[i]!;
  const x = mid - w / 2 + ((n - 1) * spread) / 2;
  const h = w * 1.28;
  const y = 141 - h / 2 + 0.21 * w + (n - 1) * spread * 0.11;
  return { w, h, x, y, spread };
};
/** Quantize brightness only for painting. Each of the stacked maps comes from
 * this forward pass. Paths combine cells of the same intensity in one layer. */
const Plate = memo(function Plate({
  g,
  top,
  tone,
  fill,
  primary,
}: {
  g: Grid;
  top: number;
  tone: string;
  fill: string;
  primary: boolean;
}) {
  const paths = Array<string>(12).fill('');
  g.v.forEach((v, i) => {
    const b = Math.min(11, Math.round(Math.sqrt(v / top) * 11));
    if (b) paths[b] += `M${i % g.size} ${Math.floor(i / g.size)}h1v1h-1Z`;
  });
  return (
    <>
      <rect
        x="0"
        y="0"
        width={g.size}
        height={g.size}
        fill={fill}
        strokeWidth={primary ? 2.25 : 1.2}
        vectorEffect="non-scaling-stroke"
        stroke={tone}
        rx={g.size * 0.035}
        className={primary ? 'cv-face' : 'cv-glass'}
      />
      {paths.map(
        (d, i) =>
          d && (
            <path
              key={i}
              d={d}
              opacity={(i / 11) * (primary ? 1 : 0.5)}
              fill={i >= 9 ? 'white' : tone}
            />
          ),
      )}
      {primary && (
        <path
          d={Array.from(
            { length: g.size - 1 },
            (_, i) => `M0 ${i + 1}h${g.size}M${i + 1} 0v${g.size}`,
          ).join('')}
          fill="none"
          stroke={tone}
          opacity=".3"
          vectorEffect="non-scaling-stroke"
          strokeWidth=".62"
        />
      )}
    </>
  );
});

const xy = (i: number, n: number, size: number, r: number, c: number) => {
  const { w, h, x, y } = fields(i, n);
  return [x + (w * c) / size, y + (h * r) / size - (0.42 * w * c) / size] as const;
};
function windowOn(i: number, group: Grid[], r: number, c: number, width: number) {
  const cell = (a: number, b: number) => xy(i, group.length, group[0]!.size, r + a, c + b);
  return [cell(0, 0), cell(0, width), cell(width, width), cell(width, 0)] as const;
}
export default function FeatureStack({
  input,
  seen,
  pick,
  zh,
  choose,
}: {
  input: Grid;
  seen: Seen;
  pick: Pick;
  zh: boolean;
  choose: (n: number) => void;
}) {
  const id = useId().replaceAll(':', '');
  const groups = [[input], seen.maps1, seen.pool1, seen.maps2, seen.pool2];
  const step = stages.indexOf(pick.stage);
  const focus = step + 1;
  const pool = step === 1 || step === 3;
  const from =
    step < 4
      ? windowOn(
          step,
          groups[step]!,
          pick.r * (pool ? 2 : 1),
          pick.c * (pool ? 2 : 1),
          pool ? 2 : 3,
        )
      : undefined;
  const to = step < 4 ? windowOn(focus, groups[focus]!, pick.r, pick.c, 1) : undefined;
  const words = zh
    ? ['输入', '卷积 1', '池化 1', '卷积 2', '池化 2']
    : ['Input', 'Conv 1', 'Pool 1', 'Conv 2', 'Pool 2'];
  const labels = groups.map(
    (g, i) => words[i] + ' · ' + g.length + ' × ' + g[0]!.size + ' × ' + g[0]!.size,
  );
  return (
    <>
      <svg className="cv-stack" viewBox="0 0 865 306" role="img" aria-label={labels.join(', ')}>
        <defs>
          {tones.map((tone, i) => (
            <linearGradient id={id + '-cv' + i} key={tone} x1=".07" y1=".01" x2=".69" y2="1">
              <stop stopColor={tone} stopOpacity=".65" />
              <stop offset=".14" stopColor="#123968" stopOpacity=".95" />
              <stop offset=".54" stopColor="#0a1d47" stopOpacity=".97" />
              <stop offset="1" stopColor={tone} stopOpacity=".55" />
            </linearGradient>
          ))}
        </defs>
        <g opacity=".38" fill="none" stroke="#3460b5" strokeWidth="1">
          {Array.from({ length: 22 }, (_, i) => (
            <path key={i} d={`M${i * 50 - 76} 197l${(i - 10.5) * 17} 116`} />
          ))}
          {[197, 210, 226, 247, 273, 304].map((y) => (
            <path key={y} d={'M0 ' + y + 'h865'} />
          ))}
        </g>
        {groups.map((maps, i) => {
          const tone = tones[i]!;
          const { x, y, w, h, spread } = fields(i, maps.length);
          const size = maps[0]!.size,
            top = i === 0 ? 1 : stageTop(maps);
          const front =
            focus === i || (pool && step === i)
              ? pick.map
              : maps.reduce(
                  (best, g, j) =>
                    g.v.reduce((a, b) => a + b, 0) > maps[best]!.v.reduce((a, b) => a + b, 0)
                      ? j
                      : best,
                  0,
                );
          const order = maps
            .map((_, j) => j)
            .filter((j) => j !== front)
            .concat(front);
          const name = words[i]!;
          return (
            <g
              key={i}
              style={{ '--plane': tone } as CSSProperties}
              data-selected={i === focus || (step === 4 && i === 4)}
              className="cv-group"
              onClick={() => choose(Math.max(0, i - 1))}
            >
              <title>
                {labels[i] + ' · ' + (zh ? '最前面是通道 ' : 'front channel ') + (front + 1)}
              </title>
              <ellipse
                cx={geometry[i]!.mid}
                cy={142 + h * 0.63}
                rx={w * 0.65}
                ry="9"
                fill={tone}
                opacity=".22"
                style={{ filter: 'blur(8px)' }}
              />
              {order.map((j, n) => {
                const shift = (maps.length - 1 - n) * spread;
                return (
                  <g
                    key={j}
                    transform={`matrix(${w / size} ${(-0.42 * w) / size} 0 ${h / size} ${x - shift} ${y - shift * 0.22})`}
                  >
                    <Plate
                      g={maps[j]!}
                      top={top}
                      fill={`url(#${id}-cv${i})`}
                      tone={tone}
                      primary={j === front}
                    />
                  </g>
                );
              })}
              <g className="cv-size" transform={`translate(${geometry[i]!.mid} 278)`}>
                <rect
                  x="-65"
                  y="-18"
                  width="130"
                  height="36"
                  rx="9"
                  stroke={tone}
                  fill="#071936"
                  strokeWidth="1.5"
                />
                <text textAnchor="middle" y="7" fill="white">
                  {maps.length} × {size} × {size}
                </text>
              </g>
              <text textAnchor="middle" x={geometry[i]!.mid} y="24" className="cv-name" fill={tone}>
                {name}
              </text>
            </g>
          );
        })}
        {from && to && (
          <g className="cv-bridge" key={step}>
            {from.map(([x, y], i) => (
              <path
                key={i}
                d={`M${x} ${y} L${to[i]!.join(' ')}`}
                pathLength={100}
                fill="none"
                stroke="#ffd667"
                strokeWidth="1.25"
                opacity=".88"
              />
            ))}
            {[from, to].map((box, n) => (
              <polygon
                key={n}
                fill="#ffb50044"
                stroke="#fff4a3"
                strokeWidth="2.6"
                points={box.map((p) => p.join(',')).join(' ')}
              />
            ))}
          </g>
        )}
      </svg>
      <div className="cv-dims" aria-hidden="true">
        {groups.map((maps, i) => (
          <span key={i} style={{ color: tones[i] }}>
            {words[i]}
            <b>
              {maps.length}×{maps[0]!.size}²
            </b>
          </span>
        ))}
      </div>
    </>
  );
}

import { useId } from 'react';
import type { attend } from '../../lib/lesson-llm';
import { show } from '../../lib/lesson-math';
import { probabilityLabel } from '../../lib/sampling-strip';
import type { Locale } from '../../lib/types';
import './attention-road.css';

export const words = ['the', 'cat'];
export const vec = (v: readonly number[], d = 3) => '[' + v.map((x) => show(x, d)).join(', ') + ']';
const pc = (n: number) => (n > 0.999 ? '>99.9%' : n < 0.001 ? '<0.1%' : show(n * 100, 1) + '%');

type Row = ReturnType<typeof attend>;
interface Props {
  locale: Locale;
  a: Row;
  reader: number;
  step: number;
  scale: boolean;
  pick: number;
  setPick: (v: number) => void;
}

/** Both layout variants use the same computed values. The active stage is
 * bright; later values stay legible as a preview of where the signal goes. */
export default function AttentionRoad({ locale, a, reader, step, scale, pick, setPick }: Props) {
  const id = useId();
  const zh = locale === 'zh';
  const columns = zh
    ? ['问题 Q', '键 K', '点积', scale ? '÷ √2' : '不缩放', '权重', '值 V']
    : ['Query Q', 'Key K', 'Q · K', scale ? '÷ √2' : 'Unscaled', 'Softmax', 'Value V'];
  const x = [84, 294, 455, 598, 752, 917];
  const widths = [157, 168, 62, 96, 127, 103];
  const fill = ['#58f3ff', '#ba99ff', '#7be5ff', '#54e5ff', '#ffd666', '#72ffbc'];
  const data = [
    words[reader] + ' · ' + vec(a.q),
    a.k.map((v, i) => words[i] + ' · ' + vec(v)),
    a.scores.map((v) => show(v)),
    a.scaled.map((v) => show(v, 3)),
    a.weights.map(pc),
    a.v.map((v) => vec(v)),
  ];
  const showCell = (col: number, row: number) => {
    const values = data[col]!;
    return typeof values === 'string' ? values : values[row]!;
  };
  const wave = [0, 1, 2, 3, 4, 5];
  const label = [
    columns[0] + ' ' + data[0],
    ...[0, 1].map((i) =>
      columns
        .slice(1)
        .map((c, j) => c + ' ' + showCell(j + 1, i))
        .join(', '),
    ),
    (zh ? '混合结果' : 'Output') + ' ' + vec(a.out),
  ].join('. ');
  const track = (d: string, hue: number, active: boolean, width = 3) => (
    <g key={d} style={{ color: fill[hue] }} className="attention-signal">
      <path
        d={d}
        fill="none"
        stroke="currentColor"
        strokeWidth={width}
        markerEnd={`url(#${id}-tip${hue})`}
      />
      {active && (
        <path
          key={step + '-' + reader + '-' + d}
          d={d}
          stroke="white"
          strokeWidth={Math.min(width + 2, 6)}
          pathLength={100}
          strokeDasharray="12 110"
          strokeLinecap="round"
          className="road-current"
          fill="none"
        />
      )}
    </g>
  );
  return (
    <div className="attn-road">
      <svg className="wide-road" viewBox="0 0 1024 328" role="img" aria-label={label}>
        <defs>
          {fill.map((color, i) => (
            <g key={i}>
              <linearGradient id={id + '-glass' + i} x2="0" y2="1">
                <stop stopColor={color} />
                <stop offset=".09" stopColor={color} stopOpacity=".48" />
                <stop offset=".38" stopColor={color} stopOpacity=".11" />
                <stop offset=".71" stopColor={color} stopOpacity=".055" />
                <stop offset=".94" stopColor={color} stopOpacity=".28" />
                <stop offset="1" stopColor={color} />
              </linearGradient>
              <marker
                id={id + '-tip' + i}
                markerUnits="userSpaceOnUse"
                viewBox="0 0 12 12"
                markerWidth="13"
                markerHeight="13"
                refX="10"
                refY="6"
                orient="auto"
              >
                <path fill={color} d="M0 0 12 6 0 12 3 6Z" />
              </marker>
            </g>
          ))}
        </defs>
        {x.map((cx, i) => (
          <text className="route-head" key={i} x={cx} y={30} textAnchor="middle">
            {columns[i]}
          </text>
        ))}
        {[80, 174].map((cy, r) => (
          <g key={r} data-selected={pick === r}>
            {track(`M163 127C190 127 179 ${cy} 205 ${cy}`, 1, step === 1)}
            {track(`M379 ${cy}H418`, 2, step === 2)}
            {track(`M487 ${cy}H545`, 3, step === 3)}
            {track(`M647 ${cy}H683`, 4, step === 4)}
            {track(`M816 ${cy}H860`, 4, step >= 4, 2 + 11 * a.weights[r]!)}
            {track(
              r
                ? `M969 174Q993 174 993 203T960 234H841Q818 234 818 256`
                : `M969 80Q1014 80 1014 132V188Q1014 223 973 223H831Q808 223 808 256`,
              4,
              step === 5,
              2.4,
            )}
          </g>
        ))}
        {x.map((cx, i) =>
          (i ? [80, 174] : [127]).map((cy, j) => {
            const w = widths[i]!,
              h = i === 0 ? 113 : i === 2 ? 62 : 52;
            return (
              <g
                key={i + '-' + j}
                className="road-glass"
                style={{ color: fill[i] }}
                data-live={wave[i] === step || (i === 5 && step === 1)}
                transform={`translate(${cx} ${cy})`}
              >
                <rect
                  x={-w / 2}
                  y={-h / 2}
                  width={w}
                  height={h}
                  rx={i === 0 ? 20 : i === 2 ? 31 : 13}
                  fill="#04112a"
                />
                <rect
                  x={-w / 2}
                  y={-h / 2}
                  width={w}
                  height={h}
                  rx={i === 0 ? 20 : i === 2 ? 31 : 13}
                  stroke="currentColor"
                  strokeWidth={2.4}
                  fill={`url(#${id}-glass${i})`}
                />
                {i === 0 ? (
                  <>
                    <text y={-7} textAnchor="middle">
                      {words[reader]}
                    </text>
                    <text y={26} textAnchor="middle">
                      {vec(a.q)}
                    </text>
                  </>
                ) : (
                  <text
                    className={i === 3 || showCell(i, j).length > 11 ? 'small-num' : ''}
                    textLength={
                      showCell(i, j).length > 6 && i !== 1
                        ? w - 13
                        : showCell(i, j).length > 10
                          ? 153
                          : undefined
                    }
                    lengthAdjust="spacingAndGlyphs"
                    y={8}
                    textAnchor="middle"
                  >
                    {showCell(i, j)}
                  </text>
                )}
              </g>
            );
          }),
        )}
        <g className="attention-result">
          <rect
            x="658"
            y="260"
            width="310"
            height="55"
            rx="14"
            fill="#261f1b"
            stroke="#ffe070"
            strokeWidth="2"
          />
          <text
            x="813"
            y="296"
            textLength={vec(a.out).length > 14 ? 274 : undefined}
            lengthAdjust="spacingAndGlyphs"
            textAnchor="middle"
          >
            {zh ? '混合' : 'Mix'} {vec(a.out)}
          </text>
        </g>
        <g className="dot-math">
          <rect
            x="10"
            y="248"
            width="575"
            height="63"
            rx="14"
            fill="#071632"
            stroke="#4a95d1"
            strokeWidth="1.6"
          />
          <text x={25} y={288}>
            {words[reader]} · {words[pick]}
          </text>
          <path d="M174 257v44" stroke="#5985ac" strokeWidth="1.8" />
          <text x={375} y={288} textAnchor="middle" style={{ fontSize: 22 }}>
            {a.q[0]} × {a.k[pick]![0]} + {a.q[1]} × {a.k[pick]![1]} = {a.scores[pick]}
          </text>
        </g>
      </svg>
      <div className="narrow-road">
        <div className="tall-query">
          {columns[0]} · {data[0]}
        </div>
        {columns.slice(1).map((title, i) => (
          <div
            key={i}
            className="road-row"
            data-live={step === wave[i + 1]}
            style={{ color: fill[i + 1] }}
          >
            <span>{title}</span>
            <b>{showCell(i + 1, 0)}</b>
            <b>{showCell(i + 1, 1)}</b>
          </div>
        ))}
        <div className="tall-query route-sum">
          {zh ? '混合结果' : 'Blend'} · {vec(a.out)}
        </div>
        <div className="dot-short">
          {words[reader]} · {words[pick]} = {a.q[0]} × {a.k[pick]![0]} + {a.q[1]} × {a.k[pick]![1]}{' '}
          = {a.scores[pick]}
        </div>
      </div>
      <div className="attention-choices">
        <span>{zh ? '看其中一条路径' : 'Inspect a path'}</span>
        {words.map((word, i) => (
          <button type="button" key={word} aria-pressed={i === pick} onClick={() => setPick(i)}>
            {word} · {probabilityLabel(a.weights[i]!)}
          </button>
        ))}
      </div>
    </div>
  );
}

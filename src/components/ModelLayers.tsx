import { useId } from 'react';
import type { HomePrediction } from '../lib/home-prediction';
import type { Locale } from '../lib/types';
import type { CSSProperties } from 'react';

/** The grid is drawn in isometric coordinates. Only the top and two exposed
 * faces are visible. The row is the query, the column is the key. */
function Plane({ weights, id }: { weights: number[][]; id: string }) {
  const n = weights.length;
  const a = 88 / n,
    b = 34 / n;
  const url = (part: string) => `url(#${id}-${part})`;
  return (
    <>
      <path d="M-88 0 0 -34 88 0 88 13 0 47 -88 13Z" fill={url('base')} stroke="var(--rim)" />
      <path d="M-88 0 0 34 88 0M0 34V47" stroke="white" fill="none" opacity=".9" />
      {Array.from({ length: n }, (_, k) => {
        const m = (k + 1) * 2 * a,
          h = (k + 1) * 2 * b;
        return (
          <path
            key={k}
            d={`M${-88 + m / 2} ${h / 2}v13 M${88 - m / 2} ${h / 2}v13`}
            stroke="#fff"
            opacity=".58"
            fill="none"
          />
        );
      })}
      {weights.map((row, r) =>
        row.map((w, c) => {
          const x = (c - r) * a,
            y = (c + r) * b - 34;
          const height = 1 + 12 * Math.sqrt(w);
          return (
            <g
              key={r + '-' + c}
              transform={`translate(${x.toFixed(2)} ${y.toFixed(2)})`}
              data-weight={w}
            >
              <path
                d={`M${-a} ${b}L0 ${b * 2} ${a} ${b}v${height}L0 ${b * 2 + height} ${-a} ${b + height}Z`}
                transform={`translate(0 -${height})`}
                fill={url('edge')}
                stroke="#fff"
                opacity={Math.min(0.95, 0.18 + Math.sqrt(w))}
              />
              <g transform={`translate(0 -${height.toFixed(2)})`}>
                <path
                  d={`M0 0l${a} ${b} -${a} ${b} -${a} -${b}Z`}
                  fill={url('top')}
                  stroke="#fff"
                  strokeWidth="1.15"
                />
                <path
                  className="weight"
                  d={`M0 0l${a} ${b} -${a} ${b} -${a} -${b}Z`}
                  fill={url('light')}
                  stroke="#fff"
                  strokeWidth="1.15"
                  opacity={Math.pow(w, 0.36)}
                />
              </g>
            </g>
          );
        }),
      )}
      <path d="M-88 10 0 44 88 10" stroke="white" opacity=".55" fill="none" />
    </>
  );
}

function Stack({ heads }: { heads: number[][][] }) {
  const id = useId().replace(/[^A-Za-z0-9]/g, '');
  return (
    <svg viewBox="0 0 204 214" fill="none" strokeLinejoin="round" aria-hidden="true">
      <defs>
        <linearGradient id={id + '-base'} x2=".95" y2=".3">
          <stop stopColor="var(--gem)" stopOpacity=".98" />
          <stop offset=".45" stopColor="var(--flash)" stopOpacity=".8" />
          <stop offset=".56" stopColor="var(--gem)" stopOpacity=".66" />
          <stop offset="1" stopColor="var(--rim)" />
        </linearGradient>
        <linearGradient id={id + '-edge'}>
          <stop stopColor="var(--rim)" />
          <stop offset=".35" stopColor="var(--gem)" />
          <stop offset=".51" stopColor="var(--flash)" />
          <stop offset="1" stopColor="var(--gem)" />
        </linearGradient>
        <linearGradient id={id + '-top'} x2=".84" y2="1">
          <stop stopColor="var(--rim)" />
          <stop offset=".55" stopColor="var(--ice)" />
          <stop offset="1" stopColor="var(--gem)" stopOpacity=".72" />
        </linearGradient>
        <linearGradient id={id + '-light'} x2=".9" y2=".4">
          <stop stopColor="var(--gem)" />
          <stop offset=".56" stopColor="var(--gem)" />
          <stop offset="1" stopColor="var(--flash)" />
        </linearGradient>
        <radialGradient id={id + '-glow'}>
          <stop stopColor="var(--gem)" stopOpacity=".55" />
          <stop offset="1" stopColor="var(--gem)" stopOpacity="0" />
        </radialGradient>
      </defs>
      <ellipse cx="102" cy="190" rx="102" ry="23" fill={`url(#${id}-glow)`} />
      {heads
        .map((_, k) => heads.length - 1 - k)
        .map((n) => (
          <g key={n} transform={`translate(102 ${52 + n * 34})`}>
            <g className="sheet" style={{ '--order': n } as CSSProperties}>
              <Plane weights={heads[n]!} id={id} />
            </g>
          </g>
        ))}
    </svg>
  );
}

/** Pieces with a leading space start a new keycap. Keep the original IDs for the handoff. */
function words(pieces: string[]) {
  const out: string[] = [];
  for (const s of pieces.slice(-7)) {
    if (!out.length || s.startsWith(' ')) out.push(s);
    else out[out.length - 1] += s;
  }
  return out;
}

function Signals() {
  return (
    <svg viewBox="0 0 100 130" aria-hidden="true" className="model-signals">
      {['M3 16 C40 16 50 48 96 12', 'M3 66H94', 'M3 114C43 84 58 128 96 114'].map((d, i) => (
        <g key={i} fill="none" strokeLinecap="round" strokeWidth={i === 1 ? 3.5 : 2.6}>
          <path
            d={d}
            stroke="var(--signal)"
            strokeDasharray={i === 1 ? undefined : '1.2 5'}
            opacity={i === 1 ? 1 : 0.74}
          />
          <path
            d={d}
            className="pulse"
            pathLength={100}
            stroke="var(--signal)"
            strokeWidth={6}
            strokeDasharray="1 101"
            strokeDashoffset={1}
          />
        </g>
      ))}
      <path
        stroke="var(--signal)"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="4"
        fill="none"
        d="M83 57 95 66 83 75"
      />
    </svg>
  );
}

export default function ModelLayers({
  sample,
  locale,
  hint,
  inspect,
}: {
  sample: HomePrediction;
  locale: Locale;
  hint: string;
  inspect: string;
}) {
  const last = words(sample.pieces);
  return (
    <div className="model-stage">
      <div className="model-tokens" aria-hidden="true">
        {last.map((s, i) => (
          <span key={i + '-' + s} title={s} lang="en">
            {s.trim() || '␣'}
          </span>
        ))}
      </div>
      <div className="stage-links">
        {sample.layers.map((heads, i) => {
          const label = locale === 'zh' ? `第 ${i + 1} 层` : `Layer ${i + 1}`;
          return (
            <a
              key={label}
              title={hint}
              aria-label={`${inspect} · ${label}`}
              href={`/${locale}/explainers/transformer/?ids=${sample.ids.join('.')}&layer=${i + 1}&k=5`}
            >
              <div className="model-stack">
                <Stack heads={heads} />
              </div>
              <span>{label}</span>
            </a>
          );
        })}
        <img
          className="model-guide"
          src="/illustrations/guide.webp"
          alt=""
          width="510"
          height="510"
          fetchPriority="high"
        />
        <div className="signal-wires" key={sample.ids.join('.')}>
          <Signals />
          <Signals />
        </div>
      </div>
    </div>
  );
}

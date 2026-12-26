import { useId } from 'react';
import { xorNet } from '../../lib/lesson-nets';
import type { Locale } from '../../lib/types';
import './xor.css';

function Chip({ x, y }: { x: number; y: number }) {
  return (
    <g transform={`translate(${x} ${y})`}>
      <rect width="39" height="32" fill="#06132a" stroke="#6b819f" strokeWidth="2" rx="4" />
      <path d="M2 2H37L33 6H6V26L2 30Z" fill="#47617c" opacity=".75" />
      {Array.from({ length: 5 }, (_, i) => (
        <path
          key={i}
          stroke="#cba76d"
          strokeWidth="3.5"
          d={`M-4 ${5 + i * 5.5}h5M38 ${5 + i * 5.5}h5M${6 + i * 6.7} -4v5M${6 + i * 6.7} 31v5`}
        />
      ))}
      <ellipse cx="10" cy="10" rx="2.3" ry="2.3" fill="#829dc5" />
    </g>
  );
}
/** Geometry is independent of the four possible calculations. All six edges
 * are visible even if the contribution on a wire is zero. */
export default function XorCircuit({
  a,
  b,
  locale,
  flip,
  step,
}: {
  a: number;
  b: number;
  locale: Locale;
  flip: (n: number) => void;
  step: number;
}) {
  const zh = locale === 'zh';
  const id = useId();
  const { h1, h2, out } = xorNet(a, b);
  const label = zh
    ? `开关 A 和 B 分别是 ${a}、${b}，中间两个数为 ${h1}、${h2}，输出 ${out}，灯${out ? '亮' : '灭'}。`
    : `Switches A and B are ${a} and ${b}. Hidden units output ${h1} and ${h2}. Output ${out}, light ${out ? 'on' : 'off'}.`;
  const ref = (key: string) => `url(#${id}-${key})`;
  const colors = ['#44eeff', '#bf99ff', '#ffc844'];
  const nodes = [
    [278, 113],
    [278, 277],
    [497, 195],
  ] as const;
  const wires = [
    { path: 'M153 113C186 113 195 113 219 113', v: a, n: 0 },
    { path: 'M153 277C194 277 179 161 225 139', v: b, n: 0 },
    { path: 'M153 113C194 113 179 229 225 251', v: a, n: 1 },
    { path: 'M153 277C186 277 195 277 219 277', v: b, n: 1 },
    { path: 'M334 113C393 113 388 165 426 173', v: h1, n: 0 },
    { path: 'M334 277C393 277 388 225 426 217', v: h2, n: 1 },
  ];
  return (
    <div className="xor-circuit" data-step={step}>
      <svg viewBox="0 0 705 391" role="img" aria-label={label}>
        <defs>
          <pattern id={id + '-dots'} width="15" height="15" patternUnits="userSpaceOnUse">
            <ellipse fill="#33aaff" opacity=".38" cx="4" cy="4" rx=".87" ry=".87" />
          </pattern>
          {colors.map((c, i) => (
            <g key={c}>
              <marker
                id={id + '-tip' + i}
                viewBox="0 0 10 10"
                refX={8}
                refY={5}
                markerWidth="5"
                markerHeight="5"
                orient="auto"
              >
                <path d="M1 1 9 5 1 9Z" fill={c} />
              </marker>
              <radialGradient id={id + '-ball' + i} cx=".5" cy=".46" r=".56">
                <stop stopColor="#020b20" stopOpacity=".95" />
                <stop offset=".63" stopColor={c} stopOpacity=".15" />
                <stop offset=".84" stopColor={c} stopOpacity=".4" />
                <stop offset=".93" stopColor={c} stopOpacity=".94" />
                <stop offset="1" stopColor="#fff" />
              </radialGradient>
            </g>
          ))}
          <linearGradient id={id + '-metal'}>
            <stop stopColor="#253452" />
            <stop offset=".25" stopColor="#d8e6f8" />
            <stop offset=".52" stopColor="#53709f" />
            <stop offset=".7" stopColor="#b1c3dd" />
            <stop offset="1" stopColor="#2e4262" />
          </linearGradient>
          <radialGradient id={id + '-lamp'} cx=".4" cy=".44" r=".58">
            <stop stopColor="#fffcd0" />
            <stop offset=".48" stopColor="#ffe166" />
            <stop offset=".85" stopColor="#f9ab0b" />
            <stop offset="1" stopColor="#fff89a" />
          </radialGradient>
          <radialGradient id={id + '-bloom'}>
            <stop stopColor="#ffa20c" stopOpacity=".7" />
            <stop offset="1" stopColor="#ffb619" stopOpacity="0" />
          </radialGradient>
        </defs>
        <rect width="705" height="391" rx="14" fill={ref('dots')} />
        {[0, 1].map((row) => (
          <g key={row} transform={row ? 'translate(705 391) scale(-1 -1)' : ''}>
            <g className="circuit-traces">
              <path d="M2 71 53 20H244L265 41H358L378 21H456L484 49H538M4 55 51 8H357L383 34H447L467 54H520" />
              <path d="M304 5H451L479 33H550M584 24H622L644 2M584 36H632L651 16H666M584 48H642L668 22" />
              <path d="M201 28H233L248 43H287M65 44H92L104 32H161" />
            </g>
            <Chip x={539} y={19} />
            <g transform="translate(16 16)">
              <ellipse rx="8" ry="8" stroke="#7b91b7" fill={ref('metal')} />
              <path d="M-3-3 3 3M3-3-3 3" stroke="#091137" strokeWidth="2" />
            </g>
            <path d="M398 47h14m5 0h9" stroke="#eec485" strokeWidth="6" />
          </g>
        ))}
        {wires.map(({ path, v, n }, i) => (
          <g
            className="xor-pin"
            key={i}
            data-live={!!v}
            data-signal={i < 4 ? 'input' : 'activation'}
            style={{ color: colors[n] }}
          >
            <path
              d={path}
              fill="none"
              stroke={colors[n]}
              strokeWidth="3"
              markerEnd={ref('tip' + n)}
            />
            {!!v && (
              <path
                key={`${a}${b}${step}`}
                d={path}
                className="pin-current"
                fill="none"
                pathLength={100}
                stroke="#fff"
                strokeWidth="4"
                strokeLinecap="round"
              />
            )}
          </g>
        ))}
        {[a, b].map((value, n) => (
          <g
            key={n}
            transform={`translate(0 ${113 + 164 * n})`}
            className="switch-value"
            data-on={!!value}
          >
            <text x="20" y="11" textAnchor="middle">
              {n ? 'B' : 'A'}
            </text>
            <rect x="111" y="-23" width="42" height="46" rx="9" />
            <text x="132" y="11" textAnchor="middle">
              {value}
            </text>
          </g>
        ))}
        {nodes.map(([x, y], i) => (
          <g
            key={i}
            transform={`translate(${x} ${y})`}
            className="xor-orb"
            style={{ color: colors[i] }}
            data-light={!![h1, h2, out][i]}
            data-tracing={step === i + 1}
          >
            <ellipse rx={i === 2 ? 68 : 53} ry={i === 2 ? 68 : 53} fill="#06152e" />
            <ellipse
              rx={i === 2 ? 68 : 53}
              ry={i === 2 ? 68 : 53}
              fill={ref('ball' + i)}
              stroke={colors[i]}
              strokeWidth="3"
            />
            <path
              d={i === 2 ? 'M-55 -28A61 61 0 0 1 35 -50' : 'M-42 -21A47 47 0 0 1 26 -39'}
              stroke="#ffffffaf"
              strokeWidth="3"
              strokeLinecap="round"
              fill="none"
            />
            {i < 2 ? (
              <text y={10} textAnchor="middle">
                {i === 0 ? 'h₁' : 'h₂'} · {[h1, h2][i]}
              </text>
            ) : (
              <>
                <text y="-15" textAnchor="middle">
                  {zh ? '输出' : 'Output'}
                </text>
                <text y="37" textAnchor="middle" className="xor-digit">
                  {out}
                </text>
              </>
            )}
          </g>
        ))}
        {[1, -2].map((weight, i) => (
          <g key={i} transform={`translate(393 ${i ? 299 : 91})`} className="wire-score">
            <rect
              x="-37"
              y="-19"
              width="74"
              height="38"
              fill="#09193b"
              stroke={colors[i]}
              strokeWidth="2"
              rx="8"
            />
            <text y="9" textAnchor="middle">
              × {weight === 1 ? '1' : '−2'}
            </text>
          </g>
        ))}
        <g transform="translate(631,182)" data-lit={!!out} className="xor-light">
          {!!out && <ellipse rx="90" ry="97" fill={ref('bloom')} />}
          <g className="rays" fill="none" stroke="#fff195" strokeWidth="6" strokeLinecap="round">
            <path d="M-46 -47l-14-15M0 -63v-22M44 -47l14-15" />
          </g>
          <path
            d="M-18 55C-17 29-39 24-39-4A39 39 0 0 1 39-4C39 24 17 29 18 55Z"
            stroke={out ? '#fffce1' : '#6692c6'}
            strokeWidth="3"
            fill={out ? ref('lamp') : '#27426894'}
          />
          <path
            d="M-28-9Q-25-30-4-31"
            stroke="#fff"
            strokeOpacity=".7"
            fill="none"
            strokeWidth="4"
            strokeLinecap="round"
          />
          <path
            d="M-5 54-16-1Q-8 13 0-2 7 13 16-1L5 54"
            fill="none"
            stroke={out ? 'white' : '#92adcf'}
            strokeWidth="3"
          />
          <rect x="-12" y="80" width="24" height="11" fill="#0f1b2f" stroke="#5b7092" rx="5" />
          {[0, 1, 2, 3].map((j) => (
            <rect
              key={j}
              x={-20 + j}
              y={50 + 8 * j}
              width={40 - 2 * j}
              height="9"
              fill={ref('metal')}
              rx="4"
            />
          ))}
        </g>
      </svg>
      {[a, b].map((value, i) => (
        <button
          key={i}
          type="button"
          className="circuit-switch"
          aria-label={zh ? `开关 ${i ? 'B' : 'A'}` : `Switch ${i ? 'B' : 'A'}`}
          aria-pressed={!!value}
          onClick={() => flip(i)}
        >
          <span aria-hidden>
            <i />
          </span>
        </button>
      ))}
    </div>
  );
}

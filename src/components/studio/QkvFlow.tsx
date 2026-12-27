import { tokens, readHead, type Lens, type Pair, type Role } from '../../lib/qkv-lens';
import { percent } from './QkvMath';

const pair = (p: Pair) => `[${p.join(', ')}]`;
export const output = (p: Pair) =>
  `[${p.map((v) => (Math.abs(v) < 0.0005 ? 0 : v).toFixed(3)).join(', ')}]`;

export function QkvFlow({
  v,
  zh,
  select,
  playing,
}: {
  v: Lens;
  zh: boolean;
  select: (r: Role, j: number) => void;
  playing: boolean;
}) {
  const {
    query: i,
    source: j,
    matrices: { Q, K, V },
    stage,
  } = v;
  const row = readHead(v)[i];
  const t = (en: string, cn: string) => (zh ? cn : en);
  const roleTitles = { Q: t('Query', '查询'), K: t('Key', '键'), V: t('Value', '值') };
  const tag = (r: Role, n: number, label: string) => ({
    type: 'button' as const,
    'aria-pressed': v.role === r && (r === 'Q' || n === j),
    'aria-label': t(
      `Edit ${roleTitles[r]} of ${tokens[n]} ${label}`,
      `修改 ${tokens[n]} 的${roleTitles[r]} ${label}`,
    ),
    onClick: () => select(r, n),
  });
  const wires = (side: 'in' | 'out') => (
    <svg
      aria-hidden="true"
      className={`qv-links qv-${side}`}
      viewBox="0 0 100 400"
      preserveAspectRatio="none"
    >
      {row.weights.map((w, n) => {
        if (!w && (side !== 'in' || stage !== 1)) return null;
        const y = n * 100 + 50,
          lead = side === 'in';
        const path = lead ? `M0 200 C44 200 50 ${y} 100 ${y}` : `M0 ${y} C50 ${y} 56 200 100 200`;
        return (
          <g key={n} className={j === n ? 'is-chosen' : ''}>
            <path
              d={path}
              vectorEffect="non-scaling-stroke"
              fill="none"
              stroke="currentColor"
              strokeWidth={lead ? 2 : 1.4 + 12 * w}
            />
            {playing && ((lead && stage === 1) || (!lead && stage === 3)) && (
              <path
                className="qv-pulse"
                d={path}
                vectorEffect="non-scaling-stroke"
                fill="none"
                stroke="white"
                strokeWidth={lead ? 2.4 : 2 + 9 * w}
              />
            )}
          </g>
        );
      })}
    </svg>
  );
  return (
    <div
      className="qv-flow"
      data-stage={stage}
      data-playing={playing}
      role="group"
      aria-label={t(
        'One attention head. Select a Q, K or V to change it.',
        '单头注意力。点选 Q、K 或 V 就能修改它。',
      )}
    >
      <strong className="qv-hq">
        <b>Q</b> {roleTitles.Q}
      </strong>
      <strong className="qv-hk">
        <b>K</b> {roleTitles.K}
      </strong>
      <strong className="qv-hw">
        {stage === 1 ? t('Dot product', '点积') : t('Weight', '权重')}
      </strong>
      <strong className="qv-hv">
        <b>V</b> {roleTitles.V}
      </strong>
      <strong className="qv-ho">{t('Result', '结果')}</strong>
      <div className="qv-q">
        <button className="qv-node" data-long={pair(Q[i]).length > 9} {...tag('Q', i, pair(Q[i]))}>
          <span lang="en">{tokens[i]}</span>
          <code>{pair(Q[i])}</code>
        </button>
      </div>
      {wires('in')}
      {tokens.map((token, n) => {
        const weight = row.weights[n],
          blocked = row.scores[n] === -Infinity;
        return (
          <div key={n} className="qv-row">
            <button
              className="qv-node qv-key"
              data-long={pair(K[n]).length > 9}
              style={{ gridRow: `calc(var(--qv-first-row, 2) + ${n})` }}
              data-selected={j === n}
              data-masked={blocked}
              {...tag('K', n, pair(K[n]))}
            >
              <span lang="en">{token}</span>
              <code>{pair(K[n])}</code>
            </button>
            <div
              className="qv-weight"
              style={{ gridRow: `calc(var(--qv-first-row, 2) + ${n})` }}
              data-masked={blocked && stage !== 1}
              data-weight={weight}
              data-dot={row.dots[n]}
              data-selected={j === n}
            >
              {stage === 1 ? (
                <>
                  <span className="qv-track qv-dot" aria-hidden="true">
                    <span
                      data-negative={row.dots[n] < 0}
                      style={{
                        width: `${(Math.abs(row.dots[n]) * 50) / Math.max(1, ...row.dots.map(Math.abs))}%`,
                      }}
                    />
                  </span>
                  <span>{row.dots[n]}</span>
                </>
              ) : (
                <>
                  <span className="qv-track" aria-hidden="true">
                    <span style={{ width: `${weight * 100}%` }} />
                  </span>
                  <span>{blocked ? t('Masked', '已遮住') : percent(weight)}</span>
                </>
              )}
            </div>
            <button
              className="qv-node qv-value"
              data-long={pair(V[n]).length > 9}
              style={{ gridRow: `calc(var(--qv-first-row, 2) + ${n})` }}
              data-selected={j === n}
              data-masked={blocked}
              {...tag('V', n, pair(V[n]))}
            >
              <code>{pair(V[n])}</code>
            </button>
          </div>
        );
      })}
      {wires('out')}
      <div className="qv-outcome">
        <code>{output(row.out)}</code>
      </div>
    </div>
  );
}

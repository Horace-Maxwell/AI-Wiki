import { useMemo, useState } from 'react';
import { runLab, type Point } from '../lib/lab-engine';
import type { LabDefinition } from '../data/labs';
import type { Locale } from '../lib/types';
const colors = ['var(--blue)', 'var(--green)', 'var(--orange-text)', 'var(--purple)', 'var(--red)'];
const format = (n: number | string) =>
  typeof n === 'number'
    ? Math.abs(n) < 1e-5 && n !== 0
      ? n.toExponential(3)
      : Number(n.toFixed(5)).toLocaleString('en-US')
    : n;
function Plot({
  points = [],
  line = [],
  locale,
}: {
  points?: Point[];
  line?: Point[];
  locale: Locale;
}) {
  const all = [...points, ...line];
  if (!all.length) return null;
  const xs = all.map((p) => p.x),
    ys = all.map((p) => p.y),
    xmin = Math.min(...xs),
    xmax = Math.max(...xs),
    ymin = Math.min(...ys),
    ymax = Math.max(...ys);
  const dx = xmax - xmin || 1,
    dy = ymax - ymin || 1;
  const x = (v: number) => 52 + ((v - xmin) / dx) * 620,
    y = (v: number) => 285 - ((v - ymin) / dy) * 245;
  return (
    <svg
      className="plot"
      viewBox="0 0 730 330"
      role="img"
      aria-label={
        locale === 'zh' ? '随参数变化的计算图' : 'Computed plot that updates with parameters'
      }
    >
      <rect x="40" y="20" width="650" height="280" fill="var(--sidebar)" rx="5" />
      {Array.from({ length: 5 }, (_, i) => (
        <g key={i}>
          <path d={`M52 ${40 + i * 61.25}H672`} stroke="var(--line)" />
          <text x="43" y={44 + i * 61.25} textAnchor="end" fill="var(--muted)" fontSize="10">
            {format(ymax - (i * dy) / 4)}
          </text>
          <text x={52 + i * 155} y="317" textAnchor="middle" fill="var(--muted)" fontSize="10">
            {format(xmin + (i * dx) / 4)}
          </text>
        </g>
      ))}
      {line.length > 1 && (
        <polyline
          points={line.map((p) => `${x(p.x)},${y(p.y)}`).join(' ')}
          fill="none"
          stroke="var(--blue)"
          strokeWidth="2.2"
          strokeLinejoin="round"
        />
      )}
      {points.map((p, i) => (
        <g key={i}>
          <circle
            cx={x(p.x)}
            cy={y(p.y)}
            r={p.label ? 5.5 : 4}
            fill={colors[(p.group ?? 0) % colors.length]}
            opacity=".85"
          >
            <title>{`${p.label ?? i}: (${format(p.x)}, ${format(p.y)})`}</title>
          </circle>
          {p.label && (
            <text x={x(p.x) + 8} y={y(p.y) - 7} fontSize="11" fill="var(--muted)">
              {p.label}
            </text>
          )}
        </g>
      ))}
    </svg>
  );
}
export default function LabRunner({ lab, locale }: { lab: LabDefinition; locale: Locale }) {
  const [a, setA] = useState(lab.a.value),
    [b, setB] = useState(lab.b.value);
  const result = useMemo(() => runLab(lab.id, a, b), [lab.id, a, b]);
  const max = Math.max(1e-12, ...(result.matrix?.flat().map(Math.abs) ?? [1]));
  return (
    <div className="lab-workspace">
      <div className="lab-controls">
        {[
          [lab.a, a, setA],
          [lab.b, b, setB],
        ].map(([config, value, setter], i) => {
          const c = config as LabDefinition['a'];
          return (
            <label key={i}>
              {c.label[locale]} <strong className="mono">{String(value)}</strong>
              <input
                type="range"
                min={c.min}
                max={c.max}
                step={c.step}
                value={value as number}
                aria-label={c.label[locale]}
                onChange={(e) => (setter as typeof setA)(Number(e.target.value))}
              />
            </label>
          );
        })}
        <button
          className="button small"
          onClick={() => {
            setA(lab.a.value);
            setB(lab.b.value);
          }}
        >
          {locale === 'zh' ? '重置实验' : 'Reset experiment'}
        </button>
      </div>
      <div className="lab-output" aria-live="polite">
        <Plot points={result.points} line={result.line} locale={locale} />
        {result.matrix && (
          <div style={{ overflowX: 'auto' }}>
            <table className="lab-matrix">
              <caption className="small muted">
                {locale === 'zh' ? '计算结果' : 'Computed values'}
              </caption>
              {result.columnLabels && (
                <thead>
                  <tr>
                    {result.rowLabels && <th></th>}
                    {result.columnLabels.map((s, i) => (
                      <th key={i}>{s}</th>
                    ))}
                  </tr>
                </thead>
              )}
              <tbody>
                {result.matrix.map((row, i) => (
                  <tr key={i}>
                    {result.rowLabels && <th>{result.rowLabels[i]}</th>}
                    {row.map((v, j) => (
                      <td
                        key={j}
                        style={{
                          background:
                            v < 0
                              ? 'var(--line)'
                              : `rgba(7,85,255,${0.06 + (0.85 * Math.abs(v)) / max})`,
                          color: v / max > 0.85 ? 'white' : 'var(--ink)',
                        }}
                      >
                        {format(v)}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        {result.steps && (
          <details open={result.steps.length < 12}>
            <summary className="small">
              {locale === 'zh' ? '推导步骤 / 输入数据' : 'Derivation steps / input data'}
            </summary>
            <ol className="mono small">
              {result.steps.map((s, i) => (
                <li key={i} style={{ overflowWrap: 'anywhere' }}>
                  {s}
                </li>
              ))}
            </ol>
          </details>
        )}
        <div className="lab-stats">
          {result.stats.map((s, i) => (
            <div className="lab-stat" key={i}>
              <strong>{format(s.value)}</strong>
              <span>{s.label[locale]}</span>
            </div>
          ))}
        </div>
      </div>
      <div className="lab-explanation">{result.note[locale]}</div>
    </div>
  );
}

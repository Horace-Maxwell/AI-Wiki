import type { CSSProperties } from 'react';
import type { Locale } from '../../lib/types';
import { pythonSpans } from '../../lib/python-highlight';
import './drink-days.css';

export function MeterCup({
  value,
  limit,
  title,
}: {
  value: number | undefined;
  limit: number;
  title: string;
}) {
  return (
    <span className="glass-cup" aria-hidden>
      <span className="glass-title">{title}</span>
      <i
        className="glass-liquid"
        data-empty={!value}
        style={{ '--level': (value ?? 0) / limit } as CSSProperties}
      />
      <i className="glass-scale" />
      <b key={value}>{value ?? '?'}</b>
    </span>
  );
}
export function PyLine({ line }: { line: string }) {
  return (
    <code className="worked-python">
      {pythonSpans(line).map(([kind, text], i) => (
        <span key={i} className={kind ? 'py-' + kind : undefined}>
          {text}
        </span>
      ))}
    </code>
  );
}
export function PyTrace({
  locale,
  lines,
  active,
  changed,
}: {
  locale: Locale;
  lines: string[];
  active: number;
  changed?: number;
}) {
  return (
    <ol
      className="day-code"
      aria-label={locale === 'zh' ? '对应的 Python 代码' : 'Matching Python lines'}
    >
      {lines.map((line, i) => (
        <li key={i} data-changed={changed === i} aria-current={i === active ? 'step' : undefined}>
          <PyLine line={line} />
        </li>
      ))}
    </ol>
  );
}

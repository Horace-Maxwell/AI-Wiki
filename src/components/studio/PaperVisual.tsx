import React from 'react';
import { drawPaper } from '../../lib/paper-pictures';
import type { Locale } from '../../lib/types';
import { readNote, type Lens, type Mark } from '../../lib/paper-picture';
/** No embedded markup or downloaded illustrations. A drawing is a sequence of
 * geometry primitives derived from this numerical case. Text is escaped by React. */
export function Picture({
  lens,
  row,
  step,
  locale,
}: {
  lens: Lens;
  row: number[];
  step: number;
  locale: Locale;
}): React.ReactElement {
  const marks = drawPaper(lens.kind, locale, row, step);
  return (
    <div className="trace-picture" data-shape={lens.kind} data-frame={step + 1}>
      <PaperDrawing key={step} marks={marks} />
      <p>{readNote(lens.notes[step]!, row)}</p>
    </div>
  );
}

// A browser and the build runtime can differ by one ulp in Math.log.
// Round SVG geometry only, keeping the data, labels and formulas untouched.
const coord = (n: number) => Number(n.toFixed(4));

export function PaperDrawing({ marks }: { marks: Mark[] }) {
  return (
    <svg aria-hidden="true" viewBox="0 0 320 160" focusable="false">
      {marks.map((m, i) => {
        const ink = 'var(--draw-' + m.tone + ')';
        const key = i + '-' + m.kind;
        switch (m.kind) {
          case 'box':
            return (
              <rect
                key={key}
                x={coord(m.x)}
                y={coord(m.y)}
                width={coord(m.w)}
                height={coord(m.h)}
                rx={coord(m.r)}
                fill={ink}
                fillOpacity={m.solid ? 1 : m.tone === 'muted' ? 0.035 : 0.1}
                stroke={m.stroke ? ink : 'none'}
                strokeWidth="1.35"
              />
            );
          case 'dot':
            return (
              <circle
                key={key}
                cx={coord(m.x)}
                cy={coord(m.y)}
                r={coord(m.r)}
                stroke={m.ring ? ink : 'var(--raised)'}
                fill={m.ring ? 'var(--raised)' : ink}
                strokeWidth={m.ring ? 2 : 1}
              />
            );
          case 'line':
            return (
              <line
                key={key}
                x1={coord(m.x)}
                y1={coord(m.y)}
                x2={coord(m.u)}
                y2={coord(m.v)}
                stroke={ink}
                strokeWidth={coord(m.weight)}
                strokeDasharray={m.dash ? '4 4' : undefined}
                strokeLinecap="round"
              />
            );
          case 'curve':
            return (
              <path
                key={key}
                d={m.d}
                stroke={ink}
                strokeWidth={coord(m.weight)}
                strokeDasharray={m.dash ? '4 4' : undefined}
                fill="none"
                strokeLinejoin="round"
                strokeLinecap="round"
              />
            );
          case 'label':
            return (
              <text
                key={key}
                x={coord(m.x)}
                y={coord(m.y)}
                fill={ink}
                dominantBaseline="central"
                textAnchor={m.align}
                fontSize={coord(m.size)}
                fontWeight={m.tone === 'muted' ? 550 : 660}
              >
                {m.value}
              </text>
            );
        }
      })}
    </svg>
  );
}

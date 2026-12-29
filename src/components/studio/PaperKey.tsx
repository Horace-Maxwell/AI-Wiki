import React from 'react';
import type { Locale } from '../../lib/types';
import type { EquationKey } from '../../data/paper-keys/types';

/** A local meaning belongs to this formula. General notation examples live
 * in a separate reader. All definitions remain readable without scripts. */
export function PaperKey({ entries, locale }: { entries: EquationKey; locale: Locale }): React.ReactElement {
  const zh = locale === 'zh';
  const heading = zh ? '公式里的字母' : 'What the letters mean';
  return (
    <details className="variable-key" id="paper-key" data-pagefind-ignore="">
      <summary>
        <span>{heading}</span>
        <span aria-hidden="true" className="key-preview" dir="ltr">
          {entries
            .slice(0, 3)
            .map(([key]) => key)
            .join('　')}
          {entries.length > 3 ? ' …' : ''}
        </span>
      </summary>
      <div className="key-choices" hidden role="group" aria-label={heading}>
        {entries.map(([key]) => (
          <button
            type="button"
            dir="ltr"
            aria-controls="paper-key-definitions"
            key={key}
            data-glyph={key}
            data-word={key.length > 1 ? '' : undefined}
          >
            {key}
          </button>
        ))}
        <button type="button" aria-controls="paper-key-definitions" data-key-all="">
          {zh ? '全部' : 'All'}
        </button>
      </div>
      <dl id="paper-key-definitions" aria-live="polite" aria-atomic="true">
        {entries.map(([key, en, cn]) => (
          <div key={key}>
            <dt dir="ltr" data-word={key.length > 1 ? '' : undefined}>
              {key}
            </dt>
            <dd>{zh ? cn : en}</dd>
          </div>
        ))}
      </dl>
    </details>
  );
}

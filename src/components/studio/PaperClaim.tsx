import React from 'react';
import type { Locale } from '../../lib/types';
import type { EvidenceCheck } from '../../data/paper-evidence/types';
import { claimFor } from '../../lib/paper-claim';

/** Server-only markup also used in the offline library. No grade is stored. */
export function PaperClaim({
  id,
  locale,
  task,
}: {
  id: string;
  locale: Locale;
  task: EvidenceCheck;
}): React.ReactElement {
  const item = claimFor(id, task, locale);
  const right = item.target ? 'B' : 'A';
  return (
    <section
      id="claim-check"
      className="paper-claim"
      aria-labelledby="claim-title"
      data-pagefind-ignore=""
      data-supports={right}
      data-yes={item.correct}
      data-no={item.miss}
    >
      <h3 id="claim-title">{item.title}</h3>
      <div className="claim-hint" id="claim-hint">
        {item.hint}
      </div>
      <div
        role="radiogroup"
        aria-labelledby="claim-title"
        aria-describedby="claim-hint"
        className="claim-choices"
      >
        {item.choices.map((text, i) => {
          const key = i ? 'B' : 'A';
          return (
            <label key={key}>
              <input type="radio" name="claim" value={key} aria-controls="claim-reason" />
              <span>
                <b>{key}</b> {text}
              </span>
            </label>
          );
        })}
      </div>
      <div role="status" data-verdict="" aria-live="polite"></div>
      <details id="claim-reason">
        <summary>{item.reference}</summary>
        <div>
          <strong>
            {item.answer} · {right}
          </strong>{' '}
          {item.reason}
        </div>
      </details>
      <button type="button" data-rethink="" hidden>
        {item.again}
      </button>
    </section>
  );
}

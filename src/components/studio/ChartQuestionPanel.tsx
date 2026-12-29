import { useEffect, useRef } from 'react';
import type { ChartQuestion } from '../../lib/paper-chart-question';
import type { Locale } from '../../lib/types';

type Props = {
  locale: Locale;
  task: ChartQuestion;
  pair: [number, number];
  onCompare?: () => void;
  offline?: boolean;
};
/** The question pair stays fixed even when the reader changes the chart. */
export function ChartQuestionPanel({ locale, task, pair, onCompare, offline = false }: Props) {
  const zh = locale === 'zh';
  const panel = useRef<HTMLDetailsElement>(null);
  useEffect(() => {
    const follow = () => {
      if (location.hash === '#compare-task' && panel.current) panel.current.open = true;
    };
    follow();
    window.addEventListener('hashchange', follow);
    return () => window.removeEventListener('hashchange', follow);
  }, []);
  const match = pair[0] === task.pair[0] && pair[1] === task.pair[1];
  const shown = zh ? '查看图中已选两行' : 'View selected rows in chart';
  const choose = zh ? '在图中比较这两行' : 'Show these rows in chart';
  return (
    <details
      className="paper-trial"
      id="compare-task"
      ref={panel}
      data-pagefind-ignore=""
      data-first={task.pair[0]}
      data-second={task.pair[1]}
      suppressHydrationWarning
    >
      <summary>
        <span>
          <span className="trial-title">{zh ? '读图练习' : 'Read the chart'}</span>
          <span className="trial-question">{task.ask}</span>
        </span>
        <svg
          width="18"
          height="18"
          viewBox="0 0 18 18"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          aria-hidden="true"
        >
          <path d="m3 6 6 6 6-6" />
        </svg>
      </summary>
      <div className="trial-guide">
        <p>{task.find}</p>
        <div className="trial-pair">
          {task.rows.map(({ name, printed, index }, i) => (
            <div className="trial-row" key={index}>
              <span>
                {i ? (zh ? '对比' : 'Compare') : zh ? '基准' : 'Reference'} · {index + 1}
              </span>
              <strong>{name}</strong>
              <b dir="ltr">{printed}</b>
            </div>
          ))}
        </div>
        <button
          type="button"
          hidden={offline}
          className="trial-load"
          data-current={match}
          data-shown={shown}
          data-choose={choose}
          onClick={onCompare}
        >
          <svg
            width="17"
            height="17"
            viewBox="0 0 20 20"
            stroke="currentColor"
            strokeWidth="1.7"
            strokeLinecap="round"
            strokeLinejoin="round"
            fill="none"
            aria-hidden="true"
          >
            <path d="M3 3v14h14M7 5h5M7 9h10M7 13h8" />
          </svg>
          <span>{match ? shown : choose}</span>
        </button>
        <details className="trial-answer">
          <summary>{zh ? '核对计算与理由' : 'Check the calculation and reasoning'}</summary>
          <div className="trial-equation">
            <span
              dir="ltr"
              role="group"
              aria-label={zh ? '对比减基准' : 'Comparison minus reference'}
              tabIndex={0}
              dangerouslySetInnerHTML={{ __html: task.formula }}
            />
            {task.unit && <span>{task.unit}</span>}
          </div>
          <p>{task.why}</p>
        </details>
      </div>
    </details>
  );
}

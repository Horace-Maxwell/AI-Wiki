import type { Locale } from '../../lib/types';
import type { PaperDemo } from '../../data/paper-experiments';
import type { PaperLabState } from '../../lib/paper-lab-url';
import { metrics } from '../../lib/change-plot';
import { pct, plotLabel } from '../../lib/plot-label';
import { studioFrame } from '../../lib/paper-pictures/studios';
import { PaperDrawing } from './PaperVisual';

type Props = {
  demo: PaperDemo;
  lang: Locale;
  state: PaperLabState;
  step: number;
  setting: string;
  select?: (step: number) => void;
};

export const studioAnswer = (kind: PaperDemo['kind'], value: number) =>
  metrics[kind].unit === 'probability' ? pct(value) : plotLabel(value);

/** One numerical reading, one drawing. The three values are also the
 * columns returned by the lesson's Python example, in the same units. */
export function StudioWalk({ demo, lang, state, step, setting, select }: Props) {
  const { kind } = demo;
  const { value, mode, focus } = state;
  const { marks, labels, note, values } = studioFrame(
    kind,
    kind === 'patch' ? 2 ** value : value,
    lang,
    step,
    mode,
    focus,
  );
  const numbers = values.map((v, i) => (i === 2 ? studioAnswer(kind, v) : plotLabel(v)));
  const zh = lang === 'zh';
  const caption = zh ? '分三步算一遍' : 'Follow the calculation';
  return (
    <div
      className="studio-walk"
      id="studio-steps"
      tabIndex={-1}
      role="group"
      aria-label={caption}
      data-stage={step + 1}
    >
      <div className="walk-title">
        <strong>{caption}</strong>
        <span>{setting}</span>
      </div>
      <div className="walk-panes">
        <ol className="numbers">
          {labels.map((label, i) => {
            const item = (
              <>
                <span className="walk-index">{i + 1}</span>
                <span>{label}</span>
                <b dir="ltr">{numbers[i]}</b>
              </>
            );
            return (
              <li key={i}>
                {select ? (
                  <button
                    type="button"
                    aria-pressed={i === step}
                    aria-controls="walk-explanation"
                    onClick={() => select(i)}
                  >
                    {item}
                  </button>
                ) : (
                  <span className="walk-static">{item}</span>
                )}
              </li>
            );
          })}
        </ol>
        <div className="trace-picture" id="walk-explanation" aria-live="polite" aria-atomic="true">
          <PaperDrawing key={step} marks={marks} />
          <p>
            <span className="walk-context">
              {step + 1} · {labels[step]} = {numbers[step]}.{' '}
            </span>
            {note}
          </p>
        </div>
      </div>
    </div>
  );
}

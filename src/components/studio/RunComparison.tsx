import React from 'react';
import type { Locale } from '../../lib/types';
import type { Review } from '../../data/research/review';
import type { PaperDemo } from '../../data/paper-experiments';
import type { preparePrediction } from '../../lib/paper-prediction';
import { comparisonFrame } from '../../lib/paper-frame';
import { derivation } from '../../lib/paper-portable';
import { PaperDrawing } from './PaperVisual';
import Formula from '../lesson/Formula';

type Props = {
  locale: Locale;
  review: Review;
  demo?: PaperDemo;
  model: ReturnType<typeof preparePrediction>;
  offline?: boolean;
};

export function CompareButton({ locale }: Pick<Props, 'locale'>): React.ReactElement {
  return (
    <button
      className="rc-open"
      type="button"
      hidden
      data-open-compare=""
      aria-haspopup="dialog"
      aria-controls="run-compare"
    >
      <svg
        width="20"
        height="20"
        aria-hidden="true"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.8"
      >
        <rect x="2" y="4" width="8" height="16" rx="2" />
        <rect x="14" y="4" width="8" height="16" rx="2" />
        <path d="M4.5 15h3m9-6h3" strokeLinecap="round" />
      </svg>
      {locale === 'zh' ? '对照两次计算' : 'Compare both runs'}
    </button>
  );
}

/** Both columns use the prediction's fixed inputs. Never read the current
 * slider or rerun a student's code. Keep inert sources out of the focus order. */
export default function RunComparison({ model, review, demo, locale, offline = false }: Props) {
  const t = (en: string, zh: string) => (locale === 'zh' ? zh : en);
  const { comparison, values } = model;
  const first = comparison.findIndex((s) => !s.stable);
  const position =
    first < 0
      ? t('All three results match at the precision shown.', '按显示精度，三步的结果都相同。')
      : t(`The results first differ at step ${first + 1}`, `第 ${first + 1} 步的结果最先出现差异`);
  const names = [t('Start', '第一次'), t('Then', '第二次')];
  const storeFigures = offline && !model.trace;
  const storeMath = !offline || !model.trace;
  return (
    <dialog
      id="run-compare"
      className="run-dialog"
      aria-labelledby="rc-title"
      aria-describedby="rc-intro"
      data-pagefind-ignore=""
    >
      <div className="rc-head">
        <div>
          <strong id="rc-title">{t('Compare the two runs', '两次计算对照')}</strong>
          <div id="rc-intro">{position}</div>
        </div>
        <button type="button" data-compare-close="">
          {t('Close', '关闭')}
          <svg
            width="18"
            height="18"
            aria-hidden="true"
            viewBox="0 0 20 20"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.8"
          >
            <path d="M5 5l10 10m0-10L5 15" />
          </svg>
        </button>
      </div>
      <div className="rc-tabs" role="group" aria-label={t('Calculation step', '计算步骤')}>
        {comparison.map((s, k) => (
          <button
            key={k}
            type="button"
            data-compare-step={k}
            aria-controls="rc-view"
            aria-pressed={!k}
          >
            <span>{k + 1}</span> <b>{s.label}</b>
          </button>
        ))}
      </div>
      <div className="rc-body">
        <div id="rc-view" aria-live="polite" aria-atomic="true">
          {comparison.map((s, k) => (
            <div key={k} data-compare-row={k} hidden={k !== 0}>
              <div className="rc-metric">
                <strong>{s.label}</strong>
                <span>
                  {s.stable
                    ? t('Match at shown precision', '按显示精度相同')
                    : t('Different values', '数值不同')}
                </span>
              </div>
              <div className="rc-quick" aria-hidden="true">
                <span>
                  {names[0]} <strong>{s.cells[0]!.text}</strong>
                </span>
                <span>→</span>
                <span>
                  {names[1]} <strong>{s.cells[1]!.text}</strong>
                </span>
              </div>
              <div className="rc-columns">
                {values.map((v, j) => (
                  <div className="rc-panel" key={j}>
                    <div className="rc-setting">
                      <b>{names[j]}</b>
                      <span>
                        {model.input} = <strong>{v.x}</strong>
                      </span>
                    </div>
                    <div data-compare-plot="" />
                    <div className="rc-reading">
                      <span>{s.label}</span>
                      <strong>{s.cells[j]!.text}</strong>
                    </div>
                    <div data-compare-caption="" hidden />
                    {model.trace && (
                      <div
                        data-compare-equation=""
                        dir="ltr"
                        tabIndex={0}
                        role="group"
                        aria-label={t('Substitution', '代入公式')}
                      />
                    )}
                  </div>
                ))}
              </div>
              <div className="rc-note" hidden />
            </div>
          ))}
        </div>
        {!model.trace && (
          <details className="rc-derivation">
            <summary>
              {t('Substitute both inputs into the full calculation', '把两次输入分别代入完整公式')}
            </summary>
            <div className="rc-columns">
              {values.map((v, j) => (
                <div className="rc-panel" key={j}>
                  <div className="rc-setting">
                    <b>{names[j]}</b>
                    <span>
                      {model.input} = <strong>{v.x}</strong>
                    </span>
                  </div>
                  <div
                    data-compare-equation=""
                    dir="ltr"
                    tabIndex={0}
                    role="group"
                    aria-label={t('Calculation', '完整计算')}
                  />
                </div>
              ))}
            </div>
          </details>
        )}
      </div>
      {/* Online figures already live in PaperFrames. Offline trace guides
          already have a full drawing and substitution for every case. */}
      {(storeMath || storeFigures) && (
        <template data-compare-source="">
          {values.map((v, j) => (
            <div key={j} data-compare-run={j}>
              {storeFigures &&
                comparison.map((_, k) => {
                  const { marks, note } = comparisonFrame(review, demo, locale, v.url, k);
                  return (
                    <div data-compare-example={k} key={k}>
                      <PaperDrawing marks={marks} />
                      <div data-step-caption="">{note}</div>
                    </div>
                  );
                })}
              {storeMath &&
                derivation(review, demo, locale, v.url).map((part, k) => (
                  <div data-compare-math={k} key={k}>
                    {!model.trace && <b>{part.title}</b>}
                    {part.equations.map((tex, i) => (
                      <Formula key={i} tex={tex} display />
                    ))}
                  </div>
                ))}
            </div>
          ))}
        </template>
      )}
    </dialog>
  );
}

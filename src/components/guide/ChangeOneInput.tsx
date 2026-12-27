import { useEffect, useId, useState } from 'react';
import { RotateCcw, ChevronLeft, ChevronRight } from 'lucide-react';
import { MathLine } from '../studio/MathLine';
import RecallGraph from '../lesson/RecallGraph';
import { variation } from '../../lib/lesson-knobs';
import { recallAlt } from '../../lib/recall-alt';
import type { Locale } from '../../lib/types';

export default function ChangeOneInput({
  id,
  lang,
  index,
  onChange,
}: {
  id: string;
  lang: Locale;
  index?: number;
  onChange: (n?: number) => void;
}) {
  const [expanded, show] = useState(false);
  const anchor = useId();
  const v = variation(id, lang, index);
  const step = v.work;
  const t = (en: string, cn: string) => (lang === 'zh' ? cn : en);
  useEffect(() => {
    if (index !== undefined && index !== v.index) onChange();
  }, [index, v.index, onChange]);
  return (
    <div className="rg-trial">
      <div>
        <h3>{t('Change one input', '只改一处')}</h3>
        <button onClick={() => onChange()}>
          <RotateCcw size={15} />
          {t('Reset', '重置')}
        </button>
      </div>
      <div className="rg-graph">
        <div className="rg-value">
          <label htmlFor="rg-slider">{v.handle}</label>{' '}
          <output htmlFor="rg-slider">{v.setting}</output>
        </div>
        <RecallGraph zh={lang === 'zh'} picture={v.picture} reveal={true} />
        <div className="rg-nudge">
          <button
            disabled={!v.index}
            aria-label={t('Previous setting', '上一档')}
            onClick={() => onChange(v.index - 1)}
          >
            <ChevronLeft size={22} />
          </button>
          <input
            id="rg-slider"
            type="range"
            min="0"
            max={v.last}
            value={v.index}
            step="1"
            aria-valuetext={v.setting}
            onChange={(e) => onChange(e.currentTarget.valueAsNumber)}
          />
          <button
            disabled={v.index === v.last}
            aria-label={t('Next setting', '下一档')}
            onClick={() => onChange(v.index + 1)}
          >
            <ChevronRight size={22} />
          </button>
        </div>
      </div>
      <p aria-live="polite" aria-atomic="true" className="rg-readout">
        <span className="sr-only">{recallAlt(v.picture, lang, true)}. </span>
        {v.readout}
      </p>
      <div className="rg-solution">
        <button
          className="rg-calculation"
          aria-expanded={expanded}
          aria-controls={anchor}
          onClick={() => show(!expanded)}
        >
          {step.kind === 'math'
            ? t('Calculate with this setting', '代入当前数值')
            : step.kind === 'python'
              ? t('See the Python for this setting', '查看当前设置的 Python 代码')
              : t('Read the exchange', '查看这段对话')}
        </button>
        <div id={anchor} className="rg-substitution" hidden={!expanded}>
          {expanded &&
            (step.kind === 'math' ? (
              <MathLine
                zh={lang === 'zh'}
                label={t('Your calculation', '当前计算')}
                rule={step.rule}
                value={step.value}
              />
            ) : (
              <div className="rg-code">
                <b>
                  {step.kind === 'python'
                    ? t('Python for your input', '按当前输入运行')
                    : t('Scripted conversation', '预先写好的对话')}
                </b>
                <pre
                  tabIndex={0}
                  aria-label={step.kind === 'python' ? 'Python' : t('Dialogue', '对话')}
                >
                  <code>{step.code}</code>
                </pre>
              </div>
            ))}
        </div>
      </div>
    </div>
  );
}

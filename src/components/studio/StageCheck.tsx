import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import type { Locale } from '../../lib/types';
import type { Stage } from '../../data/study';
import { loadProgress, saveProgress } from '../../lib/progress';
import '../../styles/lessons.css';

function StageCheck({
  locale,
  id,
  check,
}: {
  locale: Locale;
  id: string;
  check: Stage['check'];
}) {
  const [answer, pick] = useState<number>();
  const [saved, setSaved] = useState(true);
  const zh = locale === 'zh';
  const label = zh ? '本步自测' : 'Checkpoint';
  const passed = answer === check.correct;
  function choose(i: number) {
    pick(i);
    const p = loadProgress();
    p.checkpoints = { ...p.checkpoints, [id]: i === check.correct };
    setSaved(saveProgress(p));
  }
  return (
    <section className="study-check" id="check" aria-labelledby="checkpoint-title">
      <h3 id="checkpoint-title">{label}</h3>
      <fieldset className="quiz">
        <legend>{check.prompt[locale]}</legend>
        {check.answers.map((a, i) => (
          <button
            key={i}
            type="button"
            aria-pressed={answer === i}
            className={answer === i ? (passed ? 'is-right' : 'is-wrong') : ''}
            onClick={() => choose(i)}
          >
            {a[locale]}
          </button>
        ))}
        <p role="status">
          {answer !== undefined && (
            <>
              <strong>
                {passed ? (zh ? '✓ 答对了。' : '✓ Correct. ') : zh ? '再想一步。' : 'Try again. '}
              </strong>
              {check.why[locale]}
              {!saved && (
                <span>
                  {' '}
                  {zh ? '未能保存到本浏览器。' : 'This browser could not save the result.'}
                </span>
              )}
            </>
          )}
        </p>
      </fieldset>
      <small>
        {zh
          ? '圆圈里的勾只表示最近一次自测答对了。课程、调试测试与项目另外记录。'
          : 'A check mark means your latest answer was right. Lessons, code tests and projects have separate records.'}
      </small>
    </section>
  );
}

export default withReadyControls(StageCheck);

import { useEffect, useState } from 'react';
import type { KnowledgeCheck as Check } from '../data/checks';
import type { Locale } from '../lib/types';
import { loadProgress, saveProgress } from '../lib/progress';
export default function KnowledgeCheck({
  id,
  locale,
  check,
}: {
  id: string;
  locale: Locale;
  check: Check;
}) {
  const [choice, setChoice] = useState<number | undefined>(),
    [submitted, setSubmitted] = useState(false),
    [saved, setSaved] = useState(true);
  const zh = locale === 'zh';
  const [ready, setReady] = useState(false);
  useEffect(() => setReady(true), []);
  const correct = choice === check.answer;
  return (
    <section className="quiz" aria-label={zh ? '知识检查' : 'Knowledge check'}>
      <h2 style={{ fontSize: 21, margin: 0 }}>
        {zh ? '先判断，再看解释' : 'Make a prediction, then check'}
      </h2>
      <p>{check.question[locale]}</p>
      <fieldset disabled={!ready} style={{ border: 0, padding: 0, margin: 0 }}>
        <legend className="small muted">{zh ? '选择一个答案' : 'Choose one answer'}</legend>
        {check.options.map((option, i) => (
          <label key={i}>
            <input
              type="radio"
              name={`check-${id}`}
              checked={choice === i}
              onChange={() => {
                setChoice(i);
                setSubmitted(false);
              }}
            />
            {option[locale]}
          </label>
        ))}
      </fieldset>
      <button
        className="button small"
        disabled={choice === undefined}
        onClick={() => {
          setSubmitted(true);
          const p = loadProgress();
          p.quizzes[id] = correct;
          setSaved(saveProgress(p));
        }}
      >
        {zh ? '检查答案' : 'Check answer'}
      </button>
      {submitted && (
        <p className="quiz-result" role="status">
          <strong style={{ color: correct ? 'var(--green)' : 'var(--orange-text)' }}>
            {correct ? (zh ? '答对了。' : 'Correct. ') : zh ? '再想一步。' : 'Take another look. '}
          </strong>
          {check.explanation[locale]}
          {!saved && (
            <span> {zh ? '浏览器未能保存结果。' : 'The browser could not save this result.'}</span>
          )}
        </p>
      )}
    </section>
  );
}

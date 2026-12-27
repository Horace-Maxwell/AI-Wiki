import { withReadyControls } from '../withReadyControls';
import { useEffect, useRef, useState } from 'react';
import {
  ArrowRight,
  ChevronDown,
  ChevronUp,
  CodeXml,
  CornerUpLeft,
  Lightbulb,
  Target,
  CheckCircle2,
} from 'lucide-react';
import { practiceCoach } from '../../data/practice-coach';
import { compareRun, matchMessage, type Match } from '../../lib/practice-feedback';
import { loadProgress, saveProgress } from '../../lib/progress';
import type { Locale } from '../../lib/types';
import PythonCell from '../PythonCell';
import './practice-bench.css';

interface Props {
  locale: Locale;
  lesson: string;
  starter: string;
  solution: string;
}
function PracticeBench({ locale, lesson, starter, solution }: Props) {
  const zh = locale === 'zh';
  const coach = practiceCoach[lesson]![locale];
  const [next, hint] = useState(false);
  const [reference, setReference] = useState(false);
  const [busy, setBusy] = useState(false);
  const [result, show] = useState<Match>();
  const [recorded, record] = useState(true);
  const area = useRef<HTMLElement>(null);
  // The two sources stay separate. Loading or editing the solution never
  // replaces the reader's text or writes a learner result.
  const draft = useRef(starter),
    sample = useRef(solution);
  const storage = `aiwiki.practice-edit.v1.${locale}.${lesson}`;
  const [restored, restore] = useState(false);
  const [hasDraft, remind] = useState(false);
  useEffect(() => {
    try {
      const local = sessionStorage.getItem(storage);
      if (local !== null && local.length <= 64000 && local !== starter) {
        draft.current = local;
        restore(true);
        remind(true);
      }
    } catch {}
  }, [storage, starter]);
  function edit(source: string) {
    show(undefined);
    if (reference) {
      sample.current = source;
      return;
    }
    remind(false);
    draft.current = source;
    try {
      if (source === starter || source.length > 64000) sessionStorage.removeItem(storage);
      else sessionStorage.setItem(storage, source);
    } catch {}
  }
  function report(text: string, error: string) {
    const verdict = compareRun(coach, text, error);
    show(verdict);
    if (reference) return;
    const p = loadProgress();
    p.outputs = { ...p.outputs, [lesson]: verdict.state === 'match' };
    record(saveProgress(p));
  }
  const toggle = () => {
    if (busy) return;
    show(undefined);
    setReference(!reference);
    requestAnimationFrame(() => {
      const cell = area.current?.querySelector<HTMLElement>('.pycell');
      if (!cell) return;
      cell.querySelector<HTMLTextAreaElement>('textarea')?.focus({ preventScroll: true });
      if (
        cell.getBoundingClientRect().top < 165 ||
        cell.getBoundingClientRect().top > innerHeight - 180
      )
        cell.scrollIntoView({ block: 'start' });
    });
  };
  const passed = result?.state === 'match';
  const copy = zh
    ? {
        coach: '练习提示',
        idea: '先想一想',
        another: '再看一条提示',
        prev: '上一条提示',
        solution: '试跑参考解法',
        back: '回到我的代码',
        sample: '这里可以随意修改参考解法。你的代码仍保留在原处，试跑结果不计入进度。',
        check: '只核对本题打印的结果。还要自己检查计算过程。',
        training: '只核对最后一行的四个输出。',
        more: '换个条件再试',
        fail: '当前浏览器无法保存这次结果。',
        actual: '你得到',
        want: '示例为',
        result: '输出核对',
        saved: '已恢复本标签页中的草稿。',
      }
    : {
        coach: 'Practice coach',
        idea: 'A starting point',
        another: 'Next hint',
        prev: 'Previous hint',
        solution: 'Try the solution',
        back: 'Back to my code',
        sample:
          'Experiment with the solution here. Your draft stays separate. These runs leave your progress unchanged.',
        check: 'Only printed results are checked. Check your reasoning, too.',
        training: 'Only the four outputs on the last line are checked.',
        more: 'Change one thing',
        fail: 'This browser could not save the result.',
        actual: 'You printed',
        want: 'Example',
        result: 'Output check',
        saved: 'Restored your draft from this tab.',
      };
  return (
    <section className="practice-guide" ref={area} aria-label={copy.coach} data-sample={reference}>
      <div className="bench-body">
        <div className="bench-left">
          {!reference && hasDraft && (
            <p className="sample-label" role="status">
              {copy.saved}
            </p>
          )}
          {reference && (
            <p className="sample-label" role="status">
              {copy.sample}
            </p>
          )}
          <PythonCell
            locale={locale}
            code={reference ? solution : starter}
            key={reference ? 'sample' : restored ? 'restored' : 'own'}
            exercise={{
              initial: reference ? sample.current : draft.current,
              reference,
              edit,
              report,
              pending(v) {
                setBusy(v);
                if (v) show(undefined);
              },
            }}
          />
        </div>
        <aside className="bench-clue" aria-label={copy.coach}>
          <header>
            <strong>{copy.coach}</strong>
            <img src="/illustrations/coach.webp" width="152" height="152" loading="lazy" alt="" />
          </header>
          <div className="clue-controls">
            <Lightbulb aria-hidden size={22} />
            <b>{next ? (zh ? '检查这一步' : 'Check this step') : copy.idea}</b>
            <span>{next ? 2 : 1} / 2</span>
          </div>
          <p aria-live="polite">{coach.hints[next ? 1 : 0]}</p>
          <div className="clue-chain">
            {coach.path.map((node, i) => (
              <span key={i}>
                {i !== 0 && <ArrowRight aria-hidden size={19} />}
                <b>{node}</b>
              </span>
            ))}
          </div>
          <div className="clue-actions">
            <button type="button" onClick={() => hint(!next)}>
              {next ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
              {next ? copy.prev : copy.another}
            </button>
            <button disabled={busy} type="button" onClick={toggle}>
              {reference ? <CornerUpLeft size={18} /> : <CodeXml size={19} />}
              {reference ? copy.back : copy.solution}
            </button>
          </div>
        </aside>
      </div>
      <div
        className="bench-answer"
        role="status"
        aria-label={copy.result}
        aria-atomic="true"
        data-outcome={result?.state}
      >
        {passed ? <CheckCircle2 size={24} /> : <Target size={24} />}
        <div>
          {result ? (
            <strong>{matchMessage(result, locale, coach)}</strong>
          ) : (
            <span>{coach.mode === 'training' ? copy.training : copy.check}</span>
          )}
          {result?.state === 'different' && (
            <div className="answer-diff">
              <span>
                {copy.actual} <code>{result.value}</code>
              </span>
              <span>
                {copy.want} <code>{result.expect}</code>
              </span>
            </div>
          )}
          {passed && (
            <p>
              <b>{copy.more} · </b>
              {coach.transfer}
            </p>
          )}
          {!reference && result && !recorded && <p>{copy.fail}</p>}
        </div>
        {result &&
          (result.state === 'match' ||
            result.state === 'missing' ||
            result.state === 'different') && (
            <b>
              {result.matched} / {result.total}
            </b>
          )}
      </div>
    </section>
  );
}

export default withReadyControls(PracticeBench);

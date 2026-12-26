import { useEffect, useRef, useState } from 'react';
import {
  CircleCheck,
  Play,
  Pause,
  RotateCcw,
  Eye,
  EyeOff,
  Check,
  Circle,
  ArrowRight,
  Lightbulb,
  Target,
  RefreshCw,
  Undo2,
} from 'lucide-react';
import { recallAlt } from '../../lib/recall-alt';
import { workFor } from '../../lib/recall';
import { useLocaleCarry } from '../studio/useLocaleCarry';
import type { Locale } from '../../lib/types';
import type { Question } from '../../lib/lesson-questions';
import { MathLine } from '../studio/MathLine';
import { QuestionText } from './QuestionText';
import RecallGraph from './RecallGraph';
import './worked-check.css';

type Props = {
  id: string;
  locale: Locale;
  question: string;
  options: Question['options'];
  onFirst?: (right: boolean, option: number) => void;
  onNext?: () => void;
  nextLabel?: string;
  restored?: { tried: number[]; x?: number; revealed?: boolean };
  remember?: (tried: number[], x: number, revealed: boolean) => void;
};

/** The same worked problem is available in an article and a review round.
 * Only review rounds call onFirst. Every number change affects the companion
 * example, never the grading target. */
export default function WorkedCheck({
  id,
  locale,
  question,
  options,
  onFirst,
  onNext,
  nextLabel,
  restored,
  remember,
}: Props) {
  const zh = locale === 'zh',
    t = (en: string, cn: string) => (zh ? cn : en);
  const [tried, setTried] = useState(restored?.tried ?? []);
  const [detail, reveal] = useState(!!restored?.revealed);
  const [setting, move] = useState(restored?.x);
  const [giveHint, hint] = useState(false);
  const group = useRef<HTMLDivElement>(null);
  const explanation = useRef<HTMLDivElement>(null);
  const graph = useRef<HTMLDivElement>(null);
  const work = workFor(id, locale, setting);
  const [playing, play] = useState(false);
  const choice = tried.at(-1),
    has = choice !== undefined,
    solved = has && !!options[choice]?.right;
  const show = solved || detail;
  const name = `check-${id}`;
  const assessment = !!onFirst;
  useLocaleCarry(
    assessment ? '' : name,
    () => (!tried.length && !giveHint ? null : { tried, setting, giveHint, detail }),
    (v) => {
      if (!v || typeof v !== 'object' || assessment) return;
      const s = v as { tried: number[]; setting?: number; giveHint: boolean; detail: boolean };
      if (
        !Array.isArray(s.tried) ||
        s.tried.length > options.length ||
        new Set(s.tried).size !== s.tried.length ||
        s.tried.some(
          (n, i) =>
            !Number.isInteger(n) || !options[n] || (i < s.tried.length - 1 && options[n]?.right),
        )
      )
        return;
      setTried(s.tried);
      move(workFor(id, locale, s.setting).x);
      hint(s.giveHint === true);
      reveal(s.tried.length > 0 && s.detail === true);
    },
  );
  function jump(target: HTMLElement | null) {
    target?.focus({ preventScroll: true });
    target?.scrollIntoView({ block: 'nearest' });
  }
  function pick(i: number) {
    if (solved || tried.includes(i)) return;
    play(false);
    if (!tried.length) onFirst?.(!!options[i]?.right, i);
    const after = [...tried, i];
    setTried(after);
    remember?.(after, work.x, detail);
    hint(false);
    requestAnimationFrame(() => {
      const el = explanation.current;
      if (el && el.getBoundingClientRect().bottom > window.innerHeight)
        el.scrollIntoView({ block: 'nearest' });
    });
  }
  function restart() {
    play(false);
    setTried([]);
    move(undefined);
    reveal(false);
    hint(false);
    requestAnimationFrame(() => jump(group.current?.querySelector('button') ?? null));
  }
  function change(value: number, run = false) {
    if (!run) play(false);
    move(value);
    remember?.(tried, value, detail);
  }
  function toggle() {
    play(false);
    reveal(!detail);
    remember?.(tried, work.x, !detail);
    // The working area is always mounted. Move focus now, before the learner
    // can Tab to a control inside it. A deferred jump can steal its first key.
    if (!detail) jump(graph.current);
  }
  const tick = useRef(() => {});
  useEffect(() => {
    tick.current = () => {
      const next = Number((work.x + work.step).toFixed(8));
      if (next >= work.max) play(false);
      change(Math.min(work.max, next), true);
    };
  });
  useEffect(() => {
    if (!playing) return;
    const cancel = () => play(false);
    const timer = window.setInterval(() => tick.current(), 1250);
    // On a short screen the title can remain visible after the example has
    // gone. Keep playing while either the chart or its controls are in view.
    const visible = new Set<Element>();
    const watch = new IntersectionObserver(
      (rows) => {
        for (const row of rows) {
          if (row.intersectionRatio >= 0.1) visible.add(row.target);
          else visible.delete(row.target);
        }
        if (!visible.size) cancel();
      },
      { threshold: 0.1 },
    );
    graph.current
      ?.querySelectorAll('.wc-frame, .wc-playback')
      .forEach((part) => watch.observe(part));
    document.addEventListener('visibilitychange', cancel);
    window.addEventListener('blur', cancel);
    return () => {
      clearInterval(timer);
      watch.disconnect();
      document.removeEventListener('visibilitychange', cancel);
      window.removeEventListener('blur', cancel);
    };
  }, [playing]);
  function animate() {
    if (playing) {
      play(false);
      return;
    }
    if (work.x === work.max) change(work.min);
    play(true);
  }
  function keys(e: React.KeyboardEvent<HTMLElement>) {
    if (
      e.ctrlKey ||
      e.altKey ||
      e.metaKey ||
      e.shiftKey ||
      e.repeat ||
      e.target instanceof HTMLInputElement
    )
      return;
    if (/^[1-3]$/.test(e.key) && Number(e.key) <= options.length) {
      e.preventDefault();
      const i = Number(e.key) - 1;
      group.current?.querySelectorAll('button')[i]?.focus({ preventScroll: true });
      pick(i);
    }
  }
  return (
    <section
      className={`worked-check ${assessment ? 'round-check' : 'lesson-check'}`}
      data-key={id}
      id={name}
      data-open={show}
      onKeyDown={keys}
      aria-labelledby={name + '-prompt'}
    >
      <div className="wc-left">
        {!assessment && (
          <div className="wc-kicker">
            <Target size={18} />
            {t('Check ', '自测 ') + id.slice(-1) + ' / 2'}
          </div>
        )}
        <div className="quiz wc-quiz" role="group" aria-labelledby={name + '-prompt'}>
          <h3 id={name + '-prompt'} tabIndex={-1} aria-label={question}>
            <QuestionText id={id} text={question} />
          </h3>
          <div className="wc-answers" ref={group}>
            {options.map((o, k) => {
              const hit = tried.includes(k),
                correct = hit && o.right;
              return (
                <button
                  type="button"
                  key={k}
                  className={hit ? (correct ? 'is-right' : 'is-wrong') : ''}
                  aria-pressed={hit}
                  aria-label={o.text}
                  aria-keyshortcuts={String(k + 1)}
                  aria-disabled={solved || hit}
                  onClick={() => pick(k)}
                >
                  <span aria-hidden="true">{String.fromCharCode(65 + k)}</span>
                  <span>
                    <QuestionText id={id} text={o.text} />
                  </span>
                  {hit ? (
                    correct ? (
                      <CircleCheck size={22} />
                    ) : (
                      <Undo2 size={20} />
                    )
                  ) : (
                    <Circle size={20} />
                  )}
                </button>
              );
            })}
          </div>
        </div>
        <div
          ref={explanation}
          className="wc-explain"
          data-outcome={has ? (solved ? 'solved' : 'retry') : ''}
          aria-live="polite"
        >
          {has && (
            <>
              <strong>
                {solved ? <Check size={20} /> : <Lightbulb size={19} />}
                {solved ? t('Correct', '答对了') : t('Try another answer', '换个选项试试')}
              </strong>
              <p>
                <QuestionText id={id} text={options[choice]!.why} />
              </p>
            </>
          )}
        </div>
        {has && (
          <div className="wc-actions">
            {solved && onNext && (
              <button type="button" className="button primary" onClick={onNext}>
                {nextLabel}
                <ArrowRight size={19} />
              </button>
            )}
            {!solved && (
              <button
                type="button"
                onClick={() =>
                  jump(group.current?.querySelector('button[aria-pressed=false]') ?? null)
                }
              >
                <RefreshCw size={17} />
                {t('Try again', '再试一次')}
              </button>
            )}
            {solved && !assessment && (
              <button type="button" onClick={restart}>
                <RefreshCw size={17} />
                {t('Try again', '再答一次')}
              </button>
            )}
            {!solved && (
              <button type="button" aria-expanded={detail} onClick={toggle}>
                {show ? <EyeOff size={18} /> : <Eye size={18} />}
                {show ? t('Hide working', '收起计算') : t('Work it out', '看计算过程')}
              </button>
            )}
            {solved && (
              <button className="wc-see" type="button" onClick={() => jump(graph.current)}>
                <Eye size={18} />
                {t('See the steps', '看计算过程')}
              </button>
            )}
          </div>
        )}
      </div>
      <div ref={graph} className="wc-working" tabIndex={-1} aria-labelledby={name + '-title'}>
        <div className="wc-title">
          <h4 id={name + '-title'}>
            <Target size={22} />
            {show ? t('Work it out', '算给你看') : t('Think it through', '想一想')}
          </h4>
          <img src="/illustrations/coach.webp" width="112" height="96" loading="lazy" alt="" />
        </div>
        <figure className="wc-frame">
          <figcaption>{work.text}</figcaption>
          <RecallGraph
            key={show ? 'answer' : 'start'}
            picture={work.picture}
            zh={zh}
            reveal={show}
          />
          <span className="sr-only">{recallAlt(work.picture, locale, show)}</span>
          {show &&
            (work.tex ? (
              <div className="wc-math wc-equation">
                <MathLine
                  compact
                  zh={zh}
                  label={zh ? '代入当前数值' : 'With these values'}
                  rule={work.tex.rule}
                  value={work.tex.value}
                />
              </div>
            ) : (
              <p className="wc-math">{work.proof}</p>
            ))}
        </figure>
        {show ? (
          <div className="wc-detail">
            <label>
              <span>
                {work.label} <b>{work.value}</b>
              </span>
              <input
                type="range"
                min={work.min}
                max={work.max}
                step={work.step}
                aria-valuetext={work.value}
                value={work.x}
                onChange={(e) => change(e.currentTarget.valueAsNumber)}
              />
            </label>
            <div aria-live={playing ? 'off' : 'polite'} aria-atomic="true">
              <span className="sr-only">{work.proof}</span>
              <p>{work.answer}</p>
            </div>
            <div className="wc-playback">
              <button type="button" aria-pressed={playing} onClick={animate}>
                {playing ? <Pause size={16} /> : <Play size={16} />}
                {playing ? t('Pause', '暂停') : t('Play example', '播放示例')}
              </button>
              <button
                type="button"
                className="wc-reset"
                disabled={work.x === work.start}
                onClick={() => change(work.start)}
              >
                <RotateCcw size={16} />
                {t('Reset example', '重置示例')}
              </button>
            </div>
          </div>
        ) : (
          <div className="wc-hint">
            <button type="button" aria-expanded={giveHint} onClick={() => hint(!giveHint)}>
              <Lightbulb size={19} />
              {giveHint ? t('Hide hint', '收起提示') : t('Get a hint', '给我提示')}
            </button>
            {giveHint ? (
              <p>{work.hint}</p>
            ) : (
              <p>
                {t(
                  'Try an answer to unlock the adjustable example.',
                  '先选一个答案，再动手调节这个例子。',
                )}
              </p>
            )}
          </div>
        )}
      </div>
    </section>
  );
}

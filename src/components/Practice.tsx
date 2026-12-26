import { useEffect, useRef, useState } from 'react';
import type { Question } from '../lib/lesson-questions';
import { reviewQueue } from '../lib/study-progress';
import { loadProgress, recordPractice, today } from '../lib/progress';
import type { Locale } from '../lib/types';
import '../styles/lessons.css';

interface Part {
  id: string;
  title: string;
  lessons: { id: string; title: string }[];
}
const ROUND = 8;
const copy = {
  en: {
    loading: 'Loading the questions…',
    failed: 'The questions did not load. Reload the page to try again.',
    choose: 'What do you want to practise?',
    due: 'Lessons I have finished',
    dueCount: (n: number) => (n === 1 ? '1 question to ask today' : `${n} questions to ask today`),
    none: 'Finish a lesson first. Its questions will appear here.',
    later: 'Nothing is waiting today. Come back tomorrow, or practise a part below.',
    count: (n: number) => `${n} questions`,
    at: (i: number, n: number) => `Question ${i} of ${n}`,
    next: 'Next question',
    end: 'See the result',
    result: (r: number, n: number) => `${r} of ${n} right the first time`,
    all: 'Every first answer was correct. These questions will come back after a longer break.',
    again: 'The ones you missed come back tomorrow at the latest. Read these lessons again:',
    more: 'Practise something else',
    from: 'From the lesson ',
  },
  zh: {
    loading: '正在加载题目……',
    failed: '题目没有加载成功，请刷新页面重试。',
    choose: '想练哪一部分？',
    due: '我学完的课',
    dueCount: (n: number) => `今天有 ${n} 道题要复习`,
    none: '先学完一课，它的题目就会出现在这里。',
    later: '今天没有要复习的题。明天再来，或者在下面选一部分练习。',
    count: (n: number) => `${n} 道题`,
    at: (i: number, n: number) => `第 ${i} 题，共 ${n} 题`,
    next: '下一题',
    end: '看结果',
    result: (r: number, n: number) => `${n} 道题里，第一次就答对 ${r} 道`,
    all: '每题第一次都答对了。这些题会隔更久再回来。',
    again: '答错的题最晚明天再出现。可以重看这几课：',
    more: '练点别的',
    from: '出自：',
  },
};

function shuffled<T>(list: T[]) {
  const out = [...list];
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [out[i], out[j]] = [out[j]!, out[i]!];
  }
  return out;
}

export default function Practice({ locale, parts }: { locale: Locale; parts: Part[] }) {
  const t = copy[locale];
  const [all, setAll] = useState<Question[]>();
  const [failed, setFailed] = useState(false);
  const [round, setRound] = useState<Question[]>();
  const [at, setAt] = useState(0);
  const [tried, setTried] = useState<number[]>([]);
  const [missed, setMissed] = useState<Question[]>([]);
  const heading = useRef<HTMLHeadingElement>(null);
  const titles = new Map(parts.flatMap((p) => p.lessons.map((l) => [l.id, l.title])));

  const begin = (questions: Question[]) => {
    // Questions that are due come first, the longest waiting before the others.
    const seen = loadProgress().practice;
    const order = shuffled(questions).sort(
      (a, b) => (seen[a.key]?.[1] ?? today()) - (seen[b.key]?.[1] ?? today()),
    );
    setRound(shuffled(order.slice(0, ROUND)).map((q) => ({ ...q, options: shuffled(q.options) })));
    setAt(0);
    setTried([]);
    setMissed([]);
  };
  useEffect(() => {
    fetch(`/practice/${locale}.json`)
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
      .then((questions: Question[]) => {
        setAll(questions);
        const part = parts.find((p) => p.id === new URLSearchParams(location.search).get('part'));
        if (part)
          begin(questions.filter((q) => part.lessons.some((lesson) => lesson.id === q.lesson)));
        else if (new URLSearchParams(location.search).get('due') === '1') {
          const due = reviewQueue(questions, loadProgress());
          if (due.length) begin(due);
        }
      })
      .catch(() => setFailed(true));
  }, []);
  useEffect(() => {
    if (round) heading.current?.focus();
  }, [round, at]);

  if (failed) return <p role="alert">{t.failed}</p>;
  if (!all) return <p className="muted">{t.loading}</p>;

  if (!round) {
    const { lessons, practice } = loadProgress();
    const finished = all.filter((q) => lessons.includes(q.lesson));
    const due = reviewQueue(all, { lessons, practice });
    return (
      <div className="practice">
        <h2>{t.choose}</h2>
        <button
          type="button"
          className="practice-main"
          disabled={!due.length}
          onClick={() => begin(due)}
        >
          <strong>{t.due}</strong>
          <span>{due.length ? t.dueCount(due.length) : finished.length ? t.later : t.none}</span>
        </button>
        <div className="practice-parts">
          {parts.map((part) => {
            const questions = all.filter((q) => part.lessons.some((l) => l.id === q.lesson));
            return (
              <button type="button" key={part.id} onClick={() => begin(questions)}>
                <strong>{part.title}</strong>
                <span>{t.count(questions.length)}</span>
              </button>
            );
          })}
        </div>
      </div>
    );
  }

  const q = round[at];
  if (!q) {
    const lessons = [...new Set(missed.map((m) => m.lesson))];
    return (
      <div className="practice">
        <h2 ref={heading} tabIndex={-1}>
          {t.result(round.length - missed.length, round.length)}
        </h2>
        <p>{lessons.length ? t.again : t.all}</p>
        {lessons.length > 0 && (
          <ul>
            {lessons.map((id) => (
              <li key={id}>
                <a href={`/${locale}/learn/${id}/`}>{titles.get(id)}</a>
              </li>
            ))}
          </ul>
        )}
        <button type="button" className="button primary" onClick={() => setRound(undefined)}>
          {t.more}
        </button>
      </div>
    );
  }
  const last = tried.at(-1);
  const solved = last !== undefined && q.options[last]!.right;
  const pick = (i: number) => {
    if (solved || tried.includes(i)) return;
    if (!tried.length) {
      recordPractice(q.key, !!q.options[i]!.right);
      if (!q.options[i]!.right) setMissed([...missed, q]);
    }
    setTried([...tried, i]);
  };
  return (
    <div className="practice">
      <p className="muted">{t.at(at + 1, round.length)}</p>
      <h2 ref={heading} tabIndex={-1}>
        {q.question}
      </h2>
      <div className="quiz">
        {q.options.map((o, i) => (
          <button
            key={o.text}
            type="button"
            aria-pressed={tried.includes(i)}
            className={tried.includes(i) ? (o.right ? 'is-right' : 'is-wrong') : ''}
            onClick={() => pick(i)}
          >
            {o.text}
          </button>
        ))}
        <p aria-live="polite">
          {last !== undefined && `${solved ? '✓' : '✗'} ${q.options[last]!.why}`}
        </p>
      </div>
      {solved && (
        <p>
          <button
            type="button"
            className="button primary"
            onClick={() => {
              setAt(at + 1);
              setTried([]);
            }}
          >
            {at + 1 < round.length ? t.next : t.end}
          </button>
        </p>
      )}
      <p className="muted practice-from">
        {t.from}
        <a href={`/${locale}/learn/${q.lesson}/`}>{titles.get(q.lesson)}</a>
      </p>
    </div>
  );
}

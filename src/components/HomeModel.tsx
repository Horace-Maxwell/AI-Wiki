import { useEffect, useRef, useState } from 'react';
import { nextTokens } from '../lib/mini-transformer';
import type { Locale } from '../lib/types';
import { useMini } from './lesson/useMini';

const LIMIT = 40;
const copy = {
  en: {
    label: 'A small language model, running in this page',
    ask: 'What comes next? Pick one.',
    write: 'Let it write',
    stop: 'Stop',
    again: 'Start over',
    loading: 'Loading the model…',
    failed: 'The model did not load. Reload the page to try again.',
    full: 'That is as much as it will write here.',
    joins: 'continues the last word',
    note: 'This is how a chatbot writes: guess the next piece of text, add it, guess again. This one is tiny and has read only this site, so it does not know facts.',
    text: 'Text so far',
  },
  zh: {
    label: '一个小语言模型，就在这个网页里运行',
    ask: '接下来写什么？选一个。',
    write: '让它自己写',
    stop: '停下',
    again: '重新开始',
    loading: '正在加载模型……',
    failed: '模型没有加载成功，请刷新页面重试。',
    full: '这里最多写到这么长。',
    joins: '接在上一个词后面',
    note: '聊天机器人就是这样写字的：猜下一小段，接上去，再猜。这个模型很小，只读过本站的英文文章，所以只会写英文，也不懂事实。',
    text: '目前的文字',
  },
};
/** Marks a reader could take for a mistake get their name. */
const marks: Record<string, [en: string, zh: string]> = {
  '-': ['hyphen', '连字符'],
  '.': ['full stop', '句号'],
  ',': ['comma', '逗号'],
  ':': ['colon', '冒号'],
  ';': ['semicolon', '分号'],
  '?': ['question mark', '问号'],
  '(': ['bracket', '括号'],
  ')': ['bracket', '括号'],
  '"': ['quotation mark', '引号'],
  "'": ['apostrophe', '撇号'],
};
export interface Guess {
  text: string;
  p: number;
}

/** The first guesses are worked out when the site is built; the model loads once the reader acts or the page is idle. */
export default function HomeModel({
  locale,
  start,
  first,
}: {
  locale: Locale;
  start: string[];
  first: Guess[];
}) {
  const t = copy[locale];
  const [pieces, setPieces] = useState(start);
  const [guesses, setGuesses] = useState(first);
  const [writing, setWriting] = useState(false);
  const [wanted, setWanted] = useState(false);
  const { model, failed } = useMini(wanted);
  const waiting = useRef<string>(undefined);
  const full = pieces.length >= LIMIT;

  useEffect(() => {
    const idle = window.requestIdleCallback ?? ((f: () => void) => window.setTimeout(f, 1500));
    idle(() => setWanted(true));
  }, []);

  const predict = (text: string[]) => {
    const ids = model!.encode(text.join(''));
    const { logits } = model!.run(ids.slice(-model!.manifest.config.context));
    return nextTokens(logits, 0.8, 5).map(({ id, p }) => ({ text: model!.token(id), p }));
  };
  const add = (piece: string) => {
    if (full) return;
    const text = [...pieces, piece];
    setPieces(text);
    setGuesses(predict(text));
  };
  const pick = (piece: string) => {
    setWriting(false);
    if (model) add(piece);
    else {
      waiting.current = piece;
      setWanted(true);
    }
  };
  useEffect(() => {
    if (!model || waiting.current === undefined) return;
    const piece = waiting.current;
    waiting.current = undefined;
    add(piece);
  }, [model]);
  useEffect(() => {
    if (!writing || !model) return;
    if (full) {
      setWriting(false);
      return;
    }
    const timer = window.setTimeout(() => {
      let left = Math.random();
      add((guesses.find((g) => (left -= g.p) < 0) ?? guesses[0]!).text);
    }, 480);
    return () => window.clearTimeout(timer);
  });

  const biggest = guesses[0]!.p;
  return (
    <div className="home-model">
      <h2>{t.label}</h2>
      <p className="home-model-text" aria-label={t.text} aria-live="polite" lang="en">
        {start.join('')}
        {pieces.slice(start.length).map((piece, i) => (
          <span key={i} className={i === pieces.length - start.length - 1 ? 'is-new' : ''}>
            {piece}
          </span>
        ))}
        <i aria-hidden="true" />
      </p>
      <p className="home-model-ask">{full ? t.full : t.ask}</p>
      <ol>
        {guesses.map(({ text, p }) => (
          <li key={text}>
            <button type="button" disabled={full} onClick={() => pick(text)}>
              <span lang="en" title={text.startsWith(' ') ? undefined : t.joins}>
                {text.startsWith(' ') ? text.trim() : /[a-z0-9]/.test(text) ? `…${text}` : text}
                {marks[text.trim()] && (
                  <small lang={locale}> {marks[text.trim()]![locale === 'zh' ? 1 : 0]}</small>
                )}
              </span>
              <span className="home-model-bar">
                <b style={{ width: `${(p / biggest) * 100}%` }} />
              </span>
              <span>{Math.round(p * 100)}%</span>
            </button>
          </li>
        ))}
      </ol>
      <div className="home-model-buttons">
        <button
          type="button"
          className="button primary"
          disabled={full && !writing}
          onClick={() => {
            setWanted(true);
            setWriting(!writing);
          }}
        >
          {writing ? t.stop : t.write}
        </button>
        <button
          type="button"
          className="button"
          disabled={pieces.length === start.length}
          onClick={() => {
            setWriting(false);
            setPieces(start);
            setGuesses(first);
          }}
        >
          {t.again}
        </button>
        {writing && !model && !failed && <span className="muted">{t.loading}</span>}
        {failed && <span role="alert">{t.failed}</span>}
      </div>
      <p className="home-model-note">{t.note}</p>
    </div>
  );
}

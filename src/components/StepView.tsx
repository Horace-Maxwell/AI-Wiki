import { useEffect, useState } from 'react';
import type { Locale } from '../lib/types';
import { same, tell, type Box, type Trace } from '../lib/steps';

const copy = {
  en: {
    back: 'Back',
    next: 'Next line',
    play: 'Play',
    pause: 'Pause',
    again: 'From the start',
    close: 'Close',
    place: (n: number, all: number) => `Step ${n} of ${all}`,
    slide: 'Go to a step',
    code: 'The code; the line that just ran is marked',
    boxes: 'What is in each box now',
    inside: (name: string) => `Inside ${name}`,
    screen: 'On screen',
    nothing: 'nothing yet',
    filled: 'With the values filled in:',
    more: 'This program does more. Only the first 300 steps are shown.',
    items: (n: number) => `${n} in total`,
  },
  zh: {
    back: '上一步',
    next: '下一步',
    play: '播放',
    pause: '暂停',
    again: '从头看',
    close: '关闭',
    place: (n: number, all: number) => `第 ${n} 步，共 ${all} 步`,
    slide: '跳到某一步',
    code: '代码，标出的是刚运行的那一行',
    boxes: '现在每个盒子里装着什么',
    inside: (name: string) => `${name} 里面`,
    screen: '屏幕上',
    nothing: '还没有内容',
    filled: '把数代进去：',
    more: '这段程序后面还有很多步，这里只显示前 300 步。',
    items: (n: number) => `一共 ${n} 个`,
  },
};

function Value({
  box,
  old,
  used,
  locale,
}: {
  box: Box;
  /** The same box one step ago, to mark what changed. */
  old?: Box | undefined;
  used: ReadonlySet<number>;
  locale: Locale;
}) {
  const t = copy[locale];
  const fresh = !same(box, old);
  if (box.k === 'row' || box.k === 'table') {
    const before = old?.k === box.k ? old : undefined;
    return (
      <>
        <span className={`step-row ${box.k === 'table' ? 'is-table' : ''}`}>
          {box.k === 'row'
            ? box.v.map((cell, i) => (
                <span
                  key={i}
                  className={`step-cell ${before && same(cell, before.v[i] as Box) ? '' : 'is-new'} ${used.has(i) ? 'is-used' : ''}`}
                >
                  <b>{String(cell.v)}</b>
                  <small>{i}</small>
                </span>
              ))
            : box.v.map((row, r) => (
                <span key={r} className={`step-line ${used.has(r) ? 'is-used' : ''}`}>
                  {row.map((cell, i) => (
                    <span
                      key={i}
                      className={`step-cell ${before && same(cell, (before.v[r] as Box[] | undefined)?.[i]) ? '' : 'is-new'}`}
                    >
                      <b>{String(cell.v)}</b>
                    </span>
                  ))}
                </span>
              ))}
          {!box.n && <span className="step-cell is-empty">[ ]</span>}
        </span>
        {(box.n > box.v.length || box.size) && (
          <small>
            {box.size
              ? `shape (${box.size.join(', ')}${box.size.length === 1 ? ',' : ''})`
              : t.items(box.n)}
          </small>
        )}
      </>
    );
  }
  if (box.k === 'pairs') {
    const before = old?.k === 'pairs' ? old : undefined;
    return (
      <span className="step-row">
        {box.v.map(([key, value], i) => (
          <span
            key={i}
            className={`step-pair ${before?.v[i] && same(value, before.v[i]![1]) ? '' : 'is-new'} ${used.has(i) ? 'is-used' : ''}`}
          >
            <small>{String(key.v)}</small>
            <b>{String(value.v)}</b>
          </span>
        ))}
        {!box.n && <span className="step-cell is-empty">{'{ }'}</span>}
        {box.n > box.v.length && <small>{t.items(box.n)}</small>}
      </span>
    );
  }
  return (
    <span className={`step-cell ${fresh ? 'is-new' : ''}`}>
      <b>{String(box.v)}</b>
      {box.size && <small>{`(${box.size.join(', ')})`}</small>}
    </span>
  );
}

/** Watch a program run line by line: the line, the boxes and the screen. */
export default function StepView({
  code,
  trace,
  locale,
  onClose,
}: {
  code: string;
  trace: Trace;
  locale: Locale;
  onClose?: () => void;
}) {
  const t = copy[locale];
  const last = trace.steps.length;
  const [at, setAt] = useState(0);
  const [playing, setPlaying] = useState(false);
  useEffect(() => {
    if (!playing) return;
    if (at >= last) {
      setPlaying(false);
      return;
    }
    const timer = setTimeout(() => setAt(at + 1), 1400);
    return () => clearTimeout(timer);
  }, [playing, at, last]);
  const now = trace.steps[at - 1];
  const before = trace.steps[at - 2];
  // Python counts an emoji as one character; a plain slice here would not.
  const letters = [...trace.text];
  const shown = letters.slice(0, before?.out ?? 0).join('');
  const added = letters.slice(before?.out ?? 0, now?.out ?? 0).join('');
  const go = (n: number) => {
    setPlaying(false);
    setAt(Math.min(last, Math.max(0, n)));
  };
  return (
    <div className="step">
      <ol className="step-code" aria-label={t.code}>
        {code.split('\n').map((line, i) => (
          <li
            key={i}
            aria-current={now?.line === i + 1 ? 'step' : undefined}
            className={now?.line === i + 1 ? (now.kind === 'error' ? 'is-on is-bad' : 'is-on') : ''}
          >
            <code>{line || ' '}</code>
          </li>
        ))}
      </ol>
      <div className="step-bar">
        <button type="button" disabled={at === 0} onClick={() => go(at - 1)}>
          {t.back}
        </button>
        <button type="button" className="is-main" disabled={at === last} onClick={() => go(at + 1)}>
          {t.next}
        </button>
        <button
          type="button"
          onClick={() => {
            if (at === last) setAt(0);
            setPlaying(!playing);
          }}
        >
          {playing ? t.pause : at === last ? t.again : t.play}
        </button>
        {onClose && (
          <button type="button" onClick={onClose}>
            {t.close}
          </button>
        )}
        <label>
          <span>{t.place(at, last)}</span>
          <input
            type="range"
            aria-label={t.slide}
            min={0}
            max={last}
            value={at}
            onChange={(e) => go(Number(e.target.value))}
          />
        </label>
      </div>
      <div className="step-tell" aria-live="polite">
        <p>{tell(trace, at, locale)}</p>
        {now?.code && (
          <p>
            {t.filled} <code>{now.code}</code>
          </p>
        )}
        {at === last && trace.more && <p>{t.more}</p>}
      </div>
      {now?.frames.map((frame, depth) =>
        frame.vars.length || depth ? (
          <div
            key={depth}
            className={`step-frame ${depth ? 'is-inner' : ''}`}
            role="group"
            aria-label={depth ? t.inside(frame.name) : t.boxes}
          >
            {depth > 0 && <p className="step-name">{t.inside(frame.name)}</p>}
            {frame.vars.map(([name, box]) => {
              const held = before?.frames[depth];
              const old =
                held?.name === frame.name ? held.vars.find(([n]) => n === name)?.[1] : undefined;
              const used = new Set((now.used ?? []).filter(([n]) => n === name).map(([, i]) => i));
              return (
                <div key={name} className="step-box">
                  <code>{name}</code>
                  <Value box={box} old={old} used={used} locale={locale} />
                </div>
              );
            })}
          </div>
        ) : null,
      )}
      {trace.text && (
        <div className="step-screen">
          <span>{t.screen}</span>
          {shown || added ? (
            <pre>
              {shown}
              <mark>{added}</mark>
            </pre>
          ) : (
            <p>{t.nothing}</p>
          )}
        </div>
      )}
    </div>
  );
}

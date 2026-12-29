import { useEffect, useRef, useState, useMemo, type CSSProperties } from 'react';
import {
  ArrowRight,
  ArrowLeft,
  Check,
  Play,
  Pause,
  RotateCcw,
  Expand,
  Shrink,
  Terminal,
  X,
} from 'lucide-react';
import { pythonSpans } from '../lib/python-highlight';
import '../styles/step-view.css';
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
    code: 'Source code with the latest line highlighted',
    boxes: 'What is in each box now',
    inside: (name: string) => `Inside ${name}`,
    screen: 'On screen',
    nothing: 'Nothing printed yet',
    filled: 'With the values filled in',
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
    filled: '把数代进去',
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

function Highlight({ text }: { text: string }) {
  return (
    <code>
      {pythonSpans(text).map(([kind, value], i) => (
        <span key={i} className={kind ? 'py-' + kind : undefined}>
          {value}
        </span>
      ))}
    </code>
  );
}

function StateBoxes({ trace, at, locale }: { trace: Trace; at: number; locale: Locale }) {
  const t = copy[locale];
  const now = trace.steps[at - 1],
    before = trace.steps[at - 2];
  const noVars = !now?.frames.some((f) => f.vars.length);
  const empty = locale === 'zh' ? '还没有保存的变量' : 'No variables stored yet';
  return (
    <div className="step-values" tabIndex={0} role="group" aria-label={t.boxes}>
      {noVars && <span className="no-boxes">{empty}</span>}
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
              const container = box.k === 'row' || box.k === 'table' || box.k === 'pairs';
              const fresh = !same(box, old);
              const previous =
                !container && old && !Array.isArray(old.v) && fresh ? String(old.v) : null;
              return (
                <div
                  key={name}
                  className={
                    'step-box' + (container ? ' collection' : '') + (fresh ? ' changed' : '')
                  }
                  data-assigned={name}
                  data-depth={depth}
                  data-long={
                    (!container && (name.length > 13 || String(box.v).length > 6)) || undefined
                  }
                >
                  <code>{name}</code>
                  <Value key={fresh ? at : 0} box={box} old={old} used={used} locale={locale} />
                  {previous !== null && (
                    <small className="step-old">
                      {locale === 'zh' ? '之前为 ' : 'Was '}
                      {previous}
                    </small>
                  )}
                </div>
              );
            })}
          </div>
        ) : null,
      )}
    </div>
  );
}
type Wire = { route: string; tip: string; color: string; name: string };
function AssignmentLinks({ trace, at, full }: { trace: Trace; at: number; full: boolean }) {
  const ref = useRef<SVGSVGElement>(null);
  const [paths, draw] = useState<Wire[]>([]);
  useEffect(() => {
    const svg = ref.current;
    const area = svg?.parentElement;
    if (!area || !svg) return;
    const code = area.querySelector<HTMLElement>('.step-code')!;
    const values = area.querySelector<HTMLElement>('.step-values')!;
    const written = trace.steps[at - 1]?.to?.[0];
    const assigned =
      written && trace.steps[at - 1]?.frames.length === 1
        ? [...values.querySelectorAll<HTMLElement>('[data-assigned]')].find(
            (el) => el.dataset.assigned === written,
          )
        : null;
    const changed = assigned ?? values.querySelector<HTMLElement>('.step-box.changed');
    if (changed) {
      const box = changed.getBoundingClientRect(),
        port = values.getBoundingClientRect();
      if (box.top < port.top || box.bottom > port.bottom)
        values.scrollTop += box.top - port.top - 12;
    }
    let raf = 0,
      active = true;
    const measure = () => {
      if (!active) return;
      const items = values.querySelectorAll<HTMLElement>('.step-box');
      const root = svg.getBoundingClientRect(),
        frame = code.getBoundingClientRect(),
        port = values.getBoundingClientRect();
      if (
        items.length > 3 ||
        values.querySelector('.collection,[data-long]') ||
        !root.width ||
        port.left < frame.right - 1 ||
        code.scrollWidth > code.clientWidth + 1
      ) {
        draw([]);
        return;
      }
      const next: Wire[] = [];
      const step = trace.steps[at - 1];
      items.forEach((item, k) => {
        const name = item.dataset.assigned!;
        const here = Number(item.dataset.depth);
        if (here !== 0 || step?.frames.length !== 1 || item.classList.contains('collection'))
          return;
        const writer = trace.steps
          .slice(0, at)
          .reverse()
          .find((x) => x.frames.length === 1 && x.to?.includes(name));
        if (!writer) return;
        const line = code.children[writer.line - 1]?.querySelector('code');
        if (!line) return;
        const from = line.getBoundingClientRect(),
          to = item.getBoundingClientRect();
        if (
          from.bottom > frame.bottom - 1 ||
          from.top < frame.top + 1 ||
          to.top < port.top ||
          to.top > port.bottom ||
          to.left < frame.right + 8
        )
          return;
        const x = from.right - root.left + 8,
          y = from.top - root.top + from.height / 2;
        const X = to.left - root.left + to.width / 2,
          Y = to.top - root.top - 6;
        const corner = frame.right - root.left - 20 + 10 * k;
        const high = 14 + (items.length - k - 1) * 11;
        // A repeated assignment can be further down the same line. Suppress
        // a wire wherever the vertical leg would cross source text.
        if (
          Array.from(code.children)
            .slice(0, writer.line - 1)
            .some((row) => {
              const bounds = row.querySelector('code')!.getBoundingClientRect();
              return bounds.bottom > frame.top && bounds.right > corner + root.left - 7;
            })
        )
          return;
        if (corner < x + 18 || Y < high + 16 || y < high + 20 || X < corner + 14) return;
        const color = getComputedStyle(item).getPropertyValue('--step-glow');
        next.push({
          name,
          color,
          route: `M${x} ${y}H${corner - 10}q10 0 10 -10V${high + 10}q0 -10 10 -10H${X - 10}q10 0 10 10V${Y}`,
          tip: `M${X - 6} ${Y - 6}L${X} ${Y + 1}L${X + 6} ${Y - 6}`,
        });
      });
      draw(next);
    };
    const queue = () => {
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(measure);
    };
    const observer = new ResizeObserver(queue);
    observer.observe(area);
    observer.observe(values);
    observer.observe(code);
    values.addEventListener('scroll', queue);
    code.addEventListener('scroll', queue);
    document.fonts.ready.then(() => {
      if (active) queue();
    });
    measure();
    return () => {
      active = false;
      cancelAnimationFrame(raf);
      observer.disconnect();
      values.removeEventListener('scroll', queue);
      code.removeEventListener('scroll', queue);
    };
  }, [trace, at, full]);
  return (
    <svg ref={ref} className="step-wires" aria-hidden="true">
      {paths.map(({ name, route, tip, color }) => (
        <g
          key={name}
          fill="none"
          stroke={color}
          color={color}
          strokeWidth="2.6"
          strokeLinecap="round"
          strokeLinejoin="round"
        >
          <path d={route} />
          <path
            d={route}
            pathLength="100"
            stroke="white"
            strokeDasharray="4 104"
            className="step-beam"
          />
          <path d={tip} />
        </g>
      ))}
    </svg>
  );
}

/** Recorded once or captured from this edited program in its Python worker.
 * The player only consumes trace data, without replaying side effects. */
export default function StepView({
  code,
  trace,
  locale,
  onClose,
  targets,
}: {
  code: string;
  trace: Trace;
  locale: Locale;
  targets?: readonly { name: string; label: string }[];
  onClose?: () => void;
}) {
  const zh = locale === 'zh',
    t = copy[locale];
  const last = trace.steps.length;
  const [at, setAt] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [full, expand] = useState(false);
  const holder = useRef<HTMLDialogElement>(null);
  const source = useRef<HTMLOListElement>(null);
  const output = useRef<HTMLPreElement>(null);
  const toggle = useRef<HTMLButtonElement>(null);
  // Locate assignments in the recorded execution, never by source line or
  // substring. An edited program may rename a variable, skip a branch, or
  // assign it many times. In that case use the last assignment actually run.
  const stops = useMemo(
    () =>
      targets?.flatMap(({ name, label }, j) => {
        const frame = trace.steps.findLastIndex(
          (s) => s.kind === 'line' && s.frames.length === 1 && s.to?.includes(name),
        );
        return frame === undefined || frame < 0
          ? []
          : [{ name, label, part: j + 1, frame: frame + 1 }];
      }) ?? [],
    [targets, trace],
  );
  const lines = useMemo(() => code.split('\n'), [code]);
  useEffect(() => {
    if (!playing || at >= last) return;
    const timer = window.setTimeout(() => {
      setAt(at + 1);
      if (at + 1 === last) setPlaying(false);
    }, 2000 / speed);
    const pause = () => {
      if (document.hidden) setPlaying(false);
    };
    document.addEventListener('visibilitychange', pause);
    return () => {
      window.clearTimeout(timer);
      document.removeEventListener('visibilitychange', pause);
    };
  }, [playing, at, last, speed]);
  useEffect(() => {
    if (full) holder.current?.showModal();
  }, [full]);
  const now = trace.steps[at - 1],
    before = trace.steps[at - 2];
  const letters = useMemo(() => [...trace.text], [trace.text]);
  const shown = letters.slice(0, before?.out ?? 0).join('');
  const added = letters.slice(before?.out ?? 0, now?.out ?? 0).join('');
  useEffect(() => {
    const list = source.current;
    if (list && !at) {
      list.scrollTop = 0;
      list.scrollLeft = 0;
    }
    const line = list?.querySelector<HTMLLIElement>('.is-on');
    if (list && line) {
      const row = line.getBoundingClientRect(),
        box = list.getBoundingClientRect();
      if (row.top < box.top || row.bottom > box.bottom)
        list.scrollTop += row.top - box.top - list.clientHeight * 0.36;
    }
    if (output.current) output.current.scrollTop = output.current.scrollHeight;
  }, [at, full]);
  const go = (n: number) => {
    setPlaying(false);
    setAt(Math.min(last, Math.max(0, n)));
  };
  const title = zh ? '逐行看 Python' : 'Python step debugger';
  const big = zh ? '放大逐行演示' : 'Enlarge debugger',
    small = zh ? '退出放大' : 'Exit enlarged view';
  const close = () => {
    setPlaying(false);
    expand(false);
    requestAnimationFrame(() => toggle.current?.focus({ preventScroll: true }));
  };
  const handleZoom = () => {
    setPlaying(false);
    if (full) holder.current?.close();
    else expand(true);
  };
  const steps = last > 0 && last <= 12;
  const screen = (
    <div
      className="step"
      data-expanded={full}
      tabIndex={-1}
      role="group"
      aria-label={title}
      aria-keyshortcuts="ArrowLeft ArrowRight Home End"
      onKeyDown={(e) => {
        if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
        const target = e.target as HTMLElement;
        if (target.closest('input,select,.step-code,.step-values,pre')) return;
        const i = { ArrowLeft: at - 1, ArrowRight: at + 1, Home: 0, End: last }[e.key];
        if (i === undefined) return;
        e.preventDefault();
        go(i);
        if (target.closest('.step-stations')) {
          const button = e.currentTarget.querySelector<HTMLButtonElement>(
            '.step-stations button:nth-child(' + Math.max(1, Math.min(last, i)) + ')',
          );
          button?.focus({ preventScroll: true });
        } else if (target.closest('.step-bar button') && (i <= 0 || i >= last))
          e.currentTarget.focus({ preventScroll: true });
      }}
    >
      <div className="step-lab">
        <div className="step-head">
          <strong>
            <span className="py-icon" aria-hidden />
            {title}
          </strong>
          <button
            ref={toggle}
            type="button"
            aria-label={full ? small : big}
            title={full ? small : big}
            onClick={handleZoom}
          >
            {full ? <Shrink size={19} /> : <Expand size={19} />}
          </button>
          <button
            type="button"
            onClick={() => go(0)}
            disabled={at === 0 && !playing}
            aria-label={zh ? '从第一行重新看' : 'Reset steps'}
          >
            <RotateCcw size={18} />
            <span>{zh ? '重置' : 'Reset'}</span>
          </button>
        </div>
        {stops.length > 0 && (
          <div
            className="step-targets"
            role="group"
            aria-label={zh ? '跳到计算结果的赋值行' : 'Jump to a calculation'}
          >
            {stops.map(({ name, label, part, frame }) => (
              <button
                key={name}
                type="button"
                data-target-name={name}
                aria-pressed={at === frame}
                title={label}
                aria-label={
                  zh ? `第 ${part} 步，${label}，${name}` : `Step ${part}, ${label}, ${name}`
                }
                onClick={() => go(frame)}
              >
                <small>{part}</small>
                <code>{name}</code>
              </button>
            ))}
          </div>
        )}
        <div className="step-visual">
          <ol className="step-code" ref={source} aria-label={t.code} tabIndex={0}>
            {lines.map((line, i) => (
              <li
                key={i}
                aria-current={now?.line === i + 1 ? 'step' : undefined}
                className={
                  now?.line === i + 1 ? (now.kind === 'error' ? 'is-on is-bad' : 'is-on') : ''
                }
              >
                <Highlight text={line || ' '} />
              </li>
            ))}
          </ol>
          <StateBoxes trace={trace} at={at} locale={locale} />
          <AssignmentLinks trace={trace} at={at} full={full} />
        </div>
        <div className="step-screen">
          <span>
            <Terminal size={20} aria-hidden />
            {t.screen}
          </span>
          {shown || added ? (
            <pre ref={output} tabIndex={0}>
              {shown}
              <mark key={at}>{added}</mark>
            </pre>
          ) : (
            <p>{t.nothing}</p>
          )}
        </div>
        <div
          className="step-timeline"
          data-stations={steps}
          style={{ '--reached': (last ? (100 * at) / last : 0) + '%' } as CSSProperties}
        >
          {steps ? (
            <div className="step-stations" role="group" aria-label={t.slide}>
              {trace.steps.map((s, i) => (
                <button
                  key={i}
                  type="button"
                  onClick={() => go(i + 1)}
                  aria-label={
                    t.place(i + 1, last) + (zh ? '，第 ' + s.line + ' 行' : ', line ' + s.line)
                  }
                  aria-current={i + 1 === at ? 'step' : undefined}
                  data-passed={i < at}
                >
                  <i aria-hidden>{i + 1 < at && <Check size={17} />}</i>
                </button>
              ))}
            </div>
          ) : null}
          <input
            type="range"
            aria-label={t.slide}
            min={0}
            max={last}
            value={at}
            onChange={(e) => go(+e.target.value)}
            aria-valuetext={t.place(at, last)}
            disabled={!last}
          />
        </div>
      </div>
      <div className="step-bar">
        <button type="button" disabled={at === 0} onClick={() => go(at - 1)}>
          <ArrowLeft size={18} />
          {t.back}
        </button>
        <button type="button" disabled={at === last} onClick={() => go(at + 1)}>
          {t.next}
          <ArrowRight size={18} />
        </button>
        <button
          type="button"
          disabled={!last}
          className="is-main"
          onClick={() => {
            if (at === last) setAt(0);
            setPlaying(!playing);
          }}
        >
          {playing ? (
            <Pause size={17} fill="currentColor" />
          ) : at === last ? (
            <RotateCcw size={17} />
          ) : (
            <Play size={17} fill="currentColor" />
          )}
          {playing ? t.pause : at === last ? t.again : t.play}
        </button>
        <span>{t.place(at, last)}</span>
        <select
          value={speed}
          onChange={(e) => setSpeed(+e.target.value)}
          aria-label={zh ? '代码播放速度' : 'Code playback speed'}
        >
          {[0.5, 1, 1.5, 2].map((v) => (
            <option key={v} value={v}>
              {v}×
            </option>
          ))}
        </select>
        {onClose && (
          <button
            type="button"
            onClick={() => {
              if (full) holder.current?.close();
              onClose();
            }}
          >
            <X size={18} />
            {t.close}
          </button>
        )}
      </div>
      <div className="step-tell" aria-live="polite">
        <p>
          <span className="py-icon" aria-hidden />
          {tell(trace, at, locale)}
        </p>
        {now?.code && (
          <p className="step-filled">
            <span className="sr-only">{t.filled}</span>
            <Highlight text={now.code} />
          </p>
        )}
        {at === last && trace.more && <p>{t.more}</p>}
      </div>
    </div>
  );
  return (
    <>
      {!full && screen}
      <dialog ref={holder} className="step-dialog" aria-label={title} onClose={close}>
        {full && screen}
      </dialog>
    </>
  );
}

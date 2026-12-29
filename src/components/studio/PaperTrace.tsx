import { flushSync } from 'react-dom';
import { useEffect, useRef, useState } from 'react';
import {
  ArrowLeft,
  ArrowRight,
  RotateCcw,
  Check,
  Link2,
  ChartColumn,
  Shapes,
  Play,
  Pause,
  Minus,
  Plus,
} from 'lucide-react';
import { withReadyControls } from '../withReadyControls';
import type { Locale } from '../../lib/types';
import { type Trace, readTrace, traceURL, traceValue, traceMath } from '../../lib/paper-trace';
import type { Lens } from '../../lib/paper-picture';
import { readNote } from '../../lib/paper-picture';
import { Picture } from './PaperVisual';
import { walkthroughProgram } from '../../lib/paper-python';
import { PaperProgram } from './PaperProgram';
import type { Recipe } from '../../data/paper-python';
import { InputPlot } from './PaperPicture';
import { MathLine } from './MathLine';
import '../../styles/paper-trace.css';

function PaperTrace({
  t,
  paper,
  locale,
  lens,
  recipe,
}: {
  t: Trace;
  paper: string;
  locale: Locale;
  lens: Lens;
  recipe: Recipe;
}) {
  const zh = locale === 'zh';
  const [{ index, step }, set] = useState({ index: t.start, step: 0 });
  const [trend, showTrend] = useState(false);
  const [running, run] = useState(false);
  const revision = useRef(0);
  const [link, setLink] = useState<{ url: string; done: boolean }>();
  useEffect(() => {
    const restore = () => {
      revision.current++;
      run(false);
      showTrend(new URLSearchParams(location.search).get('view') === 'trend');
      set(readTrace(t, location.search));
      setLink(undefined);
    };
    restore();
    window.addEventListener('popstate', restore);
    // A deliberate jump moves focus to this control. Commit the new
    // value before the browser or a screen reader inspects it.
    const preset = () => flushSync(restore);
    window.addEventListener('aiwiki:paper-preset', preset);
    return () => {
      window.removeEventListener('popstate', restore);
      window.removeEventListener('aiwiki:paper-preset', preset);
    };
  }, [t]);
  function address(i: number, s: number, graph: boolean) {
    const url = traceURL(location.href, t, i, s);
    if (graph) url.searchParams.set('view', 'trend');
    else url.searchParams.delete('view');
    return url;
  }
  function move(i: number, s: number, graph = trend, automatic = false) {
    revision.current++;
    if (!automatic) run(false);
    set({ index: i, step: s });
    showTrend(graph);
    setLink(undefined);
    try {
      history.replaceState(history.state, '', address(i, s, graph));
    } catch {
      /* Some local previews disable the History API. */
    }
  }
  useEffect(() => {
    if (!running) return;
    const stop = () => run(false);
    const timer = window.setTimeout(() => {
      if (index === t.rows.length - 1) {
        stop();
        return;
      }
      move(index + 1, step, trend, true);
    }, 1100);
    document.addEventListener('visibilitychange', stop);
    return () => {
      window.clearTimeout(timer);
      document.removeEventListener('visibilitychange', stop);
    };
  }, [running, index, step, trend, t]);
  async function share() {
    run(false);
    const origin = revision.current;
    const url = address(index, step, trend).href;
    let done = false;
    try {
      await navigator.clipboard.writeText(url);
      done = true;
    } catch {
      /* Show the URL for manual copying. */
    }
    if (origin === revision.current) setLink({ url, done });
  }
  const col = step + 1,
    row = t.rows[index]!,
    last = t.rows.length - 1;
  const note = readNote(lens.notes[step]!, row);
  const formula = traceMath(t, step, index);
  const text = t.steps[step]!.label[locale];
  const label = t.input[locale];
  const input = traceValue(row[0]!);
  const result = traceValue(row[col]!);
  return (
    <div
      className="trace-work"
      data-active-step={col}
      onKeyDown={(e) => {
        if (e.key === 'Escape') run(false);
      }}
    >
      <div className="trace-head">
        <h2 id="trace-title">{t.title[locale]}</h2>
        <button type="button" onClick={() => move(t.start, 0, false)}>
          <RotateCcw size={17} aria-hidden />
          {zh ? '重置' : 'Reset'}
        </button>
      </div>
      <p className="trace-assume">
        <span>{zh ? '教学算例' : 'Worked example'}</span>{' '}
        {t.note[locale].replace(zh ? /^教学(?:算例|题)。\s*/ : /^Teaching example\.\s*/, '')}
      </p>
      <div className="trace-grid">
        <div className="trace-choices">
          <label className="trace-dial">
            {label}
            <strong>{input}</strong>
            <input
              type="range"
              min="0"
              max={t.rows.length - 1}
              step="1"
              value={index}
              aria-label={label}
              aria-valuetext={input}
              onChange={(e) => move(+e.target.value, step)}
            />
          </label>
          <div className="trace-bounds">
            <button
              type="button"
              aria-label={zh ? '上个输入' : 'Previous input'}
              disabled={index === 0}
              onClick={() => move(index - 1, step)}
            >
              <Minus size={16} aria-hidden />
            </button>
            <span>
              {index + 1} / {t.rows.length}
            </span>
            <button
              type="button"
              aria-label={zh ? '下个输入' : 'Next input'}
              disabled={index === last}
              onClick={() => move(index + 1, step)}
            >
              <Plus size={16} aria-hidden />
            </button>
            <button
              className="trace-sweep"
              type="button"
              aria-pressed={running}
              onClick={() => {
                if (running) {
                  run(false);
                  return;
                }
                if (index === last) move(0, step);
                run(true);
              }}
            >
              {running ? <Pause size={15} /> : <Play size={15} />}
              {running ? (zh ? '暂停' : 'Pause') : zh ? '逐个看' : 'Play inputs'}
            </button>
          </div>
          <div
            className="trace-steps"
            role="group"
            aria-label={zh ? '展开计算步骤' : 'Inspect a calculation step'}
          >
            {t.steps.map(({ label }, s) => (
              <button
                type="button"
                key={s}
                aria-pressed={s === step}
                onClick={() => move(index, s)}
              >
                <span>
                  <small>{zh ? '第 ' : 'Step '}</small>
                  {s + 1}
                  <small>{zh ? ' 步' : ''}</small>
                </span>
                <b>{label[locale]}</b>
                <strong>{traceValue(row[s + 1]!)}</strong>
              </button>
            ))}
          </div>
        </div>
        <figure className="trace-chart">
          <figcaption>
            <span>{text}</span>
            <strong>{result}</strong>
          </figcaption>
          <div
            role="group"
            className="trace-views"
            aria-label={zh ? '图示方式' : 'View this calculation'}
          >
            <button type="button" aria-pressed={!trend} onClick={() => move(index, step, false)}>
              <Shapes size={17} />
              {zh ? '图解原理' : 'How it works'}
            </button>
            <button type="button" aria-pressed={trend} onClick={() => move(index, step, true)}>
              <ChartColumn size={17} />
              {zh ? '比较输入' : 'Compare inputs'}
            </button>
          </div>
          {!trend ? (
            <Picture locale={locale} row={row} step={step} lens={lens} />
          ) : (
            <InputPlot
              locale={locale}
              t={t}
              index={index}
              step={step}
              onSelect={(i) => move(i, step)}
            />
          )}
          <MathLine
            label={(zh ? '第 ' + col + ' 步' : 'Step ' + col + ' of 3') + ' · ' + text}
            compact
            zh={zh}
            rule={formula}
          />
          <span className="sr-only" role="status" aria-live={running ? 'off' : 'polite'}>
            {label} {input}. {col}. {text} {result}. {trend ? '' : note}
          </span>
          <div className="trace-actions">
            <button
              type="button"
              aria-label={zh ? '上一步' : 'Previous step'}
              disabled={step === 0}
              onClick={() => move(index, step - 1)}
            >
              <ArrowLeft size={18} />
            </button>
            <button type="button" className="trace-do" onClick={() => move(index, (step + 1) % 3)}>
              {step === 2 ? (zh ? '再算一遍' : 'Start again') : zh ? '下一步' : 'Next step'}
              {step === 2 ? <RotateCcw size={16} /> : <ArrowRight size={17} />}
            </button>
            <button type="button" className="trace-share" onClick={share}>
              {link?.done ? <Check size={17} /> : <Link2 size={17} />}
              {link?.done ? (zh ? '已复制' : 'Copied') : zh ? '复制链接' : 'Copy link'}
            </button>
          </div>
          {link && !link.done && (
            <input
              className="trace-url"
              aria-label={zh ? '本步链接' : 'Link to this step'}
              value={link.url}
              readOnly
              onFocus={(e) => e.target.select()}
            />
          )}
        </figure>
      </div>
      {/* The reader may open either native disclosure while Astro loads the island.
          Keep that DOM-owned open state instead of forcing it back to closed. */}
      <details suppressHydrationWarning className="trace-table" onToggle={() => run(false)}>
        <summary>
          {zh ? '核对所有输入和中间值' : 'Check every input and intermediate result'}
        </summary>
        <p className="trace-rounding">
          {zh
            ? '点选首列可切换输入。显示值可能经过舍入，下一步仍用完整数值。'
            : 'Select the first column to change the input. The display rounds long numbers. Each step uses the full value from the last one.'}
        </p>
        <div className="trace-sheet" tabIndex={0} role="region" aria-label={t.title[locale]}>
          <table>
            <thead>
              <tr>
                <th scope="col">{label}</th>
                {t.steps.map((s, i) => (
                  <th key={i} scope="col">
                    {s.label[locale]}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {t.rows.map((r, i) => (
                <tr key={i} className={i === index ? 'trace-row' : ''}>
                  <th scope="row">
                    <button type="button" aria-pressed={index === i} onClick={() => move(i, step)}>
                      {traceValue(r[0]!)}
                    </button>
                  </th>
                  {r.slice(1).map((v, j) => (
                    <td key={j}>{traceValue(v)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
      <PaperProgram
        current={walkthroughProgram(t, recipe, index, locale)}
        paper={paper}
        locale={locale}
        stop={() => run(false)}
      />
    </div>
  );
}
export default withReadyControls(PaperTrace);

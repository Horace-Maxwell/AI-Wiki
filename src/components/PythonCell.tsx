import { withReadyControls } from './withReadyControls';
import { useEffect, useMemo, useRef, useState } from 'react';
import { codeKey } from '../lib/code-key.mjs';
import type { Trace } from '../lib/steps';
import type { Locale } from '../lib/types';
import StepView from './StepView';
import '../styles/lessons.css';
import '../styles/python-editor.css';
import { Check, Copy, Play, RotateCcw, Square, StepForward } from 'lucide-react';
import { pythonSpans } from '../lib/python-highlight';
import { comparePrint } from '../lib/project-lab';

const copy = {
  en: {
    label: 'Python code, editable',
    run: 'Run',
    steps: 'Watch line by line',
    stop: 'Stop',
    reset: 'Put the code back',
    loading: 'Starting Python. The first time takes a few seconds…',
    running: 'Running…',
    failed: 'Python could not start. Reload the page to try again.',
    stopped: 'Stopped.',
    quiet: 'The code ran. There was nothing to show.',
    output: 'Output',
    earlier: (n: number) => `Step ${n} has a mistake now. Repair it there, or put its code back:`,
  },
  zh: {
    label: '可以修改的 Python 代码',
    run: '运行',
    steps: '逐行看',
    stop: '停止',
    reset: '恢复原来的代码',
    loading: '正在启动 Python，第一次需要几秒钟……',
    running: '正在运行……',
    failed: 'Python 启动失败，请刷新页面重试。',
    stopped: '已停止。',
    quiet: '代码已运行，没有要显示的内容。',
    output: '输出',
    earlier: (n: number) => `第 ${n} 步的代码现在有错。先在那里改好，或者恢复原来的代码：`,
  },
};

// One Python for the whole page; it starts only when a reader first presses Run.
let worker: Worker | undefined;
let warm = false;
// Only one cell can listen to a given worker. Overlapping runs borrow
// independent workers, so stopping one cannot cancel another cell's run.
let occupied = false;
// On a project page: the code of every step as it stands now, so a change in step 1 reaches step 5.
const parts: string[] = [];
export type ProjectCell = {
  project: string;
  id: string;
  expected: string;
  solution?: boolean;
  task?: boolean;
};

function PythonCell({
  code,
  locale,
  steps = false,
  part,
  projectCell,
  after = 0,
  standalone = false,
  liveSteps,
  exercise,
}: {
  exercise?: {
    initial: string;
    reference: boolean;
    edit: (source: string) => void;
    pending: (busy: boolean) => void;
    report: (text: string, error: string) => void;
  };
  code: string;
  locale: Locale;
  /** Marks a cell that is meant to fail, for scripts/check-lesson-code.py. */
  breaks?: boolean;
  /** Opens the line-by-line view straight away. */
  steps?: boolean;
  /** The number of this step on a project page, from 1. */
  part?: number;
  projectCell?: ProjectCell;
  /** How many steps of the page run first, unseen. */
  after?: number;
  /** A long, standalone program is run as one unit, without step recording. */
  standalone?: boolean;
  /** Interactive paper inputs generate Python at runtime. The local worker records these directly. */
  liveSteps?: readonly { name: string; label: string }[];
}) {
  const t = copy[locale];
  const start = code.trim();
  const [text, setText] = useState(exercise?.initial ?? start);
  const [output, setOutput] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [copied, setCopied] = useState<'idle' | 'ok' | 'fail'>('idle');
  const marks = useMemo(() => pythonSpans(text), [text]);
  const painter = useRef<HTMLElement>(null);
  const numbers = useRef<HTMLDivElement>(null);
  const input = useRef<HTMLTextAreaElement>(null);
  const zh = locale === 'zh';
  const rowCount = text.split('\n').length;
  const [report, compare] = useState<ReturnType<typeof comparePrint>>();
  const [outdated, dirty] = useState(false);
  const [awaiting, wait] = useState(!!projectCell && after > 0);
  const [recovered, loaded] = useState(false);
  const [blocked, block] = useState(false);
  const storageKey =
    projectCell && !projectCell.solution
      ? 'aiwiki:project-edit:1:' + locale + ':' + projectCell.project + ':' + projectCell.id
      : '';
  const sync = () => {
    const a = input.current;
    if (!a || !painter.current || !numbers.current) return;
    painter.current.style.transform = `translate(${-a.scrollLeft}px,${-a.scrollTop}px)`;
    numbers.current.style.transform = `translateY(${-a.scrollTop}px)`;
  };
  useEffect(() => {
    sync();
    setCopied('idle');
  }, [text]);
  useEffect(() => {
    if (copied === 'idle') return;
    const timer = window.setTimeout(() => setCopied('idle'), 2200);
    return () => window.clearTimeout(timer);
  }, [copied]);
  const [watched, setWatched] = useState<{ code: string; trace: Trace }>();
  const cleanup = useRef<() => void>(() => {});
  // A trace request can finish after the learner has edited, run or reset the
  // cell. Invalidate it before touching the active source or worker.
  const traceRequest = useRef<AbortController | undefined>(undefined);
  const cancelTrace = () => {
    traceRequest.current?.abort();
    traceRequest.current = undefined;
  };
  function draft(next: string) {
    if (!storageKey) return;
    compare(undefined);
    dirty(false);
    loaded(false);
    try {
      if (next === start || next.length > 64000) sessionStorage.removeItem(storageKey);
      else sessionStorage.setItem(storageKey, next);
      block(next.length > 64000);
    } catch {
      block(true);
    }
    if (part) {
      parts[part - 1] = next;
      window.dispatchEvent(new CustomEvent<number>('aiwiki:project-code', { detail: part }));
    }
  }
  useEffect(() => {
    if (!projectCell) return;
    let saved = start;
    if (storageKey)
      try {
        const local = sessionStorage.getItem(storageKey);
        if (local !== null && local.length <= 64000 && local !== start) {
          saved = local;
          setText(saved);
          loaded(true);
        }
      } catch {
        block(true);
      }
    const updated = (e: Event) => {
      wait(!Array.from({ length: after }, (_, i) => parts[i]).every((s) => s !== undefined));
      const changed = (e as CustomEvent<number>).detail;
      if (changed <= after) {
        if (input.current?.closest('.pycell')?.querySelector('.pycell-out pre, .step')) dirty(true);
        compare(undefined);
        setWatched(undefined);
        cancelTrace();
      }
    };
    window.addEventListener('aiwiki:project-code', updated);
    if (part) parts[part - 1] = saved;
    window.dispatchEvent(new CustomEvent<number>('aiwiki:project-code', { detail: Infinity }));
    return () => {
      window.removeEventListener('aiwiki:project-code', updated);
      if (part) delete parts[part - 1];
    };
  }, [projectCell, storageKey, start, part, after]);
  useEffect(() => {
    if (steps) void watch(true);
    return () => {
      cancelTrace();
      cleanup.current();
    };
    // Only when the page opens.
  }, []);

  /** Show the recorded steps, or record them now when the code has been changed. */
  const watchButton = useRef<HTMLButtonElement>(null);
  const requestedFocus = useRef(false);
  const showSteps = () => {
    const panel = watchButton.current?.closest('.pycell')?.querySelector<HTMLElement>('.step');
    if (!panel) return;
    panel.focus({ preventScroll: true });
    panel.scrollIntoView({ block: 'nearest' });
  };
  useEffect(() => {
    if (watched && requestedFocus.current) {
      requestedFocus.current = false;
      if (
        watchButton.current === document.activeElement ||
        document.body === document.activeElement
      )
        showSteps();
    }
  }, [watched]);
  const watch = async (auto = false) => {
    if (watched) {
      showSteps();
      return;
    }
    requestedFocus.current = !auto;
    cancelTrace();
    if (text === start && !projectCell && !liveSteps) {
      const request = new AbortController();
      traceRequest.current = request;
      try {
        const response = await fetch(`/steps/${codeKey(start)}.json`, { signal: request.signal });
        if (response.ok) {
          const trace = (await response.json()) as Trace;
          if (request.signal.aborted) return;
          setError('');
          setOutput('');
          setWatched({ code: start, trace });
          return;
        }
      } catch {
        // No recording here. The current source can still run in Python.
      }
      if (request.signal.aborted) return;
    }
    if (!auto) run(true);
  };
  const run = (record = false) => {
    if (awaiting) return;
    const before = parts.slice(0, after);
    dirty(false);
    compare(undefined);
    cancelTrace();
    exercise?.pending(true);
    setWatched(undefined);
    cleanup.current();
    const shared = !occupied;
    let current: Worker;
    try {
      current = (shared && worker) || new Worker('/py-worker.js', { type: 'module' });
      if (shared) {
        worker = current;
        occupied = true;
      }
    } catch {
      exercise?.pending(false);
      setError(t.failed);
      return;
    }
    setBusy(true);
    setError('');
    setOutput(shared && warm ? t.running : t.loading);
    let finished = false;
    const fail = () => {
      cleanup.current();
      setBusy(false);
      setOutput('');
      exercise?.pending(false);
      setError(t.failed);
    };
    const listen = ({ data }: MessageEvent) => {
      if (data.type === 'ready') {
        if (shared) warm = true;
        setOutput(t.running);
      } else if (data.type === 'failed') fail();
      else {
        exercise?.pending(false);
        if (!record) exercise?.report(data.text || '', data.error || '');
        const stale = before.some((p, i) => p !== parts[i]);
        if (projectCell && !stale && !record && !data.error && !projectCell.solution) {
          const result = comparePrint(data.text || '', projectCell.expected);
          compare(result);
        }
        finished = true;
        if (shared) warm = true;
        cleanup.current();
        setBusy(false);
        setError(data.step ? `${t.earlier(data.step)}\n${data.error}` : data.error);
        if (stale) {
          setOutput('');
          setError('');
          dirty(true);
          return;
        }
        if (data.trace && data.trace.steps.length) {
          setOutput('');
          setWatched({ code: text, trace: data.trace });
        } else setOutput(data.text || (data.error ? '' : t.quiet));
      }
    };
    current.addEventListener('message', listen);
    current.addEventListener('error', fail);
    cleanup.current = () => {
      current.removeEventListener('message', listen);
      current.removeEventListener('error', fail);
      if (shared) occupied = false;
      if (!finished || !shared) {
        current.terminate();
        if (shared) {
          worker = undefined;
          warm = false;
        }
      }
      cleanup.current = () => {};
    };
    current.postMessage({ code: text, steps: record, before });
  };
  const stop = () => {
    cleanup.current();
    exercise?.pending(false);
    setBusy(false);
    setOutput(t.stopped);
  };

  return (
    <div className="pycell" data-project-cell={projectCell?.id}>
      <div className="py-head">
        <span>
          <span className="py-icon" aria-hidden="true"></span>
          {projectCell?.solution
            ? zh
              ? '参考解法'
              : 'Solution'
            : projectCell?.task
              ? zh
                ? '你的 Python 代码'
                : 'Your Python'
              : exercise
                ? exercise.reference
                  ? zh
                    ? '参考解法'
                    : 'Solution'
                  : zh
                    ? '你的代码'
                    : 'Your code'
                : 'Python'}
        </span>
        <div>
          <button
            type="button"
            onClick={async () => {
              try {
                await navigator.clipboard.writeText(text);
                setCopied('ok');
              } catch {
                setCopied('fail');
                input.current?.select();
              }
            }}
          >
            {copied === 'ok' ? <Check size={17} /> : <Copy size={17} />}
            <span aria-live="polite">
              {copied === 'ok'
                ? zh
                  ? '已复制'
                  : 'Copied'
                : copied === 'fail'
                  ? zh
                    ? '请手动复制'
                    : 'Copy manually'
                  : zh
                    ? '复制'
                    : 'Copy'}
            </span>
          </button>
          <button
            disabled={busy || text === start}
            type="button"
            title={t.reset}
            aria-label={t.reset}
            onClick={() => {
              cancelTrace();
              setText(start);
              draft(start);
              exercise?.edit(start);
              setWatched(undefined);
              setError('');
              setOutput('');
              if (input.current) {
                input.current.scrollTop = 0;
                input.current.scrollLeft = 0;
              }
            }}
          >
            <RotateCcw size={17} />
            {zh ? '重置' : 'Reset'}
          </button>
        </div>
      </div>
      <div className="py-source">
        <div className="py-gutter" aria-hidden="true">
          <div ref={numbers}>
            {Array.from({ length: Math.min(9999, rowCount) }, (_, i) => i + 1).join('\n')}
          </div>
        </div>
        <div className="py-pane">
          <div className="py-overlay" aria-hidden="true">
            <code ref={painter}>
              {marks.map(([type, v], i) => (
                <span key={i} className={type ? 'py-' + type : undefined}>
                  {v}
                </span>
              ))}
            </code>
          </div>
          <textarea
            ref={input}
            onScroll={sync}
            aria-keyshortcuts="Control+Enter Meta+Enter"
            wrap="off"
            autoComplete="off"
            aria-label={t.label}
            value={text}
            rows={
              standalone
                ? 16
                : exercise
                  ? Math.min(15, Math.max(7, rowCount + 1))
                  : Math.max(2, Math.min(22, rowCount))
            }
            spellCheck={false}
            autoCapitalize="off"
            autoCorrect="off"
            readOnly={busy}
            onChange={(e) => {
              cancelTrace();
              setOutput('');
              setError('');
              setText(e.target.value);
              draft(e.target.value);
              exercise?.edit(e.target.value);
              setWatched(undefined);
            }}
            onKeyDown={(e) => {
              if (
                e.key === 'Enter' &&
                (e.metaKey || e.ctrlKey) &&
                !busy &&
                !e.nativeEvent.isComposing
              ) {
                e.preventDefault();
                run();
              }
            }}
          />
        </div>
      </div>
      <div className="pycell-bar">
        <button
          type="button"
          className="is-main"
          disabled={awaiting && !busy}
          onClick={busy ? stop : () => run()}
          title={busy ? t.stop : zh ? '运行 (⌘ / Ctrl + Enter)' : 'Run (⌘ / Ctrl + Enter)'}
        >
          {busy ? <Square size={16} fill="currentColor" /> : <Play size={17} fill="currentColor" />}
          {busy ? t.stop : t.run}
        </button>
        {(!standalone || !!liveSteps) && ((!part && !after) || projectCell) && (
          <button
            ref={watchButton}
            type="button"
            aria-expanded={Boolean(watched)}
            disabled={busy || awaiting}
            onClick={() => void watch()}
          >
            <StepForward size={18} />
            {t.steps}
          </button>
        )}
        <span className="py-key" aria-hidden="true">
          ⌘ / Ctrl + Enter
        </span>
      </div>
      {projectCell && (
        <div className="pc-message" role="status">
          {awaiting && <p>{zh ? '正在准备前面几步…' : 'Preparing earlier steps…'}</p>}
          {recovered && (
            <p>{zh ? '已恢复本标签页的草稿。' : 'Restored the draft from this tab.'}</p>
          )}
          {blocked && (
            <p>
              {zh
                ? '本次修改无法在标签页中暂存。请复制代码保留。'
                : 'This tab could not keep the edit. Copy the code to keep it.'}
            </p>
          )}
          {outdated && (
            <p>
              {zh
                ? '前面的步骤已修改。重新运行，查看现在的结果。'
                : 'An earlier step changed. Run again for a current result.'}
            </p>
          )}
          {report && (
            <div data-compare={report.match ? 'match' : 'different'}>
              {report.match ? (
                <>
                  <Check size={18} />
                  {zh ? '输出与原例一致。' : 'Output matches the example.'}
                </>
              ) : (
                <>
                  <strong>
                    {zh
                      ? '第 ' + report.line + ' 行与示例不同。'
                      : 'Line ' + report.line + ' differs from the example.'}
                  </strong>
                  <span>
                    {zh ? '原例' : 'Expected'} ·{' '}
                    {report.expected ?? (zh ? '没有这一行' : 'No line here')}
                  </span>
                  <span>
                    {zh ? '本次' : 'Yours'} ·{' '}
                    {report.actual ?? (zh ? '没有这一行' : 'No line here')}
                  </span>
                  <span>
                    {zh
                      ? '改了输入或做法，答案也可能随之改变。'
                      : 'A different input or method can explain a different result.'}
                  </span>
                </>
              )}
            </div>
          )}
        </div>
      )}
      {watched && (
        <StepView
          key={codeKey(JSON.stringify(watched.trace))}
          {...watched}
          targets={liveSteps}
          locale={locale}
          onClose={() => {
            setWatched(undefined);
            watchButton.current?.focus();
          }}
        />
      )}
      <div className="pycell-out" role="group" aria-live="polite" aria-label={t.output}>
        {output && !outdated && <pre>{output}</pre>}
        {error && !outdated && <pre className="is-error">{error}</pre>}
      </div>
    </div>
  );
}

export default withReadyControls(PythonCell);

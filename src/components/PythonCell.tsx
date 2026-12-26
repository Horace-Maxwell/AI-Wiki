import { useEffect, useRef, useState } from 'react';
import { codeKey } from '../lib/code-key.mjs';
import type { Trace } from '../lib/steps';
import type { Locale } from '../lib/types';
import StepView from './StepView';
import '../styles/lessons.css';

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

export default function PythonCell({
  code,
  locale,
  steps = false,
  part,
  after = 0,
  standalone = false,
}: {
  code: string;
  locale: Locale;
  /** Marks a cell that is meant to fail, for scripts/check-lesson-code.py. */
  breaks?: boolean;
  /** Opens the line-by-line view straight away. */
  steps?: boolean;
  /** The number of this step on a project page, from 1. */
  part?: number;
  /** How many steps of the page run first, unseen. */
  after?: number;
  /** A long, standalone program is run as one unit, without step recording. */
  standalone?: boolean;
}) {
  const t = copy[locale];
  const start = code.trim();
  const [text, setText] = useState(start);
  const [output, setOutput] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [watched, setWatched] = useState<{ code: string; trace: Trace }>();
  const cleanup = useRef<() => void>(() => {});
  if (part) parts[part - 1] = text;
  useEffect(() => {
    if (steps) void watch();
    return () => cleanup.current();
    // Only when the page opens.
  }, []);

  /** Show the recorded steps, or record them now when the code has been changed. */
  const watch = async () => {
    if (text === start) {
      try {
        const response = await fetch(`/steps/${codeKey(start)}.json`);
        if (response.ok) {
          setError('');
          setOutput('');
          setWatched({ code: start, trace: (await response.json()) as Trace });
          return;
        }
      } catch {
        // Not recorded: let Python do it below.
      }
    }
    if (!steps || text !== start) run(true);
  };
  const run = (record = false) => {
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
      setError(t.failed);
    };
    const listen = ({ data }: MessageEvent) => {
      if (data.type === 'ready') {
        if (shared) warm = true;
        setOutput(t.running);
      } else if (data.type === 'failed') fail();
      else {
        finished = true;
        if (shared) warm = true;
        cleanup.current();
        setBusy(false);
        setError(data.step ? `${t.earlier(data.step)}\n${data.error}` : data.error);
        if (data.trace) {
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
    current.postMessage({ code: text, steps: record, before: parts.slice(0, after) });
  };
  const stop = () => {
    cleanup.current();
    setBusy(false);
    setOutput(t.stopped);
  };

  return (
    <div className="pycell">
      <textarea
        aria-label={t.label}
        value={text}
        rows={standalone ? 16 : Math.max(2, text.split('\n').length)}
        spellCheck={false}
        autoCapitalize="off"
        autoCorrect="off"
        readOnly={busy}
        onChange={(e) => {
          setOutput('');
          setError('');
          setText(e.target.value);
          setWatched(undefined);
        }}
        onKeyDown={(e) => {
          if (e.key === 'Enter' && (e.metaKey || e.ctrlKey) && !busy) run();
        }}
      />
      <div className="pycell-bar">
        <button type="button" className="is-main" onClick={busy ? stop : () => run()}>
          {busy ? t.stop : t.run}
        </button>
        {!standalone && !part && !after && (
          <button type="button" disabled={busy} onClick={() => void watch()}>
            {t.steps}
          </button>
        )}
        {text !== start && (
          <button
            disabled={busy}
            type="button"
            onClick={() => {
              setText(start);
              setWatched(undefined);
              setError('');
              setOutput('');
            }}
          >
            {t.reset}
          </button>
        )}
      </div>
      {watched && (
        <StepView
          key={codeKey(JSON.stringify(watched.trace))}
          {...watched}
          locale={locale}
          onClose={() => setWatched(undefined)}
        />
      )}
      <div className="pycell-out" aria-live="polite" aria-label={t.output}>
        {output && <pre>{output}</pre>}
        {error && <pre className="is-error">{error}</pre>}
      </div>
    </div>
  );
}

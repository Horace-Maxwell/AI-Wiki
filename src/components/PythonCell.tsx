import { useEffect, useRef, useState } from 'react';
import type { Locale } from '../lib/types';
import '../styles/lessons.css';

const copy = {
  en: {
    label: 'Python code, editable',
    run: 'Run',
    stop: 'Stop',
    reset: 'Put the code back',
    loading: 'Starting Python. The first time takes a few seconds…',
    running: 'Running…',
    failed: 'Python could not start. Reload the page to try again.',
    stopped: 'Stopped.',
    quiet: 'The code ran. There was nothing to show.',
    output: 'Output',
  },
  zh: {
    label: '可以修改的 Python 代码',
    run: '运行',
    stop: '停止',
    reset: '恢复原来的代码',
    loading: '正在启动 Python，第一次需要几秒钟……',
    running: '正在运行……',
    failed: 'Python 启动失败，请刷新页面重试。',
    stopped: '已停止。',
    quiet: '代码已运行，没有要显示的内容。',
    output: '输出',
  },
};

// One Python for the whole page; it starts only when a reader first presses Run.
let worker: Worker | undefined;
let warm = false;

export default function PythonCell({
  code,
  locale,
}: {
  code: string;
  locale: Locale;
  /** Marks a cell that is meant to fail, for scripts/check-lesson-code.py. */
  breaks?: boolean;
}) {
  const t = copy[locale];
  const start = code.trim();
  const [text, setText] = useState(start);
  const [output, setOutput] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const cleanup = useRef<() => void>(() => {});
  useEffect(() => () => cleanup.current(), []);

  const run = () => {
    cleanup.current();
    worker ??= new Worker('/py-worker.js', { type: 'module' });
    const current = worker;
    setBusy(true);
    setError('');
    setOutput(warm ? t.running : t.loading);
    const fail = () => {
      cleanup.current();
      current.terminate();
      worker = undefined;
      warm = false;
      setBusy(false);
      setOutput('');
      setError(t.failed);
    };
    const listen = ({ data }: MessageEvent) => {
      if (data.type === 'ready') {
        warm = true;
        setOutput(t.running);
      } else if (data.type === 'failed') fail();
      else {
        warm = true;
        cleanup.current();
        setBusy(false);
        setError(data.error);
        setOutput(data.text || (data.error ? '' : t.quiet));
      }
    };
    current.addEventListener('message', listen);
    current.addEventListener('error', fail);
    cleanup.current = () => {
      current.removeEventListener('message', listen);
      current.removeEventListener('error', fail);
    };
    current.postMessage({ code: text });
  };
  const stop = () => {
    cleanup.current();
    worker?.terminate();
    worker = undefined;
    warm = false;
    setBusy(false);
    setOutput(t.stopped);
  };

  return (
    <div className="pycell">
      <textarea
        aria-label={t.label}
        value={text}
        rows={Math.max(2, text.split('\n').length)}
        spellCheck={false}
        autoCapitalize="off"
        autoCorrect="off"
        onChange={(e) => setText(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === 'Enter' && (e.metaKey || e.ctrlKey) && !busy) run();
        }}
      />
      <div className="pycell-bar">
        <button type="button" className="is-main" onClick={busy ? stop : run}>
          {busy ? t.stop : t.run}
        </button>
        {text !== start && (
          <button type="button" onClick={() => setText(start)}>
            {t.reset}
          </button>
        )}
      </div>
      <div className="pycell-out" aria-live="polite" aria-label={t.output}>
        {output && <pre>{output}</pre>}
        {error && <pre className="is-error">{error}</pre>}
      </div>
    </div>
  );
}

import { withReadyControls } from '../withReadyControls';
import { useEffect, useRef, useState } from 'react';
import {
  ArrowRight,
  Check,
  ChevronDown,
  ChevronRight,
  CodeXml,
  Download,
  Lightbulb,
  Play,
  RotateCcw,
  Square,
  X,
} from 'lucide-react';
import { repairs, type Repair } from '../../data/repairs';
import { loadProgress, saveProgress } from '../../lib/progress';
import { repairProgram, parseVerdicts, type Verdict } from '../../lib/repair-run';
import type { Locale } from '../../lib/types';

const token = (value: unknown): string =>
  value === null
    ? 'None'
    : Array.isArray(value)
      ? '[' + value.map(token).join(', ') + ']'
      : typeof value === 'number'
        ? String(Number(value.toFixed(7)))
        : String(value);

function Editor({
  task,
  locale,
  onResult,
  next,
}: {
  task: Repair;
  locale: Locale;
  onResult: (passed: boolean) => boolean;
  next?: () => void;
}) {
  const zh = locale === 'zh';
  const [source, setSource] = useState(task.starter);
  const [results, display] = useState<Verdict[]>([]);
  const [notes, log] = useState('');
  const [message, status] = useState('');
  const [busy, toggle] = useState(false);
  const [expanded, expand] = useState(0);
  const [tip, reveal] = useState(false);
  const [saved, record] = useState(true);
  const [dirty, mark] = useState(false);
  const [compare, preview] = useState<'proposal' | 'solution'>();
  const editor = useRef<HTMLTextAreaElement>(null);
  const worker = useRef<Worker | undefined>(undefined);
  const timeout = useRef<number>(0);
  const count = results.filter((v) => v.ok).length;
  const storage = `aiwiki.code.v1.${task.id}`;
  function stop() {
    clearTimeout(timeout.current);
    worker.current?.terminate();
    worker.current = undefined;
  }
  useEffect(() => {
    try {
      const local = sessionStorage.getItem(storage);
      if (local !== null && local.length < 20000) setSource(local);
    } catch {}
    return stop;
  }, [storage]);
  function edit(value: string) {
    setSource(value);
    display([]);
    log('');
    status('');
    mark(true);
    try {
      sessionStorage.setItem(storage, value);
    } catch {}
  }
  function run() {
    if (busy) return;
    display([]);
    log('');
    status(zh ? '正在准备 Python……' : 'Starting Python…');
    toggle(true);
    mark(false);
    function end(reason: string) {
      stop();
      status(reason);
      toggle(false);
    }
    try {
      const w = (worker.current ??= new Worker('/py-worker.js', { type: 'module' }));
      timeout.current = window.setTimeout(
        () =>
          end(
            zh
              ? '已在 45 秒后停止。检查循环或重试。'
              : 'Stopped after 45 seconds. Check your loop or retry.',
          ),
        45000,
      );
      w.onerror = () =>
        end(zh ? 'Python 启动失败，请刷新重试。' : 'Could not start Python. Reload to try again.');
      w.onmessage = ({ data }) => {
        if (data.type === 'ready') {
          status(zh ? '正在逐项检查……' : 'Checking cases…');
          return;
        }
        if (data.type === 'failed') {
          end(
            zh ? 'Python 启动失败，请刷新重试。' : 'Could not start Python. Reload to try again.',
          );
          return;
        }
        if (data.type !== 'done') return;
        clearTimeout(timeout.current);
        toggle(false);
        if (data.error) {
          status(data.error);
          record(onResult(false));
          return;
        }
        try {
          const { results: rows, printed } = parseVerdicts(data.text, task.tests.length);
          status('');
          display(rows);
          log(printed);
          const first = rows.findIndex((v) => !v.ok);
          expand(Math.max(0, first));
          record(onResult(first < 0));
        } catch {
          end(
            zh
              ? '没读到检查结果。请减少打印内容并保留函数名。'
              : 'No readable results. Keep the function name and reduce printed output.',
          );
        }
      };
      w.postMessage({ code: repairProgram(task, source) });
    } catch {
      end(zh ? '当前浏览器无法启动执行环境。' : 'This browser could not start the worker.');
    }
  }
  function download() {
    const url = URL.createObjectURL(
      new Blob([repairProgram(task, source)], { type: 'text/x-python' }),
    );
    const a = document.createElement('a');
    a.href = url;
    a.download = task.name + '-with-tests.py';
    a.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  const passed = !!results.length && results.every((r) => r.ok);
  const replace = (value: string) => {
    edit(value);
    preview(undefined);
    editor.current?.focus();
  };
  return (
    <div className="repair-panel">
      <div className="repair-brief">
        <h2>{task.title[locale]}</h2>
        <p>
          {task.task[locale]}{' '}
          {task.id !== 'split' && (zh ? '不要修改输入。' : 'Leave inputs unchanged.')}
        </p>
      </div>
      <div className="repair-actions">
        <button
          type="button"
          className="studio-button main"
          disabled={!source.trim() && !busy}
          data-run-tests
          onClick={() => {
            if (busy) {
              stop();
              toggle(false);
              status(zh ? '已停止。' : 'Stopped.');
            } else run();
          }}
        >
          {busy ? <Square size={15} fill="currentColor" /> : <Play size={16} fill="currentColor" />}
          {busy ? (zh ? '停止' : 'Stop') : zh ? '运行测试' : 'Run tests'}
        </button>
        <button
          type="button"
          className="studio-button"
          aria-pressed={compare === 'proposal'}
          onClick={() => preview(compare === 'proposal' ? undefined : 'proposal')}
        >
          <CodeXml size={17} />
          {zh ? '审查建议' : 'Review suggestion'}
        </button>
        <button
          type="button"
          className="studio-button quiet"
          onClick={() => reveal(!tip)}
          aria-expanded={tip}
        >
          <Lightbulb size={18} />
          {zh ? '提示' : 'Hint'}
        </button>
        <button
          type="button"
          className="studio-button quiet"
          disabled={busy}
          onClick={() => replace(task.starter)}
        >
          <RotateCcw size={16} />
          {zh ? '还原起始代码' : 'Reset code'}
        </button>
      </div>
      {tip && <p className="studio-note">{task.clue[locale]}</p>}
      {compare && (
        <div className="repair-review">
          <div>
            <h3>
              {compare === 'proposal'
                ? zh
                  ? '一份未经验证的修改建议'
                  : 'An untested suggestion'
                : zh
                  ? '参考解法'
                  : 'Worked solution'}
            </h3>
            <p>
              {compare === 'proposal'
                ? zh
                  ? '先找一组会让它出错的输入。这是一段特意写来练习审查的代码。'
                  : 'Find an input that would break this patch. This suggestion was written for the exercise.'
                : task.reason[locale]}
            </p>
            <button
              type="button"
              className="studio-button"
              disabled={busy}
              onClick={() => replace(task[compare])}
            >
              {zh ? '替换编辑框里的代码' : 'Replace editor contents'}
            </button>
          </div>
          <pre>
            <code>{task[compare]}</code>
          </pre>
        </div>
      )}
      <div className="repair-grid">
        <div className="repair-left">
          <div className="repair-source">
            <div>
              <code>{task.name}.py</code>
              <span>{zh ? '可编辑' : 'Editable'} · Ctrl / ⌘ + Enter</span>
            </div>
            <textarea
              ref={editor}
              aria-label={zh ? '修改 Python 函数' : 'Edit the Python function'}
              readOnly={busy}
              spellCheck="false"
              autoCapitalize="off"
              maxLength={19999}
              value={source}
              onChange={(e) => edit(e.target.value)}
              onKeyDown={(e) => {
                if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
                  e.preventDefault();
                  if (source.trim()) run();
                }
              }}
            />
          </div>
          <div className="repair-actions">
            <button type="button" className="studio-action" onClick={download}>
              <Download size={17} />
              {zh ? '下载代码和测试' : 'Download with tests'}
            </button>
            <button
              type="button"
              className="studio-action"
              aria-pressed={compare === 'solution'}
              onClick={() => preview(compare === 'solution' ? undefined : 'solution')}
            >
              {zh ? '查看解法' : 'Show solution'}
              <ChevronDown size={17} />
            </button>
          </div>
          {notes && <pre>{notes}</pre>}
          <small>
            {zh
              ? '代码在浏览器里运行。测试检查返回值和输入是否被修改。浮点数的绝对和相对容差均为 10⁻⁸。'
              : 'Runs in your browser. Tests compare return values and check for input mutation. Float tolerances are 10⁻⁸ for both relative and absolute differences.'}
          </small>
        </div>
        <div className="repair-outcomes">
          <header>
            <h3>{zh ? '测试用例' : 'Test cases'}</h3>
            <b data-passed={passed} role="status">
              {results.length
                ? zh
                  ? `通过 ${count} / ${results.length}`
                  : `${count} / ${results.length} passed`
                : dirty
                  ? zh
                    ? '待重测'
                    : 'Rerun needed'
                  : message
                    ? zh
                      ? '未完成测试'
                      : 'No completed tests'
                    : zh
                      ? '尚未运行'
                      : 'Not run yet'}
            </b>
          </header>
          {message && (
            <pre className="repair-message" role="status">
              {message}
            </pre>
          )}
          {!saved && (
            <p role="status">
              {zh ? '浏览器无法保存本次结果。' : 'This browser could not save your result.'}
            </p>
          )}
          {task.tests.map((test, i) => {
            const actual = results[i];
            const value = token(test.want);
            const open = expanded === i;
            return (
              <div className="repair-case" key={i} data-correct={actual?.ok}>
                <button type="button" onClick={() => expand(open ? -1 : i)} aria-expanded={open}>
                  <span>
                    {actual ? (
                      actual.ok ? (
                        <Check size={18} aria-label={zh ? '通过' : 'Pass'} />
                      ) : (
                        <X size={18} aria-label={zh ? '失败' : 'Fail'} />
                      )
                    ) : (
                      i + 1
                    )}
                  </span>
                  <code>
                    {task.name}({test.args.map(token).join(', ')})
                  </code>
                  {open ? <ChevronDown size={18} /> : <ChevronRight size={18} />}
                </button>
                {open && (
                  <div>
                    <p>{test.why[locale]}</p>
                    <p>
                      {zh ? '期望' : 'Expected'} <code>{value}</code>
                    </p>
                    {actual && (
                      <p>
                        {zh ? '得到' : 'Received'} <code>{actual.error ?? actual.actual}</code>
                      </p>
                    )}
                    {actual?.mutated && (
                      <p>{zh ? '函数修改了输入。' : 'The function changed an input.'}</p>
                    )}
                  </div>
                )}
              </div>
            );
          })}
          {passed && (
            <div className="studio-note">
              <p>
                {zh
                  ? '这些用例都通过了。再想一组边界输入，看看还有没有遗漏。'
                  : 'All listed cases passed. What boundary would you test next?'}
              </p>
              {next ? (
                <button type="button" className="studio-action" onClick={next}>
                  {zh ? '下一题' : 'Next challenge'} <ArrowRight size={17} />
                </button>
              ) : (
                <a className="studio-action" href={`/${locale}/explainers/train-gpt/`}>
                  {zh ? '试着训练 GPT' : 'Try training a GPT'} →
                </a>
              )}
            </div>
          )}
        </div>
      </div>
      <div className="studio-related">
        <a href={`/${locale}/learn/${task.lesson}/`}>{zh ? '补基础' : 'Review the lesson'}</a>
        <a href={`/${locale}/wiki/${task.topic}/`}>
          {zh ? '查看相关原理' : 'Read the underlying math'}
        </a>
        <a href={`/${locale}/learning/`}>{zh ? '我的学习记录' : 'My learning record'}</a>
      </div>
    </div>
  );
}

function RepairBench({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [current, choose] = useState(0),
    [passed, refresh] = useState<Record<string, boolean>>({});
  const task = repairs[current]!;
  const menu = useRef<HTMLElement>(null);
  useEffect(() => {
    const sync = () => {
      choose(
        Math.max(
          0,
          repairs.findIndex((t) => t.id === new URL(location.href).searchParams.get('task')),
        ),
      );
      refresh(loadProgress().repairs ?? {});
    };
    sync();
    window.addEventListener('popstate', sync);
    return () => window.removeEventListener('popstate', sync);
  }, []);
  function to(i: number, scroll = false) {
    const url = new URL(location.href);
    url.searchParams.set('task', repairs[i]!.id);
    url.hash = '';
    if (i !== current) history.pushState(null, '', url);
    choose(i);
    if (scroll) menu.current?.scrollIntoView({ block: 'start' });
  }
  return (
    <>
      <nav ref={menu} className="repair-tabs" aria-label={zh ? '选择练习' : 'Choose a repair'}>
        {repairs.map((r, i) => (
          <button key={r.id} aria-pressed={current === i} onClick={() => to(i)}>
            <span>
              {passed[r.id] ? (
                <Check size={17} aria-label={zh ? '最近测试通过' : 'Last run passed'} />
              ) : (
                i + 1
              )}
            </span>
            {r.name}
          </button>
        ))}
      </nav>
      <Editor
        key={task.id}
        task={task}
        locale={locale}
        next={current < repairs.length - 1 ? () => to(current + 1, true) : undefined}
        onResult={(ok) => {
          const p = loadProgress();
          p.repairs = { ...p.repairs, [task.id]: ok };
          refresh({ ...passed, [task.id]: ok });
          return saveProgress(p);
        }}
      />
    </>
  );
}

export default withReadyControls(RepairBench);

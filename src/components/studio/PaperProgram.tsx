import { lazy, Suspense, useEffect, useRef, useState } from 'react';
import { Download, RotateCcw } from 'lucide-react';
import type { ProgramSnapshot } from '../../lib/studio-program';
import { traceValue } from '../../lib/paper-trace';
import '../../styles/paper-program.css';
import type { Locale } from '../../lib/types';

const PythonCell = lazy(() => import('../PythonCell'));

/** Treat the selected numbers as a snapshot. Opening and closing the disclosure,
 * following another step and playing inputs must all preserve code edits. */
export function PaperProgram({
  current,
  locale,
  stop,
  paper,
}: {
  current: ProgramSnapshot;
  locale: Locale;
  stop?: () => void;
  paper: string;
}) {
  const [snapshot, capture] = useState<ProgramSnapshot>();
  const [ready, enable] = useState(false);
  const [confirm, ask] = useState(false);
  const ref = useRef<HTMLDetailsElement>(null);
  const file = paper + '-' + locale;
  const zh = locale === 'zh';
  useEffect(() => enable(true), []);
  useEffect(() => {
    if (ready && ref.current?.open && !snapshot) capture(current);
    ask(false);
  }, [ready, current.key, snapshot]);
  const shown = snapshot ?? current;
  const editable = !!snapshot;
  return (
    <details
      suppressHydrationWarning
      className="trace-program"
      data-pagefind-ignore
      ref={ref}
      onToggle={(e) => {
        stop?.();
        ask(false);
        if (ready && e.currentTarget.open && !snapshot) capture(current);
      }}
    >
      <summary>{zh ? '用 Python 逐行验算' : 'Walk through the Python'}</summary>
      <div className="trace-py-header">
        <p>
          {zh
            ? '点「逐行看」追踪代码里的变量。改一个数字再运行，看看哪一项先变。'
            : 'Choose “Watch line by line” to follow the variables. Edit one number and run it again. Which value changes first?'}
        </p>
        <dl>
          {shown.labels.map((name, j) => (
            <div key={j}>
              <dt>{name}</dt>
              <dd>
                <code>{shown.names[j]}</code> = <strong>{traceValue(shown.values[j]!)}</strong>
              </dd>
            </div>
          ))}
        </dl>
        <p>
          {zh
            ? '表格保留打开代码时的预期值。Python 可以多显示几位小数。离开或切换语言前，可下载修改过的代码。'
            : 'The table keeps the original values. Python can print more digits. Download your edits before leaving or switching languages.'}
        </p>
        {shown.instruction && <p>{shown.instruction}</p>}
        <div className="py-paper-tools">
          <span>
            {zh ? '代码取值' : 'Code setting'} · {shown.setting}
          </span>
          <a href={`/${locale}/examples/papers/${paper}.ipynb`} download={file + '.ipynb'}>
            <Download size={16} aria-hidden />
            {zh ? '原例笔记本' : 'Worked notebook'} · .ipynb
          </a>
          {editable && (
            <button
              type="button"
              onClick={() => {
                const textarea = ref.current?.querySelector('textarea');
                if (!textarea) return;
                const a = document.createElement('a');
                a.href = URL.createObjectURL(
                  new Blob([textarea.value], { type: 'text/plain;charset=utf-8' }),
                );
                a.download = file + '.py';
                a.click();
                setTimeout(() => URL.revokeObjectURL(a.href), 1000);
              }}
            >
              <Download size={16} aria-hidden />
              {zh ? '保存当前代码' : 'Save current code'} · .py
            </button>
          )}
        </div>
        {editable && shown.key !== current.key && (
          <div className="trace-refresh">
            {!confirm ? (
              <button
                type="button"
                onClick={() => {
                  stop?.();
                  ask(true);
                }}
              >
                <RotateCcw size={16} aria-hidden />
                {zh ? '载入当前输入' : 'Use current input'} · {current.setting}
              </button>
            ) : (
              <>
                <span>
                  {zh ? '要替换编辑器中的代码吗？' : 'Replace your edits with a fresh copy?'}
                </span>
                <button
                  type="button"
                  onClick={() => {
                    capture(current);
                    ask(false);
                  }}
                >
                  {zh ? '替换代码' : 'Replace code'}
                </button>
                <button type="button" onClick={() => ask(false)}>
                  {zh ? '保留改动' : 'Keep edits'}
                </button>
              </>
            )}
          </div>
        )}
      </div>
      {snapshot ? (
        <Suspense fallback={<p role="status">{zh ? '正在打开编辑器…' : 'Opening the editor…'}</p>}>
          <PythonCell
            key={snapshot.key}
            code={snapshot.code}
            locale={locale}
            standalone
            liveSteps={snapshot.names
              .slice(1)
              .map((name, i) => ({ name, label: snapshot.labels[i + 1]! }))}
          />
        </Suspense>
      ) : (
        <pre dir="ltr" tabIndex={0}>
          <code>{shown.code}</code>
        </pre>
      )}
    </details>
  );
}

import { lazy, Suspense, useEffect, useRef, useState } from 'react';
import { ChevronDown, RotateCcw } from 'lucide-react';
import type { Locale } from '../../lib/types';
import { readHead, tokens, type Lens } from '../../lib/qkv-lens';
import { headProgram } from '../../lib/qkv-python';

const PythonCell = lazy(() => import('../PythonCell'));
function capture(v: Lens, locale: Locale) {
  const row = readHead(v)[v.query];
  return {
    source: headProgram(v, locale),
    label: tokens[v.query],
    expected: row.out.map((x) => Number(x.toFixed(6))).join(', '),
  };
}
/** Copy only on request. Moving a slider or hiding the panel never destroys
 * edits to the code. The worker executes only on the explicit Run action. */
export function QkvPython({ locale, v }: { locale: Locale; v: Lens }) {
  const zh = locale === 'zh';
  const [snap, keep] = useState<ReturnType<typeof capture>>();
  const panel = useRef<HTMLDetailsElement>(null);
  const [version, restart] = useState(0);
  const [confirm, ask] = useState(false);
  const t = (en: string, cn: string) => (zh ? cn : en);
  const changed = !!snap && snap.source !== headProgram(v, locale);
  // Open is a native browser action, including before hydration. Wait for
  // the parent handoff before taking a snapshot. Never overwrite an edit.
  const [attached, setAttached] = useState(false);
  useEffect(() => setAttached(true), []);
  useEffect(() => {
    if (attached && panel.current?.open && !snap) keep(capture(v, locale));
  }, [attached, v, locale, snap]);
  return (
    <details
      ref={panel}
      className="qv-python"
      onToggle={(e) => {
        if (attached && e.currentTarget.open && !snap) keep(capture(v, locale));
      }}
    >
      <summary>
        {t('Run this row in Python', '用 Python 算这一行')}
        <ChevronDown size={20} />
      </summary>
      {snap && (
        <>
          <div className="qp-intro">
            <div>
              <p>
                {t(
                  'This is a copy of the diagram. Run it, then change one number in V and compare the two printed lines.',
                  '这里复制了图中的数字。先运行一次，再改 V 里的一个数，观察输出的两行分别有什么变化。',
                )}
              </p>
              <p>
                {t('Expected result for the unedited copy', '初始副本的预期结果')} ·{' '}
                <strong>
                  {snap.label} → [{snap.expected}]
                </strong>
              </p>
            </div>
            {changed && (
              <div className="qp-refresh">
                {!confirm ? (
                  <button type="button" onClick={() => ask(true)}>
                    <RotateCcw size={16} />
                    {t('Copy the latest diagram', '载入图中最新数值')}
                  </button>
                ) : (
                  <>
                    <p>
                      {t(
                        'Replace your code edits with the current diagram?',
                        '要用图中最新的数值覆盖你改过的代码吗？',
                      )}
                    </p>
                    <button
                      type="button"
                      onClick={() => {
                        keep(capture(v, locale));
                        restart(version + 1);
                        ask(false);
                      }}
                    >
                      {t('Replace code', '替换代码')}
                    </button>
                    <button type="button" onClick={() => ask(false)}>
                      {t('Keep edits', '保留改动')}
                    </button>
                  </>
                )}
              </div>
            )}
          </div>
          <Suspense fallback={<p role="status">{t('Opening Python…', '正在打开 Python…')}</p>}>
            <PythonCell key={version} standalone code={snap.source} locale={locale} />
          </Suspense>
          <p>
            {t(
              'The code uses only Python’s standard library. Copy any edits you want to keep before switching languages or reloading.',
              '代码只使用 Python 标准库。切换语言或刷新页面前，请复制想保留的代码改动。',
            )}
          </p>
        </>
      )}
    </details>
  );
}

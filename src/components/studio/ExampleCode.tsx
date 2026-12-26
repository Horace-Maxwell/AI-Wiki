import { lazy, Suspense } from 'react';
import type { MiniQuestion } from '../../data/experiments';
import type { Locale } from '../../lib/types';
import { questionPython } from '../../lib/question-python';
const PythonCell = lazy(() => import('../PythonCell'));
export type Snapshot = { n: number; copy: number };

/** Edits live in the editor. Changing the graph never discards them. */
export default function ExampleCode({
  active,
  locale,
  example,
  replace,
}: {
  active: MiniQuestion;
  locale: Locale;
  example: Snapshot;
  replace: () => void;
}) {
  const zh = locale === 'zh';
  return (
    <div className="question-python" id="example-python">
      <div>
        <b>{active.title[locale]}</b>
        <span>
          {zh
            ? '这份代码保留了打开时的数值，改动不会影响上图。'
            : 'This copy keeps the value you opened it with. Code edits run separately from the picture.'}
        </span>
        <button className="question-reload" type="button" onClick={replace}>
          {zh ? '用滑块数值替换代码' : 'Replace code with slider value'}
        </button>
      </div>
      <Suspense fallback={<p role="status">{zh ? '加载编辑器……' : 'Loading editor…'}</p>}>
        <PythonCell
          locale={locale}
          key={example.copy}
          code={questionPython(active.id, example.n)}
        />
      </Suspense>
    </div>
  );
}

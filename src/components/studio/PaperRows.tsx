import React, { lazy, Suspense, useEffect, useRef, useState } from 'react';
import type { Locale } from '../../lib/types';
import type { Review } from '../../data/research/review';
import type { ChartWork } from '../../lib/paper-chart-work';

const PythonCell = lazy(() => import('../PythonCell'));

export function PaperRows({
  calc,
  plot,
  pair,
  locale,
  offline = false,
}: {
  calc: ChartWork;
  plot: Review['comparison'];
  pair: [number, number];
  locale: Locale;
  offline?: boolean;
}): React.ReactElement {
  const zh = locale === 'zh';
  const [a, b] = pair;
  const editor = useRef<HTMLDetailsElement>(null);
  const [seed, save] = useState<string>();
  const [all, showAll] = useState(false);
  const [hydrated, enable] = useState(false);
  const load = () => {
    if (!offline && !seed && editor.current?.open)
      save(
        calc.code
          .replace(/^reference_row = \d+$/m, 'reference_row = ' + (a + 1))
          .replace(/^comparison_row = \d+$/m, 'comparison_row = ' + (b + 1)),
      );
  };
  useEffect(() => {
    enable(true);
    load();
  }, []);
  const heading = zh ? '逐行看怎么算' : 'How each row is calculated';
  const tags = zh ? ['基准', '对比', '同一行'] : ['Reference', 'Compare', 'Same row'];
  return (
    <details
      className="row-work"
      id="row-work"
      data-ref-label={tags[0]}
      data-compare-label={tags[1]}
      data-same-label={tags[2]}
      data-show-all={zh ? '展开全部行' : 'Show all rows'}
      data-show-selected={zh ? '只看选中行' : 'Selected rows only'}
      suppressHydrationWarning
      data-pagefind-ignore=""
    >
      <summary>
        <span>{heading}</span>
        <span className="row-sigma" aria-hidden="true">
          ∑
        </span>
      </summary>
      <div className="row-panel">
        <p>{calc.note}</p>
        {calc.rule && (
          <div
            dir="ltr"
            className="row-expression"
            tabIndex={0}
            dangerouslySetInnerHTML={{ __html: calc.rule }}
          />
        )}
        <p className="row-caption">
          {zh
            ? '代入数值，按图表精度显示结果。'
            : 'Substitute the numbers, then round to the chart’s precision.'}
        </p>
        <div className="row-lines">
          {plot.rows.map(([name, value], i) => {
            const pick = i === a && i === b ? 2 : i === a ? 0 : i === b ? 1 : -1;
            return (
              <section
                key={i}
                data-row-index={i}
                data-role={pick}
                hidden={hydrated && !all && pick < 0}
              >
                <div className="row-head">
                  <strong>
                    {i + 1} · {name[locale]}
                  </strong>
                  <span data-row-tag>{tags[pick]}</span>
                </div>
                <div className="row-math">
                  <div
                    className="row-expression"
                    dir="ltr"
                    tabIndex={0}
                    role="group"
                    aria-label={name[locale]}
                    dangerouslySetInnerHTML={{ __html: calc.rows[i]! }}
                  />
                  <strong>
                    <span aria-hidden="true">→ </span>
                    {value.toFixed(plot.precision).replace(/^-/, '−')}
                    {plot.unit}
                  </strong>
                </div>
              </section>
            );
          })}
        </div>
        <button
          className="row-toggle"
          type="button"
          hidden={!hydrated || (!all && plot.rows.length === 2 && a !== b)}
          aria-pressed={all}
          onClick={() => showAll(!all)}
        >
          {all ? (zh ? '只看选中行' : 'Selected rows only') : zh ? '展开全部行' : 'Show all rows'}
        </button>
        <details className="row-python" suppressHydrationWarning ref={editor} onToggle={load}>
          <summary>
            {offline
              ? zh
                ? '用 Python 复算表格'
                : 'Python for this table'
              : zh
                ? '改动假设并运行 Python'
                : 'Change an assumption in Python'}
          </summary>
          <p>
            {offline
              ? zh
                ? '可在所附笔记本的最后一个代码单元修改参数。'
                : 'Edit the parameters in the last code cell of the included notebook.'
              : zh
                ? '代码沿用第一次打开时的两行。修改行号或参数后再运行，图表保留原例。'
                : 'The code starts with the first pair you open. Edit the row numbers or a parameter and run again. The chart keeps the original example.'}
          </p>
          {seed ? (
            <Suspense
              fallback={<p role="status">{zh ? '正在打开编辑器…' : 'Opening the editor…'}</p>}
            >
              <PythonCell code={seed} locale={locale} standalone />
            </Suspense>
          ) : (
            <pre tabIndex={0} dir="ltr">
              <code>{calc.code}</code>
            </pre>
          )}
        </details>
      </div>
    </details>
  );
}

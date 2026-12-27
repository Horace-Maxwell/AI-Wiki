import { useMemo } from 'react';
import { ArrowUpRight, ChevronRight, Telescope, ListChecks } from 'lucide-react';
import type { ReadingGuide } from '../../lib/reading-guide';
import { readPassage } from '../../lib/guide-passage';
import { MathLine } from '../studio/MathLine';
import Formula from '../lesson/Formula';
import { Rich } from './GuideContent';

export default function ArticleReading({
  data,
  at,
  go,
  follow,
  define,
}: {
  data: ReadingGuide;
  at: number;
  go: (n: number) => void;
  follow: () => void;
  define: (i: number, from: HTMLElement) => void;
}) {
  const zh = data.locale === 'zh',
    t = (en: string, cn: string) => (zh ? cn : en);
  const step = data.steps![at]!;
  const section = step.href!.slice(1);
  const result = useMemo(() => readPassage(section), [section]);
  const items = result?.content ?? [];
  // Keep the context before and after the first display together.
  const firstMath = items.findIndex((x) => x.kind === 'equation');
  const count = firstMath >= 0 ? firstMath + 2 : 2;
  const prompt = step.body;
  const heading = result?.heading ?? step.label;
  return (
    <div className="rg-focus">
      <div className="rg-focus-list">
        <div className="rg-ladder" role="group" aria-label={t('Reading steps', '精读步骤')}>
          {data.steps!.map(({ label }, i) => (
            <button key={i} aria-pressed={at === i} aria-label={label} onClick={() => go(i)}>
              <b>{i + 1}</b>
              <span>{label}</span>
            </button>
          ))}
        </div>
        <div className="rg-goal">
          <h3>
            <ListChecks size={18} />
            {t('Try to explain', '试着讲清楚')}
          </h3>
          <p>{data.goals![Math.min(at, data.goals!.length - 1)]}</p>
          {data.before?.length ? (
            <details>
              <summary>{t('Useful background', '相关基础')}</summary>
              {data.before.map((a) => (
                <a href={a.href} key={a.href} onClick={follow}>
                  {a.label}
                  <ArrowUpRight size={15} />
                </a>
              ))}
            </details>
          ) : null}
        </div>
      </div>
      <div className="rg-passage" key={section}>
        <div className="rg-read-question">
          <Telescope size={21} />
          <span>{prompt}</span>
        </div>
        <div className="rg-step-head">
          <span>
            {at + 1} / {data.steps!.length}
          </span>
          <h3>{heading}</h3>
        </div>
        <div className="rg-excerpt">
          {items.slice(0, count).map((item, i) =>
            item.kind === 'equation' ? (
              <div className="rg-formula" key={i}>
                <MathLine
                  zh={zh}
                  label={
                    t('In the article', '文内公式') + ' · ' + item.href.replace('#equation-', '')
                  }
                  rule={item.tex}
                />
                <a href={item.href} onClick={follow}>
                  {t('See in context', '回到公式原处')}
                  <ArrowUpRight size={16} />
                </a>
              </div>
            ) : (
              <p key={i}>
                {item.runs.map((x, k) =>
                  x.kind === 'math' ? (
                    <Formula key={k} tex={x.text} />
                  ) : x.kind === 'code' ? (
                    <code key={k}>{x.text}</code>
                  ) : x.kind === 'link' ? (
                    <a key={k} href={x.href} onClick={follow}>
                      {x.text}
                    </a>
                  ) : (
                    <Rich key={k} text={x.text} data={data} define={define} />
                  ),
                )}
              </p>
            ),
          )}
        </div>
        <a onClick={follow} className="rg-link" href={step.href}>
          {t('Open the full section', '打开完整小节')}
          <ChevronRight size={18} />
        </a>
        {at === data.steps!.length - 1 && (
          <a onClick={follow} className="rg-link" href="#references">
            {t('Sources for this article', '查看参考资料')}
            <ChevronRight size={18} />
          </a>
        )}
      </div>
    </div>
  );
}

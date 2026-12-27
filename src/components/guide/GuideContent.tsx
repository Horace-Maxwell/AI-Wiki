import { lazy, Suspense, useState } from 'react';
import {
  ArrowDown,
  ArrowUp,
  Minus,
  Check,
  ChevronRight,
  RotateCcw,
  Eye,
  BookOpen,
  FlaskConical,
  CornerDownRight,
} from 'lucide-react';
import type { ReadingGuide, TrialTable } from '../../lib/reading-guide';
import { termPieces } from '../../lib/paper-route';
import type { WalkState } from '../../lib/open-guide';

const ArticleReading = lazy(() => import('./ArticleReading'));
const SmallExperiment = lazy(() => import('./SmallExperiment'));
const CompareScenes = lazy(() => import('./CompareScenes'));
const ChangeOneInput = lazy(() => import('./ChangeOneInput'));
const StagePicture = lazy(() => import('./StagePicture'));
const MathLine = lazy(() => import('../studio/MathLine').then((m) => ({ default: m.MathLine })));

type Props = {
  data: ReadingGuide;
  state: WalkState;
  update: (s: Partial<WalkState>) => void;
  follow: () => void;
  define: (i: number, from: HTMLElement) => void;
};

export function Rich({
  text,
  data,
  define,
}: {
  text: string;
  data: ReadingGuide;
  define: (i: number, from: HTMLElement) => void;
}) {
  return (
    <>
      {text.split(/(`[^`]+`)/g).map((part, i) =>
        part.startsWith('`') && part.endsWith('`') ? (
          <code key={i}>{part.slice(1, -1)}</code>
        ) : (
          <span key={i}>
            {termPieces(part, data.terms ?? []).map(({ entry, text }, j) =>
              entry === undefined ? (
                text
              ) : (
                <button key={j} className="rg-term" onClick={(e) => define(entry, e.currentTarget)}>
                  {text}
                </button>
              ),
            )}
          </span>
        ),
      )}
    </>
  );
}
export function Paragraphs({
  text,
  data,
  define,
}: {
  text: string;
  data: ReadingGuide;
  define: (i: number, from: HTMLElement) => void;
}) {
  return (
    <>
      {text.split(/\n\n+/).map((p, i) => (
        <p key={i}>
          <Rich data={data} define={define} text={p} />
        </p>
      ))}
    </>
  );
}

export function Start({ data, define, follow }: Props) {
  const zh = data.locale === 'zh',
    t = (en: string, cn: string) => (zh ? cn : en);
  const category: Record<ReadingGuide['kind'], string> = {
    article: t('The idea', '先看意思'),
    paper: t('The contribution', '主要贡献'),
    lab: t('The experiment', '实验问题'),
    study: t('Your challenge', '任务'),
    project: t('The decision', '要做的判断'),
    lesson: t('Start with a question', '从问题入手'),
    route: t('One way in', '从这里出发'),
    explainer: t('What to watch', '看什么'),
  };
  const show = data.kind !== 'route';
  const labels: Record<ReadingGuide['kind'], [string, string]> = {
    article: [t('An everyday example', '举个例子'), t('Why it matters', '为什么值得学')],
    paper: [t('Picture it', '想象一下'), t('How it works', '怎么做到的')],
    lesson: [t('Try this first', '先试一试'), t('Check the result', '核对结果')],
    project: [t('The setting', '具体场景'), t('What could go wrong?', '有什么局限？')],
    study: [t('Initial setting', '初始设置'), t('What to change', '接下来改什么')],
    lab: [t('Before comparing', '比较前先看'), t('Why it happens', '为什么会这样')],
    explainer: [t('Start here', '从这里开始'), t('What the example leaves out', '例子的边界')],
    route: ['', ''],
  };
  const [sample, meaning] = labels[data.kind];
  const wrap = (text: string) => <Paragraphs text={text} data={data} define={define} />;
  return (
    <>
      <div className="rg-lead">
        <span className="rg-overline">{category[data.kind]}</span>
        <div className="rg-question">
          <Rich data={data} text={data.idea} define={define} />
        </div>
      </div>
      {show ? (
        <div className="rg-start-grid">
          <section>
            <h3>
              <FlaskConical size={19} />
              {sample}
            </h3>
            {wrap(data.example)}
          </section>
          <section>
            <h3>
              <BookOpen size={19} />
              {meaning}
            </h3>
            {['lesson', 'lab'].includes(data.kind) ? (
              <details>
                <summary>{t('Make a prediction, then reveal', '先猜一猜，再看答案')}</summary>
                {wrap(data.context)}
              </details>
            ) : (
              wrap(data.context)
            )}
          </section>
        </div>
      ) : (
        <ol className="rg-journey">
          {data.steps!.map((s, i) => (
            <li key={s.label}>
              <a href={s.href} onClick={follow}>
                <b>{i + 1}</b>
                <span>{s.label}</span>
                <ChevronRight size={19} />
              </a>
              <p>{s.body}</p>
            </li>
          ))}
        </ol>
      )}
      {data.terms?.length ? (
        <div className="rg-words">
          <span>{t('In this example', '相关词义')}</span>
          {data.terms.map((w, i) => (
            <button key={i} onClick={(e) => define(i, e.currentTarget)}>
              {w.term}
            </button>
          ))}
        </div>
      ) : null}
    </>
  );
}

function Stat({ v, zh }: { v: string | number; zh: boolean }) {
  if (typeof v === 'string')
    return <>{v === 'no' ? (zh ? '否' : 'No') : v === 'yes' ? (zh ? '是' : 'Yes') : v}</>;
  return <>{Number(v.toPrecision(5)).toString().replaceAll('-', '−')}</>;
}
function Trials({ table, zh }: { table: TrialTable; zh: boolean }) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  return (
    <div className="rg-table">
      <table>
        <caption>{t('Two runs with the lab presets', '用实验预设跑两次')}</caption>
        <thead>
          <tr>
            <th scope="col">{t('Setting or result', '设置或结果')}</th>
            {table.names.map((name, i) => (
              <th key={i} scope="col">
                <b>{i ? 'B' : 'A'}</b> {name}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {table.items.map(({ input, label, values }, i) => {
            const [a, b] = values;
            const numeric = typeof a === 'number' && typeof b === 'number';
            const same = numeric
              ? Math.abs(a - b) < 1e-12 * Math.max(1, Math.abs(a), Math.abs(b))
              : a === b;
            const size = numeric ? Math.max(Math.abs(a), Math.abs(b)) : 0;
            const Move = same ? Minus : numeric && b > a ? ArrowUp : ArrowDown;
            return (
              <tr key={label + i} data-input={input}>
                <th scope="row">
                  <small>{input ? t('Input', '输入') : t('Output', '输出')}</small>
                  {label}
                </th>
                {values.map((v, j) => (
                  <td key={j}>
                    <div className="rg-number">
                      <Stat v={v} zh={zh} />
                      {!!j && numeric && (
                        <span
                          className="rg-change"
                          role="img"
                          aria-label={
                            same
                              ? t('Unchanged', '不变')
                              : b > a
                                ? t('Higher', '上升')
                                : t('Lower', '下降')
                          }
                        >
                          <Move size={16} aria-hidden />
                        </span>
                      )}
                    </div>
                    {numeric && typeof v === 'number' && (
                      <span className="rg-track" aria-hidden>
                        <i style={{ width: `${size ? (100 * Math.abs(v)) / size : 0}%` }} />
                      </span>
                    )}
                  </td>
                ))}
              </tr>
            );
          })}
        </tbody>
      </table>
      <p className="rg-hint">
        {t(
          'Bars compare magnitudes within each row. The arrow compares B with A, including the sign. Displayed values are rounded.',
          '条形长度只比较同一行的绝对值。箭头按带符号的数值比较 B 和 A。显示值经过舍入。',
        )}
      </p>
    </div>
  );
}

function Output({ text, title }: { text: string; title: string }) {
  return (
    <div className="rg-code">
      <b>{title}</b>
      <pre tabIndex={0} aria-label={title}>
        <code>{text}</code>
      </pre>
    </div>
  );
}

export function totalSteps(data: ReadingGuide) {
  return data.demo ? data.demo.end + 1 : (data.steps?.length ?? 1);
}
export function Example({ data, state, update, follow, define }: Props) {
  const zh = data.locale === 'zh',
    t = (en: string, cn: string) => (zh ? cn : en);
  const n = totalSteps(data);
  const at = Math.min(n - 1, state.step ?? 0);
  const go = (step: number) => update({ step });
  const step = data.steps?.[at];
  const wait = <p role="status">{t('Preparing the example…', '正在准备例子…')}</p>;
  if (state.page === 'compare' && data.scene) {
    const scenes = [data.scene, ...(data.extra ?? [])];
    const index = Math.min(scenes.length - 1, state.diagram ?? 0);
    const src = scenes[index]!;
    return (
      <>
        {scenes.length > 1 && (
          <div
            className="rg-controls rg-scenes"
            role="group"
            aria-label={t('Article diagrams', '文章图解')}
          >
            {scenes.map((s, i) => (
              <button
                key={s}
                aria-pressed={i === index}
                onClick={() => update({ diagram: i, first: undefined, second: undefined })}
              >
                {t('Diagram', '图解')} {i + 1}
              </button>
            ))}
          </div>
        )}
        <Suspense fallback={wait}>
          <CompareScenes
            key={src}
            state={state}
            lang={data.locale}
            src={src}
            paper={data.kind === 'paper'}
            update={update}
          />
        </Suspense>
      </>
    );
  }
  if (data.kind === 'article')
    return (
      <Suspense fallback={wait}>
        <ArticleReading {...{ data, at, go, follow, define }} />
      </Suspense>
    );
  if (data.demo)
    return (
      <Suspense fallback={wait}>
        <SmallExperiment data={data} step={at} go={go} />
      </Suspense>
    );
  if (!step) return null;
  const project = data.kind === 'project';
  const sample = data.kind === 'lesson';
  const evidence = data.kind === 'paper';
  const lab = !!data.table;
  const example = () => {
    const rule = step.rule && !lab;
    return (
      <section key={at} className="rg-example" aria-live="polite" aria-atomic="true">
        <div className="rg-step-head">
          <span>
            {at + 1} / {n}
          </span>
          <h3>{step.label}</h3>
        </div>
        {data.study && (
          <Suspense fallback={wait}>
            <StagePicture trace={data.study} phase={at} zh={zh} />
          </Suspense>
        )}
        {rule && (
          <Suspense fallback={wait}>
            <MathLine
              zh={zh}
              label={sample ? t('Worked example', '原例计算') : step.label}
              rule={step.rule!}
              value={step.value}
            />
          </Suspense>
        )}
        {step.code && (
          <Output
            text={step.code}
            title={
              project
                ? t('Python · in order', 'Python · 按顺序运行')
                : t('Worked example', '原例推演')
            }
          />
        )}
        {project && step.out && (
          <details className="rg-result">
            <summary>{t('Predict the output, then check', '先猜输出，再核对')}</summary>
            <Output text={step.out} title={t('Reference output', '参考输出')} />
          </details>
        )}
        <Paragraphs text={step.body} data={data} define={define} />
        {step.href && (
          <a className="rg-link" href={step.href} onClick={follow}>
            {project
              ? t('Run this step in the project', '在项目中运行这一步')
              : evidence
                ? t('Go to the source note', '查看出处')
                : step.label}
            <ChevronRight size={18} />
          </a>
        )}
      </section>
    );
  };
  return (
    <>
      {project && (
        <p className="rg-hint">
          {t(
            'These are successive parts of one program. Outputs below come from the reference run. Run your own edits on the project page.',
            '下方代码按顺序组成一个程序，输出来自参考运行。要测试自己改过的版本，请回到项目页。',
          )}
        </p>
      )}
      {evidence && (
        <p className="rg-hint">
          {t(
            'Read a finding next to its location in the paper. The last step marks the limits of the claim.',
            '将每项结果与原文位置对读。最后一步会说明结论的适用边界。',
          )}
        </p>
      )}
      {lab ? (
        <>
          <Trials table={data.table!} zh={zh} />
          <Suspense fallback={wait}>
            <MathLine zh={zh} label={step.label} rule={step.rule!} />
          </Suspense>
          <Paragraphs text={step.body} data={data} define={define} />
        </>
      ) : (
        <div className="rg-trace">
          <div
            className="rg-ladder"
            role="group"
            aria-label={
              evidence ? t('Evidence', '证据') : t('Steps in the example', '例子中的步骤')
            }
          >
            {data.steps!.map((line, i) => (
              <button
                key={i}
                aria-pressed={at === i}
                aria-label={`${i + 1} · ${line.label}`}
                onClick={() => go(i)}
              >
                <b>{i + 1}</b>
                <span>{line.label}</span>
              </button>
            ))}
          </div>
          <div className="rg-work">
            {example()}
            {data.lesson && (
              <Suspense fallback={wait}>
                <ChangeOneInput
                  id={data.lesson}
                  lang={data.locale}
                  index={state.setting}
                  onChange={(setting) => update({ setting })}
                />
              </Suspense>
            )}
          </div>
        </div>
      )}
    </>
  );
}

export function CheckPoint({ data, define, follow }: Props) {
  const zh = data.locale === 'zh',
    t = (en: string, cn: string) => (zh ? cn : en);
  const [choice, pick] = useState<number | null>(null);
  const [open, show] = useState(false);
  const task = data.task;
  const visible = !!task.options ? choice !== null : open;
  const right = choice === task.correct;
  return (
    <div className="rg-check">
      <span className="rg-overline">
        {t('Practice only · no score saved', '自由练习 · 不记成绩')}
      </span>
      <div className="rg-question" id="rg-prompt">
        <Rich data={data} text={task.ask} define={define} />
      </div>
      {task.options ? (
        <div role="group" aria-labelledby="rg-prompt" className="rg-options">
          {task.options.map((option, i) => (
            <button
              key={i}
              onClick={() => pick(i)}
              aria-pressed={choice === i}
              data-correct={visible && i === task.correct}
            >
              <b>{String.fromCharCode(65 + i)}</b>
              <span>{option}</span>
              {visible && i === task.correct && <Check size={22} />}
            </button>
          ))}
        </div>
      ) : (
        <button className="rg-secondary" aria-expanded={open} onClick={() => show(!open)}>
          <Eye size={18} />
          {open ? t('Hide reasoning', '收起思路') : t('Show the reasoning', '看看思路')}
        </button>
      )}
      {task.options && visible && (
        <button className="rg-secondary" onClick={() => pick(null)}>
          <RotateCcw size={17} />
          {t('Try again', '再试一次')}
        </button>
      )}
      <div aria-live="polite" aria-atomic="true">
        {visible && (
          <div className="rg-explain">
            <h3>
              {task.options
                ? right
                  ? t('Correct', '答对了')
                  : t('Look again at ', '再看看选项 ') + String.fromCharCode(65 + task.correct!)
                : t('One way to explain it', '可以这样想')}
            </h3>
            <Paragraphs text={task.answer} data={data} define={define} />
          </div>
        )}
      </div>
      <div className="rg-next">
        <h3>
          <CornerDownRight size={18} />
          {t('Continue on the site', '接着看')}
        </h3>
        {data.links.map(({ href, label }, i) => (
          <a href={href} key={i} onClick={follow}>
            <span>{label}</span>
            <ChevronRight size={18} />
          </a>
        ))}
      </div>
    </div>
  );
}

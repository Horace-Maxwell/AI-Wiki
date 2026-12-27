import { withReadyControls } from '../withReadyControls';
import {
  useState,
  useEffect,
  useLayoutEffect,
  useRef,
  type MouseEvent,
  type SubmitEvent,
} from 'react';
import {
  ArrowRight,
  CheckCircle2,
  BookOpen,
  ExternalLink,
  Play,
  RotateCcw,
  ChevronDown,
  Check,
  PencilLine,
  FlaskConical,
  CircleHelp,
} from 'lucide-react';
import { paths, pathStops } from '../../data/paths';
import { challenges, finish, scenarioText } from '../../data/trails';
import { MathLine } from './MathLine';
import { changes, explainChange, trailEquation } from '../../lib/path-practice';
import { emptyProgress, loadProgress, saveProgress } from '../../lib/progress';
import { useLocaleCarry } from './useLocaleCarry';
import DiagramCover from './DiagramCover';
import TrailChart from './TrailChart';
import type { Visual } from '../../lib/visual-library';
import type { Locale } from '../../lib/types';

type Entry = Pick<Visual, 'cover' | 'id' | 'title' | 'count'> & { meaning: string };
type Attempt = { choice: number; sent: boolean; x: number };
type Attempts = Record<string, Attempt>;
const start = { route: 0, stop: 0 };
function readLocation() {
  const route = paths.findIndex((p) => p.id === location.hash.slice(1));
  const i = Math.max(0, route);
  const stop = Number(new URL(location.href).searchParams.get('stop')) - 1;
  return {
    route: i,
    stop: Number.isInteger(stop) && stop >= 0 && stop < paths[i]!.stages.length ? stop : 0,
  };
}
function checkState(data: unknown) {
  const valid: Attempts = {};
  if (typeof data !== 'object' || !data) return valid;
  for (const key of pathStops.map((s) => s.id)) {
    const value = (data as Attempts)[key];
    const example = challenges[key]!;
    if (
      !value ||
      !Number.isInteger(value.choice) ||
      value.choice < -1 ||
      value.choice >= example.choices.length ||
      typeof value.sent !== 'boolean' ||
      (value.choice < 0 && value.sent)
    )
      continue;
    const [lo, hi, step, defaultX] = changes[example.scene];
    const n = value.x / step;
    if (
      !Number.isFinite(value.x) ||
      value.x < lo ||
      value.x > hi ||
      Math.abs(n - Math.round(n)) > 1e-7
    )
      continue;
    valid[key] = { choice: value.choice, sent: value.sent, x: value.sent ? value.x : defaultX };
  }
  return valid;
}

function Trails({
  locale,
  entries,
  projectsByPath,
}: {
  locale: Locale;
  entries: Record<string, Entry>;
  projectsByPath: Record<string, string>;
}) {
  const zh = locale === 'zh',
    t = (en: string, cn: string) => (zh ? cn : en);
  const [selected, go] = useState(start),
    [p, refresh] = useState(emptyProgress),
    [ready, enable] = useState(false),
    [collapsed, collapse] = useState(false);
  const [attempts, setAttempts] = useState<Attempts>({}),
    [unsaved, setUnsaved] = useState(false),
    [hint, setHint] = useState(false);
  const { route, stop } = selected;
  const path = paths[route]!,
    id = path.id + '-' + (stop + 1),
    item = challenges[id]!,
    scene = item.scene;
  const [lo, hi, step, defaultX, en, cn] = changes[scene];
  const active = attempts[id] ?? { choice: -1, sent: false, x: defaultX };
  const { sent, choice, x } = active;
  const right = choice === item.answer;
  const question = useRef<HTMLElement>(null);
  const answerFeedback = useRef<HTMLDivElement>(null);
  const currentStop = useRef<HTMLButtonElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const afterAction = useRef<'check' | 'retry' | 'move' | null>(null);
  const equation = sent ? trailEquation(scene, x, zh) : undefined;
  // Focus only for an explicit action and only after React mounts its
  // destination. A delayed animation frame could steal the next slider key.
  useLayoutEffect(() => {
    const action = afterAction.current;
    if (!action) return;
    afterAction.current = null;
    if (action === 'move') {
      const control = currentStop.current;
      control?.focus({ preventScroll: true });
      const target = window.innerWidth > 1020 ? control?.closest('.trail-spine') : control;
      target?.scrollIntoView({ block: 'start' });
    } else if (action === 'check') {
      answerFeedback.current?.focus({ preventScroll: true });
      answerFeedback.current?.scrollIntoView({ block: 'nearest' });
    } else {
      input.current?.focus({ preventScroll: true });
      question.current?.scrollIntoView({ block: 'start' });
    }
  }, [id, sent]);
  useLocaleCarry(
    'trails',
    () => attempts,
    (v) => setAttempts(checkState(v)),
  );
  useEffect(() => {
    const sync = () => refresh(loadProgress());
    function load() {
      go(readLocation());
      collapse(false);
      setHint(false);
    }
    sync();
    load();
    enable(true);
    window.addEventListener('hashchange', load);
    window.addEventListener('popstate', load);
    window.addEventListener('aiwiki:progress', sync);
    window.addEventListener('storage', sync);
    window.addEventListener('pageshow', sync);
    return () => {
      window.removeEventListener('hashchange', load);
      window.removeEventListener('popstate', load);
      window.removeEventListener('aiwiki:progress', sync);
      window.removeEventListener('storage', sync);
      window.removeEventListener('pageshow', sync);
    };
  }, []);
  function choosePosition(a: number, b: number, focus = false) {
    setHint(false);
    const url = new URL(location.href);
    if (b === 0) url.searchParams.delete('stop');
    else url.searchParams.set('stop', String(b + 1));
    url.hash = paths[a]!.id;
    if (location.href !== url.href) history.pushState(null, '', url.href);
    if (focus) afterAction.current = 'move';
    go({ route: a, stop: b });
    collapse(false);
  }
  function selectRoute(e: MouseEvent<HTMLAnchorElement>, i: number) {
    if (e.metaKey || e.altKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
    e.preventDefault();
    choosePosition(i, 0);
  }
  function practice() {
    question.current?.focus({ preventScroll: true });
    question.current?.scrollIntoView({ block: 'start' });
  }
  function change(delta: Partial<Attempt>) {
    setAttempts((prev) => ({ ...prev, [id]: { ...active, ...delta } }));
    setHint(false);
  }
  function check(event: SubmitEvent) {
    event.preventDefault();
    if (choice < 0) {
      setHint(true);
      input.current?.focus();
      return;
    }
    afterAction.current = 'check';
    change({ sent: true });
    const latest = loadProgress();
    latest.pathChecks = { ...latest.pathChecks, [id]: right };
    setUnsaved(!saveProgress(latest));
  }
  function retry() {
    afterAction.current = 'retry';
    change({ choice: -1, sent: false, x: defaultX });
  }
  const number = (n: number) => t(n + ' topics', n + ' 篇');
  const track = path.stages[stop]!;
  const capstone = finish[path.id]!;
  const nextLabel = t('Next stop', '下一站');
  const compare = scene === 'proposal' || scene === 'hours' || scene === 'validation';
  return (
    <div className="trail-chooser" data-ready={ready}>
      <nav className="trail-tabs" aria-label={t('Choose a path', '选择学习路线')}>
        {paths.map((a, i) => {
          const visits = a.stages.flatMap((s) => s.topics),
            n = visits.filter((k) => p.read.includes(k)).length;
          return (
            <a
              key={a.id}
              href={`/${locale}/paths/#${a.id}`}
              aria-current={route === i ? 'location' : undefined}
              onClick={(e) => selectRoute(e, i)}
            >
              <span aria-hidden="true" className="trail-art" />
              <span>
                <strong>{a.title[locale]}</strong>
                <small>
                  {n
                    ? t(n + ' of ' + visits.length + ' read', `已读 ${n} / ${visits.length} 篇`)
                    : t(a.stages.length + ' stops', '共 ' + a.stages.length + ' 站') +
                      ' · ' +
                      number(visits.length)}
                </small>
              </span>
              {route === i && (
                <i>
                  <Check size={15} strokeWidth={3.5} />
                </i>
              )}
            </a>
          );
        })}
      </nav>
      <div className="trail-columns">
        <div className="trail-map">
          {paths.map((a, i) => (
            <section
              id={a.id}
              key={a.id}
              data-active={route === i}
              aria-labelledby={'trail-' + a.id}
            >
              <h2 id={'trail-' + a.id} className="trail-section-title">
                {a.title[locale]}
              </h2>
              <div className="trail-spine">
                {a.stages.map((s, j) => {
                  const which = a.id + '-' + (j + 1);
                  const open = route === i && j === stop && !collapsed;
                  const next = challenges[which]!;
                  const flag = p.pathChecks?.[which];
                  return (
                    <article className="trail-stop" key={which} data-open={open}>
                      <h3>
                        <button
                          type="button"
                          aria-expanded={open}
                          aria-controls={which + '-body'}
                          ref={open ? currentStop : null}
                          onClick={() => (open ? collapse(true) : choosePosition(i, j, true))}
                        >
                          <span className="trail-badge">{j + 1}</span>
                          <span>
                            <strong>{s.title[locale]}</strong>
                            <small>{next.aim[locale]}</small>
                          </span>
                          {flag !== undefined && (
                            <span className="trail-mark" data-pass={flag}>
                              {flag ? <CheckCircle2 size={22} /> : <RotateCcw size={20} />}
                              <span className="sr-only">
                                {flag
                                  ? t('Last answer correct', '上次答对')
                                  : t('Review this question', '上次答错，请再试')}
                              </span>
                            </span>
                          )}
                          <ChevronDown size={23} strokeWidth={2.5} className="trail-chevron" />
                        </button>
                      </h3>
                      <div id={which + '-body'} className="trail-body">
                        <ol>
                          {s.topics.map((k) => {
                            const e = entries[k]!;
                            const story = `/${locale}/wiki/${k}/`;
                            return (
                              <li key={k}>
                                <a className="trail-article" href={story}>
                                  <span className="trail-cover">
                                    <DiagramCover item={e} />
                                  </span>
                                  <span className="trail-caption">
                                    <strong>{e.title}</strong>
                                    <span>{e.meaning}</span>
                                  </span>
                                  {p.read.includes(k) && (
                                    <span className="trail-read">
                                      <Check size={17} strokeWidth={3} />
                                      {t('Read', '已读')}
                                    </span>
                                  )}
                                </a>
                                <a
                                  className="trail-play"
                                  href={story + '#diagram'}
                                  aria-label={
                                    t('Explore the diagram for ', '查看图解 ') +
                                    e.title +
                                    t(` in ${e.count} steps`, `，共 ${e.count} 步`)
                                  }
                                >
                                  <Play size={16} fill="currentColor" />
                                  {t(e.count + ' steps', e.count + ' 步')}
                                </a>
                              </li>
                            );
                          })}
                        </ol>
                        <div className="trail-assignment">
                          <PencilLine size={20} />
                          <p>{s.task[locale]}</p>
                        </div>
                        <button className="trail-practice-link" type="button" onClick={practice}>
                          <CircleHelp size={20} />
                          {t('Try the question', '试答本题')}
                          <ArrowRight size={20} />
                        </button>
                      </div>
                    </article>
                  );
                })}
              </div>
              <div className="trail-goal">
                <div>
                  <BookOpen size={20} />
                  <p>
                    <strong>{t('Before you start', '开始之前')}</strong>
                    <span>{a.prerequisites[locale]}</span>
                  </p>
                </div>
                <p>{a.description[locale]}</p>
                <div>
                  <FlaskConical size={21} />
                  <p>
                    <strong>{t('Finish with a project', '最后做个项目')}</strong>{' '}
                    <a href={`/${locale}/projects/${finish[a.id]!.project}/`}>
                      {projectsByPath[a.id]} <ArrowRight size={18} />
                    </a>
                  </p>
                </div>
                <p>{finish[a.id]!.task[locale]}</p>
              </div>
            </section>
          ))}
        </div>
        <aside
          className="trail-practice"
          aria-labelledby="trail-quiz-title"
          ref={question}
          tabIndex={-1}
          data-scene={scene}
        >
          <h2 id="trail-quiz-title">{t('Try it yourself', '动手试一试')}</h2>
          <p className="trail-num">
            {t('Stop ' + (stop + 1), '第 ' + (stop + 1) + ' 站')} · {track.title[locale]}
          </p>
          <TrailChart key={id} scene={scene} x={defaultX} zh={zh} show={false} />
          <form onSubmit={check}>
            <fieldset key={id} aria-describedby="trail-summary">
              <legend>{item.prompt[locale]}</legend>
              <p id="trail-summary" className="sr-only">
                {scenarioText[scene][locale]}
              </p>
              {item.choices.map((o, k) => (
                <label
                  key={k}
                  data-picked={choice === k}
                  data-pass={sent && choice === k ? right : undefined}
                >
                  <input
                    type="radio"
                    name="answer"
                    ref={k === 0 ? input : null}
                    value={k}
                    checked={choice === k}
                    onChange={() => change({ choice: k, sent: false, x: defaultX })}
                  />
                  <span>{o.label[locale]}</span>
                </label>
              ))}
            </fieldset>
            <div role="alert">{hint && t('Choose an answer first.', '请先选一个答案。')}</div>
            {!sent && (
              <button className="trail-main" type="submit">
                {t('Check answer', '核对答案')}
              </button>
            )}
            {sent && (
              <div className="trail-feedback" ref={answerFeedback} tabIndex={-1} data-pass={right}>
                <strong>{right ? t('Correct', '答对了') : t('Look again', '再想一步')}</strong>
                <p>{item.choices[choice]!.feedback[locale]}</p>
                {unsaved && (
                  <p role="alert">
                    {t(
                      'This result could not be saved on this device.',
                      '本次结果无法保存在此设备上。',
                    )}
                  </p>
                )}
                <div className="trail-actions">
                  <button type="button" onClick={retry}>
                    <RotateCcw size={17} />
                    {t('Try again', '重试')}
                  </button>
                  {right &&
                    (stop < path.stages.length - 1 ? (
                      <button type="button" onClick={() => choosePosition(route, stop + 1, true)}>
                        {nextLabel}
                        <ArrowRight size={17} />
                      </button>
                    ) : (
                      <a href={`/${locale}/projects/${capstone.project}/`}>
                        {t('Start project', '开始项目')}
                        <ArrowRight size={17} />
                      </a>
                    ))}
                </div>
              </div>
            )}
          </form>
          {sent && (
            <section className="trail-change">
              <h3>
                {compare
                  ? t('Follow the evidence', '顺着线索查')
                  : t('Change one number', '改一个数试试')}
              </h3>
              <TrailChart scene={scene} x={x} zh={zh} show />
              <label>
                <span>
                  {t(en, cn)} <b>{compare ? x + 1 + ' / ' + (hi + 1) : x}</b>
                </span>
                <input
                  type="range"
                  min={lo}
                  max={hi}
                  step={step}
                  value={x}
                  aria-valuetext={compare ? x + 1 + ' / ' + (hi + 1) : String(x)}
                  onChange={(e) => change({ x: e.currentTarget.valueAsNumber })}
                />
              </label>
              {equation && <MathLine compact zh={zh} {...equation} />}
              <p aria-live="polite">{explainChange(scene, x, zh)}</p>
            </section>
          )}
          <a className="trail-more" href={`/${locale}/${item.link}`}>
            {item.practice[locale]}
            <ArrowRight size={19} />
          </a>
          <div className="trail-source">
            {scene !== 'proposal' && <span>{t('Illustrative example', '自拟示例')} · </span>}
            {item.sources.map(([label, url]) => (
              <a key={url} href={url} rel="noreferrer" target="_blank">
                {zh
                  ? (({ Precision: '精确率', Recall: '召回率' } as Record<string, string>)[label] ??
                    label)
                  : label}{' '}
                <ExternalLink size={14} />
              </a>
            ))}
          </div>
        </aside>
      </div>
    </div>
  );
}

export default withReadyControls(Trails);

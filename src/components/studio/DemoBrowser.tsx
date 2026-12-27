import { withReadyControls } from '../withReadyControls';
import {
  lazy,
  Suspense,
  useEffect,
  useMemo,
  useRef,
  useState,
  type CSSProperties,
  type MouseEvent,
} from 'react';
import {
  ArrowRight,
  BookOpen,
  ChevronDown,
  ChevronRight,
  CodeXml,
  Pause,
  Play,
  RotateCcw,
  Search,
  X,
} from 'lucide-react';
import type { Locale } from '../../lib/types';
import { demos, demoFromUrl, matchesDemo } from '../../data/demos';
import { catExample } from '../../lib/demo-calculations';
import { reading } from '../../data/demo-reading';
import { demoNote } from '../../lib/demo-notes';
import { demoPython } from '../../lib/demo-python';
import { MathLine } from './MathLine';
import { galleryMath } from '../../lib/gallery-math';
import DemoCharts from './DemoCharts';
const PythonCell = lazy(() => import('../PythonCell'));

function Pic({ index }: { index: number }) {
  return (
    <i
      className="demo-pic"
      aria-hidden
      style={
        {
          '--x': ((index % 4) * 100) / 3 + '%',
          '--y': (Math.floor(index / 4) * 100) / 3 + '%',
        } as CSSProperties
      }
    />
  );
}
function demoUrl(index: number, at: number, push = false) {
  const url = new URL(location.href);
  url.searchParams.set('demo', demos[index]!.id);
  url.searchParams.set('frame', String(at));
  url.hash = '';
  if (url.href !== location.href)
    window.history[push ? 'pushState' : 'replaceState'](window.history.state, '', url);
}

const defaultState = () => ({ index: 0, at: demos[0]!.start });
type Editor = { at: number; code: string; version: number };
function DemoBrowser({ locale, program }: { locale: Locale; program: string }) {
  const zh = locale === 'zh';
  const [{ index, at }, setView] = useState(defaultState);
  const [ready, mount] = useState(false);
  const [query, filter] = useState('');
  const [playing, play] = useState(false);
  const [expanded, expand] = useState(false);
  const [editors, cache] = useState<Record<string, Editor>>({});
  const [showCode, toggle] = useState(false);
  const cats = useMemo(catExample, []);
  const input = useRef<HTMLInputElement>(null);
  const article = useRef<HTMLElement>(null);
  const list = useRef<HTMLDivElement>(null);
  const menu = useRef<HTMLButtonElement>(null);
  const codeButton = useRef<HTMLButtonElement>(null);
  const codePanel = useRef<HTMLDivElement>(null);
  const demo = demos[index]!;
  const { id, end } = demo;
  const nextDelay = id === 'train-gpt' ? 800 : id === 'backpropagation' ? 3250 : 1850;
  const matches = demos.map((d, i) => (matchesDemo(d, query) ? i : -1)).filter((i) => i >= 0);
  const navigate = (next: number, fromSearch = false) => {
    play(false);
    expand(false);
    toggle(false);
    const current = demos[next]!;
    setView({ index: next, at: current.start });
    demoUrl(next, current.start, true);
    if (fromSearch || menu.current?.offsetWidth) {
      article.current?.focus({ preventScroll: true });
      if (menu.current?.offsetWidth) menu.current.scrollIntoView({ block: 'start' });
    }
  };
  const step = (next: number) => {
    play(false);
    setView({ index, at: next });
    demoUrl(index, next);
  };
  const changeDemo = (e: MouseEvent<HTMLAnchorElement>, i: number) => {
    if (e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    navigate(i);
  };
  useEffect(() => {
    const read = () => {
      setView(demoFromUrl(new URL(location.href).searchParams));
      play(false);
      expand(false);
      toggle(false);
      filter('');
    };
    mount(true);
    read();
    window.addEventListener('popstate', read);
    return () => window.removeEventListener('popstate', read);
  }, []);
  useEffect(() => {
    const nav = list.current;
    const active = nav?.querySelector<HTMLElement>('[aria-current]');
    if (nav && active) {
      if (active.offsetTop < nav.scrollTop) nav.scrollTop = active.offsetTop;
      if (active.offsetTop + active.offsetHeight > nav.scrollTop + nav.clientHeight)
        nav.scrollTop = active.offsetTop + active.offsetHeight - nav.clientHeight;
    }
  }, [index, expanded, query]);
  useEffect(() => {
    if (!playing) return;
    const pause = () => {
      if (document.hidden) play(false);
    };
    document.addEventListener('visibilitychange', pause);
    const timer = setTimeout(() => {
      if (document.hidden || at >= end) {
        play(false);
        return;
      }
      setView({ index, at: at + 1 });
      demoUrl(index, at + 1);
      if (at + 1 === end) play(false);
    }, nextDelay);
    return () => {
      clearTimeout(timer);
      document.removeEventListener('visibilitychange', pause);
    };
  }, [playing, at, end, index, nextDelay]);
  const editor = editors[id];
  const snapshot = () =>
    cache((prev) => ({
      ...prev,
      [id]: { at, code: demoPython(id, at, cats, program), version: (prev[id]?.version ?? 0) + 1 },
    }));
  const openCode = () => {
    play(false);
    if (!editor) snapshot();
    toggle(!showCode);
    if (!showCode)
      requestAnimationFrame(() => {
        codePanel.current?.focus({ preventScroll: true });
        codePanel.current?.scrollIntoView({ block: 'start' });
      });
  };
  const hint = demoNote(id, at, zh, cats);
  const start = zh ? '播放' : 'Play';
  const pause = zh ? '暂停' : 'Pause';
  const label = playing ? pause : start;
  const training = id === 'train-gpt';
  const isStep = training || id === 'memory' || id === 'optimizers' || id === 'generate';
  const count = isStep ? at : at + 1;
  const max = isStep ? end : end + 1;
  const counter = zh
    ? `${demo.quantity.zh} ${count} / ${max}`
    : `${demo.quantity.en} ${count} of ${max}`;
  const full =
    `/${locale}/explainers/${id}/` + (training ? `?example=cat&updates=${at}&step=train` : '');
  const active = at === end;
  const action = active ? (zh ? '从头再看' : 'Replay') : demo.action[locale];
  const clear = () => {
    filter('');
    input.current?.focus();
  };
  return (
    <div className="demo-browser">
      <nav className="demo-nav" aria-label={zh ? '选择互动图解' : 'Pick an explainer'}>
        <button
          type="button"
          className="demo-menu"
          ref={menu}
          aria-expanded={expanded}
          aria-controls="demo-pick"
          onClick={() => {
            expand(!expanded);
            play(false);
          }}
        >
          <Pic index={index} />
          <strong>{demo.title[locale]}</strong>
          <span>
            {index + 1} / {demos.length}
          </span>
          <ChevronDown />
        </button>
        <div
          id="demo-pick"
          className="demo-pick"
          data-expanded={expanded}
          onKeyDown={(e) => {
            if (e.key === 'Escape') {
              if (query) clear();
              else if (expanded) {
                expand(false);
                menu.current?.focus();
              } else input.current?.focus();
              e.stopPropagation();
              return;
            }
            if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return;
            const links = list.current?.querySelectorAll('a');
            if (!links?.length) return;
            e.preventDefault();
            const selected = Array.from(links).indexOf(document.activeElement as HTMLAnchorElement);
            if (e.key === 'ArrowUp' && selected === 0) input.current?.focus();
            else
              links[
                e.key === 'ArrowDown'
                  ? Math.min(links.length - 1, selected + 1)
                  : selected < 0
                    ? links.length - 1
                    : selected - 1
              ]?.focus();
          }}
        >
          <label className="demo-find">
            <Search />
            <input
              type="search"
              ref={input}
              spellCheck={false}
              value={query}
              onChange={(e) => {
                filter(e.target.value);
                play(false);
              }}
              placeholder={zh ? '查找互动图解' : 'Find an explainer'}
              aria-label={zh ? '查找互动图解' : 'Find an explainer'}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.nativeEvent.isComposing && matches.length)
                  navigate(matches[0]!, true);
              }}
            />
            {query && (
              <button type="button" onClick={clear} aria-label={zh ? '清空' : 'Clear'}>
                <X />
              </button>
            )}
          </label>
          <div className="demo-list" ref={list}>
            {matches.map((i) => {
              const entry = demos[i]!;
              return (
                <a
                  key={entry.id}
                  href={`/${locale}/explainers/${entry.id}/`}
                  aria-current={i === index ? 'true' : undefined}
                  data-select={entry.id}
                  onClick={(e) => changeDemo(e, i)}
                  title={entry.full.description[locale]}
                >
                  <Pic index={i} />
                  <span>{entry.title[locale]}</span>
                  <ChevronRight />
                </a>
              );
            })}
            {!matches.length && (
              <div className="demo-no" role="status">
                {zh
                  ? '没找到合适的图解。试试“注意力”或“梯度”。'
                  : 'No match. Try “attention” or “gradient”.'}{' '}
                <button type="button" onClick={clear}>
                  {zh ? '查看全部' : 'Show all'}
                </button>
              </div>
            )}
          </div>
        </div>
      </nav>
      <article
        className="demo-panel"
        tabIndex={-1}
        ref={article}
        aria-labelledby="demo-title"
        data-ready={ready}
        data-demo={id}
      >
        <div className="demo-titlebar">
          <h2 id="demo-title">{demo.title[locale]}</h2>
          <a className="demo-action" href={full}>
            <Play fill="currentColor" />
            {zh ? '打开完整图解' : 'Open full explainer'}
            <ArrowRight />
          </a>
          <p>{demo.question[locale]}</p>
        </div>
        <div className="demo-stage">
          <div key={index} className="demo-frames">
            <DemoCharts id={id} at={at} cats={cats} zh={zh} />
          </div>
          <div className="demo-controls">
            <button
              type="button"
              className="demo-play"
              onClick={() => {
                if (active && !playing) step(0);
                play(!playing);
              }}
              aria-label={label}
              title={label}
            >
              {playing ? <Pause fill="currentColor" /> : <Play fill="currentColor" />}
            </button>
            <input
              type="range"
              min={0}
              max={end}
              step={1}
              value={at}
              aria-label={demo.quantity[locale]}
              aria-valuetext={counter}
              onChange={(e) => step(Number(e.target.value))}
              style={{ '--position': (at / end) * 100 + '%' } as CSSProperties}
            />
            <span>{counter}</span>
            <button type="button" className="demo-next" onClick={() => step(active ? 0 : at + 1)}>
              {action}
            </button>
            <button type="button" className="demo-reset" onClick={() => step(0)}>
              <RotateCcw />
              {zh ? '重置' : 'Reset'}
            </button>
          </div>
        </div>
        <div className="demo-teach">
          <img src="/illustrations/coach.webp" alt="" width="110" height="110" />
          <p role="status">{hint}</p>
        </div>
        <div className="demo-links">
          <a href={`/${locale}/wiki/${demo.topic}/`}>
            <BookOpen />
            {demo.read[locale]}
          </a>
          <button
            type="button"
            aria-expanded={showCode}
            aria-controls="demo-code"
            onClick={openCode}
            ref={codeButton}
          >
            <CodeXml />
            {showCode ? (zh ? '收起代码' : 'Close code') : zh ? '试着跑代码' : 'Try it in code'}
          </button>
        </div>
        <details key={id} className="demo-understand">
          <summary>
            {zh ? '这些数字是怎么算出来的？' : 'How do these numbers work?'}
            <ChevronDown />
          </summary>
          <div className="demo-equations">
            {galleryMath(id, at, cats).map((line, i) => (
              <MathLine
                key={i}
                compact
                zh={zh}
                label={zh ? line.zh : line.en}
                rule={line.rule}
                value={line.value}
              />
            ))}
          </div>
          <ol>
            {reading[id]!.map((line, i) => (
              <li key={i}>
                <b>{i + 1}</b>
                <span>{line[locale]}</span>
              </li>
            ))}
          </ol>
        </details>
        <div id="demo-code" hidden={!showCode} ref={codePanel} tabIndex={-1}>
          {Object.entries(editors).map(([key, entry]) => {
            const data = demos.find((d) => d.id === key)!;
            return (
              <div key={key} hidden={!showCode || id !== key}>
                <div className="demo-code-note">
                  <div>
                    <strong>
                      {data.title[locale]} · {data.quantity[locale]} {entry.at + (isStep ? 0 : 1)}
                    </strong>
                    <br />
                    {zh
                      ? '代码保留打开时的设置。替换将覆盖当前编辑。'
                      : 'The code keeps the settings from when you opened it. Replacing it overwrites your edits.'}
                  </div>
                  <button type="button" onClick={snapshot}>
                    {zh ? '用当前设置替换' : 'Replace with current settings'}
                  </button>
                </div>
                <Suspense fallback={<p>{zh ? '正在加载编辑器…' : 'Opening editor…'}</p>}>
                  <PythonCell
                    key={entry.version}
                    locale={locale}
                    code={entry.code}
                    standalone={key === 'train-gpt'}
                  />
                </Suspense>
                <button
                  type="button"
                  className="demo-finish"
                  onClick={() => {
                    toggle(false);
                    codeButton.current?.focus();
                  }}
                >
                  {zh ? '收起代码' : 'Close code'}
                </button>
              </div>
            );
          })}
        </div>
      </article>
    </div>
  );
}

export default withReadyControls(DemoBrowser);

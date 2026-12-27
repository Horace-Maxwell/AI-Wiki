import { withReadyControls } from '../withReadyControls';
import { useState, useRef, useMemo, useEffect } from 'react';
import {
  Play,
  BookOpen,
  Link2,
  Check,
  MousePointerClick,
  ArrowRight,
  CodeXml,
  ChevronLeft,
  ChevronRight,
  RotateCcw,
  Search,
  X,
  Shuffle,
} from 'lucide-react';
import DiagramCover from './DiagramCover';
import { runs } from '../../lib/diagram-frame';
import { mountDiagram } from '../../lib/anim-player';
import { volumes } from '../../data/volumes';
import type { Visual } from '../../lib/visual-library';
import type { Locale } from '../../lib/types';

const perPage = 12;
type Filter = { q: string; volume: string; level: string; code: boolean };
const empty = { q: '', volume: '', level: '', code: false };
const fields = ['q', 'volume', 'level'] as const;
function getFilter() {
  const params = new URL(location.href).searchParams;
  const volume = params.get('volume') ?? '',
    level = params.get('level') ?? '';
  return {
    q: (params.get('q') ?? '').slice(0, 160),
    code: params.get('code') === '1',
    volume: volumes.some((v) => v.id === volume) ? volume : '',
    level: ['beginner', 'intermediate', 'advanced'].includes(level) ? level : '',
  };
}
function filterRows(all: Visual[], f: Filter) {
  const terms = f.q.trim().toLowerCase().split(/\s+/).filter(Boolean);
  return all.filter(
    (d) =>
      (!f.volume || d.volume === f.volume) &&
      (!f.level || f.level === d.level) &&
      (!f.code || d.code) &&
      terms.every((t) => d.search.includes(t)),
  );
}
const levels = (zh: boolean) => ({
  beginner: zh ? '入门' : 'Beginner',
  intermediate: zh ? '进阶' : 'Intermediate',
  advanced: zh ? '研究' : 'Advanced',
});
function Scene({
  item,
  locale,
  initial,
  close,
  go,
  before,
  after,
}: {
  item: Visual;
  locale: Locale;
  initial?: number;
  close: () => void;
  go: (offset: number) => void;
  before: boolean;
  after: boolean;
}) {
  const target = useRef<HTMLElement>(null);
  const selector = useRef<HTMLOListElement>(null);
  const [caps, load] = useState<string[]>([]);
  const [frame, setFrame] = useState(initial ?? 0);
  const [copied, setCopy] = useState(false);
  const [manual, setManual] = useState('');
  const move = useRef<(i: number) => void>(() => {});
  const pause = useRef<() => void>(() => {});
  const [values, manualMode] = useState('');
  const share = useRef<number>(0);
  const zh = locale === 'zh';
  const article = `/${locale}/wiki/${item.topic}/`;
  const link = new URLSearchParams({ figure: item.anchor, step: String(frame + 1) });
  if (values) link.set('try', values);
  useEffect(() => {
    const controller = new AbortController();
    const fig = target.current!;
    const original = fig.querySelector('img')!.cloneNode(true);
    void mountDiagram(fig, 0, controller.signal, {
      initial,
      controls: new URLSearchParams(location.search).get('try')?.slice(0, 48),
      pause(handler) {
        pause.current = handler;
      },
      custom(serialized) {
        manualMode(serialized);
        const url = new URL(location.href);
        if (serialized) {
          url.searchParams.set('scene', item.id);
          url.searchParams.set('try', serialized);
        } else url.searchParams.delete('try');
        history.replaceState(null, '', url);
      },
      ready(lines, jump) {
        load(lines);
        move.current = jump;
      },
      change(i) {
        setFrame(i);
        if (i === 0 && initial === undefined && !new URLSearchParams(location.search).has('step'))
          return;
        const url = new URL(location.href);
        if (
          url.searchParams.has('scene') &&
          url.searchParams.get('scene') !== item.id &&
          url.searchParams.get('scene') !== item.topic
        )
          return;
        url.searchParams.set('scene', item.id);
        url.searchParams.set('step', String(i + 1));
        if (url.href !== location.href) history.replaceState(null, '', url);
      },
    });
    return () => {
      controller.abort();
      fig.replaceChildren(original);
      window.clearTimeout(share.current);
    };
  }, [item, initial]);
  useEffect(() => {
    const list = selector.current;
    const row = list?.children[frame];
    if (list && row) {
      const a = list.getBoundingClientRect(),
        b = row.getBoundingClientRect();
      if (b.top < a.top || b.bottom > a.bottom)
        list.scrollTop += b.top - a.top - (a.height - b.height) / 2;
    }
    setManual('');
    setCopy(false);
  }, [frame, caps, values]);
  async function copy() {
    pause.current();
    const url = new URL(`/${locale}/visuals/`, location.origin);
    url.searchParams.set('scene', item.id);
    url.searchParams.set('step', String(frame + 1));
    if (values) url.searchParams.set('try', values);
    try {
      await navigator.clipboard.writeText(url.href);
      setCopy(true);
      window.clearTimeout(share.current);
      share.current = window.setTimeout(() => setCopy(false), 2300);
    } catch {
      setManual(url.href);
    }
  }
  return (
    <>
      <figure ref={target} data-anim={item.url} data-lang={locale}>
        <img src={item.image} alt={item.alt} width={item.w} height={item.h} />
      </figure>
      <aside>
        <div className="visual-dock">
          <span>
            {levels(zh)[item.level as keyof ReturnType<typeof levels>]} · {item.count}{' '}
            {zh ? '步' : 'steps'}
          </span>
          <button
            type="button"
            className="copy-scene"
            onClick={copy}
            disabled={!caps.length}
            aria-live="polite"
            title={zh ? '复制这一步的链接' : 'Copy link to this step'}
          >
            {copied ? <Check size={18} /> : <Link2 size={18} />}
            {copied
              ? zh
                ? '已复制'
                : 'Copied'
              : values
                ? zh
                  ? '分享参数'
                  : 'Share settings'
                : zh
                  ? '分享这步'
                  : 'Share step'}
          </button>
          <button
            onClick={close}
            title={zh ? '收起' : 'Close preview'}
            aria-label={zh ? '收起' : 'Close preview'}
          >
            <X size={18} />
          </button>
        </div>
        {manual && (
          <input
            className="manual-link"
            ref={(v) => {
              v?.select();
            }}
            onFocus={(e) => e.target.select()}
            readOnly
            aria-label={zh ? '这一步的链接' : 'Link to this step'}
            value={manual}
          />
        )}
        <h2>{item.title}</h2>
        {values && (
          <p className="visual-custom">
            {zh
              ? '当前在试自己的参数。点任一步回到原例。'
              : 'You’re testing your own values. Choose a step to return to the example.'}
          </p>
        )}
        {caps.length ? (
          <ol
            className="visual-script"
            ref={selector}
            aria-label={zh ? '图解步骤' : 'Diagram steps'}
          >
            {caps.map((s, i) => (
              <li key={i}>
                <button
                  aria-pressed={!values && i === frame}
                  onClick={() => {
                    move.current(i);
                    const bounds = target.current?.getBoundingClientRect();
                    if (bounds && bounds.top < 0)
                      target.current?.scrollIntoView({ block: 'start' });
                  }}
                  onKeyDown={(e) => {
                    const to = (
                      { ArrowUp: i - 1, ArrowDown: i + 1, Home: 0, End: caps.length - 1 } as Record<
                        string,
                        number
                      >
                    )[e.key];
                    if (to === undefined) return;
                    e.preventDefault();
                    if (to >= 0 && to < caps.length) {
                      move.current(to);
                      selector.current?.children[to]
                        .querySelector('button')
                        ?.focus({ preventScroll: true });
                    }
                  }}
                >
                  <span>{i + 1}</span>
                  <span>
                    {runs(s).map(([text, sub], k) => (sub ? <sub key={k}>{text}</sub> : text))}
                  </span>
                </button>
              </li>
            ))}
          </ol>
        ) : (
          <p className="visual-summary">{item.description}</p>
        )}
        <div className="visual-buttons">
          <a href={article + '?' + link + '#' + item.anchor}>
            <BookOpen size={20} />
            {zh ? '读原文' : 'Read article'}
          </a>
          {item.code ? (
            <a href={article + '#implementation'}>
              <CodeXml size={21} />
              {zh ? '运行 Python' : 'Try Python'}
            </a>
          ) : null}
        </div>
        <div className="visual-advance">
          <button
            disabled={!before}
            title={zh ? '上一个图解' : 'Previous diagram'}
            aria-label={zh ? '上一个图解' : 'Previous diagram'}
            onClick={() => go(-1)}
          >
            <ChevronLeft size={19} />
          </button>
          {item.demo ? (
            <a href={`/${locale}/explainers/${item.demo.id}/`}>
              <MousePointerClick size={18} />
              {item.demo.title}
            </a>
          ) : (
            <a href={`/${locale}/catalogue/?volume=${item.volume}`}>
              {volumes.find((v) => v.id === item.volume)?.title[locale]}
            </a>
          )}
          <button
            disabled={!after}
            title={zh ? '下一个图解' : 'Next diagram'}
            aria-label={zh ? '下一个图解' : 'Next diagram'}
            onClick={() => go(1)}
          >
            <ChevronRight size={19} />
          </button>
        </div>
      </aside>
    </>
  );
}

function VisualLibrary({
  locale,
  first,
  total,
  topicCount,
}: {
  locale: Locale;
  first: Visual[];
  total: number;
  topicCount: number;
}) {
  const zh = locale === 'zh';
  const [all, save] = useState(first),
    [status, set] = useState<'loading' | 'ready' | 'failed'>('loading');
  const [f, update] = useState<Filter>(empty),
    [page, move] = useState(0);
  const [chosen, pick] = useState(first[0].id),
    [initial, setInitial] = useState<number>(),
    [retry, again] = useState(0),
    [view, resetView] = useState(0);
  const focus = useRef<HTMLDivElement>(null);
  const label = useRef<HTMLHeadingElement>(null);
  const last = useRef<HTMLButtonElement | null>(null);
  const focusOnOpen = useRef(false);
  const loaded = status === 'ready';
  const results = useMemo(() => filterRows(all, f), [all, f]);
  const pages = Math.ceil(results.length / perPage);
  const now = Math.max(0, Math.min(page, pages - 1));
  const list = results.slice(now * perPage, (now + 1) * perPage);
  const at = chosen ? results.findIndex((item) => item.id === chosen) : -1;
  const item = results[at];
  const topicN = useMemo(
    () => (loaded ? new Set(results.map((r) => r.topic)).size : topicCount),
    [results, loaded, topicCount],
  );
  const resultN = loaded ? results.length : total;
  const filters = Object.values(f).some(Boolean);
  const countLabel = zh
    ? `${resultN.toLocaleString('en-US')} 个图解 · ${topicN.toLocaleString('en-US')} 个主题`
    : `${resultN.toLocaleString('en-US')} ${resultN === 1 ? 'diagram' : 'diagrams'} · ${topicN.toLocaleString('en-US')} ${topicN === 1 ? 'topic' : 'topics'}`;
  function sync(next: Filter, p: number, id: string, push = false) {
    const url = new URL(location.href);
    fields.forEach((k) => {
      if (next[k]) url.searchParams.set(k, next[k]);
      else url.searchParams.delete(k);
    });
    if (next.code) url.searchParams.set('code', '1');
    else url.searchParams.delete('code');
    if (p > 0) url.searchParams.set('page', String(p + 1));
    else url.searchParams.delete('page');
    url.searchParams.delete('step');
    url.searchParams.delete('try');
    url.searchParams.delete('grid');
    if (id) url.searchParams.set('scene', id);
    else {
      url.searchParams.delete('scene');
      if (!Object.values(next).some(Boolean) && p === 0) url.searchParams.set('grid', '1');
    }
    url.hash = '';
    if (push) history.pushState(null, '', url);
    else history.replaceState(null, '', url);
    update(next);
    move(p);
    pick(id);
    setInitial(undefined);
    resetView((n) => n + 1);
  }
  useEffect(() => {
    const c = new AbortController();
    let records: Visual[] = [];
    function read() {
      const params = new URL(location.href).searchParams;
      const number = Number(params.get('page'));
      const next = getFilter();
      const matches = filterRows(records, next);
      const numberSafe = Number.isSafeInteger(number) ? Math.max(0, number - 1) : 0;
      const requested = params.get('scene') ?? '';
      const s = matches.findIndex((d) => d.id === requested || d.topic === requested);
      const row = matches[s >= 0 ? s : 0];
      const show =
        s >= 0 ||
        (!Object.values(next).some(Boolean) && numberSafe === 0 && params.get('grid') !== '1');
      update(next);
      move(s >= 0 ? Math.floor(s / perPage) : numberSafe);
      pick(show ? (row?.id ?? '') : '');
      const step = Number(params.get('step'));
      setInitial(
        s >= 0 && Number.isSafeInteger(step) && step > 0 && step <= row.count
          ? step - 1
          : undefined,
      );
      resetView((n) => n + 1);
    }
    set('loading');
    fetch(`/${locale}/visual-index.json`, { signal: c.signal })
      .then((r) => {
        if (!r.ok) throw Error();
        return r.json();
      })
      .then((rows: Visual[]) => {
        if (!c.signal.aborted) {
          records = rows;
          save(rows);
          set('ready');
          read();
        }
      })
      .catch(() => {
        if (!c.signal.aborted) set('failed');
      });
    window.addEventListener('popstate', read);
    return () => {
      c.abort();
      window.removeEventListener('popstate', read);
    };
  }, [locale, retry]);
  useEffect(() => {
    if (!item || !focusOnOpen.current) return;
    focusOnOpen.current = false;
    focus.current?.focus({ preventScroll: true });
    focus.current?.scrollIntoView({ block: 'start' });
  }, [view, item]);
  function select(i: number, push = true) {
    const next = results[i];
    if (!next) return;
    focusOnOpen.current = true;
    sync(f, Math.floor(i / perPage), next.id, push);
  }
  function close() {
    sync(f, now, '');
    requestAnimationFrame(() => {
      const target = last.current?.isConnected ? last.current : label.current;
      target?.focus({ preventScroll: true });
      target?.scrollIntoView({ block: 'center' });
    });
  }
  function paginate(p: number) {
    sync(f, p, '');
    requestAnimationFrame(() => {
      label.current?.focus({ preventScroll: true });
      label.current?.scrollIntoView({ block: 'start' });
    });
  }
  return (
    <div className="visual-library">
      <header className="visual-cover">
        <div className="visual-info">
          <img src="/illustrations/reel.webp" width={440} height={440} alt="" />
          <p aria-live="polite">
            <a href={`/${locale}/catalogue/`} title={zh ? '百科目录' : 'Encyclopedia'}>
              {countLabel}
            </a>
          </p>
          <h1>{zh ? '图解馆' : 'Visual library'}</h1>
          <span>
            {zh ? '一个数变了，下一步会发生什么？' : 'Follow a number, one step at a time.'}
          </span>
        </div>
        <div className="visual-filters">
          <label>
            <Search size={18} aria-hidden="true" />
            <input
              type="search"
              maxLength={160}
              disabled={!loaded}
              aria-label={zh ? '搜索图解' : 'Search diagrams'}
              value={f.q}
              placeholder={zh ? '试试反向传播、BPE、注意力…' : 'Try backprop, BPE, attention…'}
              onChange={(e) => sync({ ...f, q: e.target.value }, 0, '')}
            />
          </label>
          <select
            disabled={!loaded}
            value={f.volume}
            aria-label={zh ? '选择分卷' : 'Choose volume'}
            onChange={(e) => sync({ ...f, volume: e.target.value }, 0, '')}
          >
            <option value="">
              {zh ? '全部分卷' : 'All volumes'} ({volumes.length})
            </option>
            {volumes.map((v, i) => (
              <option key={v.id} value={v.id}>
                {String(i + 1).padStart(2, '0')} · {v.title[locale]}
              </option>
            ))}
          </select>
          <select
            disabled={!loaded}
            value={f.level}
            aria-label={zh ? '阅读难度' : 'Reading level'}
            onChange={(e) => sync({ ...f, level: e.target.value }, 0, '')}
          >
            <option value="">{zh ? '所有难度' : 'All levels'}</option>
            {Object.entries(levels(zh)).map(([id, title]) => (
              <option key={id} value={id}>
                {title}
              </option>
            ))}
          </select>
          <label>
            <input
              type="checkbox"
              checked={f.code}
              disabled={!loaded}
              onChange={(e) => sync({ ...f, code: e.target.checked }, 0, '')}
            />
            {zh ? '能运行 Python' : 'Runnable Python'}
          </label>
          <button
            type="button"
            className="shuffle"
            disabled={!loaded || !results.length}
            onClick={() => {
              last.current = null;
              select(
                at < 0
                  ? Math.floor(Math.random() * results.length)
                  : (at + 1 + Math.floor(Math.random() * (results.length - 1))) % results.length,
              );
            }}
          >
            <Shuffle size={19} />
            {zh ? '随机看一个' : 'Surprise me'}
          </button>
        </div>
      </header>
      {status === 'failed' && (
        <div className="visual-message">
          {zh
            ? '完整索引加载失败。仍可阅读下面的推荐文章。'
            : 'Index unavailable. Featured articles still open below.'}{' '}
          <button onClick={() => again(retry + 1)}>{zh ? '重试' : 'Retry'}</button>
        </div>
      )}
      {item && (
        <div className="visual-focus" ref={focus} tabIndex={-1} aria-busy={status === 'loading'}>
          {status === 'loading' ? (
            <div className="visual-start" role="status">
              {zh ? '正在准备图解……' : 'Loading diagram…'}
            </div>
          ) : loaded ? (
            <Scene
              key={view + item.id}
              initial={initial}
              item={item}
              locale={locale}
              close={close}
              go={(n) => select(at + n, false)}
              before={at > 0}
              after={at < results.length - 1}
            />
          ) : (
            <>
              <figure>
                <img src={item.image} width={item.w} height={item.h} alt={item.alt} />
              </figure>
              <aside>
                <h2>{item.title}</h2>
                <p className="visual-summary">{item.description}</p>
                <div className="visual-buttons">
                  <a href={`/${locale}/wiki/${item.topic}/#${item.anchor}`}>
                    {zh ? '读原文' : 'Read article'}
                    <ArrowRight size={18} />
                  </a>
                </div>
              </aside>
            </>
          )}
        </div>
      )}
      <div className="visual-browse">
        <h2 ref={label} tabIndex={-1}>
          {filters ? (zh ? '筛选结果' : 'Results') : zh ? '浏览图解' : 'Browse diagrams'}
        </h2>
        <div>
          {filters && (
            <button className="visual-reset" onClick={() => sync(empty, 0, '')}>
              <RotateCcw size={16} />
              {zh ? '清空筛选' : 'Clear filters'}
            </button>
          )}
          {(
            [
              ['', 'All', '全部'],
              ['neural', 'Neural networks', '神经网络'],
              ['math', 'Math', '数学'],
              ['probability', 'Probability', '概率'],
              ['llm', 'Language models', '语言模型'],
              ['systems', 'Systems', '系统'],
            ] as const
          ).map(([id, en, cn]) => (
            <button
              key={id}
              disabled={!loaded}
              aria-pressed={f.volume === id}
              onClick={() => sync({ ...f, volume: id }, 0, '')}
            >
              {zh ? cn : en}
            </button>
          ))}
        </div>
        <a href={`/${locale}/catalogue/`}>
          {zh ? '百科目录' : 'All topics'} <ArrowRight size={17} />
        </a>
      </div>
      {!results.length && (
        <p className="studio-note">
          {zh
            ? '没有匹配图解。试试缩写，或清空筛选。'
            : 'No matching diagrams. Try an acronym or clear the filters.'}
        </p>
      )}
      <div className="visual-grid">
        {list.map((v, i) => (
          <article key={v.id}>
            <button
              type="button"
              disabled={!loaded}
              onClick={(e) => {
                last.current = e.currentTarget;
                select(now * perPage + i);
              }}
              aria-pressed={v.id === chosen}
            >
              <div className="visual-thumb">
                <DiagramCover item={v} />
                <span>
                  <Play size={13} fill="currentColor" />
                  {v.count} {zh ? '步' : 'steps'}
                </span>
              </div>
              <h3>{v.name}</h3>
            </button>
            <a href={`/${locale}/wiki/${v.topic}/`}>
              {v.title} <ArrowRight size={15} />
            </a>
            {v.code && (
              <a href={`/${locale}/wiki/${v.topic}/#implementation`}>
                <CodeXml size={16} />
                Python
              </a>
            )}
          </article>
        ))}
      </div>
      {pages > 1 && (
        <nav className="visual-pagination" aria-label={zh ? '图解页码' : 'Diagram pages'}>
          <button className="button" disabled={!now} onClick={() => paginate(now - 1)}>
            <ChevronLeft size={17} />
            {zh ? '上一页' : 'Previous'}
          </button>
          <select
            value={now}
            aria-label={zh ? '跳到第几页' : 'Go to page'}
            onChange={(e) => paginate(+e.target.value)}
          >
            {Array.from({ length: pages }, (_, i) => (
              <option value={i} key={i}>
                {i + 1} / {pages}
              </option>
            ))}
          </select>
          <button className="button" disabled={now >= pages - 1} onClick={() => paginate(now + 1)}>
            {zh ? '下一页' : 'Next'}
            <ChevronRight size={17} />
          </button>
        </nav>
      )}
    </div>
  );
}

export default withReadyControls(VisualLibrary);

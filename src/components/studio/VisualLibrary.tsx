import { useState, useRef, useMemo, useEffect } from 'react';
import {
  Play,
  ArrowRight,
  CodeXml,
  ChevronLeft,
  ChevronRight,
  RotateCcw,
  Search,
  X,
  Shuffle,
} from 'lucide-react';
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
function Scene({ item, locale }: { item: Visual; locale: Locale }) {
  const target = useRef<HTMLElement>(null);
  useEffect(() => {
    const controller = new AbortController();
    const fig = target.current!;
    const original = fig.querySelector('img')!.cloneNode(true);
    void mountDiagram(fig, 0, controller.signal);
    return () => {
      controller.abort();
      fig.replaceChildren(original);
    };
  }, [item]);
  return (
    <figure ref={target} data-anim={item.url} data-lang={locale}>
      <img src={item.image} alt={item.alt} width={item.w} height={item.h} />
    </figure>
  );
}

export default function VisualLibrary({ locale, first }: { locale: Locale; first: Visual[] }) {
  const zh = locale === 'zh';
  const [all, save] = useState(first),
    [status, set] = useState<'loading' | 'ready' | 'failed'>('loading');
  const [f, update] = useState<Filter>(empty),
    [page, move] = useState(0);
  const [chosen, pick] = useState(''),
    [retry, again] = useState(0);
  const focus = useRef<HTMLDivElement>(null);
  const label = useRef<HTMLParagraphElement>(null);
  const last = useRef<HTMLButtonElement | null>(null);
  const loaded = status === 'ready';
  const results = useMemo(() => filterRows(all, f), [all, f]);
  const pages = Math.ceil(results.length / perPage);
  const now = Math.max(0, Math.min(page, pages - 1));
  const list = results.slice(now * perPage, (now + 1) * perPage);
  const at = chosen ? results.findIndex((item) => item.id === chosen) : -1;
  const item = results[at];
  const levels = {
    beginner: zh ? '入门' : 'Beginner',
    intermediate: zh ? '进阶' : 'Intermediate',
    advanced: zh ? '研究' : 'Advanced',
  };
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
    if (id) url.searchParams.set('scene', id);
    else url.searchParams.delete('scene');
    url.hash = '';
    if (push) history.pushState(null, '', url);
    else history.replaceState(null, '', url);
    update(next);
    move(p);
    pick(id);
  }
  useEffect(() => {
    const c = new AbortController();
    function read() {
      const params = new URL(location.href).searchParams;
      const number = Number(params.get('page'));
      update(getFilter());
      move(Number.isSafeInteger(number) ? Math.max(0, number - 1) : 0);
      pick(params.get('scene') ?? '');
    }
    set('loading');
    fetch(`/${locale}/visual-index.json`, { signal: c.signal })
      .then((r) => {
        if (!r.ok) throw Error();
        return r.json();
      })
      .then((rows) => {
        if (!c.signal.aborted) {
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
    if (!item) return;
    focus.current?.focus({ preventScroll: true });
    focus.current?.scrollIntoView({ block: 'start' });
  }, [chosen, item]);
  function select(i: number) {
    const next = results[i];
    if (!next) return;
    sync(f, Math.floor(i / perPage), next.id, !chosen);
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
    label.current?.focus({ preventScroll: true });
    label.current?.scrollIntoView({ block: 'start' });
  }
  return (
    <div className="visual-library">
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
          {Object.entries(levels).map(([id, title]) => (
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
      </div>
      <div className="visual-info">
        <p ref={label} tabIndex={-1} aria-live="polite">
          {!loaded
            ? status === 'loading'
              ? zh
                ? '正在载入图解索引……'
                : 'Loading diagram index…'
              : zh
                ? '完整索引加载失败。仍可阅读下面的推荐文章。'
                : 'Index unavailable. Featured articles still open below.'
            : zh
              ? `${results.length.toLocaleString('en-US')} 个图解 · ${new Set(results.map((d) => d.topic)).size.toLocaleString('en-US')} 个主题`
              : `${results.length.toLocaleString('en-US')} ${results.length === 1 ? 'diagram' : 'diagrams'} · ${new Set(results.map((d) => d.topic)).size.toLocaleString('en-US')} ${new Set(results.map((d) => d.topic)).size === 1 ? 'topic' : 'topics'}`}
        </p>
        {status === 'failed' ? (
          <button className="button" onClick={() => again(retry + 1)}>
            {zh ? '重试' : 'Retry'}
          </button>
        ) : (
          <div>
            {Object.values(f).some(Boolean) && (
              <button className="studio-action" onClick={() => sync(empty, 0, '')}>
                <RotateCcw size={16} />
                {zh ? '清空筛选' : 'Clear filters'}
              </button>
            )}
            <button
              className="studio-action"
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
              <Shuffle size={17} />
              {zh ? '随机看一个' : 'Surprise me'}
            </button>
          </div>
        )}
      </div>
      {item && (
        <div className="visual-focus" ref={focus} tabIndex={-1}>
          <Scene key={item.id} item={item} locale={locale} />
          <aside>
            <div className="visual-info">
              <span>
                {levels[item.level as keyof typeof levels]} · {item.count} {zh ? '步' : 'steps'}
              </span>
              <button className="studio-action" onClick={close}>
                <X size={18} />
                {zh ? '收起' : 'Close preview'}
              </button>
            </div>
            <h2>{item.title}</h2>
            <p>{item.description}</p>
            <div className="studio-stack">
              <a className="studio-action" href={`/${locale}/wiki/${item.topic}/#${item.anchor}`}>
                {zh ? '看图解上下文' : 'Read the explanation'} <ArrowRight size={18} />
              </a>
              {item.code && (
                <a className="studio-action" href={`/${locale}/wiki/${item.topic}/#implementation`}>
                  <CodeXml size={18} />
                  {zh ? '试试本篇的 Python' : 'Try the Python example'}
                </a>
              )}
            </div>
            <div className="visual-info">
              <button
                type="button"
                className="button"
                disabled={at <= 0}
                onClick={() => select(at - 1)}
              >
                <ChevronLeft size={17} />
                {zh ? '上一个' : 'Previous'}
              </button>
              <button
                type="button"
                className="button"
                disabled={at >= results.length - 1}
                onClick={() => select(at + 1)}
              >
                {zh ? '下一个' : 'Next'}
                <ChevronRight size={17} />
              </button>
            </div>
          </aside>
        </div>
      )}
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
                <img src={v.image} loading="lazy" width={v.w} height={v.h} alt="" />
                <span>
                  <Play size={13} fill="currentColor" />
                  {v.count} {zh ? '步' : 'steps'}
                </span>
              </div>
              <h2>{v.name}</h2>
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

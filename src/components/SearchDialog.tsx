import { useEffect, useMemo, useRef, useState } from 'react';
import {
  resourceMatches,
  resourceKinds,
  resourceLabel,
  type Kind,
  type Resource,
} from '../lib/resource-search';
import { createHanSearch, isHanQuery } from '../lib/han-search';
import type { Locale } from '../lib/types';
type Entry = {
  id: string;
  title: string;
  otherTitle: string;
  aliases: string[];
  volume: string;
  volumeTitle: string;
  level: string;
  href: string;
  available: boolean;
  description: string;
};
type SearchEngine = {
  search: (query: string) => Promise<{
    results: {
      id: string;
      data: () => Promise<{ url: string; meta: Record<string, string>; excerpt: string }>;
    }[];
  }>;
};
type SearchPage = Awaited<
  ReturnType<Awaited<ReturnType<SearchEngine['search']>>['results'][number]['data']>
>;
const PAGE_SIZE = 40;
export default function SearchDialog({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const dialog = useRef<HTMLDialogElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const [entries, setEntries] = useState<Entry[]>([]),
    [query, setQuery] = useState(''),
    [volume, setVolume] = useState(''),
    [level, setLevel] = useState(''),
    [kind, setKind] = useState(''),
    [matches, setMatches] = useState<Entry[]>([]),
    [limit, setLimit] = useState(PAGE_SIZE),
    [hasMore, setHasMore] = useState(false),
    [searching, setSearching] = useState(false),
    [fullTextFailed, setFullTextFailed] = useState(false),
    [loading, setLoading] = useState(false),
    [error, setError] = useState('');
  const [resources, setResources] = useState<Resource[]>([]);
  const [resourceError, unavailable] = useState(false);
  const otherKind = Object.hasOwn(resourceKinds, kind);
  const suggestions = useMemo(
    () =>
      kind && !otherKind ? [] : resourceMatches(resources, query, kind, entries, volume, level),
    [resources, query, kind, entries, volume, level, otherKind],
  );
  const [engineReady, setEngineReady] = useState(false);
  const loaded = useRef(false),
    engine = useRef<SearchEngine | undefined>(undefined),
    generation = useRef(0),
    previousSearch = useRef(''),
    pageCache = useRef(new Map<string, Promise<SearchPage>>()),
    hanSearch = useRef<ReturnType<typeof createHanSearch> | undefined>(undefined);
  useEffect(() => {
    let alive = true;
    async function open() {
      dialog.current?.showModal();
      input.current?.focus();
      if (loaded.current) return;
      unavailable(false);
      void fetch(`/${locale}/resource-index.json`)
        .then(async (r) => {
          if (!r.ok) throw Error('resources');
          const rows: Resource[] = await r.json();
          if (alive) setResources(rows);
        })
        .catch(() => {
          if (alive) unavailable(true);
        });
      loaded.current = true;
      setLoading(true);
      setError('');
      try {
        const res = await fetch(`/${locale}/search-index.json`);
        if (!res.ok) throw Error('index');
        const rows: Entry[] = await res.json();
        if (alive) setEntries(rows);
        // Absolute browser URL keeps the dev server from treating Pagefind's
        // generated public module as a source import.
        const url = new URL('/pagefind/pagefind.js', location.origin).href;
        try {
          engine.current = await import(/* @vite-ignore */ url);
          if (alive) setEngineReady(true);
        } catch {
          /* The catalogue remains searchable without a generated full-text index. */
        }
      } catch {
        loaded.current = false;
        if (alive)
          setError(
            zh
              ? '搜索索引未能加载，请关闭后重试。'
              : 'The search index could not be loaded. Close and retry.',
          );
      } finally {
        if (alive) setLoading(false);
      }
    }
    const trigger = () => void open();
    const key = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        if (dialog.current?.open) dialog.current.close();
        else void open();
      }
    };
    const button = document.querySelector<HTMLButtonElement>('[data-open-search]');
    button?.addEventListener('click', trigger);
    if (button) {
      button.disabled = false;
      const hint = button.querySelector<HTMLElement>('[data-shortcut]');
      if (hint && !/Mac|iPhone|iPad|iPod/i.test(navigator.platform)) {
        hint.dataset.shortcut = 'Ctrl K';
      }
    }
    document.addEventListener('keydown', key);
    return () => {
      alive = false;
      button?.removeEventListener('click', trigger);
      if (button) button.disabled = true;
      document.removeEventListener('keydown', key);
    };
  }, [locale, zh]);
  useEffect(() => {
    const token = ++generation.current;
    const q = query.trim().toLocaleLowerCase();
    if (otherKind) {
      setSearching(false);
      setHasMore(false);
      setFullTextFailed(false);
      previousSearch.current = '';
      return;
    }
    const key = JSON.stringify([locale, q, volume, level, kind]);
    const changed = previousSearch.current !== key;
    previousSearch.current = key;
    const filter = (e: Entry) =>
      (!volume || e.volume === volume) &&
      (!level || e.level === level) &&
      (!kind || (kind === 'article' ? e.available : !e.available));
    const direct = entries
      .filter(
        (e) =>
          filter(e) &&
          (!q ||
            [e.title, e.otherTitle, ...e.aliases].some((s) => s.toLocaleLowerCase().includes(q))),
      )
      .sort((a, b) => Number(b.available) - Number(a.available));
    if (changed || !q || !engine.current) {
      setMatches(direct.slice(0, limit));
      setHasMore(direct.length > limit);
    }
    setFullTextFailed(false);
    const useHan = locale === 'zh' && isHanQuery(q);
    if (!q || (!engine.current && !useHan)) {
      setSearching(false);
      return;
    }
    setSearching(true);
    const timer = setTimeout(async () => {
      try {
        hanSearch.current ??= createHanSearch();
        const [indexed, han] = await Promise.allSettled([
          engine.current ? engine.current.search(q) : Promise.resolve({ results: [] }),
          useHan ? hanSearch.current(q) : Promise.resolve([]),
        ]);
        if (generation.current !== token) return;
        const partialFailure = indexed.status === 'rejected' || han.status === 'rejected';
        setFullTextFailed(partialFailure);
        const results = indexed.status === 'fulfilled' ? indexed.value : { results: [] };
        const hanIds = new Set(han.status === 'fulfilled' ? han.value : []);
        if (generation.current !== token) return;
        const pages = await Promise.all(
          results.results.slice(0, limit).map((r) => {
            const cached = pageCache.current.get(r.id);
            if (cached) return cached;
            const request = r.data().catch((error) => {
              pageCache.current.delete(r.id);
              throw error;
            });
            pageCache.current.set(r.id, request);
            return request;
          }),
        );
        if (generation.current !== token) return;
        const byHref = new Map(entries.map((e) => [e.href, e]));
        const full = pages.flatMap((p) => {
          const e = byHref.get(new URL(p.url, window.location.origin).pathname);
          return e && filter(e) ? [e] : [];
        });
        const exactHan = entries.filter((e) => e.available && filter(e) && hanIds.has(e.id));
        const all = new Map([...direct, ...full, ...exactHan].map((e) => [e.id, e]));
        setMatches([...all.values()].slice(0, limit));
        setHasMore(partialFailure || results.results.length > limit || all.size > limit);
      } catch {
        if (generation.current === token) {
          setFullTextFailed(true);
          setHasMore(true);
        }
      } finally {
        if (generation.current === token) setSearching(false);
      }
    }, 180);
    return () => {
      clearTimeout(timer);
      if (generation.current === token) generation.current++;
    };
  }, [query, volume, level, kind, entries, engineReady, limit, locale, otherKind]);
  function navigate(event: React.KeyboardEvent<HTMLDialogElement>) {
    if (event.altKey || event.ctrlKey || event.metaKey || event.nativeEvent.isComposing) return;
    if (!(event.target instanceof HTMLInputElement || event.target instanceof HTMLAnchorElement))
      return;
    const links = Array.from(
      dialog.current?.querySelectorAll<HTMLAnchorElement>('a[href]') ?? [],
    ).filter((link) => link.getClientRects().length);
    if (!links.length) return;
    if (event.key === 'Enter' && event.target === input.current) {
      event.preventDefault();
      const exact = links.find(
        (a) => a.querySelector('strong')?.textContent?.toLowerCase() === query.trim().toLowerCase(),
      );
      (exact ?? links[0])?.click();
      return;
    }
    if (!['ArrowDown', 'ArrowUp'].includes(event.key)) return;
    event.preventDefault();
    const index = links.indexOf(document.activeElement as HTMLAnchorElement);
    const next = index + (event.key === 'ArrowDown' ? 1 : -1);
    if (next < 0) input.current?.focus();
    else links[Math.min(next, links.length - 1)]!.focus();
  }
  const volumes = [...new Map(entries.map((e) => [e.volume, e.volumeTitle])).entries()];
  return (
    <dialog
      className="search-dialog"
      ref={dialog}
      onKeyDown={navigate}
      aria-label={zh ? '搜索百科' : 'Search encyclopedia'}
      onClick={(e) => {
        if (e.target === dialog.current) {
          const r = dialog.current.getBoundingClientRect();
          if (
            e.clientX < r.left ||
            e.clientX > r.right ||
            e.clientY < r.top ||
            e.clientY > r.bottom
          )
            dialog.current.close();
        }
      }}
    >
      <div className="search-top">
        <svg
          width="21"
          height="21"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.7"
          aria-hidden="true"
        >
          <circle cx="10" cy="10" r="7" />
          <path d="m15 15 6 6" />
        </svg>
        <input
          ref={input}
          aria-label={zh ? '搜索词' : 'Search query'}
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setLimit(PAGE_SIZE);
          }}
          placeholder={zh ? '试试 Transformer、反向传播、A*…' : 'Try Transformer, backprop, A*…'}
        />
        <button
          className="icon-button"
          aria-label={zh ? '关闭搜索' : 'Close search'}
          onClick={() => dialog.current?.close()}
        >
          <kbd>Esc</kbd>
        </button>
      </div>
      <div className="search-filters">
        <select
          className="field"
          aria-label={zh ? '领域筛选' : 'Filter by field'}
          value={volume}
          onChange={(e) => {
            setVolume(e.target.value);
            setLimit(PAGE_SIZE);
          }}
        >
          <option value="">{zh ? '所有领域' : 'All fields'}</option>
          {volumes.map(([id, title]) => (
            <option key={id} value={id}>
              {title}
            </option>
          ))}
        </select>
        <select
          className="field"
          aria-label={zh ? '难度筛选' : 'Filter by level'}
          value={level}
          onChange={(e) => {
            setLevel(e.target.value);
            setLimit(PAGE_SIZE);
          }}
        >
          <option value="">{zh ? '所有难度' : 'All levels'}</option>
          <option value="beginner">{zh ? '入门' : 'Beginner'}</option>
          <option value="intermediate">{zh ? '进阶' : 'Intermediate'}</option>
          <option value="advanced">{zh ? '研究' : 'Advanced'}</option>
        </select>
        <select
          className="field"
          aria-label={zh ? '内容类型' : 'Content type'}
          value={kind}
          onChange={(e) => {
            setKind(e.target.value);
            setLimit(PAGE_SIZE);
          }}
        >
          <option value="">{zh ? '所有类型' : 'All types'}</option>
          <option value="article">{zh ? '百科正文' : 'Articles'}</option>
          {(Object.keys(resourceKinds) as Kind[]).map((key) => (
            <option key={key} value={key}>
              {resourceLabel(key, locale)}
            </option>
          ))}
          {entries.some((e) => !e.available) && (
            <option value="planned">{zh ? '待编写主题' : 'Planned topics'}</option>
          )}
        </select>
      </div>
      {!loading && !error && !kind && suggestions.length > 0 && (
        <div className="search-suggest">
          <span>{zh ? '学习入口' : 'Learn by doing'}</span>
          {suggestions.slice(0, query.trim() ? 3 : 2).map((r) => (
            <a key={r.href} href={r.href} onClick={() => dialog.current?.close()}>
              <b>{resourceLabel(r.kind, locale)}</b>
              {r.title}
            </a>
          ))}
        </div>
      )}
      <div className="search-results" aria-live="polite" aria-busy={searching}>
        {resourceError && (
          <p role="status">
            {zh
              ? '学习资源索引无法加载。仍可搜索百科。'
              : 'The learning index is unavailable. Article search still works.'}
          </p>
        )}
        {loading ? (
          <div className="empty-state">{zh ? '正在加载…' : 'Loading…'}</div>
        ) : error ? (
          <div className="empty-state">{error}</div>
        ) : otherKind ? (
          suggestions.length ? (
            suggestions.slice(0, limit).map((r) => (
              <a key={r.href} href={r.href} onClick={() => dialog.current?.close()}>
                <strong>{r.title}</strong>
                <small>
                  {resourceLabel(r.kind, locale)}
                  {r.other && ' · ' + r.other}
                </small>
                <p>{r.summary}</p>
              </a>
            ))
          ) : (
            <div className="empty-state">
              {zh ? '这个类型里没有匹配的内容。' : 'No matches in this category.'}
            </div>
          )
        ) : matches.length === 0 ? (
          <div className="empty-state">
            {searching
              ? zh
                ? '正在搜索正文…'
                : 'Searching articles…'
              : hasMore
                ? zh
                  ? '当前结果无匹配，可继续加载。'
                  : 'No matches in the current results. Load more to continue.'
                : zh
                  ? '没有匹配的百科正文，试试英文名或缩写。'
                  : suggestions.length && !kind
                    ? 'No matching articles. Try a synonym or acronym.'
                    : 'No matches. Try a synonym or acronym.'}
          </div>
        ) : (
          matches.map((e) => (
            <a href={e.href} key={e.id}>
              <strong>{e.title}</strong>
              <small>{e.otherTitle}</small>
              <p>
                {e.volumeTitle} ·{' '}
                {e.available
                  ? zh
                    ? '阅读正文'
                    : 'Read article'
                  : zh
                    ? '查看目录条目 · 正文待编写'
                    : 'Directory entry · article pending'}
              </p>
              {e.description && <small>{e.description}</small>}
            </a>
          ))
        )}
        {otherKind && !loading && !error && (
          <div className="search-pagination">
            <p>{zh ? `共 ${suggestions.length} 项` : `${suggestions.length} results`}</p>
            {suggestions.length > limit && (
              <button className="button small" onClick={() => setLimit(limit + PAGE_SIZE)}>
                {zh ? '加载更多结果' : 'Load more results'}
              </button>
            )}
          </div>
        )}
        {!otherKind && !loading && !error && (
          <div
            className="search-pagination"
            style={{ padding: '12px', borderTop: '1px solid var(--line)' }}
          >
            <p>{zh ? `已显示 ${matches.length} 条结果` : `${matches.length} results shown`}</p>
            <p>
              {zh
                ? '将整个查询放入双引号，可按短语匹配。'
                : 'Wrap the whole query in double quotes for a phrase match.'}
            </p>
            {fullTextFailed && (
              <p role="status">
                {zh
                  ? '正文搜索暂时失败，已保留现有结果。'
                  : 'Full-text search failed. Existing results are still available.'}
              </p>
            )}
            {(hasMore || searching) && (
              <button
                className="button small"
                disabled={searching}
                onClick={() => setLimit((value) => value + PAGE_SIZE)}
              >
                {searching
                  ? zh
                    ? '正在加载…'
                    : 'Loading…'
                  : fullTextFailed
                    ? zh
                      ? '重试正文搜索'
                      : 'Retry full-text search'
                    : zh
                      ? '加载更多结果'
                      : 'Load more results'}
              </button>
            )}
          </div>
        )}
      </div>
    </dialog>
  );
}

import { withReadyControls } from './withReadyControls';
import { useEffect, useMemo, useRef, useState } from 'react';
import {
  ArrowLeft,
  ArrowRight,
  ChevronLeft,
  ChevronRight,
  BookOpen,
  Search,
  Layers,
  Play,
  ChevronsRight,
  ArrowRightLeft,
  X,
} from 'lucide-react';
import type { Locale } from '../lib/types';
import type { HistoricalInfluence } from '../data/relationships';
import type { TopicSketch } from '../lib/atlas-data';
import { diagramPage, topicIndex, type MapNode, type Direction } from '../lib/topic-map';
import { attachSymbols } from '../lib/notation-control';
import Formula from './lesson/Formula';

interface Influence extends HistoricalInfluence {
  sourceTitle: string;
  sourceUrl: string;
}
function SymbolTile({ node }: { node: MapNode }) {
  const special: Record<string, string> = {
    transformer: 'stack',
    'self-attention': 'stack',
    'multihead-attention': 'multi',
    attention: 'signal',
    'matrix-multiplication': 'matrix',
    softmax: 'bell',
    'vision-transformers': 'photo',
    detr: 'cube',
    'vision-language-models': 'chat',
    'contextual-embeddings': 'links',
    'gradient-descent': 'down',
    backpropagation: 'signal',
    'chain-rule': 'links',
    'kv-cache': 'multi',
    'diffusion-models': 'cloud',
    'ai-origins': 'scroll',
    'decision-trees': 'signal',
    'q-learning': 'grid',
    convolution: 'matrix',
  };
  return (
    <i aria-hidden="true" className={'map-icon icon-' + (special[node.id] ?? 'v' + node.subject)} />
  );
}

function SearchTopics({
  index,
  zh,
  select,
}: {
  index: ReturnType<typeof topicIndex>;
  zh: boolean;
  select: (id: string) => void;
}) {
  const [q, setQ] = useState('');
  const [expanded, expand] = useState(false);
  const [at, point] = useState(0);
  const matches = useMemo(() => index.match(q), [q, index]);
  const options = matches.slice(0, 12);
  const input = useRef<HTMLInputElement>(null);
  const results = useRef<HTMLDivElement>(null);
  const open = expanded && !!q.trim();
  const pick = (topic: MapNode) => {
    select(topic.id);
    setQ('');
    point(0);
    expand(false);
  };
  useEffect(() => {
    if (open) results.current?.children[at]?.scrollIntoView({ block: 'nearest' });
  }, [open, at]);
  return (
    <div
      className="map-search"
      onBlur={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget)) expand(false);
      }}
    >
      <div className="ref-search">
        <Search aria-hidden size={21} />
        <input
          ref={input}
          type="text"
          role="combobox"
          maxLength={108}
          autoComplete="off"
          spellCheck={false}
          aria-label={zh ? '搜索主题' : 'Search topics'}
          aria-autocomplete="list"
          aria-expanded={open}
          aria-controls="topic-matches"
          aria-activedescendant={open && options[at] ? 'match-' + at : undefined}
          placeholder={zh ? '按名称或缩写搜索' : 'Search topics or abbreviations'}
          value={q}
          onFocus={() => expand(true)}
          onClick={() => expand(true)}
          onChange={(e) => {
            setQ(e.target.value);
            point(0);
            expand(true);
          }}
          onKeyDown={(event) => {
            if (event.nativeEvent.isComposing) return;
            if (event.key === 'Escape' && open) {
              event.stopPropagation();
              event.preventDefault();
              expand(false);
              return;
            }
            if (!options.length) return;
            if (event.key === 'Enter' && open) {
              event.preventDefault();
              pick(options[at]!);
            }
            if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
              event.preventDefault();
              expand(true);
              point(
                (i) => (i + (event.key === 'ArrowDown' ? 1 : -1) + options.length) % options.length,
              );
            }
          }}
        />
        {q && (
          <button
            className="map-clear"
            aria-label={zh ? '清空检索词' : 'Clear search'}
            onClick={() => {
              setQ('');
              point(0);
              input.current?.focus();
            }}
          >
            <X size={19} aria-hidden />
          </button>
        )}
      </div>
      <div className="map-matches" hidden={!open}>
        <div
          ref={results}
          id="topic-matches"
          role="listbox"
          aria-label={zh ? '匹配的主题' : 'Matching topics'}
        >
          {options.map((node, i) => (
            <div
              key={node.id}
              id={'match-' + i}
              role="option"
              aria-selected={i === at}
              onMouseDown={(e) => e.preventDefault()}
              onClick={() => pick(node)}
            >
              <SymbolTile node={node} />
              {node.title}
            </div>
          ))}
        </div>
        <p role="status">
          {matches.length === 0
            ? zh
              ? '没有匹配的主题。试试别名或英文缩写。'
              : 'No matches. Try a shorter name or an abbreviation.'
            : matches.length > options.length
              ? zh
                ? `显示前 ${options.length} 条，共 ${matches.length} 条`
                : `Showing ${options.length} of ${matches.length}. Type more to narrow the list.`
              : zh
                ? `${matches.length} 个主题`
                : matches.length + (matches.length === 1 ? ' topic' : ' topics')}
        </p>
      </div>
    </div>
  );
}

function Connector({ row, total }: { row: number; total: number }) {
  const delta = (total - 1) / 2 - row;
  const d = `M0 50 C48 50 50 ${50 + 100 * delta} 100 ${50 + 100 * delta}`;
  return (
    <svg className="map-wire" aria-hidden viewBox="0 0 100 100" preserveAspectRatio="none">
      <path d={d} vectorEffect="non-scaling-stroke" />
      <path d={d} vectorEffect="non-scaling-stroke" pathLength={100} className="map-flow" />
    </svg>
  );
}

function Branch({
  side,
  items,
  center,
  zh,
  select,
}: {
  side: Direction;
  items: MapNode[];
  center: MapNode;
  zh: boolean;
  select: (id: string) => void;
}) {
  const [page, setPage] = useState(0);
  const { count, at, items: visible } = diagramPage(items, page);
  const related = side === 'across';
  const name =
    side === 'before'
      ? zh
        ? '先修知识'
        : 'Learn first'
      : side === 'after'
        ? zh
          ? '后续主题'
          : 'Up next'
        : zh
          ? '其他相关主题'
          : 'Related topics';
  return (
    <section data-side={side} className={'map-branch branch-' + side}>
      <div className="branch-name">
        <h2>{name}</h2>
        {count > 1 && (
          <div className="map-pages">
            <button
              aria-label={zh ? name + '，上一页' : 'Previous page of ' + name}
              onClick={() => setPage((at + count - 1) % count)}
            >
              <ChevronLeft size={19} aria-hidden />
            </button>
            <span aria-live="polite">
              {at + 1} / {count}
            </span>
            <button
              aria-label={zh ? name + '，下一页' : 'Next page of ' + name}
              onClick={() => setPage((at + 1) % count)}
            >
              <ChevronRight size={19} aria-hidden />
            </button>
          </div>
        )}
      </div>
      {visible.length > 0 ? (
        <ul className="map-nodes" data-n={visible.length}>
          {visible.map((node, i) => {
            const shared = !related && center.related.includes(node.id);
            const also = zh ? '也标记为相关主题' : 'Also a related topic';
            return (
              <li key={node.id}>
                {!related && <Connector row={i} total={visible.length} />}
                <button
                  className="map-node"
                  data-topic={node.id}
                  onClick={() => select(node.id)}
                  aria-describedby={shared ? 'also-related' : undefined}
                >
                  <SymbolTile node={node} />
                  <span>{node.title}</span>
                  {shared && (
                    <span className="also-mark" title={also}>
                      <ArrowRightLeft aria-hidden size={17} />
                    </span>
                  )}
                </button>
              </li>
            );
          })}
        </ul>
      ) : (
        <p className="map-empty">
          {side === 'before'
            ? zh
              ? '还没有标出先修主题。'
              : 'No prerequisites mapped yet.'
            : side === 'after'
              ? zh
                ? '还没有标出后续主题。'
                : 'No follow-up topics mapped yet.'
              : zh
                ? '所有相关主题都已在上方列出。'
                : 'All related topics are in the learning sequence.'}
        </p>
      )}
    </section>
  );
}

function Preview({ selected, zh }: { selected: MapNode; zh: boolean }) {
  const math = useRef<HTMLDivElement>(null);
  const reader = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (reader.current && selected.formula)
      attachSymbols(
        reader.current,
        selected.formula,
        zh,
        selected.title,
        'map-notation',
        math.current,
      );
  }, [selected, zh]);
  const [overflow, setOverflow] = useState(false);
  useEffect(() => {
    const el = math.current;
    if (!el) return;
    // Measure at the original type size. Feeding a rounded, scaled width
    // back into the observer can make WebKit alternate between two sizes.
    let lastWidth = 0;
    let frame = 0;
    const fitEquation = () => {
      frame = 0;
      const formula = el.querySelector<HTMLElement>('.katex-html');
      if (!formula || !el.clientWidth) return;
      lastWidth = el.clientWidth;
      el.style.removeProperty('--map-fit');
      const natural = formula.getBoundingClientRect().width;
      const floor = Math.min(1, 17 / parseFloat(getComputedStyle(formula).fontSize));
      const fit = Math.min(1, Math.max(floor, (lastWidth - 12) / Math.max(natural, 1)));
      if (fit < 1) el.style.setProperty('--map-fit', fit.toFixed(4));
      setOverflow(el.scrollWidth > lastWidth + 2);
    };
    const schedule = () => {
      if (!frame) frame = requestAnimationFrame(fitEquation);
    };
    // Observe the available width, never the glyphs we are resizing.
    const ro = new ResizeObserver(() => {
      if (el.clientWidth !== lastWidth) schedule();
    });
    ro.observe(el);
    window.addEventListener('resize', schedule);
    document.fonts.addEventListener('loadingdone', schedule);
    fitEquation();
    return () => {
      ro.disconnect();
      window.removeEventListener('resize', schedule);
      document.fonts.removeEventListener('loadingdone', schedule);
      cancelAnimationFrame(frame);
    };
  }, [selected]);
  return (
    <section className="map-center" aria-labelledby="picked-title">
      <SymbolTile node={selected} />
      <h2 id="picked-title" tabIndex={-1}>
        {selected.title}
      </h2>
      {selected.formula && (
        <>
          <div
            className="map-equation"
            ref={math}
            tabIndex={overflow ? 0 : undefined}
            dir="ltr"
            aria-describedby={overflow ? 'map-formula-scroll' : undefined}
          >
            <Formula tex={selected.formula} display />
          </div>
          {overflow && (
            <span className="map-caption" id="map-formula-scroll">
              {zh ? '↔ 左右滑动查看完整公式' : '↔ Scroll to see the full equation'}
            </span>
          )}
          <div key={selected.id} ref={reader} className="mr-holder map-notation" />
        </>
      )}
      <div className="map-actions">
        <a href={selected.href}>
          <BookOpen size={18} aria-hidden />
          {zh ? '阅读正文' : 'Read article'}
          <ArrowRight size={18} aria-hidden />
        </a>
        {selected.formula && (
          <a href={selected.href + '#equation-1'}>
            {zh ? '公式 (1) 的解释' : 'Equation (1) in context'}{' '}
            <ArrowRight size={17} aria-hidden />
          </a>
        )}
      </div>
    </section>
  );
}

function Example({ node, locale }: { node: MapNode; locale: Locale }) {
  const zh = locale === 'zh';
  const [data, update] = useState<{ id: string; sketch?: TopicSketch }>();
  const sketch = data?.id === node.id ? data.sketch : undefined;
  useEffect(() => {
    const controller = new AbortController();
    fetch(`/${locale}/catalogue/${node.volume}.json`, { signal: controller.signal })
      .then((r) => r.json())
      .then((rows) => {
        if (!controller.signal.aborted) update({ id: node.id, sketch: rows[node.id] });
      })
      .catch(() => {
        if (!controller.signal.aborted) update({ id: node.id });
      });
    return () => controller.abort();
  }, [node, locale]);
  return (
    <section className="map-example">
      <h2>{zh ? '举个例子' : 'An example'}</h2>
      {sketch ? (
        <p>{sketch.example}</p>
      ) : data?.id === node.id ? (
        <a href={node.href + '#plain-title'}>
          {zh ? '到正文看这个例子' : 'Read the example in the article'} →
        </a>
      ) : (
        <p aria-busy>{zh ? '正在读取例子…' : 'Loading example…'}</p>
      )}
      <div>
        <a href={`/${locale}/visuals/?scene=${node.id}-1`}>
          <Layers size={18} aria-hidden />
          {zh ? '逐步看图解' : 'Step through the diagram'}
        </a>
        {sketch?.lesson && (
          <a href={`/${locale}/learn/${sketch.lesson.id}/`}>
            <Play aria-hidden size={16} />
            {sketch.lesson.title}
          </a>
        )}
      </div>
    </section>
  );
}

type Trail = { items: string[]; at: number };
const start = (id: string): Trail => ({ items: [id], at: 0 });
const stateKey = 'aiWikiMap';
function KnowledgeGraph({
  locale,
  nodes,
  influences,
}: {
  locale: Locale;
  nodes: MapNode[];
  influences: Influence[];
}) {
  const zh = locale === 'zh';
  const index = useMemo(() => topicIndex(nodes), [nodes]);
  const [trail, setTrail] = useState<Trail>(() => start('transformer'));
  const id = trail.items[trail.at]!;
  const selected = index.byId.get(id)!;
  const around = useMemo(() => index.neighbors(id), [index, id]);
  const historyNotes = influences.filter((x) => x.from === id || x.to === id);
  const map = useRef<HTMLDivElement>(null);
  const moveFocus = useRef(false);
  const [ready, setReady] = useState(false);
  const also = [...around.before, ...around.after].some((n) => selected.related.includes(n.id));

  useEffect(() => {
    function restore() {
      const value = new URLSearchParams(location.search).get('topic') ?? 'transformer';
      const topic = index.byId.has(value) ? value : 'transformer';
      const data = history.state?.[stateKey] as Trail | undefined;
      const valid =
        data &&
        Array.isArray(data.items) &&
        Number.isInteger(data.at) &&
        data.items[data.at] === topic &&
        data.items.length <= 100 &&
        data.items.every((key) => index.byId.has(key));
      const previous = valid ? data : start(topic);
      if (!valid)
        history.replaceState({ ...history.state, [stateKey]: previous }, '', location.href);
      setTrail(previous);
      setReady(true);
    }
    restore();
    window.addEventListener('popstate', restore);
    return () => window.removeEventListener('popstate', restore);
  }, [index]);
  useEffect(() => {
    if (!moveFocus.current || !map.current) return;
    moveFocus.current = false;
    const title = map.current.querySelector<HTMLElement>('#picked-title')!;
    title.focus({ preventScroll: true });
    const box = title.getBoundingClientRect();
    if (box.top < 86 || box.bottom > innerHeight - 100)
      map.current.scrollIntoView({ block: 'start' });
  }, [id]);
  function go(next: Trail) {
    const target = next.items[next.at]!;
    if (target === id || !index.byId.has(target)) return;
    const url = new URL(location.href);
    url.searchParams.set('topic', target);
    url.hash = '';
    const state = { ...history.state, [stateKey]: next };
    history.pushState(state, '', url);
    setTrail(next);
  }
  function select(target: string) {
    if (target === id) return;
    moveFocus.current = true;
    const items = [...trail.items.slice(0, trail.at + 1), target].slice(-100);
    go({ items, at: items.length - 1 });
  }
  function shift(dir: -1 | 1) {
    const at = trail.at + dir;
    if (at < 0 || at >= trail.items.length) return;
    go({ ...trail, at });
  }
  const actions = { select, zh, center: selected };
  return (
    <>
      <div className="map-toolbar">
        <SearchTopics index={index} zh={zh} select={select} />
        <label htmlFor="graph-topic">{zh ? '中心主题' : 'Central topic'}</label>
        <select
          className="field"
          id="graph-topic"
          value={id}
          disabled={!ready}
          onChange={(e) => select(e.target.value)}
        >
          {nodes.map((n) => (
            <option key={n.id} value={n.id}>
              {n.title}
            </option>
          ))}
        </select>
        <div
          className="map-trail"
          role="group"
          aria-label={zh ? '本次探索记录' : 'Topics visited on this map'}
        >
          <button onClick={() => shift(-1)} disabled={!trail.at}>
            <ArrowLeft size={18} aria-hidden />
            {zh ? '后退' : 'Back'}
          </button>
          <button onClick={() => shift(1)} disabled={trail.at + 1 === trail.items.length}>
            {zh ? '前进' : 'Forward'}
            <ArrowRight size={18} aria-hidden />
          </button>
        </div>
      </div>
      <div className="map-board graph-connections" ref={map}>
        <div className="map-network" key={id}>
          <Branch side="before" items={around.before} {...actions} />
          <Preview selected={selected} zh={zh} />
          <Branch side="after" items={around.after} {...actions} />
          <Branch side="across" items={around.across} {...actions} />
        </div>
        {also && (
          <p className="map-legend" id="also-related">
            <ArrowRightLeft aria-hidden size={16} />
            {zh ? '也标记为相关主题' : 'Also listed as a related topic'}
          </p>
        )}
      </div>
      {historyNotes.length > 0 && (
        <section className="map-history">
          <i className="map-icon icon-scroll" aria-hidden />
          <div>
            <h2>{zh ? '历史影响' : 'Historical influence'}</h2>
            {historyNotes.map((edge) => (
              <div key={edge.from + '-' + edge.to}>
                <p className="event-pair">
                  {[edge.from, edge.to].map((k, i) => (
                    <span key={k}>
                      {i === 1 && <ArrowRight size={18} aria-hidden />}
                      {k === id ? (
                        <strong>{selected.title}</strong>
                      ) : (
                        <button onClick={() => select(k)}>{index.byId.get(k)!.title}</button>
                      )}
                    </span>
                  ))}
                </p>
                <p>
                  {edge.note[locale]}{' '}
                  <a href={edge.sourceUrl} target="_blank" rel="noopener noreferrer">
                    {edge.sourceTitle} ↗
                  </a>
                </p>
              </div>
            ))}
          </div>
        </section>
      )}
      <Example node={selected} locale={locale} />
      <p className="map-caption-note">
        <ChevronsRight size={20} aria-hidden />
        {zh
          ? '连线表示编辑整理的直接关系。后续主题把当前主题列为先修。空白处表示我们还没有记录相应的关系。'
          : 'Each line is a direct connection in the catalogue. Topics under “Up next” list this one as a prerequisite. Empty branches mean we haven’t mapped that relationship yet.'}
      </p>
    </>
  );
}

export default withReadyControls(KnowledgeGraph);

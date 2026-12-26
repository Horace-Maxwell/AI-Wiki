import { MathLine } from './MathLine';
import { integer, useBoardState } from '../lesson/useBoardState';
import { useEffect, useRef, useState } from 'react';
import { GitFork, Plus, RotateCcw, Redo2, Undo2 } from 'lucide-react';
import {
  newPool,
  pageNumber,
  pageStats,
  references,
  resolveSlot,
  restorePages,
  updatePages,
} from '../../lib/kv-lab';
import { Switches } from './StudioSteps';

export function PagesPanel({ zh }: { zh: boolean }) {
  const [history, record] = useState(() => [newPool()]);
  const [at, seek] = useState(0);
  const [selection, focus] = useState<number | null>(null);
  const [seekAt, locate] = useState<{ request: 0 | 1; index: number } | null>(null);
  const rows = useRef<HTMLDivElement>(null);
  const pool = history[at]!;
  useBoardState('kv-pages', { history, at, selection, seekAt }, (s) => {
    const restored = restorePages(s.history);
    if (!restored || !integer(s.at, restored.length - 1)) return;
    const frame = restored[s.at]!;
    const loc = s.seekAt as { request?: unknown; index?: unknown } | null;
    if (loc) {
      if (
        (loc.request !== 0 && loc.request !== 1) ||
        !integer(loc.index, pageStats(frame).logical[loc.request]! - 1)
      )
        return;
      locate({ request: loc.request, index: loc.index });
    }
    if (integer(s.selection, frame.slots.length - 1) && frame.slots[s.selection]!.length)
      focus(s.selection);
    record(restored);
    seek(s.at);
  });
  function move(step: number) {
    if (step < 0 || step >= history.length) return;
    locate(null);
    focus(null);
    seek(step);
  }
  function set(next: typeof pool) {
    if (next === pool) return;
    if (next.event === 'start') {
      seek(0);
      locate(null);
      focus(null);
      record([next]);
      return;
    }
    const frames = [...history.slice(0, at + 1), next].slice(-121);
    record(frames);
    seek(frames.length - 1);
    locate(null);
    focus(null);
  }
  const previous = history[at - 1];
  const updated = pool.slots.findIndex(
    (slot, i) => slot.length > 0 && slot.length !== previous?.slots[i]?.length,
  );
  const slot = seekAt ? resolveSlot(pool, seekAt.request, seekAt.index) : null;
  const hot =
    slot?.page ?? selection ?? (previous && updated >= 0 ? updated : pool.map[0]!.at(-1)!);
  useEffect(() => {
    const host = rows.current;
    const el = host?.children[hot] as HTMLElement | undefined;
    if (!host || !el || host.clientHeight >= host.scrollHeight) return;
    const top = el.offsetTop - host.scrollTop;
    if (top < 0 || top + el.clientHeight > host.clientHeight)
      host.scrollTop = el.offsetTop - (host.clientHeight - el.clientHeight) / 2;
  }, [hot, pool]);
  const { size, map, slots, event } = pool;
  const stats = pageStats(pool);
  const second = !!map[1]!.length;
  const req = seekAt?.request ?? (map[1]!.includes(hot) && !map[0]!.includes(hot) ? 1 : 0);
  const block = Math.max(0, map[req]!.indexOf(hot));
  const current =
    seekAt?.index ??
    (map[req]!.includes(hot) ? block * size + slots[hot]!.length - 1 : stats.logical[req]! - 1);
  const address = resolveSlot(pool, req, current);
  const addressToken = (address.token > 0 ? 'A' : 'B') + Math.abs(address.token);
  const events = {
    start: zh
      ? '请求 A 有 6 个词元。先分出一条分支 B，再给 B 增加一个词元。'
      : 'Request A has six tokens. Fork a second request B, then append one token to B.',
    fork: zh
      ? 'B 暂时只复制了页码。查看两行相同的页码，物理页数保持不变。'
      : 'B copied the page numbers. Both rows point to the same pages, so the physical page count stayed fixed.',
    copy: zh
      ? '两个请求共用的最后一页还有空位。写入前先复制它，避免改到另一条序列。'
      : 'The shared tail had space. We copied it before writing, preserving the other request’s contents.',
    grow: zh
      ? '旧页已满。给新词元分配一页，已经写满的共享页无需复制。'
      : 'The previous page was full. A new page holds this token. Full shared pages stay shared.',
    write: zh
      ? '最后一页归这条序列独用，直接写入空位。'
      : 'The tail belongs to this request alone. Write directly into its next slot.',
    finish: zh
      ? '释放 B 的引用。还有 A 在用的页要保留，空闲页可以再次使用。'
      : 'Release B’s references. Keep any pages still used by A and recycle the rest.',
  };
  return (
    <>
      <div className="studio-tools">
        <button
          className="studio-button main"
          onClick={() => set(updatePages(pool, 0, 'fork'))}
          disabled={second}
        >
          <GitFork size={17} />
          {zh ? '分出 B' : 'Fork B'}
        </button>
        {[0, 1].map((r) => (
          <button
            className="studio-button"
            key={r}
            disabled={!map[r]!.length || stats.logical[r]! >= 24}
            onClick={() => set(updatePages(pool, r as 0 | 1))}
          >
            <Plus size={17} />
            {zh ? '追加到' : 'Append to'} {r ? 'B' : 'A'}
          </button>
        ))}
        <button
          className="studio-button"
          disabled={!second}
          onClick={() => set(updatePages(pool, 1, 'finish'))}
        >
          {zh ? '结束 B' : 'Finish B'}
        </button>
        <button className="studio-button quiet" onClick={() => set(newPool(size))}>
          <RotateCcw size={16} />
          {zh ? '重置' : 'Reset'}
        </button>
      </div>
      <div className="studio-split">
        <div className="studio-stack">
          <h2>{zh ? '先查页码，再找数据' : 'Look up the page numbers'}</h2>
          {map.map((pages, j) => (
            <div key={j} className="kv-table-row">
              <b>{j ? 'B' : 'A'}</b>
              {pages.length ? (
                pages.map((i, column) => (
                  <button
                    type="button"
                    key={i}
                    aria-label={
                      zh
                        ? `${j ? 'B' : 'A'} 第 ${column + 1} 块，物理页 P${pageNumber(i)}`
                        : `${j ? 'B' : 'A'} block ${column + 1}, physical page P${pageNumber(i)}`
                    }
                    data-shared={references(pool, i) === 2}
                    aria-pressed={hot === i}
                    onClick={() => {
                      focus(i);
                      locate({ request: j as 0 | 1, index: column * size + slots[i]!.length - 1 });
                    }}
                  >
                    P{pageNumber(i)}
                  </button>
                ))
              ) : (
                <small>{zh ? '等待分支' : 'No fork yet'}</small>
              )}
            </div>
          ))}
          <h3>{zh ? '实际存储的页' : 'Physical pages'}</h3>
          <div className="kv-pages" ref={rows}>
            {slots.map((slot, i) => (
              <div
                key={i}
                data-hot={hot === i}
                data-shared={references(pool, i) === 2}
                className="kv-page"
              >
                <b>P{pageNumber(i)}</b>
                <div>
                  {Array.from({ length: size }, (_, j) => {
                    const id = slot[j];
                    return (
                      <span
                        key={String(j) + ':' + String(id)}
                        data-located={address.page === i && address.offset === j}
                        data-new={!!previous && !!id && previous.slots[i]?.[j] !== id}
                        data-from={id ? (id > 0 ? 'a' : 'b') : 'free'}
                      >
                        {id ? (id > 0 ? 'A' : 'B') + Math.abs(id) : '·'}
                      </span>
                    );
                  })}
                </div>
                <small>× {references(pool, i)}</small>
              </div>
            ))}
          </div>
          <div className="page-history">
            <button
              aria-label={zh ? '撤销上一步' : 'Undo page operation'}
              disabled={at === 0}
              onClick={() => move(at - 1)}
            >
              <Undo2 size={19} />
            </button>
            <input
              type="range"
              aria-label={zh ? '回看分配过程' : 'Inspect page history'}
              min={0}
              max={history.length - 1}
              value={at}
              disabled={history.length === 1}
              onChange={(e) => move(+e.target.value)}
            />
            <span>
              {at} / {history.length - 1}
            </span>
            <button
              aria-label={zh ? '重做下一步' : 'Redo page operation'}
              disabled={at === history.length - 1}
              onClick={() => move(at + 1)}
            >
              <Redo2 size={19} />
            </button>
          </div>
          <div className="page-links" aria-live="polite">
            {hot < 0 ? (
              events[event]
            ) : (
              <>
                <b>P{pageNumber(hot)}</b>
                {map.map((pages, j) =>
                  pages.includes(hot) ? (
                    <span key={j}>
                      {j ? 'B' : 'A'} ·{' '}
                      {zh ? `第 ${pages.indexOf(hot) + 1} 块` : `block ${pages.indexOf(hot) + 1}`}
                    </span>
                  ) : null,
                )}
                <span>
                  {slots[hot]?.length ?? 0} / {size} {zh ? '格已用' : 'slots filled'}
                </span>
              </>
            )}
          </div>
          <div className="page-address">
            <h3>{zh ? '从词元序号找到物理地址' : 'Find a token in physical memory'}</h3>
            <Switches
              label={zh ? '查看请求' : 'Read request'}
              items={second ? ['A', 'B'] : ['A']}
              index={req}
              change={(r) =>
                locate({ request: r as 0 | 1, index: Math.min(current, stats.logical[r]! - 1) })
              }
            />
            <label className="studio-slider">
              {zh ? '第几个词元' : 'Token number'}
              <input
                type="range"
                min={1}
                max={stats.logical[req]}
                value={current + 1}
                onChange={(e) => locate({ request: req, index: +e.target.value - 1 })}
              />
              <output>{current + 1}</output>
            </label>
            <MathLine
              zh={zh}
              compact
              label={
                zh
                  ? '每页 S 格 · 除以 S，商选块，余数选格'
                  : 'S slots per page · quotient picks a block, remainder a slot'
              }
              rule={String.raw`t-1=bS+r`}
              value={String.raw`${current + 1}-1=${address.block}\cdot ${size}+${address.offset}`}
            />
            <p aria-live="polite">
              {zh
                ? `请求 ${req ? 'B' : 'A'} 的第 ${current + 1} 个词元在第 ${address.block + 1} 块。查页表得到 P${pageNumber(address.page)}，读第 ${address.offset + 1} 格，内容是 ${addressToken}。`
                : `Request ${req ? 'B' : 'A'} needs token ${current + 1}. Look up block ${address.block + 1} to get P${pageNumber(address.page)}. Slot ${address.offset + 1} contains ${addressToken}.`}
            </p>
            <small>
              {zh
                ? '第一个词元的编号 t 为 1。公式里的块偏移 b、格偏移 r 都从零起算。'
                : 'Token number t starts at one. The offsets b and r start at zero.'}
            </small>
          </div>
          <small>
            {zh
              ? '双线框表示共享页。× 后是引用次数。每格装一个位置的全部键值，字母标明最初写入者。点页码查看引用。可回看最近 120 步，在旧位置继续操作会替换后续步骤。'
              : 'A double border marks shared pages. × counts references. Each slot holds one position’s K and V. Its letter identifies the original writer. Pick a page number to trace its references. Replay the last 120 operations. Editing an earlier state replaces later steps.'}
          </small>
        </div>
        <aside className="studio-stack">
          <h2>{zh ? '空间用在哪儿？' : 'Where did the space go?'}</h2>
          <span>{zh ? '每页词元数（更改后重置）' : 'Tokens per page (resets the run)'}</span>
          <Switches
            label={zh ? '页大小' : 'Page size'}
            items={['2', '4', '8']}
            index={[2, 4, 8].indexOf(size)}
            change={(i) => set(newPool(2 ** (i + 1)))}
          />
          <dl className="studio-values">
            {[
              [zh ? '逻辑长度 A / B' : 'Tokens in A / B', stats.logical.join(' / ')],
              [zh ? '占用物理页' : 'Physical pages used', stats.pages],
              [zh ? '共享省下的页' : 'Pages saved by sharing', stats.saved],
              [zh ? '实际占用的格子' : 'Occupied slots', stats.slots],
              [zh ? '页内空位' : 'Unused slots inside pages', stats.unused],
            ].map(([key, value]) => (
              <div key={key}>
                <dt>{key}</dt>
                <dd>{value}</dd>
              </div>
            ))}
          </dl>
          <MathLine
            zh={zh}
            label={zh ? '共享前的逻辑槽位与实际占用之差' : 'Slots saved by sharing'}
            compact
            rule={String.raw`D=N_A+N_B-N_{\rm used}`}
            value={String.raw`${stats.logical[0]}+${stats.logical[1]}-${stats.slots}=${stats.logical[0]! + stats.logical[1]! - stats.slots}`}
          />
          <MathLine
            zh={zh}
            label={zh ? '尾页里的空位' : 'Unfilled slots in allocated pages'}
            compact
            rule={String.raw`F=S\,P-N_{\rm used}`}
            value={String.raw`${size}\cdot ${stats.pages}-${stats.slots}=${stats.unused}`}
          />
          <p className="studio-note" role="status">
            {events[event]}
          </p>
          <small>
            {zh
              ? '每条请求最多 24 个词元。这里演示页表分配和写时复制，未模拟真实显卡或调度器。'
              : 'Up to 24 tokens per request. This illustrates page allocation and copy-on-write. It does not simulate GPU kernels or scheduling.'}
          </small>
        </aside>
      </div>
      <p className="studio-takeaway">
        {zh
          ? '试试每页 2 格和 4 格。6 个词元恰好填满 3 张小页，换成 4 格就会留下半张尾页。两种情况下，分支后第一次写入发生了什么变化？'
          : 'Compare pages of two and four. Six tokens fill three small pages exactly. With four slots per page, half a tail page stays empty. How does that change the first write after a fork?'}
      </p>
    </>
  );
}

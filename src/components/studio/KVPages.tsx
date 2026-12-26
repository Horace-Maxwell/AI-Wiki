import { useState } from 'react';
import { GitFork, Plus, RotateCcw } from 'lucide-react';
import { newPool, pageNumber, pageStats, references, updatePages } from '../../lib/kv-lab';
import { Switches } from './StudioSteps';

export function PagesPanel({ zh }: { zh: boolean }) {
  const [pool, set] = useState(() => newPool());
  const { size, map, slots, event } = pool;
  const stats = pageStats(pool);
  const second = !!map[1]!.length;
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
                pages.map((i) => (
                  <code key={i} data-shared={references(pool, i) === 2}>
                    P{pageNumber(i)}
                  </code>
                ))
              ) : (
                <small>{zh ? '等待分支' : 'No fork yet'}</small>
              )}
            </div>
          ))}
          <h3>{zh ? '实际存储的页' : 'Physical pages'}</h3>
          <div className="kv-pages">
            {slots.map((slot, i) => (
              <div key={i} data-shared={references(pool, i) === 2} className="kv-page">
                <b>P{pageNumber(i)}</b>
                <div>
                  {Array.from({ length: size }, (_, j) => {
                    const id = slot[j];
                    return (
                      <span key={j} data-from={id ? (id > 0 ? 'a' : 'b') : 'free'}>
                        {id ? (id > 0 ? 'A' : 'B') + Math.abs(id) : '·'}
                      </span>
                    );
                  })}
                </div>
                <small>× {references(pool, i)}</small>
              </div>
            ))}
          </div>
          <small>
            {zh
              ? '双线框表示共享页。× 后是引用次数。每格装一个位置的全部键值，字母标明最初写入者。'
              : 'A double border marks shared pages. × counts references. Each slot holds one position’s K and V. Its letter identifies the original writer.'}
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

import { useEffect, useState } from 'react';
import type { Locale } from '../lib/types';
import type { HistoricalInfluence } from '../data/relationships';
interface Node {
  id: string;
  title: string;
  prerequisites: string[];
  related: string[];
  href: string;
}
interface Influence extends HistoricalInfluence {
  sourceTitle: string;
  sourceUrl: string;
}
export default function KnowledgeGraph({
  locale,
  nodes,
  influences,
}: {
  locale: Locale;
  nodes: Node[];
  influences: Influence[];
}) {
  const [id, setId] = useState('transformer');
  const zh = locale === 'zh';
  useEffect(() => {
    const requested = new URLSearchParams(location.search).get('topic');
    if (requested && nodes.some((n) => n.id === requested)) setId(requested);
  }, [nodes]);
  const selected = nodes.find((n) => n.id === id)!;
  const prerequisites = selected.prerequisites
      .map((p) => nodes.find((n) => n.id === p)!)
      .filter(Boolean),
    next = nodes.filter((n) => n.prerequisites.includes(id)),
    related = selected.related.map((p) => nodes.find((n) => n.id === p)!).filter(Boolean);
  const influenceEdges = influences.filter((edge) => edge.from === id || edge.to === id);
  const historical = influenceEdges
    .map((edge) => nodes.find((n) => n.id === (edge.from === id ? edge.to : edge.from))!)
    .filter(Boolean);
  const sides = [prerequisites, next, related, historical];
  const colors = ['var(--blue)', 'var(--green)', 'var(--purple)', 'var(--orange-text)'];
  function select(value: string) {
    setId(value);
    const url = new URL(location.href);
    url.searchParams.set('topic', value);
    history.replaceState(null, '', url);
  }
  return (
    <>
      <div className="toolbar">
        <div>
          <label htmlFor="graph-topic">{zh ? '中心主题' : 'Central topic'}</label>{' '}
          <select
            id="graph-topic"
            className="field"
            value={id}
            onChange={(e) => select(e.target.value)}
          >
            {nodes.map((n) => (
              <option key={n.id} value={n.id}>
                {n.title}
              </option>
            ))}
          </select>
        </div>
        <a className="button small" href={selected.href}>
          {zh ? '打开主题' : 'Open topic'} →
        </a>
      </div>
      <div className="graph-legend">
        <span style={{ color: colors[0] }}>— {zh ? '先修知识' : 'Prerequisite'}</span>
        <span style={{ color: colors[1] }}>— {zh ? '后续主题' : 'Next topic'}</span>
        <span style={{ color: colors[2] }}>┄ {zh ? '相关主题' : 'Related topic'}</span>
        <span style={{ color: colors[3] }}>··· {zh ? '历史影响' : 'Historical influence'}</span>
      </div>
      <div className="graph-view">
        <svg
          viewBox="0 0 850 530"
          role="img"
          aria-label={zh ? '当前主题的知识关联' : 'Knowledge connections for the selected topic'}
        >
          {sides.flatMap((list, side) =>
            list.slice(0, side > 1 ? 3 : 5).map((node, i) => {
              const displayed = Math.min(list.length, 3);
              const x = side === 0 ? 140 : side === 1 ? 710 : 425 + (i - (displayed - 1) / 2) * 275,
                y = side === 2 ? 480 : side === 3 ? 40 : 100 + i * 65;
              return (
                <g key={`${side}-${node.id}`}>
                  <path
                    d={`M425 255 L${x} ${y}`}
                    fill="none"
                    stroke={colors[side]}
                    strokeWidth="1.5"
                    strokeDasharray={side === 2 ? '5 4' : side === 3 ? '2 4' : undefined}
                  />
                  <a
                    href={`?topic=${node.id}`}
                    aria-label={node.title}
                    onClick={(e) => {
                      e.preventDefault();
                      select(node.id);
                    }}
                  >
                    <rect
                      x={x - 112}
                      y={y - 21}
                      width="224"
                      height="42"
                      rx="5"
                      fill="var(--on-fill)"
                      stroke={colors[side]}
                    />
                    <text x={x} y={y + 5} textAnchor="middle" fontSize="14" fill="var(--ink)">
                      {node.title.length > 28 ? node.title.slice(0, 26) + '…' : node.title}
                    </text>
                  </a>
                </g>
              );
            }),
          )}
          <rect x="307" y="228" width="236" height="54" rx="7" fill="var(--blue)" />
          <text x="425" y="260" textAnchor="middle" fontSize="16" fill="var(--on-fill)">
            {selected.title.length > 25 ? selected.title.slice(0, 23) + '…' : selected.title}
          </text>
        </svg>
      </div>
      <div className="graph-connections">
        {sides.map(
          (list, side) =>
            list.length > 0 && (
              <section key={side}>
                <h2>
                  {
                    (zh
                      ? ['先修知识', '后续主题', '相关主题', '历史影响']
                      : ['Prerequisites', 'Next topics', 'Related topics', 'Historical influence'])[
                      side
                    ]
                  }
                </h2>
                <ul>
                  {list.map((node) => (
                    <li key={node.id}>
                      <button className="button link" onClick={() => select(node.id)}>
                        {node.title}
                      </button>
                    </li>
                  ))}
                </ul>
              </section>
            ),
        )}
      </div>
      {influenceEdges.map((edge) => (
        <p className="small" key={`${edge.from}-${edge.to}`}>
          <strong>
            {nodes.find((n) => n.id === edge.from)!.title} →{' '}
            {nodes.find((n) => n.id === edge.to)!.title}:{' '}
          </strong>
          {edge.note[locale]}{' '}
          <a href={edge.sourceUrl} target="_blank" rel="noopener noreferrer">
            {edge.sourceTitle} ↗
          </a>
        </p>
      ))}
      <p className="small muted">
        {zh
          ? '只展示已编辑的直接关系。暂无连线表示关系尚未整理，不表示该主题没有前置知识。点击节点可以继续探索。'
          : 'Only editorially recorded direct relationships are shown. No connections means relationships have not yet been mapped, not that prerequisites do not exist. Select a node to continue exploring.'}
      </p>
    </>
  );
}

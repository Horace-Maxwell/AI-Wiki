import { MathLine } from './MathLine';
import { integer, useBoardState } from '../lesson/useBoardState';
import { useState } from 'react';
import { RotateCcw } from 'lucide-react';
import { formatNumber, formatBytes, kvBytes, groupOf } from '../../lib/kv-lab';
import { Switches, VisualBar } from './StudioSteps';

/** Oblique projection of a stack of K or V arrays. These planes illustrate
 * one table. The actual dimensions are in the calculator, not the cell count. */
function Stack({
  x,
  y,
  size,
  warm,
  hot,
}: {
  x: number;
  y: number;
  size: number;
  warm: boolean;
  hot: boolean;
}) {
  const name = warm ? 'value' : 'key';
  const rim = warm ? '#ffd791' : '#90ffff';
  return (
    <g transform={`translate(${x} ${y}) scale(${size})`} className={hot ? 'kv-hot-stack' : ''}>
      <g strokeLinejoin="round" stroke={rim} strokeWidth="1.8" className={`kv-glass-${name}`}>
        {[3, 2, 1, 0].map((i) => {
          let layer = i * 15;
          // The layer is made from a face plus two visible bevels.
          return (
            <g key={i} transform={`translate(-15 ${layer})`}>
              <path
                d="M-62 57L31 80.5L93 23.5V29.5L31 86.5L-62 63Z"
                fill={`url(#kv-${name}-wall)`}
              />
              <path d="M31 80.5v6" />
              <g transform="matrix(.93 .235 -.62 .57 0 0)">
                <rect
                  width="100"
                  height="100"
                  rx="3"
                  fill={`url(#kv-${name}-face)`}
                  strokeWidth={2.35}
                />
                {!i &&
                  [25, 50, 75].map((j) => (
                    <path
                      key={j}
                      d={`M0 ${j}h100 M${j} 0v100`}
                      stroke="#fff"
                      strokeOpacity=".87"
                      strokeWidth="1.42"
                    />
                  ))}
              </g>
            </g>
          );
        })}
      </g>
    </g>
  );
}

function KvGradients() {
  return (
    <defs>
      {(['key', 'value'] as const).map((name) => {
        const warm = name === 'value';
        return (
          <linearGradient key={name} id={`kv-${name}-face`} x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor={warm ? '#fff4ae' : '#beffff'} />
            <stop offset="24%" stopColor={warm ? '#ffaf1d' : '#08d6ed'} />
            <stop offset="65%" stopColor={warm ? '#cf500d' : '#016dbe'} />
            <stop offset="100%" stopColor={warm ? '#ffaa26' : '#2ff3ff'} />
          </linearGradient>
        );
      })}
      <linearGradient id="kv-key-wall">
        <stop stopColor="#01499c" />
        <stop offset="60%" stopColor="#1afff4" />
        <stop offset="100%" stopColor="#0783ad" />
      </linearGradient>
      <linearGradient id="kv-value-wall">
        <stop stopColor="#b44305" />
        <stop offset="60%" stopColor="#ffdf57" />
        <stop offset="100%" stopColor="#dd5400" />
      </linearGradient>
    </defs>
  );
}

const queries = Array.from({ length: 8 }, (_, i) => i);
const x = (i: number) => 85 + i * 100;
export function HeadDrawing({
  heads,
  zh,
  active,
  choose,
}: {
  heads: number;
  zh: boolean;
  active: number | null;
  choose: (n: number) => void;
}) {
  const group = active === null ? null : groupOf(active, heads);
  const count = 8 / heads;
  const centers = Array.from({ length: heads }, (_, i) => 35 + (i + 0.5) * 100 * count);
  const space = Math.min(87, 23 * count);
  const scale = Math.min(1.02, 0.266 * count);
  const y = 190 + (1 - scale) * 38;
  return (
    <div className="kv-fan" data-groups={heads}>
      <div className="kv-heading">
        {zh ? '查询头' : 'Query heads'}{' '}
        <span>
          H<sub>q</sub> = 8
        </span>
      </div>
      <div className="kv-schematic">
        <div
          className="kv-queries"
          role="group"
          aria-label={zh ? '点一个查询头，看它如何共享' : 'Choose a query to trace its group'}
        >
          {queries.map((i) => (
            <button
              type="button"
              key={i}
              aria-pressed={i === active}
              data-dim={group !== null && groupOf(i, heads) !== group}
              onClick={() => choose(i)}
            >
              Q{i + 1}
            </button>
          ))}
        </div>
        <svg
          viewBox="0 0 870 376"
          role="img"
          aria-label={
            zh
              ? `每 ${count} 个查询头共用一组键和值，共 ${heads} 组。`
              : `Groups of ${count} queries share a key and a value head. ${heads} groups in total.`
          }
        >
          <KvGradients />
          {centers.map((cx, i) => {
            const left = cx - space,
              right = cx + space;
            const baseline = Math.min(363, y + scale * 134 + 34);
            const selected = active !== null && group === i;
            const reach = (n: number) =>
              `M${x(n)} 58V107 Q${x(n)} 119 ${x(n) + (x(n) < cx ? 12 : x(n) > cx ? -12 : 0)} 119 H${cx}`;
            const branch = (xx: number) =>
              `M${cx} 119V138 Q${cx} 150 ${cx + (xx < cx ? -12 : 12)} 150 H${xx + (xx < cx ? 10 : -10)} Q${xx} 150 ${xx} 160V${y - 9}`;
            return (
              <g key={i} data-group={i + 1} data-chosen={selected}>
                <g
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  fill="none"
                  strokeWidth="2.5"
                  stroke="#95b6eb"
                >
                  {queries
                    .filter((n) => groupOf(n, heads) === i)
                    .map((n) => (
                      <path key={n} d={reach(n)} />
                    ))}
                  {[left, right].map((xx) => (
                    <g key={xx}>
                      <path d={branch(xx)} />
                      <path d={`M${xx} ${y - 6}l-6-10h12Z`} fill="currentColor" color="#95b6eb" />
                    </g>
                  ))}
                  {selected && (
                    <g
                      key={`${active}-${heads}`}
                      className="kv-flow"
                      strokeWidth={3.8}
                      stroke="#4bf8ff"
                    >
                      <path pathLength={1} className="kv-circuit" d={reach(active!)} />
                      {[left, right].map((xx, j) => (
                        <g key={xx} stroke={j ? '#ffb73f' : '#4bf8ff'}>
                          <path pathLength={1} className="kv-circuit kv-branch" d={branch(xx)} />
                          <path d={`M${xx} ${y - 6}l-6-10h12Z`} fill={j ? '#ffb73f' : '#4bf8ff'} />
                        </g>
                      ))}
                    </g>
                  )}
                </g>
                <g opacity={group === null || selected ? 1 : 0.8}>
                  <Stack x={left} y={y} size={scale} warm={false} hot={selected} />
                  <Stack x={right} y={y} size={scale} warm hot={selected} />
                </g>
                <g fontWeight="790" fontSize={heads === 8 ? 21 : 26} textAnchor="middle">
                  <text x={left} y={baseline} fill={selected ? '#74fbff' : '#e7f3ff'}>
                    K{i + 1}
                  </text>
                  <text x={right} y={baseline} fill={selected ? '#ffca71' : '#ffeac4'}>
                    V{i + 1}
                  </text>
                </g>
              </g>
            );
          })}
        </svg>
      </div>
      <div className="kv-caption" aria-live="polite">
        <b>
          {group === null
            ? zh
              ? '点选 Q1 至 Q8'
              : 'Select Q1–Q8'
            : `Q${active! + 1} → K${group + 1}, V${group + 1}`}
        </b>
        <span>
          {zh
            ? `每 ${count} 个查询头读同一组键 K 和值 V。图中每叠代表一张随上下文增长的表。`
            : `${count === 1 ? 'Each query has its own pair.' : count + ' queries read the same keys K and values V.'} Each stack represents a table that grows with the context.`}
        </span>
      </div>
    </div>
  );
}

const dims = [1, 2, 4, 8];
export function HeadPanel({ zh }: { zh: boolean }) {
  const [headIndex, select] = useState(1);
  const [lastGroup, setGroup] = useState(1);
  const [exponent, setExp] = useState(15);
  const [layers, setLayers] = useState(8);
  const [width, setWidth] = useState(64);
  const [precision, setPrecision] = useState(2);
  const [active, setActive] = useState<number | null>(1);
  useBoardState(
    'kv-heads',
    { headIndex, lastGroup, exponent, layers, width, precision, active },
    (s) => {
      if (
        integer(s.headIndex, 3) &&
        integer(s.lastGroup, 2, 1) &&
        integer(s.exponent, 18, 8) &&
        integer(s.layers, 64, 1) &&
        [1, 8, 16, 32, 64].includes(s.layers) &&
        integer(s.width, 128, 32) &&
        [32, 64, 128].includes(s.width) &&
        integer(s.precision, 4, 1) &&
        [1, 2, 4].includes(s.precision) &&
        (s.active === null || integer(s.active, 7))
      ) {
        select(s.headIndex);
        setGroup(s.lastGroup);
        setExp(s.exponent);
        setLayers(s.layers);
        setWidth(s.width);
        setPrecision(s.precision);
        setActive(s.active);
      }
    },
  );
  const heads = dims[headIndex]!,
    tokens = 2 ** exponent;
  const cost = (h: number) => kvBytes(tokens, h, layers, width, precision);
  const index = headIndex === 0 ? 2 : headIndex === 3 ? 0 : 1;
  const reset = () => {
    select(1);
    setGroup(1);
    setExp(15);
    setLayers(8);
    setWidth(64);
    setPrecision(2);
    setActive(1);
  };
  const formats = ['MHA', 'GQA', 'MQA'];
  function choose(i: number) {
    select(i);
    if (i === 1 || i === 2) setGroup(i);
  }
  return (
    <>
      <div className="studio-split kv-main">
        <HeadDrawing
          heads={heads}
          zh={zh}
          active={active}
          choose={(i) => setActive(i === active ? null : i)}
        />
        <aside className="kv-options">
          <h2>{zh ? '单条序列的缓存' : 'Cache per sequence'}</h2>
          <output aria-live="polite" className="kv-total" data-bytes={cost(heads)}>
            {formatBytes(cost(heads))}
          </output>
          <Switches
            label={zh ? '注意力结构' : 'Attention architecture'}
            items={formats}
            index={index}
            change={(i) => choose([3, lastGroup, 0][i]!)}
          />
          <label className="kv-slider">
            {zh ? '上下文长度（词元）' : 'Context length (tokens)'}
            <output>{formatNumber(tokens)}</output>
            <input
              type="range"
              min="8"
              max="18"
              step="1"
              value={exponent}
              style={{ '--track': `${(exponent - 8) * 10}%` } as React.CSSProperties}
              aria-valuetext={formatNumber(tokens)}
              onChange={(e) => setExp(+e.target.value)}
            />
          </label>
          <label className="kv-slider">
            {zh ? '键值头数' : 'KV heads'} <output>{heads}</output>
            <input
              type="range"
              min="0"
              max="3"
              value={headIndex}
              style={{ '--track': `${(headIndex / 3) * 100}%` } as React.CSSProperties}
              aria-valuetext={String(heads)}
              onChange={(e) => choose(+e.target.value)}
            />
          </label>
          <h3>{zh ? '同一长度，三种结构' : 'Same length, three designs'}</h3>
          <div className="kv-compare">
            {[8, dims[lastGroup]!, 1].map((n, i) => (
              <div key={n} data-selected={i === index}>
                <span>
                  {formats[i]} ({n})
                </span>
                <VisualBar fraction={n / 8} />
                <b>{formatBytes(cost(n))}</b>
              </div>
            ))}
          </div>
          <div className="studio-row">
            <details className="studio-detail">
              <summary>{zh ? '逐项计算' : 'See the calculation'}</summary>
              <div className="studio-stack">
                <div className="studio-row">
                  {[
                    [zh ? '层数' : 'Layers', layers, setLayers, [1, 8, 16, 32, 64]],
                    [zh ? '头宽度' : 'Head width', width, setWidth, [32, 64, 128]],
                    [zh ? '每项字节' : 'Bytes per entry', precision, setPrecision, [1, 2, 4]],
                  ].map(([label, value, update, options]) => (
                    <label className="studio-field" key={String(label)}>
                      {String(label)}
                      <select
                        value={Number(value)}
                        onChange={(e) => (update as (n: number) => void)(+e.target.value)}
                      >
                        {(options as number[]).map((option) => (
                          <option key={option} value={option}>
                            {option}
                          </option>
                        ))}
                      </select>
                    </label>
                  ))}
                </div>
                <span>
                  {zh
                    ? 'K 和 V 两份 × 层数 × 词元数 × KV 头数 × 每头维数 × 每项字节'
                    : 'Two tables × layers × tokens × KV heads × head width × bytes per entry'}
                </span>
                <MathLine
                  zh={zh}
                  compact
                  label={zh ? '两个张量，每层各存一份' : 'Two tensors per layer'}
                  rule={String.raw`B=2LTH_{\rm KV}d_h b`}
                  value={String.raw`\begin{aligned}B&=2\cdot ${layers}\cdot ${tokens}\cdot ${heads}\\ &\qquad\cdot ${width}\cdot ${precision}\\&=${cost(heads)}\,\mathrm B\end{aligned}`}
                />
                <p>
                  1 MiB = 1,048,576 B.{' '}
                  {zh
                    ? '只算张量本身。模型权重、量化元数据、分配器和临时空间另算。'
                    : 'Tensor payload only. Add weights, quantization metadata, allocation overhead and workspace separately.'}
                </p>
              </div>
            </details>
            <button className="studio-action" onClick={reset}>
              <RotateCcw size={16} />
              {zh ? '重置' : 'Reset'}
            </button>
          </div>
        </aside>
      </div>
      <div className="kv-equations">
        <MathLine
          zh={zh}
          label={zh ? '缓存相对 MHA 还剩多少？' : 'Fraction of the original MHA cache'}
          rule={String.raw`\dfrac{B}{B_{\rm MHA}}=\dfrac{H_{\rm KV}}{H_q}`}
          value={String.raw`\dfrac{${heads}}8=${(100 * heads) / 8}\%`}
        />
        <MathLine
          zh={zh}
          label={zh ? '增加一个词元的字节数' : 'Bytes for one additional token'}
          rule={String.raw`\Delta B=2LH_{\rm KV}d_h b`}
          value={String.raw`\Delta B=${cost(heads) / tokens}\,\mathrm B`}
        />
      </div>
      <p className="studio-takeaway">
        {zh
          ? `查询头始终有 8 个。现在保存 ${heads} 组键和值，与 8 组相比，缓存减少 ${100 * (1 - heads / 8)}%。这是给定形状下的容量计算。换一种共享结构通常要重新训练或适配模型，不能由这个比例推出速度或质量。`
          : `We keep eight queries and store ${heads} KV ${heads === 1 ? 'pair' : 'pairs'} per layer. That cuts the payload by ${100 * (1 - heads / 8)}% relative to eight pairs. Changing architecture generally needs training or adaptation. Speed and answer quality have to be measured separately.`}
      </p>
    </>
  );
}

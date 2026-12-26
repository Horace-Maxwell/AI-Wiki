import { useId } from 'react';
import { splitCell } from '../../lib/memory-trace';
import { show, showFine } from '../../lib/lesson-math';
import type { Kind, Step, Item } from '../../lib/memory-nets';
import { ChevronLeft, ChevronRight } from 'lucide-react';

const f = (v: number) =>
  v !== 0 && Math.abs(v) < 1e-4 ? v.toExponential(2).replaceAll('-', '−') : showFine(v, 3);
const s = (v: number) => show(v, 2);
const colour = ['#ffc959', '#3ab7ff', '#c38aff', '#31f5d6'];
type Props = {
  kind: Kind;
  current: Step;
  old?: Step;
  unit: number;
  at: number;
  item: Item;
  truth: number;
  zh: boolean;
  change: (unit: number) => void;
};
export default function MemoryCell({
  kind,
  current,
  old,
  unit,
  at,
  item,
  truth,
  zh,
  change,
}: Props) {
  const {
    prior,
    keep,
    write,
    fresh,
    retained,
    proposal,
    show: gate,
    h,
    memory,
    reset,
  } = splitCell(current, old, unit, kind);
  const plain = kind === 'rnn',
    lstm = kind === 'lstm';
  const prev = lstm ? 'c' : 'h',
    varname = prev + 'ₜ';
  const id = useId().replaceAll(':', '');
  const t = (en: string, cn: string) => (zh ? cn : en);
  const node = (
    x: number,
    y: number,
    word: string,
    value: number,
    n: number,
    r = 32,
    rect = false,
  ) => (
    <g transform={`translate(${x} ${y})`} className="rec-node" style={{ color: colour[n] }}>
      {rect ? (
        <rect
          x={-r - 3}
          y={-r}
          width={r * 2 + 6}
          height={r * 2}
          rx={12}
          stroke="currentColor"
          fill={`url(#${id}${n})`}
        />
      ) : (
        <circle r={r} stroke="currentColor" fill={`url(#${id}${n})`} />
      )}
      <text textAnchor="middle" y="-5">
        {word}
      </text>
      <text
        y="16"
        textAnchor="middle"
        className="rec-numeric"
        style={{ fontSize: Math.min(17.4, 91 / Math.max(s(value).length, 1)) }}
      >
        {s(value)}
      </text>
    </g>
  );
  const op = (x: number, y: number, s: string) => (
    <g transform={`translate(${x} ${y})`} className="rec-op">
      <circle r="14" />
      <text textAnchor="middle" y="6">
        {s}
      </text>
    </g>
  );
  const route = (d: string, c: number, n = 0) => (
    <g key={d}>
      <path d={d} className="rec-wire" stroke={colour[c]} markerEnd={`url(#${id}-tip${c})`} />
      <path
        key={at + '.' + unit + '.' + d}
        d={d}
        className="rec-signal"
        pathLength={100}
        strokeDasharray="12 110"
        style={{ animationDelay: n * 0.38 + 's' }}
      />
    </g>
  );
  const term = (n: number) => (n < 0 ? '(' + f(n) + ')' : f(n));
  const label = plain ? t('Rebuild h', '重算 h') : t('Mix the state', '合并状态');
  return (
    <aside className="rec-detail">
      <div className="rec-step">
        <h2>
          {t('Step', '第 ')} {at + 1}
          {zh ? ' 步' : ''} · {kind.toUpperCase()}
        </h2>
        <div>
          <button
            type="button"
            aria-label={t('Previous unit', '上一个单元')}
            onClick={() => change(1 - unit)}
          >
            <ChevronLeft />
          </button>
          <b>
            {t('Unit', '单元')} {unit + 1}
          </b>
          <button
            type="button"
            aria-label={t('Next unit', '下一个单元')}
            onClick={() => change(1 - unit)}
          >
            <ChevronRight />
          </button>
        </div>
      </div>
      <svg
        className="rec-gates"
        viewBox="0 0 426 211"
        role="img"
        aria-label={label + ' · ' + varname + ' = ' + f(memory)}
      >
        <defs>
          {colour.map((c, i) => (
            <linearGradient key={i} id={id + i} x1=".12" y1="0" x2=".2" y2="1">
              <stop stopColor={c} />
              <stop offset=".22" stopColor="#173264" />
              <stop offset=".6" stopColor="#0a173a" />
              <stop offset="1" stopColor={c} stopOpacity=".74" />
            </linearGradient>
          ))}
          {colour.map((c, i) => (
            <marker
              key={c}
              id={id + '-tip' + i}
              markerWidth="5"
              markerHeight="5"
              refX="4"
              refY="2.5"
              orient="auto"
            >
              <path d="M0 0L5 2.5L0 5L1 2.5Z" fill={c} />
            </marker>
          ))}
        </defs>
        {plain ? (
          <>
            {route('M85 53H132Q149 53 149 70V92Q149 107 168 107H190', 0)}
            {route('M85 160H132Q149 160 149 145V123Q149 107 168 107H190', 1)}
            {route('M225 107H330', 3, 1)}
            <text x="126" y="33" textAnchor="middle">
              {t('Old h', '旧 h')}
            </text>
            <text x="147" y="192" textAnchor="middle">
              {t('Number + mark', '数值与标记')}
            </text>
            <text x="207" y="74" textAnchor="middle">
              {t('Sum + bias', '加权和与偏置')}
            </text>
            <text x="275" y="96" textAnchor="middle">
              tanh
            </text>
            {node(44, 53, 'hₜ₋₁', prior, 0, 34, true)}
            {node(44, 160, 'xₜ', item.value, 1, 34, true)}
            {op(207, 107, 'Σ')}
            {node(375, 107, 'hₜ', h, 3, 37, true)}
          </>
        ) : (
          <>
            {route('M77 46H252', 0)}
            {route('M181 80H224Q238 80 238 66V63Q238 54 252 51', 2)}
            {route('M283 46H292Q310 46 310 67V87', 0, 1)}
            {route('M77 162H114', 1)}
            {route('M182 162H252', 1, 1)}
            {route('M282 162H294Q310 162 310 145V121', 1, 2)}
            {route('M327 104H347', 3, 3)}
            <text x="143" y="30" textAnchor="middle">
              {t('Old state', '旧状态')}
            </text>
            <text x="268" y="21" textAnchor="middle">
              {t('Keep', '保留')} {s(keep)}
            </text>
            <text x="247" y="199" textAnchor="middle">
              {lstm ? t('Write', '写入') : '1 − z'} = {s(write)}
            </text>
            <text x="204" y="135" textAnchor="middle">
              {t('Proposal', '候选值')}
            </text>
            {node(42, 46, prev + 'ₜ₋₁', prior, 0, 30, true)}
            {node(42, 162, 'xₜ', item.value, 1, 30, true)}
            {node(149, 83, lstm ? 'f' : 'z', keep, 2, 30)}
            {node(149, 162, lstm ? 'c̃' : 'n', fresh, 1, 32)}
            {op(268, 46, '×')}
            {op(268, 162, '×')}
            {op(310, 104, '+')}
            {node(385, 104, varname, memory, 3, 32, true)}
          </>
        )}
      </svg>
      <div className="rec-rule">
        {plain ? (
          <p>
            hₜ = tanh({f(current.parts.new![unit]!.z)}) ≈ <b>{f(h)}</b>
          </p>
        ) : (
          <>
            <p>
              {varname} ≈ {f(keep)} × {term(prior)} + {f(write)} × {term(fresh)}
            </p>
            <p>
              ≈ {f(retained)} + {term(proposal)} ≈ <b>{f(memory)}</b>
            </p>
          </>
        )}
      </div>
      <p>
        {plain
          ? t(
              'The sum uses both previous units, the current number and its mark. There is no separate path for retaining the old value.',
              '加权和来自两个单元上一步的输出、当前数值和标记。旧值没有单独的保留通路。',
            )
          : lstm
            ? t(
                `The write gate can open independently of the keep gate. The output gate exposes h = ${f(gate!)} × tanh(c) ≈ ${f(h)}.`,
                `写入门和保留门可以分别开合。输出门让 h = ${f(gate!)} × tanh(c) ≈ ${f(h)}。`,
              )
            : t(
                `The reset gate r = ${f(reset!)} scales the old-state sum inside the proposal. The keep gate z retains ${show(keep * 100, 1)}% of this unit’s old value.`,
                `计算候选值时，重置门 r = ${f(reset!)} 缩放来自旧状态的加权和。保留门 z 留下本单元旧值的 ${show(keep * 100, 1)}%。`,
              )}
      </p>
      <div className="rec-answer">
        <span>
          {t('Target', '目标值')} <b>{s(truth)}</b>
        </span>
        <span>
          {t('Prediction', '预测值')} <b>{f(current.answer)}</b>
        </span>
        <span>
          {t('Absolute error', '绝对误差')} <b>{f(Math.abs(current.answer - truth))}</b>
        </span>
      </div>
    </aside>
  );
}

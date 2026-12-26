import { useRef, useState, useEffect, type PointerEvent } from 'react';
import { ChevronLeft, ChevronRight, Pause, Play, RotateCcw } from 'lucide-react';
import { show, showFine } from '../../lib/lesson-math';
import { magnitude, spanFor } from '../../lib/memory-trace';
import { UNITS, type Kind, type Item, type Step } from '../../lib/memory-nets';
export const tones: Record<Kind, string> = { rnn: '#ffad48', gru: '#c58cff', lstm: '#39f2f7' };
export const colors: Record<Kind, string> = { rnn: '#da6600', gru: '#7b36dc', lstm: '#007b95' };
const blue = '#45dfff',
  orange = '#ff9e46';
const kinds: Kind[] = ['rnn', 'gru', 'lstm'];
export type Results = Record<Kind, Step[]>;
interface Props {
  at: number;
  kind: Kind;
  all: Results;
  items: Item[];
  target: number[];
  pull: number[];
  zh: boolean;
  go: (i: number) => void;
  playing: boolean;
  play: (b: boolean) => void;
  set: (i: number, v: number) => void;
  mark: (i: number) => void;
  rows: { name: string; of: (s: Step) => number }[];
}
export function ErrorLine({
  kind,
  answers,
  target,
}: {
  kind: Kind;
  answers: Step[];
  target: number[];
}) {
  const miss = answers.map((a, i) => Math.abs(a.answer - target[i]!));
  const line = miss
    .map(
      (v, i) =>
        `${i ? 'L' : 'M'}${(i * 200) / (miss.length - 1)} ${(42 - (v / Math.max(...miss, 0.01)) * 37).toFixed(3)}`,
    )
    .join('');
  return (
    <svg className="rec-spark" viewBox="0 0 200 46" aria-hidden="true" preserveAspectRatio="none">
      <path fill={colors[kind]} opacity=".085" d={line + ' L200 46H0Z'} />
      <path
        stroke={colors[kind]}
        strokeWidth="2.6"
        vectorEffect="non-scaling-stroke"
        d={line}
        fill="none"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}
export default function MemoryTape({
  zh,
  kind,
  items,
  at,
  all,
  target,
  go,
  set,
  mark,
  play,
  playing,
  pull,
  rows,
}: Props) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const [width, measure] = useState(942);
  const [gates, expand] = useState(false);
  const visible = gates ? rows : rows.slice(0, UNITS);
  const h = 342 + visible.length * 29,
    pullY = h - 39;
  const holder = useRef<HTMLDivElement>(null),
    drag = useRef<number>(undefined);
  const graph = useRef<SVGSVGElement>(null);
  const length = items.length;
  const view = Math.max(257, Math.floor(width));
  const left = view < 600 ? 85 : 113;
  const limit = Math.max(1, Math.floor((view - left - 9) / 39));
  const span = spanFor(length, at, limit);
  const gap = (view - left - 10) / span.count;
  const col = (i: number) => left + gap * (i - span.start + 0.5);
  const max = magnitude(kinds.map((k) => all[k].map((v) => v.answer)));
  const Y = (x: number) => +(184 - (x / max) * 46).toFixed(3);
  const V = (x: number) => 78 - x * 34;
  const gain = Math.max(...pull.map(Math.abs), 1);
  const i0 = span.start;
  const line = (v: number[]) =>
    v
      .slice(span.start, span.end)
      .map((x, i) => `${i ? 'L' : 'M'}${col(i0 + i)} ${Y(x)}`)
      .join(' ');
  const action = playing ? t('Pause sequence', '暂停序列') : t('Play sequence', '播放序列');
  const latest = useRef({ play, go });
  useEffect(() => {
    latest.current = { play, go };
  });
  useEffect(() => {
    const el = holder.current!;
    const resize = () => measure(el.clientWidth);
    const watcher = new ResizeObserver(resize);
    watcher.observe(el);
    resize();
    return () => watcher.disconnect();
  }, []);
  useEffect(() => {
    if (!playing) return;
    const pause = () => {
      if (document.hidden) latest.current.play(false);
    };
    const token = setTimeout(() => {
      if (at >= length - 1 || document.hidden) {
        latest.current.play(false);
        return;
      }
      latest.current.go(at + 1);
      if (at >= length - 2) latest.current.play(false);
    }, 1250);
    document.addEventListener('visibilitychange', pause);
    return () => {
      clearTimeout(token);
      document.removeEventListener('visibilitychange', pause);
    };
  }, [playing, at, length]);
  const choose = (i: number) => {
    play(false);
    go(i);
  };
  const move = (e: PointerEvent<SVGRectElement>) => {
    const i = drag.current;
    if (i === undefined || !e.currentTarget.hasPointerCapture(e.pointerId)) return;
    const b = graph.current!.getBoundingClientRect();
    const next = (78 - ((e.clientY - b.top) * h) / b.height) / 34;
    set(i, Math.round(Math.min(1, Math.max(-1, next)) * 20) / 20);
  };
  const x = col(at);
  const item = items[at]!;
  const section = t('Input', '输入');
  const ticks = [-max, 0, max];
  const short = t('True', '目标');
  return (
    <div className="rec-stage">
      <div className="rec-key">
        <span>
          <i />
          {t('Marked', '记住')}
        </span>
        <span>
          <i />
          {t('Positive', '正数')}
        </span>
        <span>
          <i />
          {t('Negative', '负数')}
        </span>
        <button
          type="button"
          aria-pressed={gates}
          disabled={kind === 'rnn'}
          onClick={() => expand(!gates)}
        >
          {kind === 'rnn'
            ? t('No gates', '无门')
            : gates
              ? t('Hide gates', '收起各门')
              : t('Show gates', '展开各门')}
        </button>
      </div>
      <div className="rec-viz" ref={holder}>
        <svg
          ref={graph}
          viewBox={`0 0 ${view} ${h}`}
          role="img"
          className="ex-tape"
          aria-label={t(
            'Inputs and answers, hidden state and sensitivity to each input',
            '各步的输入、回答、隐藏状态与每个数的影响',
          )}
        >
          <rect width={view} height={h} fill="transparent" />
          {items.map((item, i) => {
            const position = col(i);
            return (
              <g key={i} visibility={i < span.start || i >= span.end ? 'hidden' : undefined}>
                <path d={`M${position} 34V${h - 6}`} className="rec-dots" />
                {item.mark && (
                  <rect
                    x={position - gap / 2 + 2}
                    y="5"
                    width={gap - 4}
                    height={h - 14}
                    rx="9"
                    fill="#ffb514"
                    opacity=".11"
                  />
                )}
                {i === at && (
                  <rect
                    x={x - gap / 2 + 1.25}
                    width={gap - 2.5}
                    y="5"
                    height={h - 13}
                    className="rec-window"
                    rx="8"
                  />
                )}
                <text
                  x={position}
                  y="25"
                  textAnchor="middle"
                  className="rec-idx"
                  style={{ fill: item.mark ? '#ffdc78' : undefined }}
                >
                  {i + 1}
                </text>
                <rect
                  x={position - Math.min(gap * 0.27, 18)}
                  width={Math.min(gap * 0.54, 36)}
                  y={Math.min(V(item.value), 78)}
                  height={Math.max(1, Math.abs(item.value) * 34)}
                  rx="3"
                  className={item.mark ? 'rec-mark' : 'rec-value'}
                  fill={item.value > 0 ? blue : item.value === 0 ? '#bbc9ea' : orange}
                />
                <text x={position} y="128" textAnchor="middle" className="rec-item">
                  {show(item.value).replace(/^0\./, '.').replace(/^−0\./, '−.')}
                </text>
                {visible.map((row, n) => {
                  const value = row.of(all[kind][i]!);
                  return (
                    <rect
                      key={row.name}
                      x={position - gap / 2 + 2}
                      width={gap - 4}
                      height="24"
                      y={258 + 29 * n}
                      rx={4}
                      fill={value < 0 ? orange : blue}
                      fillOpacity={(0.08 + 0.89 * Math.min(1, Math.abs(value))).toFixed(4)}
                      stroke={i === at ? '#fff' : '#839af068'}
                      strokeWidth={i === at ? 1.55 : 0.7}
                    >
                      <title>{row.name + ' = ' + showFine(value, 5)}</title>
                    </rect>
                  );
                })}
                <rect
                  x={position - Math.min(gap * 0.27, 18)}
                  width={Math.min(gap * 0.54, 36)}
                  y={(pullY - Math.max(0, pull[i]! / gain) * 26).toFixed(3)}
                  height={(Math.abs(pull[i]! / gain) * 26).toFixed(3)}
                  fill={pull[i]! < 0 ? orange : blue}
                  rx="2.4"
                />
              </g>
            );
          })}
          <path d={`M${left} 78H${view - 9}M${left} ${pullY}H${view - 9}`} className="rec-base" />
          <text x="7" y="24">
            {t('Step', '步数')}
          </text>
          <text x="7" y="65">
            {section}
          </text>
          <text x="7" y="87" className="rec-hint">
            {t('Drag ↕', '拖动 ↕')}
          </text>
          {ticks.map((y) => (
            <g key={y}>
              <path d={`M${left} ${Y(y)}H${view - 8}`} className="rec-base" />
              {y !== 0 && (
                <text className="rec-num" x={left - 4} y={Y(y) + 5} textAnchor="end">
                  {show(y)}
                </text>
              )}
            </g>
          ))}
          {[...kinds]
            .sort((a, b) => Number(a === kind) - Number(b === kind))
            .map((k) => {
              const v = all[k].map((p) => p.answer);
              return (
                <g key={k}>
                  <path
                    d={line(v)}
                    fill="none"
                    stroke={tones[k]}
                    strokeWidth={kind === k ? 3.6 : 2}
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    className={k === kind ? 'rec-selected' : undefined}
                  />
                  {v.slice(i0, span.end).map((a, j) => (
                    <circle
                      key={j}
                      cx={col(j + i0)}
                      cy={Y(a)}
                      r={at === j + i0 ? 6.25 : kind === k ? 3.5 : 2.85}
                      fill={tones[k]}
                      stroke={k === kind ? 'white' : '#0c2553'}
                      strokeWidth="1.2"
                    />
                  ))}
                </g>
              );
            })}
          <path
            d={line(target)}
            stroke="white"
            fill="none"
            strokeWidth="2"
            strokeDasharray="4 5"
            opacity=".94"
          />
          {kinds.map((k, j) => (
            <g key={k}>
              <path d={`M7 ${161 + 19 * j}h14`} stroke={tones[k]} strokeWidth="3" />
              <text x="26" y={165 + 19 * j} className="rec-model">
                {k.toUpperCase()}
              </text>
            </g>
          ))}
          <path d="M7 218h14" stroke="white" strokeWidth="2" strokeDasharray="3 3" />
          <text x="26" y="222" className="rec-model">
            {short}
          </text>
          {visible.map((row, j) => (
            <text key={row.name} x={7} y={275 + j * 29} className="rec-rowname">
              {row.name.replace('Memory ', '').replace(' gate', '')}
            </text>
          ))}
          <text x="7" y={pullY - 3}>
            {t('Final', '末步')}
          </text>
          <text x="7" y={pullY + 15}>
            {t('slope', '斜率')}
          </text>
          {items.map((_, i) => (
            <g key={i} visibility={i < span.start || i >= span.end ? 'hidden' : undefined}>
              <rect
                x={col(i) - gap / 2}
                y="32"
                width={gap}
                height="83"
                className="ex-drag"
                onPointerDown={(e) => {
                  if (!e.isPrimary) return;
                  e.currentTarget.setPointerCapture(e.pointerId);
                  drag.current = i;
                  play(false);
                }}
                onPointerMove={move}
                onPointerUp={() => {
                  if (drag.current !== undefined) choose(i);
                  drag.current = undefined;
                }}
                onLostPointerCapture={() => {
                  drag.current = undefined;
                }}
              />
              <rect
                x={col(i) - gap / 2}
                y="115"
                width={gap}
                height={h - 118}
                className="ex-column"
                onClick={() => choose(i)}
              />
              <rect
                x={col(i) - gap / 2}
                y="0"
                width={gap}
                height="32"
                fill="transparent"
                cursor="pointer"
                onClick={() => {
                  choose(i);
                  mark(i);
                }}
              />
            </g>
          ))}
        </svg>
      </div>
      <div className="rec-here" role="status">
        <b>
          {t('Step', '第')} {at + 1}
          {zh ? ' 步' : ''} · {t('Input', '输入')} {show(item.value)}
        </b>
        <button type="button" aria-pressed={item.mark} onClick={() => mark(at)}>
          {item.mark ? t('Remove mark', '去掉标记') : t('Mark this number', '记住此数')}
        </button>
        <span>
          {span.count < length
            ? t(`Showing ${i0 + 1}–${span.end}`, `显示第 ${i0 + 1} 至 ${span.end} 步`)
            : t('Tap a step number to mark it.', '点步数即可标记。')}
        </span>
      </div>
      <div className="rec-player">
        <button
          type="button"
          title={action}
          aria-label={action}
          onClick={() => {
            if (!playing && at === length - 1) go(0);
            play(!playing);
          }}
        >
          {playing ? <Pause /> : <Play fill="currentColor" />}
        </button>
        <button
          type="button"
          disabled={!at}
          aria-label={t('Previous step', '上一步')}
          onClick={() => choose(at - 1)}
        >
          <ChevronLeft />
        </button>
        <button
          type="button"
          disabled={at >= length - 1}
          aria-label={t('Next step', '下一步')}
          onClick={() => choose(at + 1)}
        >
          <ChevronRight />
        </button>
        <input
          type="range"
          min="1"
          max={length}
          step="1"
          value={at + 1}
          aria-label={t('Position in sequence', '序列中的位置')}
          onChange={(e) => choose(+e.target.value - 1)}
        />
        <strong>
          {at + 1} / {length}
        </strong>
        <button
          type="button"
          aria-label={t('Return to start', '回到开头')}
          onClick={() => choose(0)}
        >
          <RotateCcw />
        </button>
      </div>
    </div>
  );
}

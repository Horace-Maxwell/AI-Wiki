import { useEffect, useMemo, useRef, useState, type CSSProperties } from 'react';
import { ChevronLeft, ChevronRight, Pause, Play, RotateCcw } from 'lucide-react';
import type { Trace } from '../lib/mini-transformer';
import { activeShare, headArcs, headShares } from '../lib/head-analysis';

interface FlowProps {
  trace: Trace;
  at: number;
  layer: number;
  head: number;
  off: ReadonlySet<string>;
  mlp: boolean;
  zh: boolean;
  word: (id: number) => string;
  focus: (layer: number, mlp: boolean, position: number) => void;
  chooseHead: (head: number) => void;
}
const trim = (t: string) => t.replace(/^ /, '·');
const widthFor = (s: string) => Math.min(203, Math.max(91, Math.ceil([...s].length * 11.4) + 22));
const hues = ['#49e2ff', '#cd94ff', '#45f4cc'];
function Rail({
  zh,
  focus,
  head,
  layer,
  count,
  heads,
  off,
}: {
  zh: boolean;
  focus: (layer: number, head: number) => void;
  head: number;
  layer: number;
  count: number;
  heads: number;
  off: ReadonlySet<string>;
}) {
  return (
    <div className="flow-switch">
      {[count, heads].map((n, j) => {
        const label = j ? (zh ? '头' : 'Head') : zh ? '层' : 'Layer';
        return (
          <div key={j} role="group" aria-label={label}>
            <b>{label}</b>
            {Array.from({ length: n }, (_, i) => (
              <button
                key={i}
                type="button"
                aria-pressed={(j ? head : layer) === i}
                aria-label={label + ' ' + (i + 1)}
                data-off={j === 1 && off.has(`${layer}.${i}`)}
                onClick={() => focus(j ? layer : i, j ? i : head)}
              >
                {i + 1}
              </button>
            ))}
          </div>
        );
      })}
    </div>
  );
}

export default function TransformerFlow({
  trace,
  at,
  off,
  layer,
  head,
  zh,
  mlp,
  word,
  focus,
  chooseHead,
}: FlowProps) {
  const { ids, layers } = trace;
  const pieces = ids.map((id) => trim(word(id)));
  const number = layers.length;
  const allHeads = layers[0]!.heads.length;
  const current = layer * 2 + Number(mlp);
  const [running, start] = useState(false);
  const [matrix, allRows] = useState(false);
  const [room, size] = useState(740);
  const strip = useRef<HTMLDivElement>(null);
  const minWidth = Math.max(...pieces.map(widthFor));
  const visibleColumns = Math.min(pieces.length, Math.max(1, Math.floor(room / minWidth)));
  const col = Math.max(1, room / visibleColumns);
  const narrow = visibleColumns < pieces.length;
  const lineWidth = pieces.length * col;
  const palette = layers.map((l, i) => headShares(l, i, layer, head, at, off));
  const selected = palette[layer]!;
  const top = activeShare(selected.weights);
  const unitCount = 384;
  const steps = zh ? ['注意力', '前馈网络'] : ['Attention', 'MLP'];
  const name = (i: number) => (zh ? `第 ${i + 1} 层` : `Layer ${i + 1}`);
  const token = pieces[at]!;
  const mlpCount = layers[layer]!.active[at]!;
  const stepLabel = (n: number) => name(Math.floor(n / 2)) + ' · ' + steps[n % 2];
  const go = (i: number) => focus(Math.floor(i / 2), i % 2 === 1, at);
  const jump = (i: number) => {
    start(false);
    go(i);
  };
  const headPrompt = zh ? `第 ${head + 1} 个头` : `Head ${head + 1}`;
  const note = mlp
    ? zh
      ? `“${token}”在这一层激活了 ${mlpCount} / ${unitCount} 个隐藏单元。把这里的向量送去预测，首选是 “${trim(word(layers[layer]!.guess[at]!.id))}”。`
      : `“${token}” activates ${mlpCount} of ${unitCount} hidden units. Reading out at this layer gives “${trim(word(layers[layer]!.guess[at]!.id))}” as the first choice.`
    : selected.disabled
      ? zh
        ? `${headPrompt}已停用。虚线保留原本算出的权重，传给输出投影的是零。`
        : `${headPrompt} is off. Dashed paths show the computed weights. This head sends zeros to the output projection.`
      : zh
        ? `“${token}”在${headPrompt}分给第 ${top.index + 1} 个词元 “${pieces[top.index]}” 的权重最大，占 ${(top.weight * 100).toFixed(1)}%。`
        : `${headPrompt} at “${token}” gives its largest weight to token ${top.index + 1}, “${pieces[top.index]}” (${(top.weight * 100).toFixed(1)}%).`;
  const side = zh
    ? ['本头权重', '各头平均', '单元数', '首选', '已停用']
    : ['Head weight', 'Mean share', 'MLP active', 'Best guess', 'Muted'];
  useEffect(() => {
    const el = strip.current!;
    const observer = new ResizeObserver(() => size(el.clientWidth));
    size(el.clientWidth);
    observer.observe(el);
    return () => observer.disconnect();
  }, []);
  useEffect(() => {
    const el = strip.current;
    if (!el) return;
    const left = at * col;
    if (
      left < el.scrollLeft - 1 ||
      left + col > el.scrollLeft + el.clientWidth + 1 ||
      ids.length === 1
    ) {
      el.scrollLeft = Math.max(0, left - Math.floor(visibleColumns / 2) * col);
    } else el.scrollLeft = Math.round(el.scrollLeft / col) * col;
  }, [ids, at, col, visibleColumns]);
  useEffect(() => start(false), [ids, off, at, head]);
  const advance = useRef(go);
  useEffect(() => {
    advance.current = go;
  });
  useEffect(() => {
    if (!running) return;
    const pause = () => {
      if (document.hidden) start(false);
    };
    document.addEventListener('visibilitychange', pause);
    const timer = setTimeout(() => {
      if (document.hidden || current >= number * 2 - 1) {
        start(false);
        return;
      }
      advance.current(current + 1);
      if (current + 1 === number * 2 - 1) start(false);
    }, 4100);
    return () => {
      clearTimeout(timer);
      document.removeEventListener('visibilitychange', pause);
    };
  }, [running, current, number]);
  const overlay = useMemo(() => {
    if (!matrix || mlp) return [];
    return layers[layer]!.heads[head]!.weights.flatMap((scores, r) => {
      if (r === at) return [];
      return headArcs(scores, r, col).filter((a) => a.weight >= 0.04);
    });
  }, [col, head, layer, layers, at, matrix, mlp]);
  const last = current === number * 2 - 1;
  const next = last ? (zh ? '从头再看' : 'Start over') : zh ? '下一步' : 'Next step';
  const control = running
    ? zh
      ? '暂停讲解'
      : 'Pause walkthrough'
    : zh
      ? '逐层播放'
      : 'Play walkthrough';
  const mode = zh ? '叠加其他路径' : 'Overlay paths';
  return (
    <div className="flow" style={{ '--cell': col + 'px' } as CSSProperties}>
      <Rail
        {...{ zh, head, layer, count: number, heads: allHeads, off }}
        focus={(l, h) => {
          start(false);
          if (l !== layer || mlp) focus(l, false, at);
          if (h !== head) chooseHead(h);
        }}
      />
      <div className="flow-visual">
        <div className="flow-side">
          <div className="flow-axis">
            {narrow ? (
              <div className="flow-scroll">
                <span>
                  {zh ? '词元' : 'Token'} {at + 1}/{pieces.length}
                </span>
                {[-1, 1].map((diff) => (
                  <button
                    type="button"
                    key={diff}
                    disabled={at + diff < 0 || at + diff >= pieces.length}
                    aria-label={
                      diff < 0
                        ? zh
                          ? '上一个词元'
                          : 'Previous token'
                        : zh
                          ? '下一个词元'
                          : 'Next token position'
                    }
                    onClick={() => {
                      start(false);
                      focus(layer, mlp, at + diff);
                    }}
                  >
                    {diff < 0 ? <ChevronLeft /> : <ChevronRight />}
                  </button>
                ))}
              </div>
            ) : zh ? (
              '词元与位置'
            ) : (
              'Token + position'
            )}
          </div>
          {layers.map((_, i) => {
            const shares = palette[i]!;
            return (
              <div
                className="flow-left"
                key={i}
                data-chosen={i === layer}
                style={{ '--flow': hues[i] } as CSSProperties}
              >
                <button
                  type="button"
                  onClick={() => jump(i * 2)}
                  aria-pressed={i === layer && !mlp}
                >
                  {name(i)}
                </button>
                <span>{shares.disabled ? side[4] : shares.selected ? side[0] : side[1]}</span>
                <span>{side[2]}</span>
                <span>{side[3]}</span>
              </div>
            );
          })}
        </div>
        <div
          className="flow-strip"
          ref={strip}
          role="region"
          aria-label={
            zh ? '词元与注意力，左右键移动' : 'Tokens and attention, use left or right to move'
          }
          onKeyDown={(e) => {
            if (!['ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(e.key)) return;
            e.preventDefault();
            start(false);
            const pos =
              e.key === 'Home'
                ? 0
                : e.key === 'End'
                  ? ids.length - 1
                  : Math.max(0, Math.min(ids.length - 1, at + (e.key === 'ArrowLeft' ? -1 : 1)));
            focus(layer, mlp, pos);
            if (e.target !== strip.current)
              strip.current
                ?.querySelectorAll<HTMLButtonElement>('.tx-token')
                [pos]?.focus({ preventScroll: true });
          }}
        >
          <div className="flow-layout" style={{ width: lineWidth }}>
            <div className="flow-tokens">
              {pieces.map((piece, i) => (
                <button
                  type="button"
                  key={i}
                  className="tx-token"
                  tabIndex={i === at ? 0 : -1}
                  aria-keyshortcuts="ArrowLeft ArrowRight Home End"
                  data-id={ids[i]}
                  aria-label={`${i + 1}. ${piece} · ID ${ids[i]}`}
                  title={piece + ' · ID ' + ids[i]}
                  aria-pressed={i === at}
                  onClick={() => {
                    start(false);
                    focus(layer, mlp, i);
                  }}
                >
                  <span>{i + 1}</span>
                  <b>{piece}</b>
                </button>
              ))}
            </div>
            {layers.map((l, i) => {
              const shares = palette[i]!;
              const active = i === layer;
              const arrows = headArcs(shares.weights, at, col);
              return (
                <div
                  className="flow-layer"
                  data-muted={shares.disabled}
                  data-chosen={active}
                  data-mlp={active && mlp}
                  key={i}
                  style={{ '--flow': hues[i] } as CSSProperties}
                >
                  <svg viewBox={`0 0 ${lineWidth} 58`} width={lineWidth} height="58" aria-hidden>
                    {active &&
                      overlay.map((p, j) => (
                        <path
                          className="flow-bgpath"
                          key={j}
                          d={p.path}
                          fill="none"
                          stroke="currentColor"
                          strokeWidth={0.6 + 4 * p.weight}
                          opacity=".15"
                        />
                      ))}
                    {arrows.map((a) => (
                      <path
                        className="flow-link"
                        key={a.i}
                        stroke="currentColor"
                        opacity={active ? 0.95 : 0.72}
                        strokeDasharray={shares.disabled ? '4 6' : undefined}
                        strokeWidth={0.7 + 7.4 * a.weight}
                        d={a.path}
                        fill="none"
                        strokeLinecap="round"
                      />
                    ))}
                    {active && !mlp && !shares.disabled && (
                      <g key={`${at}.${head}.${top.index}.${token}`}>
                        {arrows
                          .filter((a) => a.weight >= 0.06)
                          .map((a) => (
                            <path
                              key={a.i}
                              className="flow-pulse"
                              pathLength="100"
                              d={a.path}
                              strokeDasharray="8 110"
                              stroke="white"
                              fill="none"
                              strokeLinecap="round"
                              strokeWidth={1.3 + 4 * a.weight}
                            />
                          ))}
                      </g>
                    )}
                  </svg>
                  {pieces.map((piece, j) => {
                    const w = shares.weights[j]!,
                      strength = (w * 100).toFixed(1);
                    const guess = l.guess[j]!;
                    const title = `${name(i)} · ${piece} · ${j > at ? (zh ? '未来位置已屏蔽' : 'Future position masked') : strength + '%'} · MLP ${l.active[j]}/${unitCount} · ${trim(word(guess.id))}`;
                    return (
                      <button
                        key={j}
                        type="button"
                        className="flow-path"
                        tabIndex={j === at && active ? 0 : -1}
                        aria-label={title}
                        title={title}
                        aria-pressed={active && j === at}
                        data-reader={j === at}
                        data-mask={j > at}
                        onClick={() => {
                          start(false);
                          focus(i, false, j);
                        }}
                      >
                        <span className="flow-joint" />
                        <span className="flow-weight" title={strength + '%'}>
                          <i>
                            <u style={{ width: strength + '%' }} />
                          </i>
                          {j > at ? '—' : w.toFixed(2)}
                        </span>
                        <span className="flow-active" title={l.active[j] + ' / ' + unitCount}>
                          <i>
                            <u
                              style={{ width: ((l.active[j]! / unitCount) * 100).toFixed(2) + '%' }}
                            />
                          </i>
                          {l.active[j]}
                        </span>
                        <span
                          className="flow-guess"
                          title={trim(word(guess.id)) + ' · ' + (guess.p * 100).toFixed(2) + '%'}
                        >
                          {trim(word(guess.id))}
                        </span>
                      </button>
                    );
                  })}
                </div>
              );
            })}
          </div>
        </div>
      </div>
      <div className="flow-caption" role="status">
        <strong>{stepLabel(current)}</strong> {note}
        {narrow && (
          <span>
            {zh
              ? '左右滑动或按方向键切换词元。'
              : 'Swipe or use the arrow keys to explore the tokens.'}
          </span>
        )}
      </div>
      <div className="flow-steps">
        <button
          type="button"
          className="flow-play"
          aria-label={control}
          title={control}
          onClick={() => {
            if (!running && last) go(0);
            start(!running);
          }}
        >
          {running ? <Pause fill="currentColor" /> : <Play fill="currentColor" />}
        </button>
        <button
          type="button"
          disabled={!current}
          aria-label={zh ? '上一步' : 'Previous step'}
          onClick={() => jump(current - 1)}
        >
          <ChevronLeft />
        </button>
        <button
          type="button"
          aria-label={next}
          title={next}
          onClick={() => jump(last ? 0 : current + 1)}
        >
          {last ? <RotateCcw /> : <ChevronRight />}
        </button>
        <div className="flow-seek" role="group" aria-label={zh ? '逐步检查' : 'Walkthrough steps'}>
          {Array.from({ length: number * 2 }, (_, i) => (
            <button
              type="button"
              key={i}
              aria-label={stepLabel(i)}
              title={stepLabel(i)}
              data-seen={current >= i}
              aria-pressed={current === i}
              onClick={() => jump(i)}
            >
              <span />
            </button>
          ))}
        </div>
        <div className="flow-total">
          {current + 1} / {number * 2}
        </div>
        <button
          type="button"
          className="flow-extra"
          title={mode}
          aria-pressed={matrix && !mlp}
          onClick={() => {
            start(false);
            allRows(mlp ? true : !matrix);
            if (mlp) focus(layer, false, at);
          }}
        >
          {mode}
        </button>
      </div>
    </div>
  );
}

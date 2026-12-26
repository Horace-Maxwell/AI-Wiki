import Formula from '../lesson/Formula';
import { weightExpression } from '../../lib/gallery-math';
import type { CSSProperties, ReactNode } from 'react';
import { ArrowRight, Check, ChevronRight, MailCheck, TriangleAlert } from 'lucide-react';
import {
  catPrompt,
  type CatTrace,
  filterMail,
  filterTrial,
  gameTrial,
  noteTrial,
  noteOrder,
  queryTrial,
  rateTrial,
  recallTrial,
  returnTrial,
  sharedHeads,
  voteTrial,
  weightTrial,
  dotTrial,
  pixelRows,
  ringTrial,
  stencil,
} from '../../lib/demo-calculations';
import { digits as d, percent } from '../../lib/demo-notes';
import { formatBytes } from '../../lib/kv-lab';
import { useMotionValue } from '../lesson/useMotionValue';

const colors = [
  '#36efff',
  '#cc96ff',
  '#ffbd53',
  '#83afff',
  '#84f4c1',
  '#f48dd4',
  '#d5eb6e',
  '#ff978b',
];
const color = (i: number) => colors[i % colors.length]!;
function Duo({ children }: { children: ReactNode }) {
  return <div className="demo-duo">{children}</div>;
}
function Bars({ rows }: { rows: [string, number, string, number?][] }) {
  return (
    <div className="demo-bars">
      {rows.map(([name, value, shown, tint], i) => (
        <div key={i} style={{ '--accent': color(tint ?? i) } as CSSProperties}>
          <b>{name}</b>
          <div>
            <i
              style={{ width: Number(Math.max(0, Math.min(100, value * 100)).toFixed(3)) + '%' }}
            />
          </div>
          <strong>{shown}</strong>
        </div>
      ))}
    </div>
  );
}

function Curve({
  label,
  at,
  limit,
  lines,
  zh,
}: {
  label: string;
  at: number;
  limit: number;
  lines: { name: string; data: number[]; tint: number }[];
  zh: boolean;
}) {
  const end = lines[0]!.data.length - 1;
  const progress = useMotionValue(at, 265);
  const fraction = Math.max(0, Math.min(end, progress)),
    whole = Math.floor(fraction);
  const X = (i: number) => 45 + (367 * i) / end;
  const Y = (n: number) => 185 - (161 * n) / limit;
  const now = (data: number[]) =>
    data[whole]! + (fraction - whole) * ((data[whole + 1] ?? data[whole]!) - data[whole]!);
  const show = (v: number) => d(v, v > 0 && v < 0.01 ? 5 : 3);
  const detail = lines.map((row) => row.name + ' ' + show(row.data[at]!)).join(', ');
  const ticks = limit === 2.5 ? 5 : 4;
  return (
    <div className="demo-plot">
      <div className="demo-legend">
        <strong>{label}</strong>
        {lines.map(({ name, data, tint }, i) => (
          <span key={i} style={{ color: color(tint) }}>
            {name} {show(data[at]!)}
          </span>
        ))}
      </div>
      <svg viewBox="0 0 432 232" role="img" aria-label={label + ' · ' + at + ' · ' + detail}>
        {Array.from({ length: ticks + 1 }, (_, i) => (limit * i) / ticks).map((v) => (
          <g key={v}>
            <path d={`M45 ${Y(v)}H412`} className="demo-gridline" />
            <text x={36} y={Y(v) + 6} textAnchor="end">
              {d(v, 2)}
            </text>
          </g>
        ))}
        {Array.from(
          { length: end % 6 === 0 ? 7 : 6 },
          (_, i) => i * (end % 6 === 0 ? end / 6 : end / 5),
        ).map((i) => (
          <g key={i}>
            <path d={`M${X(i)} 24V185`} className="demo-gridline" />
            <text x={X(i)} y={209} textAnchor="middle">
              {i}
            </text>
          </g>
        ))}
        <path d="M45 15V185H419" stroke="#dae5ff" fill="none" strokeWidth="1.9" />
        <text textAnchor="middle" x="225" y="230">
          {zh ? '步数' : 'Steps'}
        </text>
        {lines.map(({ data, tint }, i) => {
          const tail = now(data);
          const pts =
            data
              .slice(0, whole + 1)
              .map((v, k) => X(k) + ',' + Y(v))
              .join(' ') + ` ${X(fraction)},${Y(tail)}`;
          return (
            <g key={i} style={{ color: color(tint) }}>
              <path
                d={`M45 ${Y(tail)} H${X(fraction)} V185`}
                stroke="currentColor"
                strokeOpacity=".65"
                strokeDasharray="5 6"
                fill="none"
              />
              <polyline
                points={pts}
                stroke="currentColor"
                strokeWidth="3.5"
                strokeLinecap="round"
                strokeLinejoin="round"
                fill="none"
                className="demo-stroke"
              />
              {data.slice(0, whole).map((v, k) => (
                <circle
                  key={k}
                  cx={X(k)}
                  cy={Y(v)}
                  r={end > 12 ? 3.7 : 5}
                  stroke="currentColor"
                  strokeWidth="1.2"
                  fill="currentColor"
                />
              ))}
              <g transform={`translate(${X(fraction)},${Y(tail)})`}>
                <circle fill="currentColor" r="11" opacity=".28" className="demo-light" />
                <circle fill="white" r="6.3" stroke="currentColor" strokeWidth="3.3" />
              </g>
            </g>
          );
        })}
      </svg>
    </div>
  );
}
function Pair({ main, sub, children }: { main: ReactNode; sub: ReactNode; children: ReactNode }) {
  return (
    <>
      <div className="demo-top">
        <div>{main}</div>
        <div>{sub}</div>
      </div>
      <Duo>{children}</Duo>
    </>
  );
}
function Matrix({
  data,
  active,
  source,
  zh,
}: {
  data: readonly (readonly number[])[];
  active: number;
  source?: boolean;
  zh: boolean;
}) {
  const n = data.length,
    r = Math.floor(active / 3),
    c = active % 3;
  return (
    <div
      className="demo-matrix"
      aria-label={source ? (zh ? '原图' : 'Input') : zh ? '输出' : 'Output'}
      style={{ gridTemplateColumns: `repeat(${n},1fr)` }}
    >
      {data.flat().map((v, k) => {
        const x = k % n,
          y = Math.floor(k / n);
        const selected = source ? x >= c && x < c + 3 && y >= r && y < r + 3 : k === active;
        return (
          <i key={k} data-selected={selected} data-value={v}>
            {v}
          </i>
        );
      })}
      {source && <span style={{ left: c * 20 + '%', top: r * 20 + '%' }} />}
    </div>
  );
}
function Scatter({ at, ring, zh }: { at: number; ring: boolean; zh: boolean }) {
  const frame = useMotionValue(at, 445);
  const points = ring ? ringTrial(frame).points : null;
  const { neighbors, count, radius } = ring
    ? { neighbors: [], count: 0, radius: 0 }
    : voteTrial(at);
  const X = (v: number) => 172 + (ring ? 42 : 20) * v;
  const Y = (v: number) => 163 - (ring ? 42 : 20) * v;
  return (
    <svg
      className="demo-scatter"
      viewBox="0 0 344 326"
      role="img"
      aria-label={
        ring
          ? zh
            ? '96 个点，逐渐加上高斯噪声'
            : '96 points with increasing amounts of Gaussian noise'
          : zh
            ? `坐标原点周围的 ${count} 个近邻`
            : `${count} nearest neighbors of the origin`
      }
    >
      {Array.from({ length: 15 }, (_, k) => (
        <path
          d={`M${32 + k * 20} 17V309 M26 ${23 + k * 20}H318`}
          key={k}
          className="demo-gridline"
        />
      ))}
      <path d="M172 11V315 M18 163H326" stroke="#98acd6" strokeWidth="1.35" />
      {points ? (
        <>
          {points.map(({ x, y }, i) => (
            <circle
              key={i}
              r={i === 0 ? 6 : 3.8}
              fill={i === 0 ? color(2) : i % 2 ? color(0) : color(1)}
              cx={X(x)}
              cy={Y(y)}
              stroke={i === 0 ? 'white' : 'none'}
              strokeWidth={2}
            />
          ))}
        </>
      ) : (
        <>
          <circle
            cx={172}
            cy={163}
            r={radius * 20}
            fill="#76cbff16"
            stroke="#e8f6ff"
            strokeDasharray="6 4"
            strokeWidth={1.6}
            className="demo-radius"
          />
          {neighbors.map(({ x, y, c }, i) => (
            <g key={i}>
              {i < count && (
                <path
                  d={`M172 163L${X(x)} ${Y(y)}`}
                  stroke={color(c ? 0 : 2)}
                  strokeWidth="2"
                  opacity=".68"
                />
              )}
              <circle
                r="13"
                cx={X(x)}
                cy={Y(y)}
                fill={i < count ? color(c ? 0 : 2) : '#152547'}
                stroke={color(c ? 0 : 2)}
                strokeWidth="2"
              />
              <text
                x={X(x)}
                y={Y(y) + 5.8}
                textAnchor="middle"
                style={{ fill: i < count ? '#07143a' : '#e6f4ff' }}
              >
                {i + 1}
              </text>
            </g>
          ))}
          <path
            d="M172 153L182 163L172 173L162 163Z"
            fill="white"
            stroke="#99ccff"
            strokeWidth="1.5"
          />
        </>
      )}
    </svg>
  );
}
export default function DemoCharts({
  id,
  at,
  zh,
  cats,
}: {
  id: string;
  at: number;
  zh: boolean;
  cats: CatTrace;
}) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  switch (id) {
    case 'train-gpt': {
      const { sleeps, runs, rest } = cats.epochs[at]!;
      return (
        <Pair
          main={
            <>
              {catPrompt.split(' ').map((w) => (
                <b key={w}>{w}</b>
              ))}
              <b className="ask">?</b>
            </>
          }
          sub={
            <>
              {t('Target', '目标')} <strong>sleeps</strong>
            </>
          }
        >
          <Bars
            rows={[
              ['sleeps', sleeps, percent(sleeps)],
              ['runs', runs, percent(runs)],
              [t('Other', '其余'), rest, percent(rest)],
            ]}
          />
          <Curve
            label={t('Mean loss', '平均损失')}
            at={at}
            limit={2.5}
            lines={[{ data: cats.epochs.map((e) => e.train), name: '', tint: 2 }]}
            zh={zh}
          />
        </Pair>
      );
    }
    case 'kv-cache': {
      const { map, bytes, heads } = sharedHeads(at);
      return (
        <>
          <div className="demo-top">
            <div>
              8 Q <ArrowRight /> {heads} KV
            </div>
            <div>
              {t('KV memory', '键值容量')} <strong>{formatBytes(bytes)}</strong>
            </div>
          </div>
          <div
            className="demo-heads"
            role="img"
            aria-label={
              t('KV groups for Q1 to Q8', 'Q1 到 Q8 的键值分组') +
              ' · ' +
              map.map((g) => g + 1).join(', ')
            }
          >
            <div>
              {map.map((g, i) => (
                <b key={i} style={{ '--accent': color(g) } as CSSProperties}>
                  Q{i + 1}
                </b>
              ))}
            </div>
            <svg viewBox="0 0 800 80" key={heads} preserveAspectRatio="none" aria-hidden>
              {map.map((g, i) => {
                const x = i * 100 + 50,
                  y = ((g + 0.5) * 800) / heads;
                return (
                  <path
                    key={i}
                    d={`M${x} 0 C${x} 40 ${y} 40 ${y} 80`}
                    stroke={color(g)}
                    strokeWidth="3"
                    pathLength="100"
                    fill="none"
                  />
                );
              })}
            </svg>
            <div>
              {Array.from({ length: heads }, (_, i) => (
                <div key={i} style={{ '--accent': color(i) } as CSSProperties}>
                  <b>K{i + 1}</b>
                  <b>V{i + 1}</b>
                </div>
              ))}
            </div>
          </div>
          <div className="demo-formula">
            <Formula tex={String.raw`2\cdot 2048\cdot ${heads}\cdot8\cdot64\cdot2`} />
            <wbr />{' '}
            <span>
              = {bytes.toLocaleString('en-US')} {t('bytes', '字节')}
            </span>
          </div>
        </>
      );
    }
    case 'code-review': {
      const { a, b, terms, width, dot, valid } = dotTrial(at);
      return (
        <Pair
          main={<span>zip(a, b)</span>}
          sub={
            <>
              len(a) = {a.length} · len(b) = {b.length}
            </>
          }
        >
          <div className="demo-pairs">
            {([a, b, terms] as const).map((row, i) => (
              <div key={i}>
                <strong>{['a', 'b', '×'][i]}</strong>
                {row.map((v, j) => (
                  <b data-lost={j >= width} key={j}>
                    {v}
                  </b>
                ))}
                {row.length === 0 && <span>[ ]</span>}
              </div>
            ))}
          </div>
          <div className="demo-read">
            <span>{t('Unchecked sum', '直接相加')}</span>
            <b>
              <Formula tex={`${terms.length ? terms.join('+') : '0'}=${dot}`} />
            </b>
            <span>{t('With length check', '检查长度后')}</span>
            <strong data-bad={!valid}>
              {valid ? <Check /> : <TriangleAlert />}
              {valid ? dot : 'ValueError'}
            </strong>
          </div>
        </Pair>
      );
    }
    case 'transformer': {
      const { q, scores, weights, out } = queryTrial(at);
      return (
        <Pair main={<span>Q = [{q.join(', ')}]</span>} sub={<>K₁ = [1, 1] · K₂ = [1, 2]</>}>
          <div className="demo-read">
            <strong>
              {t('Dot products', '点积')} [ {scores.join(', ')} ]
            </strong>
            <Bars rows={weights.map((p, i) => ['K' + (i + 1), p, percent(p)])} />
          </div>
          <div className="demo-read">
            <span>{t('Values', '值向量')}</span>
            <b>
              <Formula tex="v_1=(2,0)" />
            </b>
            <b>
              <Formula tex="v_2=(1,3)" />
            </b>
            <span>{t('Weighted sum', '加权结果')}</span>
            <strong>[{out.map((v) => d(v)).join(', ')}]</strong>
          </div>
        </Pair>
      );
    }
    case 'backpropagation': {
      const { old, shown, w, next } = weightTrial(at);
      const labels = zh
        ? ['隐藏值', '预测', '损失', '预测处斜率', '权重处斜率', '更新后损失']
        : [
            'Hidden value',
            'Prediction',
            'Loss',
            'Slope at prediction',
            'Slope at w',
            'Updated loss',
          ];
      const expr = weightExpression(at);
      return (
        <>
          <div className="demo-top">
            <div>
              {t('First weight', '第一个权重')} <strong>{at < 5 ? w : next}</strong>
            </div>
            <div>
              {t('Target', '目标')} <strong>2</strong>
            </div>
          </div>
          <div className="demo-chain" data-reverse={at === 3 || at === 4}>
            {[
              at === 3 || at === 4 ? ['w', w] : ['x', 2],
              ['h', shown.h],
              ['ŷ', shown.out],
              ['L', shown.loss],
            ].map(([name, v], i) => (
              <div key={i}>
                <b data-active={[1, 2, 3, 2, 0, 3][at] === i}>
                  {name}
                  <span>{d(Number(v), 4)}</span>
                </b>
                {i < 3 && (
                  <div>
                    <span>
                      {at === 3 || at === 4
                        ? ['× 2', '× 1.5', d(old.dOut)][i]
                        : [`× ${at < 5 ? w : next}`, '× 1.5', '(ŷ−2)²'][i]}
                    </span>
                    <ArrowRight />
                  </div>
                )}
              </div>
            ))}
          </div>
          <div className="demo-formula">
            <span>{labels[at]}</span> · <Formula tex={expr.value} />
          </div>
        </>
      );
    }
    case 'convolution': {
      const { out, values, plus, minus } = filterTrial(at);
      return (
        <>
          <div className="demo-top">
            <div>
              5 × 5 <ChevronRight /> 3 × 3
            </div>
            <div>
              <Formula tex={`${plus}-${minus}=${out}`} />
            </div>
          </div>
          <div className="demo-windows">
            <Matrix data={pixelRows} active={at} source zh={zh} />
            <div className="demo-filter">
              {stencil.map((row, i) => (
                <span key={i}>{row.map((v) => (v === 1 ? '+1' : d(v))).join(' ')}</span>
              ))}
            </div>
            <Matrix data={values} active={at} zh={zh} />
          </div>
        </>
      );
    }
    case 'memory': {
      const { short, long, a, b } = recallTrial(at);
      return (
        <Pair main={<span>h₀ = 1</span>} sub={<>hₜ = k × hₜ₋₁</>}>
          <Bars
            rows={[
              ['k = 0.5', a, percent(a)],
              ['k = 0.9', b, percent(b), 2],
            ]}
          />
          <Curve
            label={t('Memory', '记忆')}
            at={at}
            limit={1}
            lines={[
              { name: '', data: short, tint: 0 },
              { name: '', data: long, tint: 2 },
            ]}
            zh={zh}
          />
        </Pair>
      );
    }
    case 'classic': {
      const { count, blue, gold, radius } = voteTrial(at);
      return (
        <Pair
          main={<span>k = {count}</span>}
          sub={
            <>
              {t('Radius', '半径')} {d(radius)}
            </>
          }
        >
          <Scatter at={at} ring={false} zh={zh} />
          <div className="demo-read">
            <span>{t('Ranked by distance from ◇', '按到 ◇ 的距离排序')}</span>
            <Bars
              rows={[
                [t('Blue', '蓝色'), blue / count, blue + ' / ' + count],
                [t('Gold', '金色'), gold / count, gold + ' / ' + count, 2],
              ]}
            />
          </div>
        </Pair>
      );
    }
    case 'search': {
      const { board, value, index, line } = gameTrial(at);
      return (
        <Pair
          main={
            <>
              {t('Move for X', 'X 的走法')} <strong>{index + 1}</strong>
            </>
          }
          sub={<>minimax = {value}</>}
        >
          {[board, line.at(-1)!].map((s, i) => (
            <div className="demo-game" key={i}>
              <span>{i === 0 ? t('Your move', '你的走法') : t('Best play', '最优终局')}</span>
              <div>
                {[...s].map((cell, j) => (
                  <i key={j} data-mark={cell} data-focus={j === index}>
                    {cell === '.' ? j + 1 : cell}
                  </i>
                ))}
              </div>
            </div>
          ))}
        </Pair>
      );
    }
    case 'rewards': {
      const { now, later, discount } = returnTrial(at);
      return (
        <Pair
          main={
            <span>
              <Formula tex={String.raw`\gamma=${discount}`} />
            </span>
          }
          sub={
            <span>
              <Formula tex="t=0,1,2" />
            </span>
          }
        >
          <div className="demo-read">
            <span>{t('One reward per step', '各步奖励')}</span>
            <div className="demo-rewards">
              {[
                [4, 0, 0],
                [0, 0, 10],
              ].map((rs, i) => (
                <div key={i}>
                  {rs.map((r, k) => (
                    <b key={k} data-active={r !== 0}>
                      {r}
                    </b>
                  ))}
                </div>
              ))}
            </div>
          </div>
          <div className="demo-read">
            <strong>
              <Formula tex={String.raw`10\cdot ${discount}^2=${Number(later.toFixed(3))}`} />
            </strong>
            <Bars
              rows={[
                [t('Now', '现在'), now / 10, '4'],
                [t('Later', '延迟'), later / 10, d(later), 2],
              ]}
            />
          </div>
        </Pair>
      );
    }
    case 'generate': {
      const { points, noise, strength } = ringTrial(at);
      return (
        <Pair
          main={<span>{t('Signal + noise', '信号与噪声')}</span>}
          sub={<>96 {t('dots', '个点')}</>}
        >
          <Scatter at={at} ring zh={zh} />
          <div className="demo-read">
            <span>{t('Mixing coefficients', '混合系数')}</span>
            <Bars
              rows={[
                [t('Signal', '信号'), strength, d(strength)],
                [t('Noise', '噪声'), noise, d(noise)],
              ]}
            />
            <span>
              {t('Gold dot', '金色点')} · ({d(points[0]!.x)}, {d(points[0]!.y)})
            </span>
          </div>
        </Pair>
      );
    }
    case 'retrieval': {
      const { q, rows, best } = noteTrial(at);
      const questions = zh
        ? ['茶多少钱？', '周六几点关门？', '茶里有糖吗？', '茶的外送费是多少？']
        : [
            'How much is tea?',
            'When do you close on Saturday?',
            'Is there sugar in the tea?',
            'How much is tea delivery?',
          ];
      const snippets = zh
        ? ['周末到 22:00。', '柠檬水 6 元，可乐 5 元，茶 4 元。', '茶里没有糖。']
        : ['Weekends until 22:00.', 'Lemonade $6, cola $5, tea $4.', 'No sugar in the tea.'];
      const i = best!.i;
      return (
        <Pair main={<span>{questions[at]}</span>} sub={<span>q = [{q.join(', ')}]</span>}>
          <Bars
            rows={rows.map(({ i, score }) => [
              (zh ? ['时间', '价格', '配料'] : ['Hours', 'Prices', 'Recipe'])[i]!,
              score / 20,
              score.toString(),
            ])}
          />
          <div className="demo-read">
            <img
              src={`/illustrations/${['hours', 'price-tag', 'tea'][i]}.webp`}
              alt=""
              width="128"
              height="128"
            />
            <b>{snippets[i]}</b>
            <strong>
              {i === noteOrder[at]
                ? t('Evidence found', '找到了证据')
                : t('Evidence missing', '缺少证据')}
            </strong>
          </div>
        </Pair>
      );
    }
    case 'chance': {
      const { spam, after, flaggedSpam, falseAlarms } = filterMail(at);
      return (
        <Pair
          main={
            <>
              <MailCheck />
              {spam} / 1,000 {t('spam', '封垃圾邮件')}
            </>
          }
          sub={
            <>
              {t('Flagged', '已标记')} <strong>{flaggedSpam + falseAlarms}</strong>
            </>
          }
        >
          <div className="demo-read">
            <span>{t('Among flagged emails', '在已标记的邮件中')}</span>
            <Bars
              rows={[
                [t('Spam', '垃圾邮件'), after, '' + flaggedSpam],
                [t('Normal', '正常邮件'), 1 - after, '' + falseAlarms, 2],
              ]}
            />
          </div>
          <div className="demo-read">
            <b>
              <Formula tex={String.raw`0.9\cdot ${spam}=${flaggedSpam}`} />
            </b>
            <b>
              <Formula tex={String.raw`0.05\cdot ${1000 - spam}=${falseAlarms}`} />
            </b>
            <strong>
              <Formula
                tex={String.raw`\frac{${flaggedSpam}}{${flaggedSpam + falseAlarms}}\approx ${Number((100 * after).toFixed(2))}\%`}
              />
            </strong>
          </div>
        </Pair>
      );
    }
    case 'optimizers': {
      const { a, b, stable, large } = rateTrial(at);
      return (
        <Pair
          main={
            <b>
              <Formula tex="L(x)=x^2" />
            </b>
          }
          sub={
            <span>
              <Formula tex={String.raw`x\leftarrow x-\eta\cdot 2x`} />
            </span>
          }
        >
          <div className="demo-read">
            <span>{t('Loss by learning rate', '各学习率对应的损失')}</span>
            <Bars
              rows={[
                ['η = 0.12', a.loss / 12, d(a.loss)],
                ['η = 1.02', b.loss / 12, d(b.loss), 2],
              ]}
            />
          </div>
          <Curve
            label={t('Loss', '损失')}
            zh={zh}
            at={at}
            limit={12}
            lines={[
              { name: '', data: stable.map((o) => o.loss), tint: 0 },
              { name: '', data: large.map((o) => o.loss), tint: 2 },
            ]}
          />
        </Pair>
      );
    }
    default:
      throw new Error('Unknown explainer');
  }
}

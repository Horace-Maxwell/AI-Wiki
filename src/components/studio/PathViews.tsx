import { memo } from 'react';
import { WIDE, MUD, type Ground, type Plan, type FrontierEntry } from '../../lib/search-lab';
import { coordinate, priorities, rankQuiz } from '../../lib/path-study';
import { ListOrdered } from 'lucide-react';

export const xCell = (i: number) => (i % WIDE) * 40 + 20;
export const yCell = (i: number) => Math.floor(i / WIDE) * 40 + 20;
const pos = (i: number) => xCell(i) + ' ' + yCell(i);
export const Terrain = memo(function Terrain({ ground }: { ground: Ground[] }) {
  return (
    <g>
      <defs>
        <linearGradient id="pf-stone" x2="0" y2="1">
          <stop stopColor="#7b91bc" />
          <stop stopColor="#384d71" offset=".62" />
          <stop stopColor="#2b4064" offset="1" />
        </linearGradient>
        <linearGradient id="pf-mud" x2="0" y2="1">
          <stop stopColor="#a75f2a" />
          <stop stopColor="#623217" offset="1" />
        </linearGradient>
        <linearGradient id="pf-shell" x2=".2" y2="1">
          <stop stopColor="#fff" />
          <stop stopColor="#d8ebff" offset=".55" />
          <stop stopColor="#529cff" offset="1" />
        </linearGradient>
        <linearGradient id="pf-flag" x2=".15" y2="1">
          <stop stopColor="#fff398" />
          <stop stopColor="#ff9800" offset="1" />
        </linearGradient>
        <radialGradient id="pf-bloom">
          <stop stopColor="#48defe" stopOpacity=".28" />
          <stop stopColor="#16beff" stopOpacity="0" offset="1" />
        </radialGradient>
        <pattern id="pf-tiles" width="40" height="40" patternUnits="userSpaceOnUse">
          <path d="M0 40V0H40" stroke="#345387" strokeWidth="1.7" fill="none" />
          <path d="M2 39H39V1" stroke="#010d28" strokeWidth="2" fill="none" />
        </pattern>
        <g id="pf-brick">
          <rect x="1" y="3" width="38" height="37" rx="5" fill="#050b21" />
          <rect
            x="1.5"
            y="1.5"
            width="37"
            height="34"
            rx="5"
            stroke="#192746"
            strokeWidth=".8"
            fill="url(#pf-stone)"
          />
          <path
            d="M3.5 26V7Q3.5 3 8 3H32 Q36 3 36 7"
            stroke="#c8dfff"
            opacity=".52"
            fill="none"
            strokeWidth="1.6"
          />
          <path d="M6 31H33" stroke="#98bbe2" opacity=".23" />
        </g>
        <g id="pf-earth">
          <rect
            x="1.5"
            y="1.5"
            width="37"
            height="37"
            rx="5"
            fill="url(#pf-mud)"
            stroke="#d18241"
          />
          <path
            d="M5 12L11 7 17 11 13 16H7ZM23 30L29 24 34 30 32 33H25Z"
            fill="#c17c3b"
            stroke="#ffba72"
            strokeWidth="1.3"
          />
          <path d="M24 7h7l-4 5M7 26h7l-3 5" fill="#633013" />
        </g>
      </defs>
      <rect width="100%" height="100%" fill="url(#pf-tiles)" />
      {ground.map((v, i) =>
        v === 0 ? null : (
          <use
            key={i}
            href={v === 1 ? '#pf-brick' : '#pf-earth'}
            x={xCell(i) - 20}
            y={yCell(i) - 20}
          />
        ),
      )}
    </g>
  );
});
export function Scout({ cell }: { cell: number }) {
  return (
    <g transform={`translate(${pos(cell)})`} className="pf-avatar">
      <ellipse rx="16" ry="4" cy="15" fill="#001541" />
      <path d="M0 -10V-16" stroke="#fff" strokeWidth="2" />
      <circle cy="-16" r="2.7" fill="#23e6ff" />
      <rect x="-11" y="2" width="22" height="15" rx="7" fill="url(#pf-shell)" stroke="#aaddff" />
      <ellipse cx="-12" cy="9" rx="3" ry="5" fill="#75b5ff" />
      <ellipse cx="12" cy="9" rx="3" ry="5" fill="#75b5ff" />
      <rect x="-16" y="-12" width="32" height="22" rx="10" fill="url(#pf-shell)" stroke="#d1f6ff" />
      <rect x="-12" y="-8" width="24" height="14" rx="7" fill="#00102a" />
      <path d="M-5 -3v3M5 -3v3" stroke="#4df8ff" strokeLinecap="round" strokeWidth="3.5" />
    </g>
  );
}
export function Flag({ cell }: { cell: number }) {
  return (
    <g transform={`translate(${pos(cell)})`} className="pf-flag">
      <ellipse cx="-4" cy="14" rx="12" ry="3" fill="#ff9420" stroke="#fff7ae" strokeWidth="1.6" />
      <path d="M-7 14V-17" stroke="#fff6c0" strokeWidth="3" strokeLinecap="round" />
      <path
        d="M-5 -16L16 -7L-5 2Z"
        fill="url(#pf-flag)"
        stroke="#ffe88c"
        strokeLinejoin="round"
        strokeWidth="1.4"
      />
    </g>
  );
}
export function Trace({
  path,
  focus,
  visited,
  queue,
  start,
  goal,
  winning,
}: {
  path: number[];
  focus: number;
  visited: number[];
  queue: FrontierEntry[];
  start: number;
  goal: number;
  winning: boolean;
}) {
  const trace = path.length > 1 ? `M${path.map(pos).join('L')}` : '';
  return (
    <>
      {visited.map((i) => (
        <g key={i} transform={`translate(${pos(i)})`}>
          <circle r="22" fill="url(#pf-bloom)" />
          <circle className="pf-pop" r="6.3" fill="#12ddff" stroke="#8efaff" strokeWidth=".7" />
        </g>
      ))}
      {queue.map((e) => (
        <path
          key={e.cell}
          d="M0 -8L8 0 0 8 -8 0Z"
          transform={`translate(${pos(e.cell)})`}
          fill="#df8afd"
          stroke="#f9dfff"
          strokeWidth="1.4"
          className="pf-star"
        />
      ))}
      {trace && (
        <g fill="none" strokeLinejoin="round" strokeLinecap="round" className="pf-route">
          <path d={trace} stroke={winning ? '#80ffc2' : '#04dafe'} strokeWidth="10" opacity=".42" />
          <path d={trace} stroke={winning ? '#72ffae' : '#57f1ff'} strokeWidth="4.5" />
          {path.map((i) => (
            <circle
              key={i}
              cx={xCell(i)}
              cy={yCell(i)}
              r="5.4"
              stroke={winning ? '#70ffb0' : '#53f0ff'}
              strokeWidth="2"
              fill="white"
            />
          ))}
        </g>
      )}
      <Scout cell={start} />
      <Flag cell={goal} />
      <rect
        x={xCell(focus) - 18}
        y={yCell(focus) - 18}
        width="36"
        height="36"
        fill="none"
        stroke="white"
        strokeWidth="3"
        rx="6"
      />
    </>
  );
}
export function MapKey({ zh }: { zh: boolean }) {
  const en = ['Start', 'Goal', 'Wall', 'Mud × ' + MUD, 'Visited', 'Waiting', 'Route'];
  const cn = ['起点', '目标', '墙', '泥地 × ' + MUD, '已看', '候选', '路径'];
  return (
    <div className="pf-key">
      {(zh ? cn : en).map((label, i) => (
        <span key={label}>
          <svg width="24" height="24" viewBox="0 0 40 40" aria-hidden="true">
            {
              [
                <Scout cell={0} />,
                <Flag cell={0} />,
                <use href="#pf-brick" />,
                <use href="#pf-earth" />,
                <circle cx="20" cy="20" r="11" fill="#13dfff" />,
                <path d="M20 7L33 20 20 33 7 20Z" fill="#e19afc" />,
                <>
                  <path stroke="#55e9ff" d="M0 20H40" strokeWidth="6" />
                  <circle cx="20" cy="20" r="9" fill="#fff" />
                </>,
              ][i]
            }
          </svg>
          {label}
        </span>
      ))}
    </div>
  );
}

type RankProps = { entry: FrontierEntry; plan: Plan; goal: number; zh: boolean };
export function Rank({ entry, plan, goal, zh }: RankProps) {
  const { g, h, order, score } = priorities(entry, plan, goal);
  const total = plan === 'astar';
  const fifo = plan === 'bfs',
    stack = plan === 'dfs';
  const name =
    fifo || stack
      ? zh
        ? '入队次序'
        : 'Arrival'
      : total
        ? 'f = g + h'
        : plan === 'ucs'
          ? 'g'
          : 'h';
  return (
    <div className="pf-rank">
      <span>
        <b>{zh ? '已花 g' : 'Cost g'}</b>
        <strong>{g}</strong>
      </span>
      <i>{total ? '+' : '·'}</i>
      <span>
        <b>{zh ? '估计 h' : 'Estimate h'}</b>
        <strong>{h}</strong>
      </span>
      <i>{total ? '=' : '→'}</i>
      <span>
        <b>{name}</b>
        <strong>{fifo || stack ? '#' + (order + 1) : score}</strong>
      </span>
    </div>
  );
}
type FrontierProps = {
  queue: FrontierEntry[];
  plan: Plan;
  goal: number;
  zh: boolean;
  active: number;
  choose: (cell: number) => void;
  attempt?: number;
  ask: (i?: number) => void;
  next: () => void;
};
export function Queue({
  queue,
  plan,
  goal,
  zh,
  active,
  choose,
  attempt,
  ask,
  next,
}: FrontierProps) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const quiz = attempt !== undefined;
  const items = quiz
    ? rankQuiz(queue, plan, goal)
    : queue.map((e) => ({ ...e, ...priorities(e, plan, goal) }));
  const winner = queue[0]!;
  const correct = attempt === winner.cell;
  const help = {
    bfs: t(
      'Take the earliest arrival. A step counts once, even in mud.',
      '最先入队的先取。即使走泥地，也只算一步。',
    ),
    dfs: t(
      'Take the newest arrival. We push the neighbours in reverse order to try up first.',
      '最后入栈的先取。邻格逆序入栈，优先向上试。',
    ),
    ucs: t(
      'Take the smallest cost g. Break ties by arrival.',
      '取已花代价 g 最小的格子。并列则先到先取。',
    ),
    greedy: t(
      'Take the smallest remaining estimate h. Break ties by arrival.',
      '取剩余估计 h 最小的格子。并列则先到先取。',
    ),
    astar: t(
      'Take the smallest g + h. Ties go to smaller h, then earlier arrival.',
      '取 g + h 最小的格子。并列时先选 h 较小的，再按到达顺序选。',
    ),
  }[plan];
  const limit = quiz ? items : items.slice(0, 4);
  return (
    <section className="pf-next">
      <div className="pf-mini-head">
        <h3>
          <ListOrdered size={21} />
          {quiz
            ? t('Which square is next?', '下一格选谁？')
            : t('Waiting squares', '候选格')} · {items.length}
        </h3>
        {queue.length >= 2 && (
          <button type="button" onClick={() => ask(quiz ? undefined : -1)}>
            {quiz ? t('See order', '查看顺序') : t('Predict next', '预测下一格')}
          </button>
        )}
      </div>
      <p className="tx-note">{help}</p>
      <div className="pf-queue">
        {limit.map((e) => (
          <button
            type="button"
            key={e.cell}
            aria-pressed={active === e.cell}
            data-choice={quiz && attempt === e.cell ? (correct ? 'right' : 'wrong') : ''}
            onClick={() => {
              choose(e.cell);
              if (quiz) ask(e.cell);
            }}
          >
            <b>({coordinate(e.cell)})</b>
            <span>
              {plan === 'bfs' || plan === 'dfs'
                ? '#' + (e.order + 1)
                : plan === 'astar'
                  ? e.g + ' + ' + e.h
                  : plan === 'greedy'
                    ? 'h = ' + e.h
                    : 'g = ' + e.g}
              {quiz && plan !== 'bfs' && plan !== 'dfs' && <small> · #{e.order + 1}</small>}
            </span>
          </button>
        ))}
        {!quiz && items.length > limit.length && <span>+{items.length - limit.length}</span>}
      </div>
      {quiz && attempt! >= 0 && (
        <p role="status">
          {correct
            ? t(
                'Correct. The solver will visit this square next.',
                '答对了。下一步就会检查这个格子。',
              )
            : t(
                'Another square has priority. Check the tie rule, then try again.',
                '另一个格子的优先级更高。检查并列规则，再试一次。',
              )}{' '}
          {correct && (
            <button type="button" onClick={next}>
              {t('Visit it', '走这一步')}
            </button>
          )}
        </p>
      )}
      {!quiz && queue.length > 4 && (
        <details>
          <summary>{t('All candidates with cost and priority', '查看全部候选和优先级')}</summary>
          <div className="pf-frontier">
            {items.map((e) => (
              <button
                key={e.cell}
                aria-pressed={e.cell === active}
                type="button"
                onClick={() => choose(e.cell)}
              >
                <b>({coordinate(e.cell)})</b> · g {e.g} · h {e.h} · # {e.order + 1}
              </button>
            ))}
          </div>
        </details>
      )}
    </section>
  );
}

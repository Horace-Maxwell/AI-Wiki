import { useEffect, useMemo, useState } from 'react';
import {
  alphaBeta,
  bestLine,
  findPath,
  free,
  minimax,
  MUD,
  over,
  play,
  readMap,
  TALL,
  treeSearch,
  turn,
  WIDE,
  winner,
  type Ground,
  type MapName,
  type Plan,
} from '../lib/search-lab';
import type { Locale } from '../lib/types';
import { Choice, Slider } from './lesson/kit';
import Plane from './Plane';
import '../styles/transformer-explainer.css';
import '../styles/explainers.css';

type Tool = 'look' | 'wall' | 'mud' | 'open' | 'start' | 'goal';
const plans: Plan[] = ['bfs', 'dfs', 'ucs', 'greedy', 'astar'];
const big = (n: number) => n.toLocaleString('en-US');

const copy = {
  en: {
    map: 'Map',
    maps: { wall: 'Wall', mud: 'Mud', trap: 'Dead end', maze: 'Maze' } as Record<MapName, string>,
    tool: 'Press or drag on the map to',
    tools: {
      look: 'Look inside',
      wall: 'Build wall',
      mud: 'Pour mud',
      open: 'Clear',
      start: 'Move start',
      goal: 'Move goal',
    } as Record<Tool, string>,
    plan: 'Search',
    plans: {
      bfs: 'Breadth-first',
      dfs: 'Depth-first',
      ucs: 'Uniform cost',
      greedy: 'Greedy',
      astar: 'A*',
    } as Record<Plan, string>,
    says: {
      bfs: 'Looks at squares in the order they were found, so it spreads out in rings. It finds the path with the fewest steps but takes no notice of mud.',
      dfs: 'Always continues from the newest square, going deep before it turns back. It finds a path, but often a roundabout one.',
      ucs: 'Always continues from the square that is cheapest to reach so far. It finds the cheapest path, but looks in every direction.',
      greedy:
        'Always continues from the square that looks closest to the goal. Often quick, but it can be led down a poor path.',
      astar:
        'Adds the cost so far and the estimate of what is left, and continues from the lowest total. It finds the cheapest path here and usually looks at fewer squares than uniform cost.',
    } as Record<Plan, string>,
    rule: `A step onto open ground costs 1, onto mud ${MUD}. Walls cannot be crossed.`,
    board: 'The map, with the squares looked at so far',
    legend:
      'Blue squares have been looked at; the darker, the earlier. Light squares with a dot are waiting. The thick line is the path found.',
    step: 'Squares looked at',
    run: 'Play',
    pause: 'Pause',
    end: 'Show the end',
    table: ['Search', 'Squares looked at', 'Path cost', 'Steps'],
    none: 'no path',
    now: (n: number, g: number, h: number) =>
      `Square ${n} in order. Cost so far ${g}; estimate to the goal ${h}.`,
    total: (g: number, h: number) => `A* ranks it by ${g} + ${h} = ${g + h}.`,
    estimate:
      'The estimate counts steps across and steps up or down, as if there were no walls or mud. It never exceeds the real cost, and that is what lets A* promise the cheapest path.',
    unseen: 'This square has not been looked at yet.',
    blocked: 'This is a wall.',
    cell: (r: number, c: number) => `Row ${r}, column ${c}.`,
    game: 'Looking ahead against an opponent',
    gameText:
      'In a game, someone else chooses every other step. Minimax tries every continuation to the end, assuming both sides play their best. The label on each empty square is the result if that move is made.',
    turnOf: (p: string) => `${p} to move. Press a square to play.`,
    won: (p: string) => `${p} has won.`,
    draw: 'A draw.',
    results: { '1': 'X wins', '0': 'draw', '-1': 'O wins' } as Record<string, string>,
    positions: 'Positions',
    starts: ['Empty board', 'X can win', 'O must block'],
    undo: 'Take back',
    reply: 'Let the computer move',
    line: 'One line of best play from here',
    counts: 'Boards looked at to be sure',
    minimax: 'Minimax',
    alphabeta: 'With alpha-beta pruning',
    prune:
      'Alpha-beta gives the same answer. It skips a branch as soon as it cannot change the choice: if one reply already makes a move worse than another, the remaining replies do not matter.',
    mcts: 'Monte Carlo tree search',
    mctsText:
      'For games too big to search to the end, play many games at random from here, and spend more of them on moves that have done well. The move played most often is chosen.',
    games: 'Random games',
    visits: 'games',
    rate: 'score',
    mctsNote:
      'Score is the share of those games won by the side to move, a draw counting half. With few games it can pick a bad move; more games usually bring it closer to minimax.',
    agrees: 'Its choice is as good as minimax’s.',
    differs: 'Its choice is worse than minimax’s. Try more games.',
    square: (i: number) => `Row ${Math.floor(i / 3) + 1}, column ${(i % 3) + 1}`,
  },
  zh: {
    map: '地图',
    maps: { wall: '一堵墙', mud: '泥地', trap: '死胡同', maze: '迷宫' } as Record<MapName, string>,
    tool: '在地图上点或拖动时',
    tools: {
      look: '查看格子',
      wall: '砌墙',
      mud: '铺泥地',
      open: '清除',
      start: '移动起点',
      goal: '移动终点',
    } as Record<Tool, string>,
    plan: '搜索方法',
    plans: {
      bfs: '广度优先',
      dfs: '深度优先',
      ucs: '一致代价',
      greedy: '贪心',
      astar: 'A*',
    } as Record<Plan, string>,
    says: {
      bfs: '先发现的格子先看，所以一圈一圈向外扩。它能找到步数最少的路，但不管泥地有多难走。',
      dfs: '总是从最新发现的格子继续，走到底才回头。找到一条路不难，但这条路往往绕远。',
      ucs: '总是从目前走过去最便宜的格子继续。能找到最便宜的路，但会朝所有方向看。',
      greedy: '总是从看起来离终点最近的格子继续。往往很快，但也可能被引上一条差的路。',
      astar:
        '把已经花的代价和剩下的估计加起来，从总和最小的格子继续。在这里它能找到最便宜的路，而且通常比一致代价搜索看得少。',
    } as Record<Plan, string>,
    rule: `走到空地花 1，走到泥地花 ${MUD}。墙不能穿过。`,
    board: '地图，以及目前看过的格子',
    legend: '蓝色格子已经看过，颜色越深看得越早。带点的浅色格子在排队等待。粗线是找到的路。',
    step: '看过的格子数',
    run: '播放',
    pause: '暂停',
    end: '直接看结果',
    table: ['方法', '看过的格子', '路的代价', '步数'],
    none: '没有路',
    now: (n: number, g: number, h: number) =>
      `第 ${n} 个被看到。已花代价 ${g}，估计离终点还有 ${h}。`,
    total: (g: number, h: number) => `A* 按 ${g} + ${h} = ${g + h} 给它排队。`,
    estimate:
      '这个估计只数横着和竖着要走几步，当作没有墙也没有泥地。它从不超过真实代价，所以 A* 才能保证找到最便宜的路。',
    unseen: '这个格子还没看到。',
    blocked: '这是墙。',
    cell: (r: number, c: number) => `第 ${r} 行第 ${c} 列。`,
    game: '有对手时怎样往前想',
    gameText:
      '下棋时，每隔一步就轮到别人选。极小化极大会把每种下法都走到底，并假设双方都下得最好。每个空格上的字，就是走那一步之后的结果。',
    turnOf: (p: string) => `轮到 ${p}。点一个空格下棋。`,
    won: (p: string) => `${p} 赢了。`,
    draw: '平局。',
    results: { '1': 'X 赢', '0': '平局', '-1': 'O 赢' } as Record<string, string>,
    positions: '局面',
    starts: ['空棋盘', 'X 能赢', 'O 必须挡'],
    undo: '悔一步',
    reply: '让电脑走一步',
    line: '从这里开始，双方都下得最好的一种走法',
    counts: '要算清楚，得看多少个局面',
    minimax: '极小化极大',
    alphabeta: '加上 alpha-beta 剪枝',
    prune:
      'Alpha-beta 的答案完全一样。一旦某个分支不可能再改变选择，就跳过它：如果对手的一个应法已经让这步棋不如另一步，其余的应法就不用看了。',
    mcts: '蒙特卡洛树搜索',
    mctsText:
      '有的棋太大，没法算到底。那就从这里随机下很多盘，并把更多盘数花在表现好的走法上，最后选下得最多的那一步。',
    games: '随机对局数',
    visits: '盘',
    rate: '得分',
    mctsNote:
      '得分是这些盘里，轮到走棋的一方赢的比例，平局算半盘。盘数少时可能选错，盘数多了通常会更接近极小化极大。',
    agrees: '它选的这步和极小化极大一样好。',
    differs: '它选的这步不如极小化极大。试试多下几盘。',
    square: (i: number) => `第 ${Math.floor(i / 3) + 1} 行第 ${(i % 3) + 1} 列`,
  },
};
const boards = ['.........', 'XX.OO....', 'X...X.O..'];

export default function SearchExplainer({ locale }: { locale: Locale }) {
  const t = copy[locale];
  const [first] = useState(() => readMap('maze'));
  const [map, setMap] = useState<MapName | undefined>('maze');
  const [ground, setGround] = useState(first.ground);
  const [start, setStart] = useState(first.start);
  const [goal, setGoal] = useState(first.goal);
  const [plan, setPlan] = useState<Plan>('astar');
  const [tool, setTool] = useState<Tool>('look');
  const [seen, setSeen] = useState(30);
  const [running, setRunning] = useState(false);
  const [looking, setLooking] = useState(first.start);
  const results = useMemo(
    () => plans.map((p) => findPath(ground, start, goal, p)),
    [ground, start, goal],
  );
  const result = results[plans.indexOf(plan)]!;
  const count = Math.min(seen, result.visits.length);
  const done = count === result.visits.length;
  const order = useMemo(() => {
    const at = new Map<number, number>();
    result.visits.forEach((v, i) => at.has(v.cell) || at.set(v.cell, i));
    return at;
  }, [result]);
  const waiting = new Set(count ? result.visits[count - 1]!.waiting : []);
  useEffect(() => {
    if (!running) return;
    if (done) return setRunning(false);
    const timer = setTimeout(() => setSeen(count + 1), 60);
    return () => clearTimeout(timer);
  }, [running, count, done]);

  const use = (cell: number) => {
    if (tool === 'look') return setLooking(cell);
    if (tool === 'start' || tool === 'goal') {
      if (ground[cell] === 1 || cell === start || cell === goal) return;
      (tool === 'start' ? setStart : setGoal)(cell);
    } else {
      if (cell === start || cell === goal) return;
      const next: Ground = tool === 'wall' ? 1 : tool === 'mud' ? 2 : 0;
      setGround((g) => g.map((v, i) => (i === cell ? next : v)));
    }
    setMap(undefined);
    setSeen(Infinity);
  };
  const load = (name: MapName) => {
    const m = readMap(name);
    setMap(name);
    setGround(m.ground);
    setStart(m.start);
    setGoal(m.goal);
    setLooking(m.start);
    setSeen(Infinity);
  };
  const visit = order.get(looking);
  const here = visit !== undefined && visit < count ? result.visits[visit] : undefined;
  const centre = (cell: number) =>
    `${(cell % WIDE) * 40 + 20} ${Math.floor(cell / WIDE) * 40 + 20}`;

  // The game.
  const [history, setHistory] = useState<string[]>(['X.......O']);
  const [games, setGames] = useState(200);
  const board = history.at(-1)!;
  const ended = over(board);
  const values = useMemo(
    () => new Map(ended ? [] : free(board).map((i) => [i, minimax(play(board, i)).value])),
    [board, ended],
  );
  const full = useMemo(() => minimax(board), [board]);
  const quick = useMemo(() => alphaBeta(board), [board]);
  const line = useMemo(() => bestLine(board).slice(1), [board]);
  const tree = useMemo(() => (ended ? [] : treeSearch(board, games)), [board, games, ended]);
  const mover = turn(board);
  const top = Math.max(1, ...tree.map((m) => m.visits));
  const move = (i: number) => setHistory([...history, play(board, i)]);
  const tone = (v: number) => (v === 0 ? '' : v > 0 ? 'is-x' : 'is-o');

  return (
    <div className="tx">
      <div className="tx-examples" role="group" aria-label={t.map}>
        {(Object.keys(t.maps) as MapName[]).map((name) => (
          <button key={name} type="button" aria-pressed={name === map} onClick={() => load(name)}>
            {t.maps[name]}
          </button>
        ))}
      </div>
      <div className="ex-steps" role="group" aria-label={t.plan}>
        {plans.map((p) => (
          <button
            key={p}
            type="button"
            aria-pressed={p === plan}
            onClick={() => {
              setPlan(p);
              setSeen(Infinity);
            }}
          >
            {t.plans[p]}
          </button>
        ))}
      </div>
      <p className="ex-task">{t.says[plan]}</p>
      <div className="ex-search">
        <div>
          <Plane
            locale={locale}
            width={WIDE * 40}
            height={TALL * 40}
            steps={[WIDE, TALL]}
            className="ex-map-grid"
            label={t.board}
            drag={tool !== 'look'}
            onPress={(x, y) => use(Math.floor(y * TALL) * WIDE + Math.floor(x * WIDE))}
          >
            {ground.map((g, i) => {
              const at = order.get(i);
              const shown = at !== undefined && at < count;
              const x = (i % WIDE) * 40;
              const y = Math.floor(i / WIDE) * 40;
              return (
                <g key={i}>
                  <rect
                    x={x}
                    y={y}
                    width="40"
                    height="40"
                    fill={g === 1 ? 'var(--wall)' : g === 2 ? 'var(--sand)' : 'var(--paper)'}
                    stroke="var(--line)"
                  />
                  {shown && (
                    <rect
                      x={x + 3}
                      y={y + 3}
                      width="34"
                      height="34"
                      fill="var(--blue)"
                      fillOpacity={(0.6 - (0.45 * at) / result.visits.length).toFixed(3)}
                    />
                  )}
                  {!shown && waiting.has(i) && (
                    <circle cx={x + 20} cy={y + 20} r="5" fill="var(--blue)" />
                  )}
                </g>
              );
            })}
            {done && result.path.length > 0 && (
              <path
                d={`M${result.path.map(centre).join('L')}`}
                fill="none"
                stroke="var(--ink)"
                strokeWidth="6"
                strokeLinejoin="round"
              />
            )}
            <circle
              cx={(start % WIDE) * 40 + 20}
              cy={Math.floor(start / WIDE) * 40 + 20}
              r="13"
              fill="var(--paper)"
              stroke="var(--ink)"
              strokeWidth="5"
            />
            <path
              d={`M${(goal % WIDE) * 40 + 12} ${Math.floor(goal / WIDE) * 40 + 35}v-29h18l-6 7l6 7h-18`}
              fill="var(--rust)"
              stroke="var(--rust)"
              strokeWidth="3"
            />
            <rect
              x={(looking % WIDE) * 40 + 1.5}
              y={Math.floor(looking / WIDE) * 40 + 1.5}
              width="37"
              height="37"
              fill="none"
              stroke="var(--yellow)"
              strokeWidth="4"
            />
          </Plane>
          <p className="tx-note">
            {t.legend} {t.rule}
          </p>
        </div>
        <div className="ex-side">
          <b>{t.tool}</b>
          <Choice
            name={t.tool}
            options={(Object.keys(t.tools) as Tool[]).map((x) => [x, t.tools[x]] as const)}
            value={tool}
            onChange={setTool}
          />
          <Slider
            name={t.step}
            value={count}
            min={0}
            max={result.visits.length}
            step={1}
            digits={0}
            onChange={(v) => {
              setRunning(false);
              setSeen(v);
            }}
          />
          <div className="tx-examples">
            <button
              type="button"
              className="tx-add"
              onClick={() => {
                if (done && !running) setSeen(0);
                setRunning(!running);
              }}
            >
              {running ? t.pause : t.run}
            </button>
            <button
              type="button"
              onClick={() => {
                setRunning(false);
                setSeen(Infinity);
              }}
            >
              {t.end}
            </button>
          </div>
          <p>
            {t.cell(Math.floor(looking / WIDE) + 1, (looking % WIDE) + 1)}{' '}
            {ground[looking] === 1 ? (
              t.blocked
            ) : here ? (
              <>
                {t.now(visit! + 1, here.g, here.h)} {plan === 'astar' && t.total(here.g, here.h)}
              </>
            ) : (
              t.unseen
            )}
          </p>
          {(plan === 'astar' || plan === 'greedy') && <p className="tx-note">{t.estimate}</p>}
        </div>
      </div>
      <div className="ex-table">
        <table>
          <thead>
            <tr>
              {t.table.map((h) => (
                <th key={h} scope="col">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {plans.map((p, i) => {
              const r = results[i]!;
              return (
                <tr key={p} className={p === plan ? 'is-on' : ''}>
                  <th scope="row">{t.plans[p]}</th>
                  <td>{r.visits.length}</td>
                  <td>{r.path.length ? r.cost : t.none}</td>
                  <td>{r.path.length ? r.path.length - 1 : '–'}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      <section className="ex-game">
        <div className="ex-side">
          <h2>{t.game}</h2>
          <p>{t.gameText}</p>
          <div className="ex-board">
            {[...board].map((c, i) => {
              const v = values.get(i);
              return (
                <button
                  key={i}
                  type="button"
                  disabled={c !== '.' || ended}
                  className={v === undefined ? '' : tone(v)}
                  aria-label={`${t.square(i)}: ${c === '.' ? (v === undefined ? '' : t.results[v]) : c}`}
                  onClick={() => move(i)}
                >
                  {c === '.' ? v !== undefined && <small>{t.results[v]}</small> : c}
                </button>
              );
            })}
          </div>
          <p aria-live="polite">
            <b>{ended ? (winner(board) ? t.won(winner(board)!) : t.draw) : t.turnOf(mover)}</b>
          </p>
          <div className="tx-examples">
            <button
              type="button"
              className="tx-add"
              disabled={ended}
              onClick={() => setHistory([...history, line[0]!])}
            >
              {t.reply}
            </button>
            <button
              type="button"
              disabled={history.length < 2}
              onClick={() => setHistory(history.slice(0, -1))}
            >
              {t.undo}
            </button>
          </div>
          <div className="tx-examples" role="group" aria-label={t.positions}>
            {boards.map((b, i) => (
              <button key={b} type="button" onClick={() => setHistory([b])}>
                {t.starts[i]}
              </button>
            ))}
          </div>
        </div>
        <div className="ex-side">
          {line.length > 0 && (
            <>
              <b>{t.line}</b>
              <div className="ex-line-boards">
                {line.map((b, n) => (
                  <div key={n} aria-label={b}>
                    {[...b].map((c, i) => (
                      <span key={i} className={c !== (line[n - 1] ?? board)[i] ? 'is-new' : ''}>
                        {c === '.' ? '' : c}
                      </span>
                    ))}
                  </div>
                ))}
              </div>
              <b>{t.counts}</b>
              <ul className="ex-sizes is-wide">
                {(
                  [
                    [t.minimax, full.count],
                    [t.alphabeta, quick.count],
                  ] as const
                ).map(([name, n]) => (
                  <li key={name}>
                    <span>{name}</span>
                    <i style={{ width: `${((n / full.count) * 100).toFixed(1)}%` }} />
                    <span>{big(n)}</span>
                  </li>
                ))}
              </ul>
              <p className="tx-note">{t.prune}</p>
              <h3>{t.mcts}</h3>
              <p>{t.mctsText}</p>
              <b>{t.games}</b>
              <Choice
                name={t.games}
                options={[20, 50, 200, 1000, 5000].map((n) => [n, big(n)] as const)}
                value={games}
                onChange={setGames}
              />
              <ul className="ex-sizes is-wide">
                {tree.map((m) => (
                  <li key={m.move}>
                    <span>{t.square(m.move)}</span>
                    <i style={{ width: `${((m.visits / top) * 100).toFixed(1)}%` }} />
                    <span>
                      {big(m.visits)} {t.visits} · {t.rate} {m.rate.toFixed(2)}
                    </span>
                  </li>
                ))}
              </ul>
              <p>{values.get(tree[0]!.move) === full.value ? t.agrees : t.differs}</p>
              <p className="tx-note">{t.mctsNote}</p>
            </>
          )}
        </div>
      </section>
    </div>
  );
}

import { withReadyControls } from './withReadyControls';
import { useEffect, useMemo, useState, useRef } from 'react';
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
import { treeMath, pathMath } from '../lib/search-equations';
import { MathLine } from './studio/MathLine';
import { Choice } from './lesson/kit';
import Plane from './Plane';
import '../styles/transformer-explainer.css';
import '../styles/explainers.css';

import {
  plans,
  mapNames,
  tools,
  initialGame,
  boards,
  routeTo,
  frontierAfter,
  speeds,
  validPath,
  type MapSnapshot,
  type Tool,
} from '../lib/path-study';
import { Terrain, Trace, Queue, Rank, MapKey } from './studio/PathViews';
import { GameTrace, LineBoards } from './studio/GameTrace';
import { useLocaleCarry } from './studio/useLocaleCarry';
import {
  BrickWall,
  Waves,
  OctagonX,
  Grid2X2,
  Layers3,
  Network,
  Coins,
  Target,
  Star,
  ChevronLeft,
  ChevronRight,
  RotateCcw,
  Play,
  Pause,
  Undo2,
  Redo2,
  Pencil,
  ChartNoAxesColumn,
  FlagTriangleRight,
  SkipForward,
  Search,
} from 'lucide-react';
import '../styles/path-study.css';
const mapArt = { wall: BrickWall, mud: Waves, trap: OctagonX, maze: Grid2X2 };
const planArt = { bfs: Layers3, dfs: Network, ucs: Coins, greedy: Target, astar: Star };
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
      'The line follows the selected square’s parents back to the start. A green line reaches the goal.',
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
      'Count horizontal and vertical steps as if there were no walls or mud. One move reduces this estimate by at most 1 and costs at least 1. That consistency lets A* close a square on its first visit and still find a cheapest path.',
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
      'Each trial follows the search tree, tries a new move when possible and plays out the rest at random. We choose the most visited first move.',
    games: 'Random games',
    visits: 'games',
    rate: 'score',
    mctsNote:
      'Score counts a win for the player to move as 1, a draw as ½ and a loss as 0. More trials do not guarantee an improvement on every run.',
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
    legend: '沿着父节点回溯，就能从选中格找到起点。绿色路径连到目标。',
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
      '忽略墙和泥地，把横向和纵向的步数加起来。每走一步，估计最多减少 1，代价至少为 1。这个性质叫一致性。有了它，A* 第一次取出格子后就能将它关闭，仍能找到最低代价的路径。',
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
      '每次试下都沿搜索树选择走法。有机会就扩展一步，剩下的棋随机走到终局。最后选择访问次数最多的第一步。',
    games: '随机对局数',
    visits: '盘',
    rate: '得分',
    mctsNote: '得分从当前走棋方看，胜记 1，平记 ½，负记 0。增加模拟次数不保证每一次都能改善选择。',
    agrees: '它选的这步和极小化极大一样好。',
    differs: '它选的这步不如极小化极大。试试多下几盘。',
    square: (i: number) => `第 ${Math.floor(i / 3) + 1} 行第 ${(i % 3) + 1} 列`,
  },
};

function SearchExplainer({ locale }: { locale: Locale }) {
  const t = copy[locale];
  const zh = locale === 'zh';
  const tr = (en: string, cn: string) => (zh ? cn : en);
  const [first] = useState(() => readMap('maze'));
  const [map, setMap] = useState<MapName | undefined>('maze');
  const [ground, setGround] = useState(first.ground);
  const [start, setStart] = useState(first.start);
  const [goal, setGoal] = useState(first.goal);
  const [plan, setPlan] = useState<Plan>('astar');
  const [tool, setTool] = useState<Tool>('look');
  const [seen, setSeen] = useState(30);
  const [running, setRunning] = useState(false);
  const [pin, focus] = useState<number>();
  const [speed, pace] = useState(1);
  const [attempt, ask] = useState<number>();
  const [past, before] = useState<MapSnapshot[]>([]);
  const [future, after] = useState<MapSnapshot[]>([]);
  const stroke = useRef(false);
  const [fog, hide] = useState(false);
  const [replay, seek] = useState(0);
  const [trial, watch] = useState(20);
  const [row, setRow] = useState(1),
    [column, setColumn] = useState(1);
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

  const queue = frontierAfter(result.visits, count);
  const looking = pin ?? result.visits[count - 1]?.cell ?? start;
  const visited = result.visits.slice(0, count);
  const mark = order.get(looking);
  const here =
    mark !== undefined && mark < count
      ? result.visits[mark]!.picked
      : queue.find((p) => p.cell === looking);
  const path = here ? routeTo(result.visits, count, here) : [];
  const priority = here ? pathMath(ground, path, here, goal, plan) : undefined;
  const pos = t.cell(Math.floor(looking / WIDE) + 1, (looking % WIDE) + 1);
  const winning = done && looking === goal;
  const jump = (i: number) => {
    setRunning(false);
    focus(undefined);
    ask(undefined);
    setSeen(i);
  };
  const startRun = () => {
    if (!running && done) setSeen(0);
    focus(undefined);
    ask(undefined);
    setRunning(!running);
  };
  const snapshot = { ground, start, goal, map };
  const remember = () => {
    before((old) => [...old.slice(-49), snapshot]);
    after([]);
  };
  const put = (s: MapSnapshot) => {
    setMap(s.map);
    setGround(s.ground);
    setStart(s.start);
    setGoal(s.goal);
    jump(WIDE * TALL);
  };
  const load = (name: MapName) => {
    remember();
    put({ ...readMap(name), map: name });
    setTool('look');
  };
  useEffect(() => {
    if (!running) return;
    if (done || document.hidden) return setRunning(false);
    const stop = () => {
      if (document.hidden) setRunning(false);
    };
    const timer = setTimeout(() => {
      if (!document.hidden) setSeen(count + 1);
    }, 260 / speed);
    document.addEventListener('visibilitychange', stop);
    return () => {
      clearTimeout(timer);
      document.removeEventListener('visibilitychange', stop);
    };
  }, [running, count, done, speed]);
  useEffect(() => {
    const url = new URLSearchParams(location.search);
    const name = url.get('map') as MapName,
      p = url.get('plan') as Plan,
      step = url.get('step');
    if (mapNames.includes(name)) put({ ...readMap(name), map: name });
    if (plans.includes(p)) setPlan(p);
    if (step && /^\d{1,3}$/.test(step)) jump(Math.min(WIDE * TALL, Number(step)));
    const end = () => {
      stroke.current = false;
    };
    window.addEventListener('pointerup', end);
    window.addEventListener('pointercancel', end);
    return () => {
      window.removeEventListener('pointerup', end);
      window.removeEventListener('pointercancel', end);
    };
  }, []);
  const inspect = (cell: number) => {
    setRunning(false);
    focus(cell);
  };
  const editCell = (cell: number) => {
    if (tool === 'look') {
      ask(undefined);
      return inspect(cell);
    }
    if (cell === start || cell === goal) return;
    const move = tool === 'start' || tool === 'goal';
    const next: Ground = tool === 'wall' ? 1 : tool === 'mud' ? 2 : 0;
    if (move ? ground[cell] === 1 : ground[cell] === next) return;
    if (!stroke.current) {
      remember();
      stroke.current = true;
    }
    if (move) (tool === 'start' ? setStart : setGoal)(cell);
    else setGround((g) => g.map((v, i) => (i === cell ? next : v)));
    setMap(undefined);
    jump(WIDE * TALL);
  };
  // The game.
  const [history, setHistory] = useState<string[]>([initialGame]);
  const [games, setGames] = useState(200);
  const board = history.at(-1)!;
  const ended = over(board);
  const values = useMemo(
    () => new Map(ended ? [] : free(board).map((i) => [i, minimax(play(board, i)).value])),
    [board, ended],
  );
  const full = useMemo(() => minimax(board), [board]);
  const quick = useMemo(() => alphaBeta(board), [board]);
  const gameWork = treeMath(board, values, full.value, full.count, quick.count);
  const line = useMemo(() => bestLine(board).slice(1), [board]);
  const tree = useMemo(() => (ended ? [] : treeSearch(board, games)), [board, games, ended]);
  const mover = turn(board);
  const top = Math.max(1, ...tree.map((m) => m.visits));
  const changeGame = (h: string[]) => {
    setHistory(h);
    seek(0);
  };
  const move = (i: number) => changeGame([...history, play(board, i)]);
  const tone = (v: number) => (v === 0 ? '' : v > 0 ? 'is-x' : 'is-o');
  useLocaleCarry(
    'search',
    () => ({
      ...snapshot,
      plan,
      tool,
      seen: count,
      looking,
      speed,
      history,
      games,
      replay,
      fog,
      trial,
    }),
    (s) => {
      if (!validPath(s)) return;
      put(s);
      setPlan(s.plan);
      setTool(s.tool);
      setSeen(s.seen);
      focus(s.looking);
      pace(s.speed);
      setHistory(s.history);
      setGames(s.games);
      seek(s.replay);
      hide(s.fog);
      watch(s.trial);
    },
  );
  return (
    <div className="tx pf-lab">
      <div className="pf-bar">
        <div className="tx-examples" role="group" aria-label={t.map}>
          {mapNames.map((name) => {
            const Icon = mapArt[name];
            return (
              <button
                key={name}
                type="button"
                aria-pressed={name === map}
                onClick={() => load(name)}
              >
                <Icon size={20} />
                {t.maps[name]}
              </button>
            );
          })}
        </div>
        <div className="ex-steps" role="group" aria-label={t.plan}>
          {plans.map((p) => {
            const Icon = planArt[p];
            return (
              <button
                key={p}
                type="button"
                aria-pressed={p === plan}
                onClick={() => {
                  setPlan(p);
                  jump(WIDE * TALL);
                }}
              >
                <Icon size={20} />
                {t.plans[p]}
              </button>
            );
          })}
        </div>
      </div>
      <div className="ex-search">
        <div className="pf-left">
          <div className="pf-screen">
            <div
              className="pf-pad"
              onKeyDownCapture={() => {
                stroke.current = false;
              }}
              onPointerDownCapture={() => {
                stroke.current = false;
              }}
            >
              <Plane
                locale={locale}
                width={WIDE * 40}
                height={TALL * 40}
                steps={[WIDE, TALL]}
                className={'ex-map-grid' + (tool === 'look' ? '' : ' is-drawing')}
                label={t.board}
                drag={tool !== 'look'}
                onPress={(x, y) => editCell(Math.floor(y * TALL) * WIDE + Math.floor(x * WIDE))}
              >
                <Terrain ground={ground} />
                <Trace
                  path={path}
                  focus={looking}
                  visited={visited.map((v) => v.cell)}
                  queue={done ? [] : queue}
                  start={start}
                  goal={goal}
                  winning={winning}
                />
              </Plane>
            </div>
            <div
              className="pf-transport"
              role="group"
              aria-label={tr('Search playback', '搜索播放控制')}
            >
              <button
                type="button"
                className="pf-play"
                aria-label={running ? t.pause : t.run}
                onClick={startRun}
              >
                {running ? (
                  <Pause size={20} fill="currentColor" />
                ) : (
                  <Play size={20} fill="currentColor" />
                )}
                {running ? t.pause : t.run}
              </button>
              <button
                type="button"
                aria-label={tr('Back one square', '上一步')}
                disabled={count === 0}
                onClick={() => jump(count - 1)}
              >
                <ChevronLeft />
              </button>
              <button
                type="button"
                aria-label={tr('Next square', '下一步')}
                disabled={done}
                onClick={() => jump(count + 1)}
              >
                <ChevronRight />
              </button>
              <input
                type="range"
                aria-label={t.step}
                min="0"
                max={result.visits.length}
                value={count}
                step="1"
                onChange={(e) => jump(e.target.valueAsNumber)}
              />
              <output>
                {count} / {result.visits.length}
              </output>
              <select
                aria-label={tr('Playback speed', '播放速度')}
                value={speed}
                onChange={(e) => pace(Number(e.target.value))}
              >
                {speeds.map((x) => (
                  <option key={x} value={x}>
                    {x}×
                  </option>
                ))}
              </select>
              <button
                type="button"
                title={tr('Back to start', '回到起点')}
                aria-label={tr('Back to start', '回到起点')}
                onClick={() => jump(0)}
              >
                <RotateCcw size={18} />
              </button>
              <button
                type="button"
                title={t.end}
                aria-label={t.end}
                onClick={() => jump(WIDE * TALL)}
              >
                <SkipForward size={18} />
              </button>
            </div>
            <MapKey zh={zh} />
          </div>
          <div className="pf-about">
            <h2>{t.plans[plan]}</h2>
            <p>{t.says[plan]}</p>
            <p className="tx-note">
              {t.rule} {t.legend}
            </p>
            {(plan === 'astar' || plan === 'greedy') && <p className="tx-note">{t.estimate}</p>}
            <details>
              <summary>{tr('How we break ties', '并列时怎么选')}</summary>
              <p>
                {tr(
                  'A square can enter the queue by several routes. We show each square once with its highest-priority entry. Arrival numbers count insertions, starting with the start square as #1. A* first favours lower h in a tie. Other ties go to the earlier entry.',
                  '一个格子可能从不同路径进入队列。这里每格只展示优先级最高的记录。编号表示入队顺序，起点为 #1。A* 总分相同时优先选 h 较小的格子，其余并列情况先到先取。',
                )}
              </p>
            </details>
          </div>
        </div>
        <div className="ex-side pf-right">
          <section className="pf-tools">
            <div className="pf-mini-head">
              <h3>
                <Pencil size={19} />
                {tr('Edit the map', '编辑地图')}
              </h3>
              <small>
                {WIDE} × {TALL}
              </small>
              <button
                aria-label={tr('Undo map edit', '撤销地图修改')}
                type="button"
                disabled={!past.length}
                onClick={() => {
                  after([snapshot, ...future]);
                  put(past.at(-1)!);
                  before(past.slice(0, -1));
                }}
              >
                <Undo2 size={19} />
              </button>
              <button
                aria-label={tr('Redo map edit', '恢复地图修改')}
                type="button"
                disabled={!future.length}
                onClick={() => {
                  before([...past, snapshot]);
                  put(future[0]!);
                  after(future.slice(1));
                }}
              >
                <Redo2 size={19} />
              </button>
            </div>
            <Choice
              name={t.tool}
              options={tools.map((x) => [x, t.tools[x]] as const)}
              value={tool}
              onChange={setTool}
            />
            <details className="pf-manual">
              <summary>{tr('Choose a square by number', '按行列选格子')}</summary>
              <div>
                <label>
                  {tr('Row', '行')}{' '}
                  <select value={row} onChange={(e) => setRow(Number(e.target.value))}>
                    {Array.from({ length: TALL }, (_, i) => (
                      <option key={i}>{i + 1}</option>
                    ))}
                  </select>
                </label>
                <label>
                  {tr('Column', '列')}{' '}
                  <select value={column} onChange={(e) => setColumn(Number(e.target.value))}>
                    {Array.from({ length: WIDE }, (_, i) => (
                      <option key={i}>{i + 1}</option>
                    ))}
                  </select>
                </label>
                <button
                  type="button"
                  onClick={() => {
                    stroke.current = false;
                    editCell((row - 1) * WIDE + column - 1);
                  }}
                >
                  {t.tools[tool]}
                </button>
              </div>
            </details>
          </section>
          <section className="pf-selected">
            <div className="pf-mini-head">
              <h3>
                <Search size={20} />
                {pos}
              </h3>
              {pin !== undefined && (
                <button
                  type="button"
                  onClick={() => {
                    focus(undefined);
                    ask(undefined);
                  }}
                >
                  {tr('Follow search', '跟随搜索')}
                </button>
              )}
            </div>
            {here ? (
              <>
                <Rank entry={here} plan={plan} goal={goal} zh={zh} />
                <p>
                  {mark !== undefined && mark < count
                    ? tr('Visit ', '第 ') + (mark + 1) + (zh ? ' 个取出' : '')
                    : tr('Waiting', '候选')}{' '}
                  · {tr('Arrival', '入队序号')} ${here.order + 1} ·{' '}
                  {tr('Steps from start', '距起点步数')} {path.length - 1}
                </p>
                {priority && (
                  <details className="pf-calc">
                    <summary>
                      {tr('Check the priority of this square', '核对这一格的优先级')}
                    </summary>
                    <p>
                      {tr(
                        'Count the squares entered, skipping the start. An ordinary square costs 1 and mud costs 5. The estimate h counts horizontal and vertical steps to the goal, ignoring terrain.',
                        '从起点走出后才记代价。普通格花 1，泥地花 5。估计 h 只算离终点还差几行、几列，暂时忽略地形。',
                      )}
                    </p>
                    <MathLine
                      zh={zh}
                      compact
                      label={tr('Cost along the route', '沿途已付代价')}
                      {...priority.cost}
                    />
                    <MathLine
                      zh={zh}
                      compact
                      label={tr('Manhattan distance', '曼哈顿距离')}
                      {...priority.estimate}
                    />
                    <p>
                      {plan === 'dfs' || plan === 'bfs'
                        ? tr(
                            'Arrival i counts from 1. With a minus sign, the newest arrival has the smallest priority number. Without it, the oldest goes first.',
                            '入队序号 i 从 1 算起。取负号后，最新的一项分数最低。直接用序号，最早的一项分数最低。',
                          )
                        : tr(
                            'Take the smallest priority number. Equal scores use the tie rule below the map.',
                            '取优先级数值最小的格。并列时按地图下方的规则决定。',
                          )}
                    </p>
                    <MathLine zh={zh} compact label={t.plans[plan]} {...priority.priority} />
                  </details>
                )}
              </>
            ) : (
              <p>{ground[looking] === 1 ? t.blocked : t.unseen}</p>
            )}
          </section>
          {!done ? (
            <Queue
              queue={queue}
              plan={plan}
              goal={goal}
              zh={zh}
              active={looking}
              choose={inspect}
              attempt={attempt}
              ask={(v) => {
                setRunning(false);
                focus(undefined);
                ask(v);
              }}
              next={() => jump(count + 1)}
            />
          ) : (
            <section className="pf-final">
              <h3>
                {result.path.length ? (
                  <>
                    <FlagTriangleRight size={20} />
                    {tr('Goal reached', '到达目标')} · {tr('cost ', '代价 ')}
                    {result.cost}
                  </>
                ) : (
                  tr('No path. The queue is empty.', '队列已空，无路可达。')
                )}
              </h3>
              <p>
                {result.path.length
                  ? tr(
                      'Why can the route with the fewest steps cost more? Try Mud, then compare Breadth-first with Uniform cost.',
                      '为什么步数较少的路径反而更贵？试试泥地，比较广度优先和一致代价。',
                    )
                  : tr('Use Clear to open a gap in a wall.', '用清除工具在墙上开个缺口。')}
              </p>
            </section>
          )}
          <section className="pf-compare">
            <h3>
              <ChartNoAxesColumn size={21} />
              {tr('All five at the finish', '五种方法的最终结果')}
            </h3>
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
                        <td>
                          <div>
                            <span>
                              <i
                                style={{
                                  width:
                                    (r.visits.length /
                                      Math.max(...results.map((v) => v.visits.length))) *
                                      100 +
                                    '%',
                                }}
                              />
                            </span>
                            <b>{r.visits.length}</b>
                          </div>
                        </td>
                        <td>{r.path.length ? r.cost : t.none}</td>
                        <td>{r.path.length ? r.path.length - 1 : '–'}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </section>
        </div>
      </div>

      <section className="ex-game">
        <div className="ex-side">
          <h2>{t.game}</h2>
          <p>{t.gameText}</p>
          <label className="pf-hide">
            <input type="checkbox" checked={fog} onChange={(e) => hide(e.target.checked)} />
            {tr('Hide the predicted outcomes', '先隐藏结果，我自己试试')}
          </label>
          <div className="ex-board">
            {[...board].map((c, i) => {
              const v = values.get(i);
              return (
                <button
                  key={i}
                  type="button"
                  disabled={c !== '.' || ended}
                  data-piece={c}
                  className={v === undefined || fog ? '' : tone(v)}
                  aria-label={`${t.square(i)}: ${c === '.' ? (v === undefined || fog ? '' : t.results[v]) : c}`}
                  onClick={() => move(i)}
                >
                  {c === '.' ? v !== undefined && <small>{fog ? i + 1 : t.results[v]}</small> : c}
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
              onClick={() => changeGame([...history, line[0]!])}
            >
              {t.reply}
            </button>
            <button
              type="button"
              disabled={history.length < 2}
              onClick={() => changeGame(history.slice(0, -1))}
            >
              {t.undo}
            </button>
          </div>
          <div className="tx-examples" role="group" aria-label={t.positions}>
            {boards.map((b, i) => (
              <button key={b} type="button" onClick={() => changeGame([b])}>
                {t.starts[i]}
              </button>
            ))}
          </div>
        </div>
        <div className="ex-side">
          {ended && (
            <div className="pf-after">
              <h3>{tr('Trace the game', '回放对局')}</h3>
              <LineBoards
                key={board}
                line={history}
                zh={zh}
                seek={seek}
                replay={replay}
                previous={true}
              />
            </div>
          )}
          {!ended && fog && (
            <p>
              {tr(
                'Play a move, then let the computer reply. Reveal outcomes to inspect what it searched.',
                '先走一步，再让电脑应对。显示结果就能查看搜索过程。',
              )}
            </p>
          )}
          {!fog && line.length > 0 && (
            <>
              <b>{t.line}</b>
              <LineBoards key={board} line={[board, ...line]} zh={zh} seek={seek} replay={replay} />
              <p>
                {tr(
                  'X wants the highest score, O the lowest. A win for X scores 1, a draw 0 and a win for O −1. Each distinct value below comes from a legal move followed by perfect play.',
                  'X 想要最高分，O 想要最低分。X 赢得 1 分，平局 0 分，O 赢记为 −1。下面列出各合法走法在双方都最优时能达到的不同分数。',
                )}
              </p>
              <MathLine
                zh={zh}
                compact
                label={tr(`Best score for ${mover} to move`, `轮到 ${mover} 时的最优分数`)}
                {...gameWork.minimax}
              />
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
              <MathLine
                zh={zh}
                compact
                label={tr('Fraction of board visits saved by pruning', '剪枝减少的局面访问比例')}
                {...gameWork.saved}
              />
              <h3>{t.mcts}</h3>
              <p>{t.mctsText}</p>
              <b>{t.games}</b>
              <Choice
                name={t.games}
                options={[20, 50, 200, 1000, 5000].map((n) => [n, big(n)] as const)}
                value={games}
                onChange={(v) => {
                  setGames(v);
                  watch(v);
                }}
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
              <GameTrace board={board} games={games} trial={trial} watch={watch} zh={zh} />
            </>
          )}
        </div>
      </section>
    </div>
  );
}

export default withReadyControls(SearchExplainer);

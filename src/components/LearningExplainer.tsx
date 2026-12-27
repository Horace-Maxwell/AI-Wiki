import { withReadyControls } from './withReadyControls';
import { useMemo, useState, useEffect, useRef } from 'react';
import {
  actionValue,
  active,
  clearBest,
  COLS,
  moves,
  newBandit,
  newLearner,
  readLayout,
  ROWS,
  solve,
  type LayoutName,
  type Rule,
  type Tile,
  type Try,
  type World,
} from '../lib/rl-lab';
import { show, showFine } from '../lib/lesson-math';
import { actionMath, tdMath, armMath } from '../lib/reward-equations';
import { MathLine } from './studio/MathLine';
import type { Locale } from '../lib/types';
import { Choice, Slider } from './lesson/kit';
import Plane from './Plane';
import '../styles/transformer-explainer.css';
import '../styles/explainers.css';

import {
  tools,
  rooms,
  modes,
  directions,
  square,
  replayRewards,
  validRewards,
  runOp,
  runArm,
  inspectArm,
  type LearningOp,
  type BanditOp,
  type Mode,
  type Tool,
} from '../lib/reward-study';
import { RewardGrid, SIZE } from './studio/RewardGrid';
import { MoveTable, SameTransition, ArmPointer, PairedLearning } from './studio/RewardSteps';
import { useLocaleCarry } from './studio/useLocaleCarry';
import {
  Play,
  Pause,
  ChevronLeft,
  ChevronRight,
  Settings2,
  BrickWall,
  Flame,
  Grid2X2,
  Sigma,
  Network,
  Waypoints,
} from 'lucide-react';
import '../styles/reward-study.css';
const mapIcons = { room: BrickWall, bridge: Flame, empty: Grid2X2 };
const modeIcons = { plan: Sigma, q: Network, sarsa: Waypoints };
const BLUE = 'var(--blue)';
const ORANGE = 'var(--rust)';
const armInk = [BLUE, ORANGE, 'var(--green)'];
const n2 = (v: number) => showFine(v, 2);

const pays = [0.3, 0.5, 0.7];

const copy = {
  en: {
    map: 'Map',
    maps: { room: 'Rooms', bridge: 'Beside the pits', empty: 'Open floor' } as Record<
      LayoutName,
      string
    >,
    mode: 'How to decide',
    modes: {
      plan: 'Plan with the map (value iteration)',
      q: 'Learn by trying (Q-learning)',
      sarsa: 'Learn by trying (SARSA)',
    } as Record<Mode, string>,
    says: {
      plan: 'The planner knows the map. Each sweep looks one step further into the future, using the previous estimates for every neighbour. Watch the effect of the goal spread one square at a time.',
      q: 'The rules are not known. The robot tries moves and keeps one number for each move in each square. After every step it nudges that number towards the reward it got plus the best it now expects from the next square.',
      sarsa:
        'SARSA uses the next action sampled by the robot, including exploratory moves. Near a pit, the risk of taking one wrong step can change what it learns.',
    } as Record<Mode, string>,
    tool: 'Press the map to',
    tools: {
      look: 'Look inside',
      wall: 'Wall',
      pit: 'Pit',
      goal: 'Goal',
      open: 'Clear',
      start: 'Move start',
    } as Record<Tool, string>,
    grid: 'The map with what is known so far',
    legendPlan:
      'The number is the current value. A white arrow marks a best action. A dot means a tie. The cyan outline marks your square. A ring marks the start. A flag or a red pit ends the try.',
    legendLearn:
      'Each square shows its largest estimate and a leading action. A dash means unvisited. Switch to four values to see each direction. A small dot in a wedge means untried. The dashed outline marks the last update.',
    slip: 'Chance of slipping sideways',
    step: 'Reward for every step',
    discount: 'Discount γ',
    discountNote:
      'A reward one step later counts γ times as much. At 0 only the next reward matters; at 1 later rewards count in full.',
    learnNote:
      'α is how far a number moves towards its target each time. ε is how often the robot ignores what it knows and tries any move.',
    ends: (g: string, p: string) =>
      `Reaching the goal gives ${g} more, falling into a pit ${p}. A slip goes left or right of the chosen direction. Running into a wall means staying put.`,
    sweeps: 'Sweeps done',
    one: 'One more sweep',
    all: 'Until it settles',
    zero: 'Start from zero',
    settled: (n: number) => `Largest change below 0.000001 after ${n} sweeps.`,
    endless:
      'The values still changed after 1,999 sweeps. An unreachable exit with a negative step reward and γ = 1 can cause this. Try lowering γ or clearing a route.',
    tied: 'several are equally good',
    inside: (r: number, c: number) => `Row ${r}, column ${c}`,
    dirs: ['Up', 'Right', 'Down', 'Left'],
    choose: 'Move',
    sum: 'For each place it may land: chance × (reward + γ × value there)',
    total: 'Value of this move',
    best: 'The square takes the value of its best move:',
    first: 'Before the first sweep every value is 0.',
    old: 'The values used are the ones from the sweep before.',
    closed: 'Nothing to decide here.',
    rate: 'Learning rate α',
    explore: 'Chance of a random move ε',
    do: ['One step', 'One try', '100 tries', '1,000 tries', 'Forget everything'],
    tries: 'Tries finished',
    last: 'The latest step',
    went: (d: string, r: string) => `It chose “${d.toLowerCase()}” and got ${r}.`,
    slid: 'It slipped sideways. A wall or the map edge can stop a slip.',
    random: 'The move was picked at random.',
    target: {
      q: 'Reward + γ × best number in the next square:',
      sarsa: 'Reward + γ × number of the move it will make next:',
    } as Record<Rule, string>,
    over: 'The try ended here, so there is nothing to add to the reward:',
    nudge: 'Old + α × (target − old):',
    nothing:
      'No step taken yet. Press “One step” a few times and watch one number change at a time.',
    curve: 'Total reward of each try, averaged over the last 50',
    compare: (a: string, b: string) =>
      `From the start, the best possible plan expects ${a} (with discount). The largest number this robot has learned for the start is ${b}.`,
    nodisc: 'The curve adds rewards without discount, so do not compare it with those two numbers.',
    bandit: 'Learning the choice itself',
    banditText:
      'The methods above learn how good each move is. A policy gradient learns the chances of choosing instead. Here are three slot machines that pay 1 or nothing. The program does not know how often each one pays.',
    arm: (i: number) => `Machine ${i + 1}`,
    pays: 'Pays',
    chance: 'Chance of choosing it',
    pulls: ['Pull once', 'Pull 100 times', 'Start again'],
    pulled: 'Pulls so far',
    history: 'Chance of choosing each machine after every pull',
    pref: 'Preference',
    pg: (i: number, won: number, base: string) =>
      `It chose machine ${i + 1} and got ${won}. The average before this was ${base}.`,
    formula:
      'Change of each preference = learning rate × (got − average) × (1 if chosen, otherwise 0, − its chance)',
    better: 'Better than average, so the chosen machine becomes more likely.',
    worse: 'Worse than average, so the chosen machine becomes less likely.',
    same: 'Exactly average, so nothing changes.',
    soft: 'Softmax turns the preferences into chances that add up to 1.',
    stuck:
      'It usually ends at the machine that pays most, but a high learning rate can make it commit to another one after a lucky start.',
  },
  zh: {
    map: '地图',
    maps: { room: '房间', bridge: '坑边的路', empty: '空地' } as Record<LayoutName, string>,
    mode: '怎样做决定',
    modes: {
      plan: '有地图，先算好（价值迭代）',
      q: '没地图，边试边学（Q 学习）',
      sarsa: '没地图，边试边学（SARSA）',
    } as Record<Mode, string>,
    says: {
      plan: '规划器知道地图。每扫一遍，利用邻格上一遍的估值再往前看一步。看看目标的影响怎样每次向外传一格。',
      q: '规则是不知道的。机器人边走边试，给每个格子的每个动作记一个数。每走一步，就把这个数朝“得到的奖励 + 下一格目前最好的预期”挪一点。',
      sarsa:
        'SARSA 使用机器人实际抽到的下一个动作，包括随机探索。靠近坑时，走错一步的风险就可能改变学到的策略。',
    } as Record<Mode, string>,
    tool: '点地图时',
    tools: {
      look: '查看格子',
      wall: '砌墙',
      pit: '挖坑',
      goal: '放目标',
      open: '清除',
      start: '移动起点',
    } as Record<Tool, string>,
    grid: '地图，以及目前知道的东西',
    legendPlan:
      '数字是当前价值，白箭头指向最优动作，圆点表示并列。青框是选中的格子，圆环是起点。到达旗帜或掉进红色的坑就结束。',
    legendLearn:
      '格子显示当前最大估值和领先的动作。短横表示还没来过。切到四个估值，查看各方向，三角区内的小点表示这个动作还没试过。虚线标出上次更新。',
    slip: '向两侧打滑的概率',
    step: '每走一步的奖励',
    discount: '折扣 γ',
    discountNote:
      '晚一步拿到的奖励，要乘以 γ 再算。γ 是 0 时只看眼前一步；是 1 时，以后的奖励一点不打折。',
    learnNote: 'α 是每次朝目标数挪多远。ε 是机器人有多常不管已知的经验，随便选一个动作。',
    ends: (g: string, p: string) =>
      `到达目标再得 ${g}，掉进坑里再得 ${p}。打滑时会走到所选方向的左边或右边。撞墙就留在原地。`,
    sweeps: '已扫几遍',
    one: '再扫一遍',
    all: '扫到稳定',
    zero: '从零开始',
    settled: (n: number) => `第 ${n} 遍时最大变化低于百万分之一。`,
    endless:
      '扫到第 1,999 遍，价值仍在变化。若每步扣分、γ = 1，有的格子又走不到终点，就可能出现这种情况。试着降低 γ，或清出一条路。',
    tied: '有几个一样好',
    inside: (r: number, c: number) => `第 ${r} 行第 ${c} 列`,
    dirs: ['向上', '向右', '向下', '向左'],
    choose: '动作',
    sum: '对每个可能到达的地方，算：概率 ×（奖励 + γ × 那里的价值）',
    total: '这个动作的价值',
    best: '格子的价值取最好的那个动作：',
    first: '第一遍之前，所有价值都是 0。',
    old: '这里用的是上一遍的价值。',
    closed: '这里不需要做决定。',
    rate: '学习率 α',
    explore: '随机乱走的概率 ε',
    do: ['走一步', '走完一次', '走 100 次', '走 1,000 次', '全部忘掉'],
    tries: '已走完几次',
    last: '最近的一步',
    went: (d: string, r: string) => `它选了“${d}”，得到 ${r}。`,
    slid: '这一步打滑了，墙或地图边缘会挡住侧滑。',
    random: '这个动作是随机选的。',
    target: {
      q: '奖励 + γ × 下一格里最大的数：',
      sarsa: '奖励 + γ × 下一步真正要走的那个动作的数：',
    } as Record<Rule, string>,
    over: '到这里就结束了，奖励后面没有别的要加：',
    nudge: '旧数 + α ×（目标数 − 旧数）：',
    nothing: '还没走。按几下“走一步”，看看每次只改一个数。',
    curve: '每次的奖励总和（最近 50 次的平均）',
    compare: (a: string, b: string) =>
      `从起点出发，最好的计划预计能得 ${a}（已算折扣）。这个机器人为起点学到的最大的数是 ${b}。`,
    nodisc: '曲线里的奖励是直接相加，没有打折扣，所以不要拿它和这两个数比。',
    bandit: '直接学“怎么选”',
    banditText:
      '上面的方法学的是每个动作有多好。策略梯度直接学选每个动作的概率。这里有三台老虎机，每次给 1 或什么也不给。程序不知道每台多久给一次。',
    arm: (i: number) => `${i + 1} 号机`,
    pays: '给 1 的概率',
    chance: '选它的概率',
    pulls: ['拉一次', '拉 100 次', '重新开始'],
    pulled: '已拉几次',
    history: '每拉一次之后，选每台机器的概率',
    pref: '偏好',
    pg: (i: number, won: number, base: string) =>
      `它选了 ${i + 1} 号机，得到 ${won}。这之前的平均是 ${base}。`,
    formula:
      '每个偏好的变化 = 学习率 ×（得到的 − 平均）×（被选中算 1，没选中算 0，再减去选它的概率）',
    better: '比平均好，所以被选中的机器以后更可能被选。',
    worse: '比平均差，所以被选中的机器以后更不可能被选。',
    same: '正好等于平均，所以什么都不变。',
    soft: 'Softmax 把偏好变成加起来等于 1 的概率。',
    stuck: '它通常会停在给得最多的那台，但学习率太高时，开头运气好就可能认定另一台。',
  },
};

const smooth = (values: readonly number[]) => {
  const out: number[] = [];
  let sum = 0;
  values.forEach((v, i) => {
    sum += v - (i >= 50 ? values[i - 50]! : 0);
    out.push(sum / Math.min(i + 1, 50));
  });
  const every = Math.max(1, Math.ceil(out.length / 200));
  return out.flatMap((value, i) => (i % every === 0 || i === out.length - 1 ? [{ value, i }] : []));
};

function LearningExplainer({ locale }: { locale: Locale }) {
  const t = copy[locale],
    zh = locale === 'zh',
    tr = (en: string, cn: string) => (zh ? cn : en);
  const [auto, play] = useState(false);
  const [showDetails, setDetails] = useState(false);
  const [armSeed, setArmSeed] = useState(1);
  const [armTime, setTime] = useState(-1);
  const [nextChoice, choose] = useState(-1);
  const ops = useRef<LearningOp[]>([]);
  const pulls = useRef<BanditOp[]>([]);
  const [layout, setLayout] = useState<LayoutName | undefined>('room');
  const [tiles, setTiles] = useState<Tile[]>(() => readLayout('room').tiles);
  const [start, setStart] = useState(() => readLayout('room').start);
  const [slip, setSlip] = useState(0.2);
  const [cost, setCost] = useState(-1);
  const [discount, setDiscount] = useState(0.9);
  const [mode, setMode] = useState<Mode>('plan');
  const [tool, setTool] = useState<Tool>('look');
  const [sweeps, setSweeps] = useState(3);
  const [looking, setLooking] = useState(25);
  const [dir, setDir] = useState(1);
  const [rate, setRate] = useState(0.2);
  const [explore, setExplore] = useState(0.2);
  const world = useMemo<World>(
    () => ({ tiles, start, slip, step: cost, goal: 10, pit: -10, discount }),
    [tiles, start, slip, cost, discount],
  );
  const history = useMemo(() => solve(world), [world]);
  const now = Math.min(sweeps, history.length - 1);
  const values = history[now]!;
  const previous = history[Math.max(0, now - 1)]!;

  const calm =
    Math.max(...history.at(-1)!.map((v, i) => Math.abs(v - (history.at(-2)?.[i] ?? v)))) < 1e-6;

  // The learner changes in place; the counter asks for a redraw.
  const [learner, setLearner] = useState(() => newLearner(world, start));
  const [last, setLast] = useState<Try & { rate: number }>();
  const [, redraw] = useState(0);
  const forget = (w: World = world) => {
    ops.current = [];
    play(false);
    choose(-1);
    setLearner(newLearner(w, w.start));
    setLast(undefined);
  };
  const change = (next: Partial<World>) => forget({ ...world, ...next });
  const go = (what: number) => {
    if (mode === 'plan') return;
    const op: LearningOp = [[0, 1, 100, 1000][what]!, rate, explore];
    ops.current.push(op);
    choose(-1);
    const transition = runOp(world, learner, mode, op);
    if (transition) {
      if (transition.done || transition.cutoff) play(false);
      setLooking(transition.s);
      setDir(transition.a);
    }
    setLast(transition);
    redraw((n) => n + 1);
  };
  const march = () => {
    if (mode === 'plan') {
      if (now < history.length - 1) setSweeps(now + 1);
      else play(false);
    } else go(0);
  };
  const tick = useRef(march);
  useEffect(() => {
    tick.current = march;
  });
  useEffect(() => {
    if (!auto) return;
    const hidden = () => {
      if (document.hidden) play(false);
    };
    document.addEventListener('visibilitychange', hidden);
    const timer = setInterval(
      () => {
        if (!document.hidden) tick.current();
      },
      mode === 'plan' ? 565 : 915,
    );
    return () => {
      clearInterval(timer);
      document.removeEventListener('visibilitychange', hidden);
    };
  }, [auto, mode]);

  const press = (s: number) => {
    play(false);
    if (tool === 'look') return setLooking(s);
    if (tool === 'start') {
      if (tiles[s] !== 'open') return;
      setStart(s);
      setLayout(undefined);
      return change({ start: s });
    }
    if (s === start) return;
    if (tiles[s] === tool) return;
    const next = tiles.map((v, i) => (i === s ? (tool as Tile) : v));
    setTiles(next);
    setLayout(undefined);
    change({ tiles: next });
  };
  const load = (name: LayoutName) => {
    const m = readLayout(name);
    setLayout(name);
    setTool('look');
    setTiles(m.tiles);
    setStart(m.start);
    setLooking(m.start);
    change(m);
  };

  const rewards = smooth(learner.returns);
  const low = Math.min(0, ...rewards.map((x) => x.value));
  const high = Math.max(10, ...rewards.map((x) => x.value));
  const curveY = (v: number) => (150 - ((v - low) / (high - low)) * 140).toFixed(1);
  const here = active(world, looking);

  const each = moves.map((_, a) => actionValue(world, previous, looking, a));

  const [bandit, setBandit] = useState(() => newBandit(3, 1));
  const [odds, setOdds] = useState(pays);
  const [speed, setSpeed] = useState(0.2);

  const restart = () => {
    const random = Math.round(bandit.random() * 1e6);
    setArmSeed(random);
    setBandit(newBandit(3, random));
    setTime(-1);
    pulls.current = [];
  };
  const pullMany = (n: number) => {
    const op: BanditOp = [n, speed];
    pulls.current.push(op);
    setTime(-1);
    runArm(bandit, odds, op);
    redraw((x) => x + 1);
  };
  useEffect(() => {
    const p = new URLSearchParams(location.search);
    const room = p.get('map') as LayoutName;
    const rule = p.get('mode') as Mode;
    if (rooms.includes(room)) load(room);
    else if (rule === 'q' || rule === 'sarsa') setLooking(start);
    if (modes.includes(rule)) setMode(rule);
  }, []);
  useLocaleCarry(
    'rewards',
    () => ({
      world,
      layout,
      mode,
      tool,
      sweeps: now,
      looking,
      dir,
      rate,
      explore,
      odds,
      speed,
      armSeed,
      armTime,
      nextChoice,
      showDetails,
      ops: ops.current,
      pulls: pulls.current,
    }),
    (s) => {
      if (!validRewards(s)) return;
      const { l, b, last } = replayRewards(s);
      setLayout(s.layout);
      setTiles(s.world.tiles);
      setStart(s.world.start);
      setSlip(s.world.slip);
      setCost(s.world.step);
      setDiscount(s.world.discount);
      setMode(s.mode);
      setTool(s.tool);
      setSweeps(s.sweeps);
      setLooking(s.looking);
      setDir(s.dir);
      setRate(s.rate);
      setExplore(s.explore);
      setOdds(s.odds);
      setSpeed(s.speed);
      setArmSeed(s.armSeed);
      setTime(s.armTime);
      setDetails(s.showDetails);
      choose(s.nextChoice);
      ops.current = s.ops;
      pulls.current = s.pulls;
      setLearner(l);
      setLast(last);
      setBandit(b);
    },
  );
  const turn = armTime === -1 ? bandit.pulls : armTime;
  const drawn = inspectArm(bandit, turn);
  const chances = bandit.history[turn]!;
  const every = Math.max(1, Math.ceil(bandit.history.length / 250));
  const shown = bandit.history
    .map((h, i) => ({ h, i }))
    .filter(({ i }) => i % every === 0 || i === bandit.history.length - 1);
  const plan =
    mode === 'plan' && here && now > 0
      ? actionMath(world, previous, looking, dir, each)
      : undefined;
  const td = last && mode !== 'plan' ? tdMath(mode, discount, last) : undefined;
  const played = drawn ? armMath(drawn) : undefined;
  return (
    <div className="tx rl-lab">
      <div className="rl-toolbar">
        <div className="tx-examples" role="group" aria-label={t.map}>
          {rooms.map((name) => {
            const Icon = mapIcons[name];
            return (
              <button
                key={name}
                type="button"
                aria-pressed={name === layout}
                onClick={() => {
                  load(name);
                  setTool('look');
                }}
              >
                <Icon />
                {t.maps[name]}
              </button>
            );
          })}
        </div>
        <div className="ex-steps" role="group" aria-label={t.mode}>
          {modes.map((m) => {
            const Icon = modeIcons[m];
            return (
              <button
                key={m}
                type="button"
                aria-pressed={m === mode}
                aria-label={t.modes[m]}
                onClick={() => {
                  if (m === mode) return;
                  setMode(m);
                  if (m !== 'plan') setLooking(start);
                  setTool('look');
                  forget();
                }}
              >
                <Icon />
                {m === 'plan'
                  ? tr('Value iteration', '价值迭代')
                  : m === 'q'
                    ? tr('Q-learning', 'Q 学习')
                    : 'SARSA'}
              </button>
            );
          })}
        </div>
      </div>
      <div className="ex-search">
        <div className="ex-side">
          <div className="rl-board">
            <div className="rl-pad">
              <Plane
                locale={locale}
                width={COLS * SIZE}
                height={ROWS * SIZE}
                steps={[COLS, ROWS]}
                className="ex-map-grid"
                label={t.grid}
                onPress={(x, y) => press(Math.floor(y * ROWS) * COLS + Math.floor(x * COLS))}
              >
                <RewardGrid
                  world={world}
                  mode={mode}
                  learner={learner}
                  last={last}
                  values={values}
                  previous={previous}
                  now={now}
                  looking={looking}
                  dir={dir}
                  all={showDetails}
                />
              </Plane>
            </div>
            <div className="rl-play">
              <button
                type="button"
                onClick={() => {
                  if (!auto && mode === 'plan' && now === history.length - 1) setSweeps(0);
                  play(!auto);
                }}
              >
                {auto ? (
                  <Pause size={19} fill="currentColor" />
                ) : (
                  <Play size={19} fill="currentColor" />
                )}
                {auto ? tr('Pause', '暂停') : tr('Play', '播放')}
              </button>
              {mode === 'plan' ? (
                <>
                  <button
                    aria-label={tr('Previous sweep', '上一遍')}
                    type="button"
                    disabled={!now}
                    onClick={() => {
                      play(false);
                      setSweeps(now - 1);
                    }}
                  >
                    <ChevronLeft />
                  </button>
                  <button
                    aria-label={tr('Next sweep', '下一遍')}
                    type="button"
                    disabled={now >= history.length - 1}
                    onClick={() => {
                      play(false);
                      march();
                    }}
                  >
                    <ChevronRight />
                  </button>
                  <input
                    type="range"
                    value={now}
                    min="0"
                    max={history.length - 1}
                    step="1"
                    aria-label={t.sweeps}
                    onChange={(e) => {
                      play(false);
                      setSweeps(e.target.valueAsNumber);
                    }}
                  />
                  <output>
                    {tr('Sweep', '遍数')} {now} / {history.length - 1}
                  </output>
                </>
              ) : (
                <>
                  <output>
                    {tr('Robot', '机器人')} ({square(learner.s)}) · {tr('Step', '步')}{' '}
                    {learner.steps}
                  </output>
                  <label>
                    <input
                      type="checkbox"
                      checked={showDetails}
                      onChange={(e) => setDetails(e.target.checked)}
                    />{' '}
                    {tr('Show all four values', '显示四个估值')}
                  </label>
                </>
              )}
            </div>
            <div className="rl-key">
              <span>
                <i />
                {tr('Start', '起点')}
              </span>
              <span>
                <i />
                {tr('Goal', '目标')}
              </span>
              <span>
                <i />
                {tr('Pit', '坑')}
              </span>
              <span>
                <i />
                {tr('Selected', '选中')}
              </span>
              {mode === 'plan' ? (
                <span>{tr('× Blocked', '× 被挡住')}</span>
              ) : (
                <span>{tr('– Unvisited', '– 没走过')}</span>
              )}
            </div>
          </div>
          <div className="rl-edits">
            <Choice
              name={t.tool}
              options={tools.map((x) => [x, t.tools[x]] as const)}
              value={tool}
              onChange={(v) => {
                setTool(v);
                play(false);
              }}
            />
            <p className="tx-note">
              {mode === 'plan' ? t.legendPlan : t.legendLearn} {t.ends('10', '−10')}
            </p>
          </div>
          <div className="rl-notes">
            <p>{t.says[mode]}</p>
            {mode === 'plan' ? (
              <p className="tx-note">
                {tr(
                  'At sweep k, the displayed value is the best expected discounted sum over the next k steps, stopping early at a flag or pit.',
                  '第 k 遍的估值表示未来 k 步能得到的最大期望折扣回报。到达旗帜或坑则提前结束。',
                )}
              </p>
            ) : (
              <p className="tx-note">
                {tr(
                  'Play pauses after one try. Its total is the sum of rewards. A timeout at step 200 resets the robot and still uses the next estimate for training.',
                  '播放一轮后自动暂停，回报按本轮得到的奖励求和。到第 200 步超时会把机器人送回起点，本步仍使用下一格的估值训练。',
                )}
              </p>
            )}
            <p className="tx-note">{t.discountNote}</p>
            {mode !== 'plan' && (
              <p className="tx-note">
                {t.learnNote}{' '}
                {tr(
                  'Changing the map, environment or learning rule resets this learner.',
                  '更改地图、环境或学习方法会重置这台机器人的经验。',
                )}
              </p>
            )}
          </div>
        </div>
        <div className="ex-side rl-opts">
          <section className="rl-options">
            <h3>
              <Settings2 size={21} />
              {tr('Environment', '环境设置')}
            </h3>
            <Slider
              name={t.slip}
              value={slip}
              min={0}
              max={0.6}
              step={0.1}
              digits={1}
              onChange={(v) => {
                setSlip(v);
                change({ slip: v });
              }}
            />
            <Slider
              name={t.step}
              value={cost}
              min={-4}
              max={0}
              step={0.5}
              digits={1}
              onChange={(v) => {
                setCost(v);
                change({ step: v });
              }}
            />
            <Slider
              name={t.discount}
              value={discount}
              min={0}
              max={1}
              step={0.05}
              digits={2}
              onChange={(v) => {
                setDiscount(v);
                change({ discount: v });
              }}
            />
          </section>
          {mode !== 'plan' && (
            <section className="rl-options">
              <Slider
                name={t.rate}
                value={rate}
                min={0.05}
                max={1}
                step={0.05}
                digits={2}
                onChange={(v) => {
                  play(false);
                  setRate(v);
                }}
              />
              <Slider
                name={t.explore}
                value={explore}
                min={0}
                max={1}
                step={0.05}
                digits={2}
                onChange={(v) => {
                  play(false);
                  setExplore(v);
                }}
              />
            </section>
          )}
          <MoveTable
            zh={zh}
            world={world}
            s={looking}
            dir={dir}
            set={setDir}
            values={mode === 'plan' ? each : learner.q[looking]!}
            dirs={t.dirs}
            tries={mode === 'plan' ? undefined : learner.tries[looking]}
            previous={previous}
            zero={now === 0}
          />
          {mode === 'plan' ? (
            <>
              <div className="tx-examples">
                <button
                  type="button"
                  className="tx-add"
                  disabled={now === history.length - 1}
                  onClick={() => {
                    play(false);
                    setSweeps(now + 1);
                  }}
                >
                  {t.one}
                </button>
                <button
                  type="button"
                  disabled={now === history.length - 1}
                  onClick={() => {
                    play(false);
                    setSweeps(history.length - 1);
                  }}
                >
                  {t.all}
                </button>
                <button
                  type="button"
                  disabled={!now}
                  onClick={() => {
                    play(false);
                    setSweeps(0);
                  }}
                >
                  {t.zero}
                </button>
              </div>
              <p className="tx-note">{calm ? t.settled(history.length - 1) : t.endless}</p>
            </>
          ) : (
            <>
              <div className="tx-examples">
                {t.do.map((label, i) => (
                  <button
                    key={label}
                    type="button"
                    className={i === 0 ? 'tx-add' : ''}
                    onClick={() => {
                      play(false);
                      if (i === 4) forget();
                      else go(i);
                    }}
                  >
                    {label}
                  </button>
                ))}
              </div>
              <p>
                {t.tries}: <b>{learner.returns.length.toLocaleString('en-US')}</b>
              </p>
            </>
          )}
        </div>
      </div>
      {mode === 'plan' ? (
        <section className="ex-side is-wide rl-work">
          <h2>{t.inside(Math.floor(looking / COLS) + 1, (looking % COLS) + 1)}</h2>
          {!here ? (
            <p>{t.closed}</p>
          ) : now === 0 ? (
            <p>{t.first}</p>
          ) : (
            <>
              <b>{t.choose}</b>
              <Choice
                name={t.choose}
                options={t.dirs.map((d, i) => [i, `${d} ${n2(each[i]!)}`] as const)}
                value={dir}
                onChange={setDir}
              />
              <p>
                {t.sum}. {t.old}
              </p>
              {plan && (
                <>
                  <p className="tx-note">
                    {tr(
                      'Each possible landing has a probability p and immediate reward r. Add the discounted value of that square from the previous sweep. At a terminal square, use zero for the future.',
                      '每个可能的落点有一个概率 p 和即时奖励 r。再加上上一轮算出的落点价值乘以折扣率。到达终点后，未来价值取零。',
                    )}
                  </p>
                  <div className="rl-branches">
                    {plan.partial.map((calc, i) => (
                      <MathLine
                        zh={zh}
                        compact
                        label={`${t.dirs[plan.branch[i]!.dir]} → (${square(plan.branch[i]!.to)})`}
                        key={i}
                        {...calc}
                      />
                    ))}
                  </div>
                  <MathLine
                    zh={zh}
                    compact
                    label={tr('Add the weighted outcomes', '加总各个落点的加权贡献')}
                    {...plan.sum}
                  />
                  <MathLine
                    zh={zh}
                    compact
                    label={tr('Choose among the four actions', '从四个动作里选最大值')}
                    {...plan.best}
                  />
                </>
              )}
              <p>
                {t.total}: <b>{n2(each[dir]!)}</b>
              </p>
              <p>
                {t.best} <b>{n2(Math.max(...each))}</b> (
                {clearBest(each) === undefined ? t.tied : t.dirs[clearBest(each)!]})
              </p>
            </>
          )}
        </section>
      ) : (
        <div className="ex-field rl-progress">
          <section className="ex-side">
            <h2>{t.last}</h2>
            {last ? (
              <>
                <p aria-live="polite">
                  {t.inside(Math.floor(last.s / COLS) + 1, (last.s % COLS) + 1)} →{' '}
                  {t.inside(Math.floor(last.to / COLS) + 1, (last.to % COLS) + 1)}
                  <br />
                  {t.went(t.dirs[last.a]!, n2(last.reward))} {last.explored && t.random}{' '}
                  {last.actual !== last.a && t.slid}
                </p>
                <p>
                  {tr('Sampled direction', '实际方向')} · {directions[last.actual]}{' '}
                  {t.dirs[last.actual]}
                  {last.s === last.to && tr(' · stayed put', ' · 原地不动')}
                </p>
                {last.cutoff && (
                  <p>
                    {tr(
                      'Step 200 reached the training limit. We keep the next-state estimate, then return the robot to the start.',
                      '第 200 步达到训练上限。这次仍用下一格的估值更新，随后把机器人放回起点。',
                    )}
                  </p>
                )}
                <p>{last.done ? t.over : t.target[mode]}</p>
                {td && (
                  <>
                    <MathLine
                      zh={zh}
                      compact
                      label={tr('Target for this move', '本步更新目标')}
                      {...td.target}
                    />
                    <MathLine
                      zh={zh}
                      compact
                      label={tr('Temporal difference error', '时序差分误差')}
                      {...td.error}
                    />
                  </>
                )}
                <p>{t.nudge}</p>
                {td && (
                  <MathLine
                    zh={zh}
                    compact
                    label={tr('New estimate for the intended action', '原计划动作的新估值')}
                    {...td.value}
                  />
                )}
                <SameTransition
                  last={last}
                  discount={discount}
                  nextChoice={nextChoice}
                  setChoice={choose}
                  dirs={t.dirs}
                  zh={zh}
                />
              </>
            ) : (
              <p>{t.nothing}</p>
            )}
          </section>
          <section className="ex-side">
            <PairedLearning zh={zh} world={world} rate={rate} explore={explore} />
            {rewards.length > 1 && (
              <>
                <b>{t.curve}</b>
                <p>
                  {tr('Latest running mean', '最新的滑动平均值')}{' '}
                  <strong>{n2(rewards.at(-1)!.value)}</strong>
                </p>
                <svg viewBox="0 0 460 160" className="ex-curve" role="img" aria-label={t.curve}>
                  <path d={`M44 ${curveY(0)}H455`} stroke="var(--line-strong)" />
                  {[low, high].map((v) => (
                    <text
                      key={v}
                      x="38"
                      y={Number(curveY(v)) + 5}
                      textAnchor="end"
                      fontSize="13"
                      fill="var(--muted)"
                    >
                      {show(v, 0)}
                    </text>
                  ))}
                  <path
                    d={`M${rewards.map(({ value, i }) => `${(44 + (411 * i) / (learner.returns.length - 1)).toFixed(1)} ${curveY(value)}`).join('L')}`}
                    fill="none"
                    stroke={BLUE}
                    strokeWidth="3"
                  />
                </svg>
                <p className="tx-note">
                  {calm && (
                    <>
                      {t.compare(n2(history.at(-1)![start]!), n2(Math.max(...learner.q[start]!)))}{' '}
                      {t.nodisc}
                    </>
                  )}
                </p>
              </>
            )}
          </section>
        </div>
      )}

      <section className="ex-field ex-bare">
        <div className="ex-side">
          <h2>{t.bandit}</h2>
          <p>{t.banditText}</p>
          {odds.map((p, i) => (
            <div key={i} className="ex-arm">
              <b style={{ color: armInk[i] }}>{t.arm(i)}</b>
              <Slider
                name={t.pays}
                value={p}
                min={0}
                max={1}
                step={0.05}
                digits={2}
                onChange={(v) => {
                  setOdds(odds.map((o, j) => (j === i ? v : o)));
                  restart();
                }}
              />
              <span>
                {t.chance}: <b>{(chances[i]! * 100).toFixed(0)}%</b>
              </span>
            </div>
          ))}
          <Slider
            name={t.rate}
            value={speed}
            min={0.05}
            max={2}
            step={0.05}
            digits={2}
            onChange={setSpeed}
          />
          <div className="tx-examples">
            <button type="button" className="tx-add" onClick={() => pullMany(1)}>
              {t.pulls[0]}
            </button>
            <button type="button" onClick={() => pullMany(100)}>
              {t.pulls[1]}
            </button>
            <button type="button" onClick={restart}>
              {t.pulls[2]}
            </button>
          </div>
        </div>
        <div className="ex-side">
          <p>
            {t.pulled}: <b>{bandit.pulls}</b>
          </p>
          <b>{t.history}</b>
          <svg viewBox="0 0 460 170" className="ex-curve" role="img" aria-label={t.history}>
            {[0, 0.5, 1].map((v) => (
              <g key={v}>
                <path d={`M44 ${160 - v * 150}H455`} stroke="var(--line)" />
                <text x="38" y={165 - v * 150} textAnchor="end" fontSize="13" fill="var(--muted)">
                  {v * 100}%
                </text>
              </g>
            ))}
            {shown.length > 1 && (
              <path
                className="rl-arm-time"
                d={`M${44 + 411 * (armTime === -1 ? 1 : armTime / bandit.pulls)} 8v152`}
                stroke="var(--ink)"
                strokeDasharray="3 3"
                strokeWidth={1.6}
              />
            )}
            {shown.length > 1 &&
              odds.map((_, arm) => (
                <path
                  key={arm}
                  d={`M${shown.map(({ h, i }) => `${(44 + (411 * i) / bandit.pulls).toFixed(1)} ${(160 - h[arm]! * 150).toFixed(1)}`).join('L')}`}
                  fill="none"
                  stroke={armInk[arm]}
                  strokeWidth="3"
                />
              ))}
          </svg>
          <ArmPointer zh={zh} pays={odds} lines={bandit.history} index={armTime} set={setTime} />
          {!turn && (
            <MathLine
              zh={zh}
              compact
              label={tr(
                'Before any pull, all three preferences are equal',
                '拉杆前，三台机器的偏好相同',
              )}
              rule={String.raw`z_1=z_2=z_3=0`}
              value={String.raw`p_i=\dfrac{e^0}{3e^0}=\dfrac13`}
            />
          )}
          {drawn && played && (
            <>
              <p aria-live="polite">{t.pg(drawn.arm, drawn.won, n2(drawn.base))}</p>
              <p>{drawn.won > drawn.base ? t.better : drawn.won < drawn.base ? t.worse : t.same}</p>
              <p className="tx-note">{t.formula}</p>
              <p className="tx-note">
                {tr(
                  `Pull ${turn} used learning rate ${n2(drawn.speed)}. The indicator I is 1 for the selected machine and 0 for the others. Move the timeline to inspect another pull without training again.`,
                  `第 ${turn} 次使用的学习率为 ${n2(drawn.speed)}。选中的机器指示值 I 为 1，其他为 0。拖动时间轴可以回看任意一次，不会重新训练。`,
                )}
              </p>
              <MathLine
                zh={zh}
                label={tr('Reward above the previous average', '奖励超过此前均值多少')}
                compact
                {...played.bias}
              />
              {played.prefs.map((eq, i) => (
                <MathLine key={i} zh={zh} compact label={t.arm(i)} {...eq} />
              ))}
              <MathLine
                zh={zh}
                compact
                label={tr('Chances for the next pull', '下一次选择的概率')}
                {...played.next}
              />
              <p className="tx-note">{t.soft}</p>
            </>
          )}
          <p className="tx-note">{t.stuck}</p>
        </div>
      </section>
    </div>
  );
}

export default withReadyControls(LearningExplainer);

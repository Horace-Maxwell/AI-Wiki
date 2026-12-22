import { useMemo, useState } from 'react';
import {
  actionValue,
  active,
  clearBest,
  land,
  COLS,
  ends,
  learn,
  moves,
  newBandit,
  newLearner,
  outcomes,
  pull,
  readLayout,
  ROWS,
  softmax,
  solve,
  tryStep,
  type LayoutName,
  type Rule,
  type Tile,
  type Try,
  type World,
} from '../lib/rl-lab';
import { show, showFine } from '../lib/lesson-math';
import type { Locale } from '../lib/types';
import { Choice, Slider } from './lesson/kit';
import Plane from './Plane';
import '../styles/transformer-explainer.css';
import '../styles/explainers.css';

type Mode = 'plan' | Rule;
type Tool = 'look' | 'wall' | 'pit' | 'goal' | 'open' | 'start';
const BLUE = 'var(--blue)';
const ORANGE = 'var(--rust)';
const armInk = [BLUE, ORANGE, 'var(--green)'];
const n2 = (v: number) => showFine(v, 2);
const par = (v: number) => (n2(v).startsWith('−') ? `(${n2(v)})` : n2(v));
const SIZE = 84;
/** The quarter of a square that belongs to each direction, and where its number goes. */
const wedge = [
  [`0,0 ${SIZE},0 42,42`, 42, 17],
  [`${SIZE},0 ${SIZE},${SIZE} 42,42`, 67, 47],
  [`0,${SIZE} ${SIZE},${SIZE} 42,42`, 42, 77],
  [`0,0 0,${SIZE} 42,42`, 17, 47],
] as const;
const turns = [0, 90, 180, 270];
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
      plan: 'The rules are known, so nothing has to be tried. Each square gets a value: the reward to expect in total from there when acting as well as possible, with later rewards counting less. Every sweep lets each square look one step ahead at its neighbours’ old values, so news of the goal spreads by one square per sweep.',
      q: 'The rules are not known. The robot tries moves and keeps one number for each move in each square. After every step it nudges that number towards the reward it got plus the best it now expects from the next square.',
      sarsa:
        'Like Q-learning, with one difference: it looks at the move it will really make next, including random ones, not at the best one. So it learns to keep clear of places where a random move would hurt.',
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
      'The number is the value of a square, the arrow its best move. A dot means several moves are equally good so far. Green is the goal, orange a pit: both end the try. The ring is the start.',
    legendLearn:
      'Each square has four numbers, one for each move. Blue is above zero, orange below, no colour still unknown. The round dot is the robot.',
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
    settled: (n: number) => `It settles after ${n} sweeps.`,
    endless:
      'It never settles: from some squares no ending can be reached, so the cost keeps growing. Lower γ or open a way to the goal.',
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
    slid: 'The floor was slippery, so it slid sideways.',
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
      plan: '规则都已知道，所以不用去试。每个格子有一个价值：从这里出发，每步都做得最好，预计总共能拿到多少奖励（越晚拿到的算得越少）。每扫一遍，每个格子就往前看一步，参考邻居上一遍的价值，所以目标的消息每遍向外传一格。',
      q: '规则是不知道的。机器人边走边试，给每个格子的每个动作记一个数。每走一步，就把这个数朝“得到的奖励 + 下一格目前最好的预期”挪一点。',
      sarsa:
        '和 Q 学习几乎一样，只有一处不同：它看的是自己下一步真正要走的动作（可能是随机的），而不是最好的动作。所以它会学着离“随机走一步就出事”的地方远一点。',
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
      '数字是格子的价值，箭头是最好的动作，圆点表示目前有几个动作一样好。绿色是目标，橙色是坑，走到哪个都会结束。圆环是起点。',
    legendLearn:
      '每个格子有四个数，每个动作一个。蓝色大于零，橙色小于零，没有颜色是还不知道。圆点是机器人。',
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
    settled: (n: number) => `扫 ${n} 遍后稳定。`,
    endless:
      '它不会稳定：有的格子走不到任何终点，代价会一直累加。把 γ 调小，或打开一条通往目标的路。',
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
    slid: '地面打滑，它滑到了旁边。',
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
  return out.filter((_, i) => i % every === 0 || i === out.length - 1);
};

export default function LearningExplainer({ locale }: { locale: Locale }) {
  const t = copy[locale];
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
    setLearner(newLearner(w, w.start));
    setLast(undefined);
  };
  const change = (next: Partial<World>) => forget({ ...world, ...next });
  const go = (what: number) => {
    const rule = mode as Rule;
    if (what === 0) setLast({ ...tryStep(world, learner, start, rule, rate, explore), rate });
    else {
      learn(world, learner, start, rule, rate, explore, [0, 1, 100, 1000][what]!);
      setLast(undefined);
    }
    redraw((n) => n + 1);
  };
  const press = (s: number) => {
    if (tool === 'look') return setLooking(s);
    if (tool === 'start') {
      if (tiles[s] !== 'open') return;
      setStart(s);
      setLayout(undefined);
      return change({ start: s });
    }
    if (s === start) return;
    const next = tiles.map((v, i) => (i === s ? (tool as Tile) : v));
    setTiles(next);
    setLayout(undefined);
    change({ tiles: next });
  };
  const load = (name: LayoutName) => {
    const m = readLayout(name);
    setLayout(name);
    setTiles(m.tiles);
    setStart(m.start);
    setLooking(m.start);
    change(m);
  };
  const top = Math.max(1, ...(mode === 'plan' ? values : learner.q.flat()).map(Math.abs));
  const shade = (v: number) => ({
    fill: v >= 0 ? BLUE : ORANGE,
    fillOpacity: ((Math.abs(v) / top) * 0.55).toFixed(3),
  });
  const rewards = smooth(learner.returns);
  const low = Math.min(0, ...rewards);
  const high = Math.max(10, ...rewards);
  const curveY = (v: number) => (150 - ((v - low) / (high - low)) * 140).toFixed(1);
  const here = active(world, looking);
  const parts = here ? outcomes(world, looking, dir) : [];
  const each = moves.map((_, a) => actionValue(world, previous, looking, a));

  const [bandit, setBandit] = useState(() => newBandit(3, 1));
  const [odds, setOdds] = useState(pays);
  const [speed, setSpeed] = useState(0.2);
  const [drawn, setDrawn] = useState<ReturnType<typeof pull> & { speed: number }>();
  const restart = () => {
    setBandit(newBandit(3, Math.round(bandit.random() * 1e6)));
    setDrawn(undefined);
  };
  const pullMany = (n: number) => {
    let r: ReturnType<typeof pull>;
    for (let i = 0; i < n; i++) r = pull(bandit, odds, speed);
    setDrawn({ ...r!, speed });
    redraw((x) => x + 1);
  };
  const chances = softmax(bandit.prefs);
  const every = Math.max(1, Math.ceil(bandit.history.length / 250));
  const shown = bandit.history.filter((_, i) => i % every === 0 || i === bandit.history.length - 1);

  return (
    <div className="tx">
      <div className="tx-examples" role="group" aria-label={t.map}>
        {(Object.keys(t.maps) as LayoutName[]).map((name) => (
          <button
            key={name}
            type="button"
            aria-pressed={name === layout}
            onClick={() => load(name)}
          >
            {t.maps[name]}
          </button>
        ))}
      </div>
      <div className="ex-steps" role="group" aria-label={t.mode}>
        {(Object.keys(t.modes) as Mode[]).map((m) => (
          <button
            key={m}
            type="button"
            aria-pressed={m === mode}
            onClick={() => {
              setMode(m);
              setTool(m === 'plan' ? 'look' : 'wall');
              forget();
            }}
          >
            {t.modes[m]}
          </button>
        ))}
      </div>
      <p className="ex-task">{t.says[mode]}</p>
      <div className="ex-search">
        <div className="ex-side">
          <Plane
            locale={locale}
            width={COLS * SIZE}
            height={ROWS * SIZE}
            steps={[COLS, ROWS]}
            className="ex-map-grid"
            label={t.grid}
            onPress={(x, y) => press(Math.floor(y * ROWS) * COLS + Math.floor(x * COLS))}
          >
            {tiles.map((tile, s) => {
              const v = values[s]!;
              const best = clearBest(moves.map((_, a) => actionValue(world, previous, s, a)));
              return (
                <g
                  key={s}
                  transform={`translate(${(s % COLS) * SIZE} ${Math.floor(s / COLS) * SIZE})`}
                >
                  <rect
                    width={SIZE}
                    height={SIZE}
                    fill={
                      tile === 'wall'
                        ? 'var(--wall)'
                        : tile === 'goal'
                          ? 'var(--green)'
                          : tile === 'pit'
                            ? ORANGE
                            : 'var(--paper)'
                    }
                  />
                  {active(world, s) && mode === 'plan' && (
                    <>
                      <rect width={SIZE} height={SIZE} {...shade(v)} />
                      <text
                        x="42"
                        y="36"
                        textAnchor="middle"
                        fontSize="19"
                        fontWeight="600"
                        fill="var(--ink)"
                      >
                        {n2(v)}
                      </text>
                      {now > 0 && (
                        <path
                          d={
                            best === undefined
                              ? 'M-3 0a3 3 0 1 0 6 0a3 3 0 1 0 -6 0'
                              : 'M0 11V-9M-7 -3L0 -11L7 -3'
                          }
                          transform={`translate(42 60) rotate(${turns[best ?? 0]})`}
                          stroke="var(--ink)"
                          strokeWidth="3"
                          fill="none"
                        />
                      )}
                    </>
                  )}
                  {active(world, s) &&
                    mode !== 'plan' &&
                    wedge.map(([points, x, y], a) => {
                      const q = learner.q[s]![a]!;
                      return (
                        <g key={a}>
                          <polygon points={points} stroke="var(--line)" {...shade(q)} />
                          {q !== 0 && (
                            <text x={x} y={y} textAnchor="middle" fontSize="14" fill="var(--ink)">
                              {show(q, 1)}
                            </text>
                          )}
                        </g>
                      );
                    })}
                  {(tile === 'goal' || tile === 'pit') && (
                    <text
                      x="42"
                      y="49"
                      textAnchor="middle"
                      fontSize="20"
                      fontWeight="700"
                      fill="var(--on-fill)"
                    >
                      {tile === 'goal' ? '+10' : '−10'}
                    </text>
                  )}
                  <rect width={SIZE} height={SIZE} fill="none" stroke="var(--line-strong)" />
                  {s === start && (
                    <circle
                      cx="12"
                      cy="12"
                      r="7"
                      fill="var(--paper)"
                      stroke="var(--ink)"
                      strokeWidth="3"
                    />
                  )}
                  {mode !== 'plan' && s === learner.s && (
                    <circle
                      cx="42"
                      cy="42"
                      r="11"
                      fill="var(--ink)"
                      stroke="var(--paper)"
                      strokeWidth="2"
                    />
                  )}
                  {mode === 'plan' && s === looking && (
                    <rect
                      x="2.5"
                      y="2.5"
                      width={SIZE - 5}
                      height={SIZE - 5}
                      fill="none"
                      stroke="var(--yellow)"
                      strokeWidth="5"
                    />
                  )}
                </g>
              );
            })}
          </Plane>
          <p className="tx-note">
            {mode === 'plan' ? t.legendPlan : t.legendLearn} {t.ends('10', '−10')}
          </p>
          <b>{t.tool}</b>
          <Choice
            name={t.tool}
            options={(Object.keys(t.tools) as Tool[])
              .filter((x) => x !== 'look' || mode === 'plan')
              .map((x) => [x, t.tools[x]] as const)}
            value={tool}
            onChange={setTool}
          />
        </div>
        <div className="ex-side">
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
          <p className="tx-note">{t.discountNote}</p>
          {mode === 'plan' ? (
            <>
              <Slider
                name={t.sweeps}
                value={now}
                min={0}
                max={history.length - 1}
                step={1}
                digits={0}
                onChange={setSweeps}
              />
              <div className="tx-examples">
                <button
                  type="button"
                  className="tx-add"
                  disabled={now === history.length - 1}
                  onClick={() => setSweeps(now + 1)}
                >
                  {t.one}
                </button>
                <button
                  type="button"
                  disabled={now === history.length - 1}
                  onClick={() => setSweeps(Infinity)}
                >
                  {t.all}
                </button>
                <button type="button" disabled={!now} onClick={() => setSweeps(0)}>
                  {t.zero}
                </button>
              </div>
              <p className="tx-note">{calm ? t.settled(history.length - 1) : t.endless}</p>
            </>
          ) : (
            <>
              <Slider
                name={t.rate}
                value={rate}
                min={0.05}
                max={1}
                step={0.05}
                digits={2}
                onChange={setRate}
              />
              <Slider
                name={t.explore}
                value={explore}
                min={0}
                max={1}
                step={0.05}
                digits={2}
                onChange={setExplore}
              />
              <p className="tx-note">{t.learnNote}</p>
              <div className="tx-examples">
                {t.do.map((label, i) => (
                  <button
                    key={label}
                    type="button"
                    className={i === 0 ? 'tx-add' : ''}
                    onClick={() => (i === 4 ? forget() : go(i))}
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
        <section className="ex-side is-wide">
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
              <ul className="ex-rows">
                {parts.map((o) => (
                  <li key={o.dir} className="ex-math">
                    {t.dirs[o.dir]}: {n2(o.chance)} × ({par(o.reward)} + {n2(discount)} ×{' '}
                    {par(ends(world, o.to) ? 0 : previous[o.to]!)}) ={' '}
                    {n2(
                      o.chance * (o.reward + discount * (ends(world, o.to) ? 0 : previous[o.to]!)),
                    )}
                  </li>
                ))}
              </ul>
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
        <div className="ex-field">
          <section className="ex-side">
            <h2>{t.last}</h2>
            {last ? (
              <>
                <p aria-live="polite">
                  {t.inside(Math.floor(last.s / COLS) + 1, (last.s % COLS) + 1)} →{' '}
                  {t.inside(Math.floor(last.to / COLS) + 1, (last.to % COLS) + 1)}
                  <br />
                  {t.went(t.dirs[last.a]!, n2(last.reward))} {last.explored && t.random}{' '}
                  {last.to !== land(world, last.s, last.a) && t.slid}
                </p>
                <p>{last.done ? t.over : t.target[mode]}</p>
                <p className="ex-math">
                  {last.done ? (
                    <b>{n2(last.target)}</b>
                  ) : (
                    <>
                      {par(last.reward)} + {n2(discount)} ×{' '}
                      {par(discount ? (last.target - last.reward) / discount : 0)} ={' '}
                      <b>{n2(last.target)}</b>
                    </>
                  )}
                </p>
                <p>{t.nudge}</p>
                <p className="ex-math">
                  {par(last.before)} + {n2(last.rate)} × ({par(last.target)} − {par(last.before)}) ={' '}
                  <b>{n2(last.after)}</b>
                </p>
              </>
            ) : (
              <p>{t.nothing}</p>
            )}
          </section>
          <section className="ex-side">
            {rewards.length > 1 && (
              <>
                <b>{t.curve}</b>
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
                    d={`M${rewards.map((v, i) => `${(44 + (411 * i) / (rewards.length - 1)).toFixed(1)} ${curveY(v)}`).join('L')}`}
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
            {shown.length > 1 &&
              odds.map((_, arm) => (
                <path
                  key={arm}
                  d={`M${shown.map((h, i) => `${(44 + (411 * i) / (shown.length - 1)).toFixed(1)} ${(160 - h[arm]! * 150).toFixed(1)}`).join('L')}`}
                  fill="none"
                  stroke={armInk[arm]}
                  strokeWidth="3"
                />
              ))}
          </svg>
          {drawn && (
            <>
              <p aria-live="polite">{t.pg(drawn.arm, drawn.won, n2(drawn.base))}</p>
              <p>{drawn.won > drawn.base ? t.better : drawn.won < drawn.base ? t.worse : t.same}</p>
              <p className="tx-note">{t.formula}</p>
              <ul className="ex-rows">
                {drawn.before.map((z, i) => (
                  <li key={i} className="ex-math">
                    {t.arm(i)}: {par(z)} + {n2(drawn.speed)} × ({drawn.won} − {n2(drawn.base)}) × (
                    {i === drawn.arm ? 1 : 0} − {n2(drawn.chances[i]!)}) ={' '}
                    <b>{n2(drawn.after[i]!)}</b>
                  </li>
                ))}
              </ul>
              <p className="tx-note">{t.soft}</p>
            </>
          )}
          <p className="tx-note">{t.stuck}</p>
        </div>
      </section>
    </div>
  );
}

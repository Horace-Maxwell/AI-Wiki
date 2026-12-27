import { withReadyControls } from './withReadyControls';
import { useMemo, useState, useEffect } from 'react';
import {
  beliefs,
  bestStory,
  fits,
  follow,
  garden,
  sample,
  update,
  worlds,
  type Chain,
  type Seen,
} from '../lib/chance-lab';
import { showFine } from '../lib/lesson-math';
import { bayesMath, gardenMath, weatherMath } from '../lib/chance-equations';
import { MathLine } from './studio/MathLine';
import type { Locale } from '../lib/types';
import { Choice, Slider } from './lesson/kit';
import '../styles/transformer-explainer.css';
import '../styles/explainers.css';
import { Population, Posterior, Evidence, Sequences } from './studio/ChanceViews';
import { useLocaleCarry } from './studio/useLocaleCarry';
import {
  displayChance,
  cohort,
  gardenChanges,
  weatherTrace,
  scenarios,
  readSession,
} from '../lib/chance-study';
import {
  ChartNoAxesCombined,
  Network,
  Umbrella,
  SlidersHorizontal,
  Play,
  RotateCcw,
} from 'lucide-react';
import '../styles/chance-study.css';

const BLUE = 'var(--blue)';
const ORANGE = 'var(--rust)';
const INK = 'var(--ink)';
const pct = (v: number | undefined) => {
  if (v === undefined) return '–';
  if (v > 0 && v < 1e-6) return '< 0.0001%';
  if (v > 0.9995 && v < 1) return '> 99.9%';
  return `${showFine(v * 100, (v > 0 && v < 0.0995) || (v > 0.99 && v < 1) ? 1 : 0)}%`;
};
const n3 = (v: number) => displayChance(v, 3);
const spots = [
  [250, 62],
  [95, 178],
  [190, 300],
  [405, 178],
] as const;

const copy = {
  en: {
    parts: [
      'One test: Bayes’ rule',
      'Several causes: a Bayesian network',
      'A chain in time: a hidden Markov model',
    ],
    intro: [
      'With these fictional numbers, a reliable-looking test can produce many false alarms. Move the starting chance and watch the two groups change.',
      'Some things cause others. Say what you have seen, and the other chances may change with it, forwards and backwards along the arrows. Sometimes they do not: once you know it rained, the street tells you nothing more about the sprinkler.',
      'Someone works in a room without windows and wants to know the weather. All they see is whether a visitor carries an umbrella. Each day’s weather depends on the day before, so one umbrella can say something about the other days too.',
    ],
    before: 'How common the illness is',
    hit: 'Ill people the test finds',
    alarm: 'Healthy people it wrongly calls ill',
    result: 'Test result',
    results: ['Positive', 'Negative'],
    crowd: 'A thousand people, sorted by health and test result',
    groups: ['ill, positive', 'ill, negative', 'healthy, positive', 'healthy, negative'],
    crowdNote:
      'One dot per person. First round the group sizes, then round the positive counts within each group. Very small expected counts can disappear from the picture.',
    count: (a: string, b: string, r: string) =>
      `Of the people whose test is ${r}, about ${a} are ill and ${b} are healthy.`,
    positive: 'positive',
    negative: 'negative',
    impossible: 'With these numbers this result can never happen.',
    rule: 'The same with chances',
    ruleText:
      'Multiply each group’s starting share by its chance of this result. Divide the first product by the sum of both products.',
    again: 'Use this as the new starting chance (a second test)',
    againNote:
      'This update assumes the two results are independent given the true condition. Repeating a measurement with the same hidden error can exaggerate the evidence.',
    start: 'Back to the start',
    was: (v: string) => `The previous test left a ${v} chance. Use it as the new starting point.`,
    net: 'The network: press an item to say whether you have seen it',
    items: ['It rained', 'Sprinkler was on', 'Lawn is wet', 'Street is wet'],
    states: ['not known', 'yes', 'no'],
    given: 'What you know',
    nothing: 'Nothing yet. These are the chances before looking.',
    tries: ['Look outside: the lawn is wet', 'The street is wet too', 'Forget everything'],
    explain:
      'With the original tables, a wet lawn makes both causes more likely. If the street is wet as well, rain alone can explain everything, so the sprinkler becomes less likely again. This is called explaining away.',
    worlds: 'All sixteen possible worlds',
    worldsText:
      'The chance of one world is the product of one number per item. Cross out the worlds that do not fit what you know. An item’s chance is the sum of the worlds where it is true, divided by the sum of all that are left.',
    world: 'chance',
    sumOf: (i: string) => `Chance of “${i}”`,
    ask: 'Work out',
    never: 'With these numbers that can never happen.',
    table: 'Change the table of',
    when: (p: string[], on: boolean[]) =>
      p.length ? p.map((x, i) => `${x}: ${on[i] ? 'yes' : 'no'}`).join(', ') : 'Always',
    samples: 'The same by sampling',
    samplesText:
      'With many items there are far too many worlds to list. A simple way out: make up worlds at random, keep those that fit, and count.',
    draws: 'Worlds to make up',
    kept: (k: string, n: string) => `${k} of ${n} fit.`,
    exact: 'Exact',
    sampled: 'Sampled',
    redraw: 'Make up new ones',
    stay: 'Chance that the weather stays the same',
    dry: 'Umbrella on a dry day',
    rainy: 'Umbrella on a rainy day',
    first: 'Chance of rain on day 1',
    days: 'Press a day to change what was seen',
    umbrella: ['no umbrella', 'umbrella', 'nobody came'],
    day: (n: number) => `Day ${n}`,
    chart: 'Chance of rain on each day',
    now: 'Using only the days up to then',
    later: 'Looking back, using all days',
    story: 'Most likely weather as one story',
    sky: ['dry', 'rain'],
    inside: (n: number) => `Day ${n} worked out`,
    predict:
      'First guess from the day before: chance it was dry × chance of a change + chance it rained × chance of staying',
    predictFirst: 'Day 1 has no day before, so it starts at',
    correct: 'Then weigh both kinds of weather by how well they explain what was seen:',
    correctNone: 'Nobody came, so the guess stays as it is.',
    scaled: 'Divide by the sum so that both add up to 1. Chance of rain:',
    back: (v: string) =>
      `Looking back with all days known, it becomes ${v}. Later umbrellas can say something about earlier days.`,
    storyNote: (p: string) =>
      `This one sequence of weather, together with exactly what was seen, has a chance of ${p}. It is found by remembering only the best way into each day’s weather (the Viterbi method). The most likely story need not match the most likely weather of each day taken alone.`,
  },
  zh: {
    parts: ['一次检测：贝叶斯定理', '好几个原因：贝叶斯网络', '随时间的链：隐马尔可夫模型'],
    intro: [
      '在这个虚构例子里，看似准确的检测也可能有很多误报。调整初始概率，看两组人数怎样变化。',
      '有的事会引起别的事。说出你看到了什么，其他事的概率也可能跟着变，顺着箭头、逆着箭头都行。有时也不变：已经知道下过雨，街道湿不湿就不再透露洒水器的任何消息。',
      '有个人在没有窗户的房间里上班，想知道外面的天气，却只能看到来访的人带没带伞。每天的天气都和前一天有关，所以一把伞也可能透露另外几天的消息。',
    ],
    before: '这种病有多常见',
    hit: '病人里能查出多少',
    alarm: '健康人里误报多少',
    result: '检测结果',
    results: ['阳性', '阴性'],
    crowd: '一千个人，按是否患病和检测结果分开',
    groups: ['有病，阳性', '有病，阴性', '健康，阳性', '健康，阴性'],
    crowdNote:
      '一人一个点。先把两组人数取整，再将每组中的阳性人数取整。很小的期望人数在图中可能看不到。',
    count: (a: string, b: string, r: string) => `检测为${r}的人里，大约 ${a} 人有病，${b} 人健康。`,
    positive: '阳性',
    negative: '阴性',
    impossible: '按这些数，这个结果不可能出现。',
    rule: '用概率算，是同一回事',
    ruleText:
      '把有病和无病两组各自的占比，乘以该组出现这个检测结果的概率。用第一组的乘积除以两组乘积之和。',
    again: '把它当作新的起点（再做一次检测）',
    againNote:
      '这样更新假设，给定真实健康状态后，两次结果相互独立。若同一隐藏误差反复出现，会夸大证据的分量。',
    start: '回到最初',
    was: (v: string) => `现在的起点是 ${v}，也就是前面几次检测之后剩下的概率。`,
    net: '网络：点一个方框，说明你看到了什么',
    items: ['下过雨', '洒水器开过', '草坪是湿的', '街道是湿的'],
    states: ['不知道', '是', '否'],
    given: '你已经知道的',
    nothing: '还什么都不知道。这些是看之前的概率。',
    tries: ['往外看：草坪是湿的', '街道也是湿的', '全部忘掉'],
    explain:
      '按最初的表，草坪湿了，两个原因的可能性都变大。如果街道也湿了，光是下雨就能解释一切，洒水器的可能性又会降下来。这叫“解释消除”。',
    worlds: '全部十六种可能的情况',
    worldsText:
      '一种情况的概率，是每件事各出一个数，全部乘起来。先划掉和你知道的不符的情况。某件事的概率，等于它为真的那些情况之和，除以剩下所有情况之和。',
    world: '概率',
    sumOf: (i: string) => `“${i}”的概率`,
    ask: '算哪一个',
    never: '按这些数，这不可能发生。',
    table: '修改这张表',
    when: (p: string[], on: boolean[]) =>
      p.length ? p.map((x, i) => `${x}：${on[i] ? '是' : '否'}`).join('，') : '任何时候',
    samples: '用抽样来算',
    samplesText:
      '事情一多，可能的情况就多得列不完。一个简单的办法：随机编出很多情况，留下相符的，再数一数。',
    draws: '编出多少种情况',
    kept: (k: string, n: string) => `${n} 种里有 ${k} 种相符。`,
    exact: '精确',
    sampled: '抽样',
    redraw: '重新编一批',
    stay: '天气保持不变的概率',
    dry: '晴天带伞的概率',
    rainy: '雨天带伞的概率',
    first: '第 1 天下雨的概率',
    days: '点某一天，改变看到的东西',
    umbrella: ['没带伞', '带了伞', '没人来'],
    day: (n: number) => `第 ${n} 天`,
    chart: '每天下雨的概率',
    now: '只用到当天为止的信息',
    later: '事后回头看，用上所有天',
    story: '整段天气最可能的样子',
    sky: ['晴', '雨'],
    inside: (n: number) => `第 ${n} 天是怎样算的`,
    predict: '先根据前一天猜：前一天晴的概率 × 变天的概率 + 前一天下雨的概率 × 不变的概率',
    predictFirst: '第 1 天没有前一天，所以从这个数开始：',
    correct: '再看两种天气各自多能解释看到的东西，按这个加权：',
    correctNone: '没人来，所以猜测保持不变。',
    scaled: '除以两者之和，让它们加起来等于 1。下雨的概率：',
    back: (v: string) =>
      `知道所有天之后再回头看，它变成 ${v}。后面几天的伞，也可能透露前面几天的消息。`,
    storyNote: (p: string) =>
      `这一段天气，加上正好看到这些东西，概率是 ${p}。做法是对每天的每种天气，只记住走到那里的最好一条路（维特比算法）。整段最可能的天气，不一定等于每天各自最可能的天气。`,
  },
};

function ChanceExplainer({ locale }: { locale: Locale }) {
  const t = copy[locale],
    zh = locale === 'zh',
    tr = (en: string, cn: string) => (zh ? cn : en);
  const [auto, play] = useState(false);
  const [part, setPart] = useState(0);

  const [before, setBefore] = useState(0.01);
  const [hit, setHit] = useState(0.9);
  const [alarm, setAlarm] = useState(0.1);
  const [positive, setPositive] = useState(true);
  const [tests, setTests] = useState(0);
  const check = { before, hit, alarm };
  const r = update(check, positive);
  const c = cohort(check, positive),
    groups = c.groups;
  const [stage, go] = useState(0);
  const [filter, limit] = useState(false);
  const reset = () => {
    setBefore(0.01);
    setHit(0.9);
    setAlarm(0.1);
    setPositive(true);
    setTests(0);
    go(0);
  };
  const [net, setNet] = useState(garden);
  const [seen, setSeen] = useState<Seen>([undefined, undefined, true, undefined]);
  const [ask, setAsk] = useState(1);
  const [draws, setDraws] = useState(200);
  const [seed, setSeed] = useState(1);
  const all = useMemo(() => worlds(net).sort((a, b) => b.chance - a.chance), [net]);
  const belief = useMemo(() => beliefs(net, seen), [net, seen]);
  const drawn = useMemo(() => sample(net, seen, draws, seed), [net, seen, draws, seed]);
  const told = seen.some((s) => s !== undefined);
  const cycle = (i: number) =>
    setSeen(seen.map((s, j) => (j === i ? (s === undefined ? true : s ? false : undefined) : s)));
  const join = locale === 'zh' ? '，' : ', ';

  const [chain, setChain] = useState<Chain>({ first: 0.5, stay: 0.7, umbrella: [0.2, 0.9] });
  const [days, setDays] = useState<(boolean | undefined)[]>([
    true,
    true,
    false,
    true,
    undefined,
    false,
    false,
  ]);
  const [day, setDay] = useState(3);
  const path = useMemo(() => follow(chain, days), [chain, days]);
  const story = useMemo(() => bestStory(chain, days), [chain, days]);
  const trace = weatherTrace(chain, days);
  const changes = gardenChanges(net, seen, ask);
  const resultMath = bayesMath(check, positive);
  const evidenceMath = gardenMath(belief.all, belief.yes[ask]);
  const weather = weatherMath(chain, days, day, path);
  useEffect(() => {
    const page = new URLSearchParams(location.search);
    const key = scenarios.indexOf(page.get('model') ?? '');
    if (key >= 0) setPart(key);
    if (page.get('week') === 'split') {
      setDays([false, true, false, true, false, false, false]);
      setDay(1);
      setPart(2);
    }
  }, []);
  useLocaleCarry(
    'chance',
    () => ({
      part,
      before,
      hit,
      alarm,
      positive,
      tests,
      stage,
      net,
      seen,
      ask,
      draws,
      seed,
      chain,
      days,
      day,
      filter,
    }),
    (raw) => {
      const v = readSession(raw);
      if (!v) return;
      setPart(v.part);
      setBefore(v.before);
      setHit(v.hit);
      setAlarm(v.alarm);
      setPositive(v.positive);
      setTests(v.tests);
      go(v.stage);
      setNet(v.net);
      setSeen(v.seen);
      setAsk(v.ask);
      setDraws(v.draws);
      setSeed(v.seed);
      setChain(v.chain);
      setDays(v.days);
      setDay(v.day);
      limit(v.filter);
    },
  );
  useEffect(() => {
    if (!auto) return;
    if (day === days.length - 1 || document.hidden) return play(false);
    const freeze = () => {
      if (document.hidden) play(false);
    };
    const timer = setTimeout(() => {
      if (!document.hidden) setDay(day + 1);
    }, 2100);
    document.addEventListener('visibilitychange', freeze);
    return () => {
      clearTimeout(timer);
      document.removeEventListener('visibilitychange', freeze);
    };
  }, [auto, day, days]);
  const visit = (i: number) => {
    setDay(i);
    play(false);
  };
  const X = (i: number) => 92 + i * 88;
  const Y = (v: number) => Number((180 - v * 150).toFixed(1));

  return (
    <div className="tx pr-lab">
      <div className="ex-steps" role="group">
        {t.parts.map((name, i) => (
          <button
            key={name}
            type="button"
            aria-label={name}
            aria-pressed={i === part}
            onClick={() => {
              play(false);
              setPart(i);
            }}
          >
            {
              [<ChartNoAxesCombined key="bayes" />, <Network key="net" />, <Umbrella key="days" />][
                i
              ]
            }
            {
              [
                tr('Bayes’ rule', '贝叶斯定理'),
                tr('Bayesian network', '贝叶斯网络'),
                tr('Hidden Markov model', '隐马尔可夫模型'),
              ][i]
            }
          </button>
        ))}
      </div>
      {part !== 0 && <p className="ex-task">{t.intro[part]}</p>}

      {part === 0 && (
        <div className="ex-field">
          <div className="ex-side">
            <Population
              c={c}
              names={t.groups}
              positive={positive}
              label={t.crowd}
              stage={stage}
              go={go}
              zh={zh}
            />
            <p className="tx-note">{t.crowdNote}</p>
            <p>{t.intro[0]}</p>
          </div>
          <div className="ex-side pr-side">
            <Posterior c={c} zh={zh} positive={positive} fmt={pct} />
            <div className="pr-check">
              <h3>
                <SlidersHorizontal size={20} />
                {tr('Test settings', '检测设定')}
              </h3>
              <Slider
                name={t.before}
                value={before}
                min={0}
                max={1}
                step={0.005}
                digits={3}
                onChange={(v) => {
                  setBefore(v);
                  setTests(0);
                }}
              />
              <Slider
                name={t.hit}
                value={hit}
                min={0}
                max={1}
                step={0.01}
                digits={2}
                onChange={setHit}
              />
              <Slider
                name={t.alarm}
                value={alarm}
                min={0}
                max={1}
                step={0.01}
                digits={2}
                onChange={setAlarm}
              />
              <b>{t.result}</b>
              <Choice
                name={t.result}
                options={t.results.map((x, i) => [i, x] as const)}
                value={positive ? 0 : 1}
                onChange={(v) => {
                  setPositive(v === 0);
                  go(1);
                }}
              />
            </div>
            {tests > 0 && (
              <p>
                <b>
                  {tr('Test ', '第 ')}
                  {tests + 1}
                  {tr('. ', ' 次检测。')}
                </b>
                {t.was(pct(before))}
              </p>
            )}
            {r.after === undefined ? (
              <button type="button" onClick={reset}>
                {t.start}
              </button>
            ) : (
              <>
                {c.selected > 0 && (
                  <p>
                    {t.count(
                      String(positive ? groups[0] : groups[1]),
                      String(positive ? groups[2] : groups[3]),
                      positive ? t.positive : t.negative,
                    )}
                  </p>
                )}

                <b>{t.rule}</b>
                <p className="tx-note">{t.ruleText}</p>
                {resultMath && (
                  <>
                    <p className="tx-note">
                      {tr(
                        'H means the condition is present. A and B count the shares of the whole population with this result, first with the condition, then without it.',
                        'H 表示有病。A 和 B 分别表示得到该结果的患病者和健康者各占总人群的比例。',
                      )}
                    </p>
                    <MathLine
                      zh={zh}
                      compact
                      label={tr('Two ways to get this result', '得到该结果的两组人')}
                      {...resultMath.contributions}
                    />
                    <MathLine
                      zh={zh}
                      compact
                      label={tr('Among those with this result', '只看得到这个结果的人')}
                      {...resultMath.share}
                    />
                  </>
                )}
                <div className="tx-examples">
                  <button
                    type="button"
                    className="tx-add"
                    onClick={() => {
                      setBefore(r.after!);
                      setTests(tests + 1);
                    }}
                  >
                    {tests > 0 ? tr('Apply one more test', '再做一次检测') : t.again}
                  </button>
                  <button type="button" onClick={reset}>
                    {t.start}
                  </button>
                </div>
                <p className="tx-note">{t.againNote}</p>
              </>
            )}
          </div>
        </div>
      )}

      {part === 1 && (
        <>
          <div className="ex-field">
            <div className="ex-side">
              <div className="ex-causes">
                <div className="pr-net-title">{tr('Garden model', '花园模型')}</div>
                <svg viewBox="0 0 500 350" aria-hidden="true">
                  <defs>
                    <marker
                      id="ex-tip"
                      viewBox="0 0 10 10"
                      refX="9"
                      refY="5"
                      markerWidth="7"
                      markerHeight="7"
                      orient="auto"
                    >
                      <path d="M0 0L10 5L0 10Z" fill="#65edff" />
                    </marker>
                  </defs>
                  {net.flatMap((item, i) =>
                    item.parents.map((p) => {
                      const [x1, y1] = spots[p]!;
                      const [x2, y2] = spots[i]!;
                      const d = Math.hypot(x2 - x1, y2 - y1);
                      const trim = 42;
                      return (
                        <path
                          key={`${p}${i}`}
                          d={`M${(x1 + ((x2 - x1) * 36) / d).toFixed(1)} ${(y1 + ((y2 - y1) * 36) / d).toFixed(1)}L${(x2 - ((x2 - x1) * trim) / d).toFixed(1)} ${(y2 - ((y2 - y1) * trim) / d).toFixed(1)}`}
                          stroke="#65edff"
                          strokeWidth="2.5"
                          markerEnd="url(#ex-tip)"
                        />
                      );
                    }),
                  )}
                </svg>
                {net.map((item, i) => (
                  <button
                    key={item.id}
                    type="button"
                    className={seen[i] === undefined ? '' : 'is-seen'}
                    style={{ left: `${spots[i]![0] / 5}%`, top: `${spots[i]![1] / 3.5}%` }}
                    onClick={() => cycle(i)}
                  >
                    <span>{t.items[i]}</span>
                    <b>
                      {seen[i] === undefined
                        ? pct(belief.yes[i])
                        : seen[i]
                          ? t.states[1]
                          : t.states[2]}
                    </b>
                    <i style={{ width: `${((belief.yes[i] ?? 0) * 100).toFixed(1)}%` }} />
                  </button>
                ))}
              </div>
              <p className="tx-note">{t.net}</p>
              {told && belief.all > 0 && (
                <Evidence
                  title={t.items[ask]!}
                  items={t.items.map((title, i) =>
                    seen[i] === undefined ? '' : title + ' · ' + t.states[seen[i] ? 1 : 2],
                  )}
                  zh={zh}
                  result={changes}
                />
              )}
              <button
                type="button"
                onClick={() => {
                  setNet(garden());
                  setSeen([undefined, undefined, true, undefined]);
                  setAsk(1);
                  setSeed(1);
                  setDraws(200);
                  limit(false);
                }}
              >
                {tr('Restore original network', '恢复原始网络')}
              </button>
            </div>
            <div className="ex-side">
              <div className="tx-examples">
                {t.tries.map((x, i) => (
                  <button
                    key={x}
                    type="button"
                    onClick={() =>
                      setSeen(
                        i === 2
                          ? [undefined, undefined, undefined, undefined]
                          : [undefined, undefined, true, i ? true : undefined],
                      )
                    }
                  >
                    {x}
                  </button>
                ))}
              </div>
              <p aria-live="polite">
                {t.given}:{' '}
                {told
                  ? seen
                      .flatMap((s, i) =>
                        s === undefined ? [] : [`${t.items[i]} (${s ? t.states[1] : t.states[2]})`],
                      )
                      .join(join)
                  : t.nothing}
              </p>
              <p>{t.explain}</p>
              <b>{t.ask}</b>
              <Choice
                name={t.ask}
                options={t.items.map((x, i) => [i, x] as const)}
                value={ask}
                onChange={setAsk}
              />
              {evidenceMath ? (
                <>
                  <p>
                    {tr(
                      'E is everything you observed. Add the probabilities of all matching rows for the denominator. For the numerator, keep just the rows where the chosen event Q is also true.',
                      'E 代表已知的全部证据。分母加总符合证据的所有行。分子只加其中所选事件 Q 也为真的行。',
                    )}
                  </p>
                  <MathLine zh={zh} compact label={t.sumOf(t.items[ask]!)} {...evidenceMath} />
                  <p>
                    {t.sumOf(t.items[ask]!)} <b>{pct(belief.yes[ask])}</b>
                  </p>
                </>
              ) : (
                <p>{t.never}</p>
              )}
              <h3>{t.table}</h3>
              <b>{t.items[ask]}</b>
              {net[ask]!.table.map((p, row) => {
                const item = net[ask]!;
                const on = item.parents.map(
                  (_, k) => ((row >> (item.parents.length - 1 - k)) & 1) === 1,
                );
                return (
                  <Slider
                    key={`${ask}${row}`}
                    name={t.when(
                      item.parents.map((x) => t.items[x]!),
                      on,
                    )}
                    value={p}
                    min={0}
                    max={1}
                    step={0.01}
                    digits={2}
                    onChange={(v) =>
                      setNet(
                        net.map((x, i) =>
                          i === ask
                            ? { ...x, table: x.table.map((q, j) => (j === row ? v : q)) }
                            : x,
                        ),
                      )
                    }
                  />
                );
              })}
            </div>
          </div>
          <section className="ex-side is-wide">
            <h2>{t.worlds}</h2>
            <p>{t.worldsText}</p>
            <label className="ex-tick">
              <input type="checkbox" checked={filter} onChange={(e) => limit(e.target.checked)} />
              {tr('Only show worlds that match', '只显示符合观察的组合')} ·{' '}
              {all.filter((r) => fits(r.world, seen)).length} / 16
            </label>
            <div className="ex-table ex-worlds">
              <table>
                <thead>
                  <tr>
                    {t.items.map((x) => (
                      <th key={x} scope="col">
                        {x}
                      </th>
                    ))}
                    <th scope="col">{t.world}</th>
                  </tr>
                </thead>
                <tbody>
                  {all
                    .filter((r) => !filter || fits(r.world, seen))
                    .map(({ world, factors, chance }) => (
                      <tr
                        key={world.join()}
                        className={`${fits(world, seen) ? '' : 'is-out'} ${fits(world, seen) && world[ask] ? 'is-on' : ''}`}
                      >
                        {world.map((w, i) => (
                          <td key={i}>
                            {w ? t.states[1] : t.states[2]}{' '}
                            <small>{showFine(factors[i]!, 2)}</small>
                          </td>
                        ))}
                        <td>
                          <b>{showFine(chance, 4)}</b>
                        </td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          </section>
          <section className="ex-side is-wide">
            <h2>{t.samples}</h2>
            <p>{t.samplesText}</p>
            <b>{t.draws}</b>
            <Choice
              name={t.draws}
              options={[20, 200, 2000, 20000].map((n) => [n, n.toLocaleString('en-US')] as const)}
              value={draws}
              onChange={setDraws}
            />
            <p>
              {t.kept(drawn.kept.toLocaleString('en-US'), draws.toLocaleString('en-US'))}{' '}
              <button type="button" onClick={() => setSeed(seed + 1)}>
                {t.redraw}
              </button>
            </p>
            <div
              className="pr-sample"
              role="img"
              aria-label={t.kept(String(drawn.kept), String(draws))}
            >
              <i style={{ width: (100 * drawn.kept) / draws + '%' }} />
            </div>
            {!drawn.kept && (
              <p>
                {tr(
                  'No sample survived. A missing estimate is different from a probability of zero.',
                  '没有样本留下。无法估计，并不代表概率为零。',
                )}
              </p>
            )}
            <div className="ex-table">
              <table>
                <thead>
                  <tr>
                    <td />
                    {t.items.map((x) => (
                      <th key={x} scope="col">
                        {x}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {(
                    [
                      [t.exact, belief.yes],
                      [t.sampled, drawn.yes],
                    ] as const
                  ).map(([name, row]) => (
                    <tr key={name}>
                      <th scope="row">{name}</th>
                      {row.map((v, i) => (
                        <td key={i}>{pct(v)}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </>
      )}

      {part === 2 && (
        <>
          <div className="pr-week">
            <button
              type="button"
              className="tx-add"
              onClick={() => {
                if (!auto && day === 6) setDay(0);
                play(!auto);
              }}
            >
              <Play size={18} />
              {auto ? tr('Pause week', '暂停') : tr('Play week', '逐日播放')}
            </button>
            <button
              type="button"
              onClick={() => {
                setChain({ first: 0.5, stay: 0.7, umbrella: [0.2, 0.9] });
                setDays([false, true, false, true, false, false, false]);
                visit(1);
              }}
            >
              {tr('Find a disagreement', '看看两种猜法不一致的情况')}
            </button>
            <button
              type="button"
              onClick={() => {
                setChain({ first: 0.5, stay: 0.7, umbrella: [0.2, 0.9] });
                setDays([true, true, false, true, undefined, false, false]);
                visit(3);
              }}
            >
              <RotateCcw size={18} />
              {tr('Original week', '还原本周')}
            </button>
            <p className="tx-note">
              {t.days}
              <span className="pr-day-note">
                {' '}
                · {t.day(day + 1)} — {t.umbrella[days[day] === undefined ? 2 : days[day] ? 1 : 0]}
              </span>
            </p>
          </div>
          <div className="ex-days">
            {days.map((d, i) => (
              <button
                key={i}
                type="button"
                data-day={i === day}
                className={d === undefined ? 'is-none' : d ? 'is-umbrella' : ''}
                aria-label={`${t.day(i + 1)}: ${t.umbrella[d === undefined ? 2 : d ? 1 : 0]}`}
                onClick={() => {
                  visit(i);
                  setDays(
                    days.map((x, j) =>
                      j === i ? (x === undefined ? false : x ? undefined : true) : x,
                    ),
                  );
                }}
              >
                <small>{t.day(i + 1)}</small>
                <strong>{i + 1}</strong>
                <svg viewBox="0 0 40 40" aria-hidden="true">
                  {d === undefined ? (
                    <path d="M12 20h16" stroke="var(--faint)" strokeWidth="4" />
                  ) : d ? (
                    <>
                      <path d="M4 20a16 15 0 0 1 32 0Z" fill={BLUE} />
                      <path d="M20 20v12a4 4 0 0 0 8 0" fill="none" stroke={INK} strokeWidth="3" />
                    </>
                  ) : (
                    <path d="M11 11l18 18M29 11l-18 18" stroke={ORANGE} strokeWidth="4" />
                  )}
                </svg>
                <span>{t.umbrella[d === undefined ? 2 : d ? 1 : 0]}</span>
              </button>
            ))}
          </div>
          <div className="ex-field">
            <div className="ex-side">
              <div className="pr-weather">
                <b>
                  {t.chart} · {t.day(day + 1)}
                </b>
                <svg
                  viewBox="0 0 680 270"
                  className="ex-curve ex-weather"
                  role="img"
                  aria-label={t.chart}
                >
                  <rect
                    x={X(day) - 39}
                    y="14"
                    width="78"
                    height="248"
                    fill="#39dcff"
                    opacity=".19"
                    rx="9"
                  />
                  {[0, 0.5, 1].map((v) => (
                    <g key={v}>
                      <path d={`M48 ${Y(v)}H672`} stroke="var(--line)" />
                      <text x="42" y={Y(v) + 6} textAnchor="end" fontSize="17" fill="var(--muted)">
                        {v * 100}%
                      </text>
                    </g>
                  ))}
                  {(
                    [
                      [path.now, '#ffc95b', '7 6'],
                      [path.later, '#49edff', undefined],
                    ] as const
                  ).map(([list, ink, dash]) => (
                    <g key={ink}>
                      <path
                        d={`M${list.map((v, i) => `${X(i)} ${Y(v[1])}`).join('L')}`}
                        fill="none"
                        stroke={ink}
                        strokeWidth="4"
                        strokeDasharray={dash}
                      />
                      {list.map((v, i) => (
                        <circle key={i} cx={X(i)} cy={Y(v[1])} r={i === day ? 9 : 6} fill={ink} />
                      ))}
                    </g>
                  ))}
                  {days.map((_, i) => (
                    <text
                      key={i}
                      x={X(i)}
                      y="206"
                      textAnchor="middle"
                      fontSize="17"
                      fill="var(--muted)"
                    >
                      {i + 1}
                    </text>
                  ))}
                  {story.story.map((s, i) => (
                    <g key={i}>
                      <rect
                        x={X(i) - 38}
                        y="222"
                        width="76"
                        height="34"
                        fill={s ? 'var(--blue-soft)' : 'var(--orange-soft)'}
                        stroke={i === day ? INK : 'none'}
                        strokeWidth="2"
                      />
                      <text
                        x={X(i)}
                        y="245"
                        textAnchor="middle"
                        fontSize="18"
                        fontWeight="600"
                        fill={INK}
                      >
                        {t.sky[s]}
                      </text>
                    </g>
                  ))}
                </svg>
                <ul className="ex-votes">
                  <li>
                    <i style={{ background: '#ffc95b' }} /> {t.now}
                  </li>
                  <li>
                    <i style={{ background: '#49edff' }} /> {t.later}
                  </li>
                </ul>
                <div className="pr-stages">
                  {[tr('Predicted', '预测'), tr('Filtered', '滤波'), tr('Smoothed', '平滑')].map(
                    (label, i) => (
                      <span key={label}>
                        {label}
                        <b>{pct([path.guess, path.now, path.later][i]![day]![1])}</b>
                      </span>
                    ),
                  )}
                </div>
              </div>
              <p className="tx-note">
                <b>{t.story}</b>: {t.storyNote(displayChance(story.chance, 4))}
              </p>
              <Slider
                name={t.stay}
                value={chain.stay}
                min={0.05}
                max={0.95}
                step={0.05}
                digits={2}
                onChange={(v) => setChain({ ...chain, stay: v })}
              />
              <Slider
                name={t.dry}
                value={chain.umbrella[0]}
                min={0.05}
                max={0.95}
                step={0.05}
                digits={2}
                onChange={(v) => setChain({ ...chain, umbrella: [v, chain.umbrella[1]] })}
              />
              <Slider
                name={t.rainy}
                value={chain.umbrella[1]}
                min={0.05}
                max={0.95}
                step={0.05}
                digits={2}
                onChange={(v) => setChain({ ...chain, umbrella: [chain.umbrella[0], v] })}
              />
              <Slider
                name={t.first}
                value={chain.first}
                min={0.05}
                max={0.95}
                step={0.05}
                digits={2}
                onChange={(v) => setChain({ ...chain, first: v })}
              />
            </div>
            <div className="ex-side">
              <h2>{t.inside(day + 1)}</h2>
              <Choice
                name={t.inside(day + 1)}
                options={days.map((_, i) => [i, String(i + 1)] as const)}
                value={day}
                onChange={visit}
              />
              {day === 0 ? (
                <p>
                  {t.predictFirst} <b>{n3(chain.first)}</b>
                </p>
              ) : (
                <>
                  <p>{t.predict}</p>
                  <p className="tx-note">
                    {tr(
                      'Here p is the chance of rain after the previous observation, s the chance of unchanged weather and q the new forecast.',
                      'p 是结合上一次观察后的下雨概率，s 是天气不变的概率，q 是本次的新预测。',
                    )}
                  </p>
                </>
              )}
              <MathLine
                zh={zh}
                compact
                label={tr('Before observing today', '看到今天的证据前')}
                {...weather.forecast}
              />
              {days[day] === undefined ? (
                <p>
                  {t.correctNone}{' '}
                  {tr(
                    'We use a likelihood of 1 for both weather states.',
                    '两种天气的似然都取 1。',
                  )}
                </p>
              ) : (
                <>
                  <p>{t.correct}</p>
                  <p className="tx-note">
                    {tr(
                      'R means rain, D means dry. Each likelihood ℓ is the chance of today’s observation in that weather. The two weights w still need to be divided by their sum.',
                      'R 表示下雨，D 表示晴天。似然 ℓ 指对应天气下出现今天这条观察的概率。两个权重 w 还要除以它们的总和。',
                    )}
                  </p>
                  <MathLine
                    zh={zh}
                    compact
                    label={tr('Weight each possibility', '给两种天气加权')}
                    {...weather.weigh}
                  />
                  <p>
                    {t.scaled} <b>{n3(path.now[day]![1])}</b>
                  </p>
                </>
              )}
              <MathLine
                zh={zh}
                compact
                label={tr('After observing today', '计入今天的证据后')}
                {...weather.normalize}
              />
              {day < days.length - 1 && (
                <>
                  <p>{t.back(n3(path.later[day]![1]))}</p>
                  <details className="pr-smoothing">
                    <summary>
                      {tr('How later observations change this day', '以后的观察怎样改变今天的判断')}
                    </summary>
                    <p>
                      {tr(
                        'Each β is the probability of all later observations given today’s weather. Start with 1 on the last day, then work backward. At each step, add the contributions of the two possible next states, weighted by their transition and observation probabilities.',
                        'β 表示给定今天天气时，随后全部证据出现的概率。最后一天没有后续证据，先取 1，再逐日倒推。下一天可能晴，也可能雨，两种情形分别乘上转移概率和观察概率后相加。',
                      )}
                    </p>
                    <MathLine
                      zh={zh}
                      compact
                      label={tr('Rain given the whole week', '结合整周证据的下雨概率')}
                      {...weather.later}
                    />
                  </details>
                </>
              )}
              <Sequences zh={zh} trace={trace} sky={t.sky} at={day} go={visit} />
            </div>
          </div>
        </>
      )}
    </div>
  );
}

export default withReadyControls(ChanceExplainer);

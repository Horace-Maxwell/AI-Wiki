import { useEffect, useMemo, useState } from 'react';
import {
  curve,
  descend,
  dots,
  error,
  fit,
  hidden,
  KEEP,
  KEEP2,
  KEEP_RMS,
  lands,
  middles,
  walkers,
  type LandName,
  type Plan,
  type Point,
  type Squeeze,
  type Walker,
} from '../lib/descent-lab';
import { show, showFine } from '../lib/lesson-math';
import type { Locale } from '../lib/types';
import { Choice, Slider } from './lesson/kit';
import Plane from './Plane';
import '../styles/transformer-explainer.css';
import '../styles/explainers.css';

const BOX = 480;
const CELLS = 60;
const INK = 'var(--ink)';
const ink: Record<Walker, string> = {
  sgd: 'var(--ink)',
  momentum: 'var(--blue)',
  nesterov: 'var(--purple)',
  adagrad: 'var(--green)',
  rmsprop: 'var(--gold)',
  adam: 'var(--rust)',
};
const n3 = (v: number) =>
  Math.abs(v) >= 1e4
    ? `${v < 0 ? '−' : ''}${Math.abs(v).toExponential(1).replace('e+', '×10^')}`
    : showFine(v, 3);
const par = (v: number) => (n3(v).startsWith('−') ? `(${n3(v)})` : n3(v));
const rates = [0.01, 0.03, 0.1, 0.3, 1];
const STEPS = 120;

const copy = {
  en: {
    land: 'Landscape',
    lands: {
      valley: 'Narrow valley',
      bend: 'Curved gorge',
      saddle: 'Saddle',
      bowls: 'Two hollows',
    } as Record<LandName, string>,
    landSays: {
      valley:
        'Twenty times steeper up and down than left and right. A rate that suits one direction is wrong for the other.',
      bend: 'The floor of the gorge is nearly flat and curves round to the lowest point.',
      saddle:
        'In the middle the ground is flat, but it is not the lowest point: it goes up one way and down the other.',
      bowls: 'A small hollow lies on the way to the deep one. Who gets stuck?',
    } as Record<LandName, string>,
    names: {
      sgd: 'Gradient descent',
      momentum: 'Momentum',
      nesterov: 'Nesterov',
      adagrad: 'Adagrad',
      rmsprop: 'RMSProp',
      adam: 'Adam',
    } as Record<Walker, string>,
    says: {
      sgd: 'Takes the slope as it is: step = −rate × slope.',
      momentum: `Keeps ${KEEP} of its earlier speed and adds the new slope. Slopes that keep changing sign partly cancel, and steady directions get faster. But the speed can also carry it past the floor, so it may swing back and forth.`,
      nesterov:
        'Like momentum, but steps as if it had already moved on with that speed, so it brakes a little earlier.',
      adagrad:
        'Adds up all squared slopes and divides by the root of the sum. Steep directions get a smaller rate, so steep and gentle directions move at a similar pace. The sum only grows, so the rate keeps falling.',
      rmsprop: `Does the same with a running average of squared slopes (${KEEP_RMS} old, ${showFine(1 - KEEP_RMS, 1)} new), so it can speed up again.`,
      adam: 'Combines the two: a running average of slopes, divided by the root of a running average of squared slopes. Both are corrected for starting at zero.',
    } as Record<Walker, string>,
    map: 'Seen from above: darker is lower. The star marks the lowest point (there can be two). Press anywhere to start there.',
    show: 'Show on the map',
    look: 'Work out the steps of',
    rate: 'Learning rate',
    plan: 'Schedule',
    plans: { same: 'Constant', fall: 'Falling (cosine)', warm: 'Warm-up, then falling' } as Record<
      Plan,
      string
    >,
    noise: 'Noise in the slope',
    noiseNote:
      'In real training the slope comes from a small batch of examples, so it is always a little off.',
    step: 'Step',
    play: 'Play',
    pause: 'Pause',
    table: ['Method', 'Height now', 'Distance to the lowest point'],
    now: (n: number) => `Step ${n} worked out`,
    dirs: ['Left–right', 'Up–down'],
    slope: 'Slope here',
    noisy: 'noise included',
    speed: 'Speed',
    sum: 'Sum of squares',
    avg: 'Average slope',
    avg2: 'Average square',
    fixed: 'Corrected',
    move: 'Move',
    lost: 'It has run off the map: the rate is too high for this landscape.',
    away: 'gone',
    fair: 'All methods use the same learning rate here, so this is not a ranking: in practice each has its own best rate.',
    height: 'Height at each step',
    reg: 'Keeping weights small',
    regText:
      'Getting the error down is only half the job. This curve is built from 15 bumps, each with its own weight, and has only a few noisy dots to learn from. With nothing to hold it back, it chases the noise. Adding a price for large weights keeps it calm.',
    kind: 'Price on weights',
    kinds: {
      none: 'None',
      square: 'Squares (L2, ridge)',
      absolute: 'Absolute values (L1, lasso)',
    } as Record<Squeeze, string>,
    kindSays: {
      none: 'Only the error on the dots counts.',
      square:
        'Price = strength × sum of squared weights. Large weights are pulled down, so the weights get smaller overall, but almost never exactly zero.',
      absolute:
        'Price = strength × sum of weights without their signs. With enough strength, some weights become exactly zero, which switches off their bumps. With too much, all of them do.',
    } as Record<Squeeze, string>,
    strength: 'Strength',
    level: 'Strength level (each step is about 3 times stronger)',
    count: 'Dots to learn from',
    dotNoise: 'Noise in the dots',
    fresh: 'Other dots',
    plot: 'Dots, the fitted curve (blue) and the true curve behind the dots (dashed)',
    trained: 'Error on the dots (average of the squared gaps)',
    tested: 'Error against the true curve',
    weights: 'The 15 weights',
    off: (n: number) => `${n} of 15 weights are exactly zero.`,
    biggest: (v: string) => `Largest weight, ignoring signs: ${v}.`,
    decay:
      'In plain gradient descent, the L2 price amounts to shrinking every weight a little at each step. That is why it is also called weight decay. With Adam the two are not the same; AdamW does the shrinking separately.',
    best: 'Too little and it chases noise, too much and it cannot bend. In real work the true curve is unknown, so the strength is chosen with held-back data.',
  },
  zh: {
    land: '地形',
    lands: { valley: '窄谷', bend: '弯曲的峡谷', saddle: '鞍点', bowls: '两个坑' } as Record<
      LandName,
      string
    >,
    landSays: {
      valley: '上下方向比左右方向陡二十倍。适合一个方向的学习率，放到另一个方向就不合适。',
      bend: '峡谷底部几乎是平的，弯弯曲曲地通向最低点。',
      saddle: '正中间是平的，但不是最低点：往一个方向是上坡，往另一个方向是下坡。',
      bowls: '去深坑的路上有一个小坑。谁会卡住？',
    } as Record<LandName, string>,
    names: {
      sgd: '梯度下降',
      momentum: '动量',
      nesterov: 'Nesterov',
      adagrad: 'Adagrad',
      rmsprop: 'RMSProp',
      adam: 'Adam',
    } as Record<Walker, string>,
    says: {
      sgd: '直接用坡度：移动 = −学习率 × 坡度。',
      momentum: `保留之前速度的 ${KEEP} 倍，再加上新的坡度。方向来回变的坡度会抵消一部分，方向一致时越走越快。但速度也可能让它冲过谷底，来回摆动。`,
      nesterov: '和动量相似，但当作自己已经按这个速度往前走了一段再迈步，所以会早一点刹车。',
      adagrad:
        '把所有坡度的平方加起来，再除以总和的平方根。陡的方向学习率变小，所以陡和缓的方向走得差不多快。总和只增不减，所以学习率越来越小。',
      rmsprop: `做法相同，但用的是坡度平方的滑动平均（旧的占 ${KEEP_RMS}，新的占 ${showFine(1 - KEEP_RMS, 1)}），所以还能重新加快。`,
      adam: '把两种办法合起来：坡度的滑动平均，除以坡度平方滑动平均的平方根。两个平均都从零开始，所以要修正。',
    } as Record<Walker, string>,
    map: '从上往下看：颜色越深，地势越低。星号是最低点（可能有两个）。点任意位置，就从那里出发。',
    show: '在地图上显示',
    look: '看哪一种的计算',
    rate: '学习率',
    plan: '学习率计划',
    plans: { same: '不变', fall: '逐渐降低（余弦）', warm: '先预热，再降低' } as Record<
      Plan,
      string
    >,
    noise: '坡度里的噪声',
    noiseNote: '真实训练时，坡度是从一小批例子算出来的，所以总会有点偏差。',
    step: '第几步',
    play: '播放',
    pause: '暂停',
    table: ['方法', '现在的高度', '离最低点多远'],
    now: (n: number) => `第 ${n} 步是怎样算的`,
    dirs: ['左右', '上下'],
    slope: '这里的坡度',
    noisy: '含噪声',
    speed: '速度',
    sum: '平方和',
    avg: '坡度的平均',
    avg2: '平方的平均',
    fixed: '修正后',
    move: '移动',
    lost: '它已经冲出地图：对这种地形来说，学习率太大了。',
    away: '跑远了',
    fair: '这里所有方法用同一个学习率，所以不是排名：实际使用时，每种方法各有最适合的学习率。',
    height: '每一步的高度',
    reg: '不让权重变得太大',
    regText:
      '把误差降下来只是一半。这条曲线由 15 个小鼓包组成，每个有自己的权重，却只有几个带噪声的点可学。没有东西拉住它，它就会去追噪声。给大权重加上代价，它就平稳下来。',
    kind: '权重的代价',
    kinds: {
      none: '没有',
      square: '平方（L2，岭回归）',
      absolute: '绝对值（L1，Lasso）',
    } as Record<Squeeze, string>,
    kindSays: {
      none: '只看这些点上的误差。',
      square: '代价 = 强度 × 各权重平方之和。大的权重被往下拉，整体变小，但几乎不会正好变成零。',
      absolute:
        '代价 = 强度 × 各权重去掉正负号后的和。强度够大时，有些权重会正好变成零，也就是关掉了那些鼓包；太大时会全部变成零。',
    } as Record<Squeeze, string>,
    strength: '强度',
    level: '强度档位（每档约强 3 倍）',
    count: '有几个点可学',
    dotNoise: '点里的噪声',
    fresh: '换一批点',
    plot: '数据点、拟合出的曲线（蓝色），以及点背后的真实曲线（虚线）',
    trained: '在这些点上的误差（差距平方的平均）',
    tested: '和真实曲线相比的误差',
    weights: '15 个权重',
    off: (n: number) => `15 个权重里有 ${n} 个正好是零。`,
    biggest: (v: string) => `最大的权重（不看正负号）：${v}。`,
    decay:
      '在普通的梯度下降里，L2 代价等于每一步都把所有权重缩小一点，所以也叫权重衰减。用 Adam 时两者并不相同，AdamW 会把缩小这一步单独做。',
    best: '太弱，它会去追噪声；太强，它就弯不起来。实际工作中不知道真实曲线，所以要用留出的数据来挑强度。',
  },
};

export default function DescentExplainer({ locale }: { locale: Locale }) {
  const t = copy[locale];
  const [name, setName] = useState<LandName>('valley');
  const land = lands[name];
  const [start, setStart] = useState<Point>(land.start);
  const [shown, setShown] = useState<Walker[]>(['sgd', 'momentum', 'adam']);
  const [look, setLook] = useState<Walker>('momentum');
  const [rate, setRate] = useState(0.1);
  const [plan, setPlan] = useState<Plan>('same');
  const [noise, setNoise] = useState(0);
  const [step, setStep] = useState(30);
  const [playing, setPlaying] = useState(false);
  const paths = useMemo(
    () =>
      Object.fromEntries(
        walkers.map((w) => [w, descend(land, w, rate, STEPS, noise, plan, start)]),
      ) as Record<Walker, ReturnType<typeof descend>>,
    [land, rate, noise, plan, start],
  );
  useEffect(() => {
    if (!playing) return;
    if (step >= STEPS) return setPlaying(false);
    const timer = setTimeout(() => setStep(step + 1), 60);
    return () => clearTimeout(timer);
  }, [playing, step]);
  const X = (v: number) => Number((((v + land.reach) * BOX) / (2 * land.reach)).toFixed(1));
  const Y = (v: number) => Number((((land.reach - v) * BOX) / (2 * land.reach)).toFixed(1));
  const ground = useMemo(() => {
    const f = Array.from({ length: CELLS * CELLS }, (_, i) =>
      land.f([
        (((i % CELLS) + 0.5) / CELLS) * 2 * land.reach - land.reach,
        land.reach - ((Math.floor(i / CELLS) + 0.5) / CELLS) * 2 * land.reach,
      ]),
    );
    const low = Math.min(...f, ...land.best.map((b) => land.f(b)));
    const high = Math.max(...f);
    // Bands get wider with height, so the floor of a valley stays visible.
    return f.map((v) => Math.floor(Math.sqrt((v - low) / (high - low)) * 16) / 16);
  }, [land]);
  const place = (w: Walker, n = step): Point => {
    const p = paths[w];
    return n === 0 ? start : p[Math.min(n, p.length) - 1]!.to;
  };
  const gone = (p: Point) => Math.max(Math.abs(p[0]), Math.abs(p[1])) > 3 * land.reach;
  const away = (p: Point) =>
    Math.min(...land.best.map((b) => Math.hypot(p[0] - b[0], p[1] - b[1])));
  const now = step > 0 ? paths[look][Math.min(step, paths[look].length) - 1]! : undefined;
  const base = Math.min(...land.best.map((b) => land.f(b)));
  const top = land.f(start) - base || 1;
  const heightY = (v: number) =>
    (150 - Math.min(1.1, Math.max(0, (v - base) / top)) * 125).toFixed(1);
  const visible = walkers.filter((w) => shown.includes(w) || w === look);

  const [kind, setKind] = useState<Squeeze>('none');
  const [level, setLevel] = useState(4);
  const [count, setCount] = useState(14);
  const [dotNoise, setDotNoise] = useState(0.25);
  const [seed, setSeed] = useState(2);
  const strength = 10 ** (-5 + level / 2);
  const data = useMemo(() => dots(count, dotNoise, seed), [count, dotNoise, seed]);
  const fitted = useMemo(() => fit(data, kind, strength), [data, kind, strength]);
  const line = Array.from({ length: 121 }, (_, i) => -1 + i / 60);
  const PX = (x: number) => (20 + ((x + 1) / 2) * 440).toFixed(1);
  const PY = (y: number) => (150 - Math.max(-9, Math.min(9, y)) * 75).toFixed(1);
  const widest = Math.max(0.5, ...fitted.w.map(Math.abs));

  return (
    <div className="tx">
      <div className="tx-examples" role="group" aria-label={t.land}>
        {(Object.keys(lands) as LandName[]).map((l) => (
          <button
            key={l}
            type="button"
            aria-pressed={l === name}
            onClick={() => {
              setName(l);
              setStart(lands[l].start);
            }}
          >
            {t.lands[l]}
          </button>
        ))}
      </div>
      <p className="ex-task">{t.landSays[name]}</p>
      <div className="ex-field">
        <div className="ex-side">
          <Plane
            locale={locale}
            width={BOX}
            height={BOX}
            steps={[40, 40]}
            className="ex-plane ex-big"
            label={t.map}
            onPress={(x, y) => {
              const r = (v: number) => Math.round(v * 100) / 100;
              setStart([r(x * 2 * land.reach - land.reach), r(land.reach - y * 2 * land.reach)]);
            }}
          >
            {ground.map((v, i) => (
              <rect
                key={i}
                x={(i % CELLS) * 8}
                y={Math.floor(i / CELLS) * 8}
                width="8"
                height="8"
                fill="var(--blue)"
                shapeRendering="crispEdges"
                fillOpacity={(0.85 * (1 - v) ** 1.5).toFixed(3)}
              />
            ))}
            {land.best.map((b, i) => (
              <path
                key={i}
                d="M0 -11L3 -3L11 -3L5 3L7 11L0 6L-7 11L-5 3L-11 -3L-3 -3Z"
                transform={`translate(${X(b[0])} ${Y(b[1])})`}
                fill="var(--yellow)"
                stroke={INK}
              />
            ))}
            {visible.map((w) => {
              const way = [start, ...paths[w].slice(0, step).map((s) => s.to)];
              const end = way.at(-1)!;
              return (
                <g key={w}>
                  <path
                    d={`M${way.map((p) => `${Math.max(-999, Math.min(1999, X(p[0])))} ${Math.max(-999, Math.min(1999, Y(p[1])))}`).join('L')}`}
                    fill="none"
                    stroke={ink[w]}
                    strokeWidth={w === look ? 3.5 : 2}
                  />
                  {!gone(end) && (
                    <circle
                      cx={X(end[0])}
                      cy={Y(end[1])}
                      r={w === look ? 8 : 6}
                      fill={ink[w]}
                      stroke="var(--paper)"
                      strokeWidth="2"
                    />
                  )}
                </g>
              );
            })}
            <circle
              cx={X(start[0])}
              cy={Y(start[1])}
              r="5"
              fill="var(--paper)"
              stroke={INK}
              strokeWidth="2.5"
            />
          </Plane>
          <p className="tx-note">{t.map}</p>
          <b>{t.height}</b>
          <svg viewBox="0 0 460 160" className="ex-curve" role="img" aria-label={t.height}>
            <path d="M10 150H455" stroke="var(--line-strong)" />
            <path d={`M${10 + (445 * step) / STEPS} 8V150`} stroke="var(--line-strong)" strokeWidth="2" />
            {visible.map((w) => (
              <path
                key={w}
                d={`M${[start, ...paths[w].map((s) => s.to)].map((p, i) => `${(10 + (445 * i) / STEPS).toFixed(1)} ${heightY(land.f(p))}`).join('L')}`}
                fill="none"
                stroke={ink[w]}
                strokeWidth={w === look ? 3 : 2}
              />
            ))}
          </svg>
        </div>
        <div className="ex-side">
          <b>{t.show}</b>
          <div className="tx-examples" role="group" aria-label={t.show}>
            {walkers.map((w) => (
              <button
                key={w}
                type="button"
                aria-pressed={visible.includes(w)}
                onClick={() => {
                  if (!shown.includes(w)) setShown([...shown, w]);
                  else if (w !== look) setShown(shown.filter((x) => x !== w));
                }}
              >
                <i className="ex-ink" style={{ background: ink[w] }} /> {t.names[w]}
              </button>
            ))}
          </div>
          <b>{t.rate}</b>
          <Choice
            name={t.rate}
            options={rates.map((r) => [r, String(r)] as const)}
            value={rate}
            onChange={setRate}
          />
          <b>{t.plan}</b>
          <Choice
            name={t.plan}
            options={(['same', 'fall', 'warm'] as const).map((p) => [p, t.plans[p]] as const)}
            value={plan}
            onChange={setPlan}
          />
          <Slider
            name={t.noise}
            value={noise}
            min={0}
            max={2}
            step={0.1}
            digits={1}
            onChange={setNoise}
          />
          <p className="tx-note">{t.noiseNote}</p>
          <Slider
            name={t.step}
            value={step}
            min={0}
            max={STEPS}
            step={1}
            digits={0}
            onChange={(v) => {
              setPlaying(false);
              setStep(v);
            }}
          />
          <div className="tx-examples">
            <button
              type="button"
              className="tx-add"
              onClick={() => {
                if (!playing && step >= STEPS) setStep(0);
                setPlaying(!playing);
              }}
            >
              {playing ? t.pause : t.play}
            </button>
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
                {visible.map((w) => {
                  const p = place(w);
                  return (
                    <tr key={w} className={w === look ? 'is-on' : ''}>
                      <th scope="row">{t.names[w]}</th>
                      <td>{gone(p) ? t.away : n3(land.f(p))}</td>
                      <td>{gone(p) ? t.away : show(away(p), 2)}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          <p className="tx-note">{t.fair}</p>
        </div>
      </div>
      <section className="ex-side is-wide">
        <h2>{t.now(step)}</h2>
        <b>{t.look}</b>
        <Choice
          name={t.look}
          options={walkers.map((w) => [w, t.names[w]] as const)}
          value={look}
          onChange={setLook}
        />
        <p>{t.says[look]}</p>
        {now && gone(now.at) && <p>{t.lost}</p>}
        {now && !gone(now.at) && (
          <div className="ex-two">
            {([0, 1] as const).map((i) => {
              const g = now.slope[i];
              const n = Math.min(step, paths[look].length);
              const old = n > 1 ? paths[look][n - 2]! : undefined;
              const was = { m: old?.m[i] ?? 0, v: old?.v[i] ?? 0 };
              const r = showFine(now.rate, 4);
              return (
                <div key={i}>
                  <b>{t.dirs[i]}</b>
                  <p>
                    {t.slope}: {n3(g)}
                    {noise > 0 && ` (${t.noisy})`}
                  </p>
                  {(look === 'momentum' || look === 'nesterov') && (
                    <p>
                      {t.speed}: {KEEP} × {par(was.m)} + {par(g)} = {n3(now.m[i])}
                    </p>
                  )}
                  {look === 'adam' && (
                    <p>
                      {t.avg}: {KEEP} × {par(was.m)} + {showFine(1 - KEEP, 1)} × {par(g)} ={' '}
                      {n3(now.m[i])}
                      <br />
                      {t.avg2}: {KEEP2} × {par(was.v)} + {showFine(1 - KEEP2, 3)} × {par(g)}² ={' '}
                      {showFine(now.v[i], 5)}
                      <br />
                      {t.fixed}: {n3(now.m[i] / (1 - KEEP ** n))}, {n3(now.v[i] / (1 - KEEP2 ** n))}
                    </p>
                  )}
                  {look === 'adagrad' && (
                    <p>
                      {t.sum}: {n3(was.v)} + {par(g)}² = {n3(now.v[i])}
                    </p>
                  )}
                  {look === 'rmsprop' && (
                    <p>
                      {t.avg2}: {KEEP_RMS} × {par(was.v)} + {showFine(1 - KEEP_RMS, 1)} × {par(g)}²
                      = {n3(now.v[i])}
                    </p>
                  )}
                  <p className="ex-math">
                    {t.move}: {look === 'sgd' && `−${r} × ${par(g)}`}
                    {look === 'momentum' && `−${r} × ${par(now.m[i])}`}
                    {look === 'nesterov' && `−${r} × (${n3(g)} + ${KEEP} × ${par(now.m[i])})`}
                    {(look === 'adagrad' || look === 'rmsprop') &&
                      `−${r} × ${par(g)} ÷ √${n3(now.v[i])}`}
                    {look === 'adam' &&
                      `−${r} × ${par(now.m[i] / (1 - KEEP ** n))} ÷ √${n3(now.v[i] / (1 - KEEP2 ** n))}`}{' '}
                    = <b>{n3(now.move[i])}</b>
                  </p>
                </div>
              );
            })}
          </div>
        )}
      </section>

      <section className="ex-field ex-bare">
        <div className="ex-side">
          <h2>{t.reg}</h2>
          <p>{t.regText}</p>
          <svg viewBox="0 0 480 300" className="ex-curve ex-flat" role="img" aria-label={t.plot}>
            <path d="M20 150H460" stroke="var(--line)" />
            <path
              d={`M${line.map((x) => `${PX(x)} ${PY(hidden(x))}`).join('L')}`}
              fill="none"
              stroke="var(--faint)"
              strokeWidth="2.5"
              strokeDasharray="7 6"
            />
            <path
              d={`M${line.map((x) => `${PX(x)} ${PY(curve(fitted, x))}`).join('L')}`}
              fill="none"
              stroke="var(--blue)"
              strokeWidth="3.5"
            />
            {data.map((d, i) => (
              <circle
                key={i}
                cx={PX(d.x)}
                cy={PY(d.y)}
                r="6"
                fill={INK}
                stroke="var(--paper)"
                strokeWidth="1.5"
              />
            ))}
          </svg>
          <p className="tx-note">{t.plot}</p>
          <b>{t.weights}</b>
          <svg viewBox="0 0 480 130" className="ex-curve" role="img" aria-label={t.weights}>
            <path d="M14 65H466" stroke="var(--line-strong)" />
            {fitted.w.map((w, i) => (
              <rect
                key={i}
                x={Number(PX(middles[i]!)) - 11}
                y={(65 - (Math.max(0, w) / widest) * 60).toFixed(1)}
                width="22"
                height={((Math.abs(w) / widest) * 60).toFixed(1)}
                fill={w < 0 ? 'var(--rust)' : 'var(--blue)'}
              />
            ))}
          </svg>
          <p>
            {t.biggest(show(Math.max(...fitted.w.map(Math.abs))))}{' '}
            {t.off(fitted.w.filter((w) => w === 0).length)}
          </p>
        </div>
        <div className="ex-side">
          <b>{t.kind}</b>
          <Choice
            name={t.kind}
            options={(['none', 'square', 'absolute'] as const).map((k) => [k, t.kinds[k]] as const)}
            value={kind}
            onChange={setKind}
          />
          <p>{t.kindSays[kind]}</p>
          {kind !== 'none' && (
            <>
              <Slider
                name={t.level}
                value={level}
                min={0}
                max={10}
                step={1}
                digits={0}
                onChange={setLevel}
              />
              <p className="tx-note">
                {t.strength}: {showFine(strength, 5)}
              </p>
            </>
          )}
          <Slider
            name={t.count}
            value={count}
            min={6}
            max={60}
            step={1}
            digits={0}
            onChange={setCount}
          />
          <Slider
            name={t.dotNoise}
            value={dotNoise}
            min={0}
            max={0.6}
            step={0.05}
            digits={2}
            onChange={setDotNoise}
          />
          <button type="button" onClick={() => setSeed(seed + 1)}>
            {t.fresh}
          </button>
          <p aria-live="polite">
            {t.trained}: <b>{n3(error(fitted, data))}</b>
            <br />
            {t.tested}:{' '}
            <b>
              {n3(
                error(
                  fitted,
                  line.map((x) => ({ x, y: hidden(x) })),
                ),
              )}
            </b>
          </p>
          <p className="tx-note">{t.best}</p>
          <p className="tx-note">{t.decay}</p>
        </div>
      </section>
    </div>
  );
}

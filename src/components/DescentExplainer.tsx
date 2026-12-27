import { withReadyControls } from './withReadyControls';
import { useEffect, useMemo, useState } from 'react';
import {
  curve,
  descend,
  dots,
  error,
  fit,
  hidden,
  KEEP,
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
import { scheduleMath, lossMath, curveMath, updateMath } from '../lib/descent-equations';
import { MathLine } from './studio/MathLine';
import type { Locale } from '../lib/types';
import { Choice, Slider } from './lesson/kit';
import {
  Mountain,
  Waves,
  Spline,
  MountainSnow,
  LocateFixed,
  RotateCcw,
  ListOrdered,
  SlidersHorizontal,
} from 'lucide-react';
import { History, Landscape } from './studio/DescentViews';
import { useLocaleCarry } from './studio/useLocaleCarry';
import {
  readAt,
  readDescent,
  distance,
  inside,
  STEPS,
  rates,
  swatches,
} from '../lib/descent-study';
import '../styles/transformer-explainer.css';
import '../styles/explainers.css';
import '../styles/descent-study.css';

const badges = { valley: Mountain, bend: Spline, saddle: Waves, bowls: MountainSnow };
const n3 = (v: number) =>
  Math.abs(v) >= 1e4 || (v !== 0 && Math.abs(v) < 1e-6)
    ? `${v < 0 ? '−' : ''}${Math.abs(v).toExponential(1).replace('e+', '×10^')}`
    : showFine(v, 3);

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
        'Move the same distance from zero along either axis. The slope along y is 20 times as steep as the slope along x.',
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
      sgd: 'Multiply the slope by the learning rate and reverse the sign to walk downhill. This uses the gradient directly.',
      momentum: `Keeps ${KEEP} of its earlier speed and adds the new slope. Slopes that keep changing sign partly cancel, and steady directions get faster. But the speed can also carry it past the floor, so it may swing back and forth.`,
      nesterov:
        'The gradient contributes twice here. It enters the speed first. The update then combines the current gradient with 0.9 times that new speed. This is the Nesterov form used by PyTorch SGD.',
      adagrad:
        'Adds up all squared slopes and divides by the root of the sum. Steep directions get a smaller rate, so steep and gentle directions move at a similar pace. The sum only grows, so the rate keeps falling.',
      rmsprop: `Does the same with a running average of squared slopes (${KEEP_RMS} old, ${showFine(1 - KEEP_RMS, 1)} new), so it can speed up again.`,
      adam: 'Combines the two: a running average of slopes, divided by the root of a running average of squared slopes. Both are corrected for starting at zero.',
    } as Record<Walker, string>,
    map: 'Warm colours mark lower loss. A star marks a minimum. The 3D view compresses heights on a log scale and draws paths over the surface. Choose a start in Top view.',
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
      'A small batch can give a noisy gradient. Here each method gets the same sequence of simulated perturbations.',
    step: 'Step',
    play: 'Play',
    pause: 'Pause',
    table: ['Method', 'Loss', 'Distance'],
    now: (n: number) => `Step ${n} worked out`,
    dirs: ['x', 'y'],
    slope: 'Slope here',
    noisy: 'noise included',
    speed: 'Speed',
    sum: 'Sum of squares',
    avg: 'Average slope',
    avg2: 'Average square',
    fixed: 'Corrected',
    move: 'Move',
    lost: 'This position is outside the visible square. Its coordinates are still in the calculation.',
    away: 'gone',
    fair: 'Distance is measured to the nearest minimum. The methods share a learning rate here. Each would need its own tuning for a fair comparison.',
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
      none: 'This fit uses a tiny squared penalty of 10⁻⁷ to keep the solution stable, as does the L1 option.',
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
    plot: 'Dots, the fitted curve (cyan) and the true curve behind the dots (dashed)',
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
      valley: '从零出发，沿两条轴各走相同距离。此时 y 方向的坡度大小是 x 方向的 20 倍。',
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
      nesterov:
        '这里的坡度用了两次。先把它加进速度，再把它和新速度的 0.9 倍加起来算位移。这是 PyTorch SGD 采用的 Nesterov 写法。',
      adagrad:
        '把所有坡度的平方加起来，再除以总和的平方根。陡的方向学习率变小，所以陡和缓的方向走得差不多快。总和只增不减，所以学习率越来越小。',
      rmsprop: `做法相同，但用的是坡度平方的滑动平均（旧的占 ${KEEP_RMS}，新的占 ${showFine(1 - KEEP_RMS, 1)}），所以还能重新加快。`,
      adam: '把两种办法合起来：坡度的滑动平均，除以坡度平方滑动平均的平方根。两个平均都从零开始，所以要修正。',
    } as Record<Walker, string>,
    map: '暖色区损失较低。星形标出最低点。立体图按对数压缩高度，把路径画在曲面上方。切到俯视图可改起点。',
    show: '在地图上显示',
    look: '看哪一种的计算',
    rate: '学习率',
    plan: '学习率计划',
    plans: { same: '不变', fall: '逐渐降低（余弦）', warm: '先预热，再降低' } as Record<
      Plan,
      string
    >,
    noise: '坡度里的噪声',
    noiseNote: '只看一小批样本，估出的梯度会有波动。这里给每种方法加上同一串模拟扰动。',
    step: '第几步',
    play: '播放',
    pause: '暂停',
    table: ['方法', '损失', '距离'],
    now: (n: number) => `第 ${n} 步是怎样算的`,
    dirs: ['x', 'y'],
    slope: '这里的坡度',
    noisy: '含噪声',
    speed: '速度',
    sum: '平方和',
    avg: '坡度的平均',
    avg2: '平方的平均',
    fixed: '修正后',
    move: '移动',
    lost: '位置超出了图上的范围。下面仍列出这一轮的坐标。',
    away: '跑远了',
    fair: '距离指到最近的最低点的直线距离。这里所有方法共用一个学习率。若要比较优劣，还要为每种方法分别调参。',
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
      none: '这里和 L1 模式都加了极小的平方惩罚（10⁻⁷），以稳定求解。',
      square: '代价 = 强度 × 各权重平方之和。大的权重被往下拉，整体变小，但几乎不会正好变成零。',
      absolute:
        '代价 = 强度 × 各权重去掉正负号后的和。强度够大时，有些权重会正好变成零，也就是关掉了那些鼓包；太大时会全部变成零。',
    } as Record<Squeeze, string>,
    strength: '强度',
    level: '强度档位（每档约强 3 倍）',
    count: '有几个点可学',
    dotNoise: '点里的噪声',
    fresh: '换一批点',
    plot: '数据点、拟合出的曲线（青色），以及点背后的真实曲线（虚线）',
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

function DescentExplainer({ locale }: { locale: Locale }) {
  const t = copy[locale];
  const [name, setName] = useState<LandName>('valley');
  const land = lands[name];
  const [start, setStart] = useState<Point>(land.start);
  const [shown, setShown] = useState<Walker[]>([...walkers]);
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
  const go = (v: number) => {
    setPlaying(false);
    setStep(v);
  };
  const [angle, turn] = useState(301);
  const [flat, setFlat] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [bump, setBump] = useState(7);
  const [quiz, answer] = useState<number>();
  const zh = locale === 'zh',
    tr = (en: string, cn: string) => (zh ? cn : en);
  const visible = walkers.filter((w) => shown.includes(w));
  const select = (w: Walker) => {
    setLook(w);
    if (!shown.includes(w)) setShown([...shown, w]);
  };
  const place = (p: Point) => {
    setStart(p);
    go(0);
  };
  const gone = (p: Point) => !inside(land, p);
  const now = step > 0 ? paths[look][step - 1] : undefined;
  const cutoff = step > paths[look].length;
  const reset = (n: LandName = 'valley') => {
    setName(n);
    setStart(lands[n].start);
    setShown([...walkers]);
    setLook('momentum');
    setRate(0.1);
    setPlan('same');
    setNoise(0);
    go(30);
    turn(301);
    setSpeed(1);
    setFlat(false);
    answer(undefined);
  };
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

  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const n = params.get('land') as LandName;
    if (n && Object.hasOwn(lands, n)) {
      setName(n);
      setStart(lands[n].start);
    }
    if (n === 'saddle' && params.get('start') === 'zero') setStart([0, 0]);
    const w = params.get('method') as Walker;
    if (walkers.includes(w)) setLook(w);
    const k = Number(params.get('step'));
    if (params.has('step') && Number.isInteger(k) && k >= 0 && k <= STEPS) setStep(k);
    const rate = Number(params.get('rate'));
    if (rates.includes(rate)) setRate(rate);
    if (params.get('view') === 'top') setFlat(true);
  }, []);
  useLocaleCarry(
    'optimizers',
    () => ({
      name,
      start,
      look,
      shown,
      rate,
      noise,
      step,
      angle,
      plan,
      speed,
      flat,
      kind,
      level,
      count,
      dotNoise,
      seed,
      bump,
    }),
    (raw) => {
      const v = readDescent(raw);
      if (!v) return;
      setName(v.name);
      setStart(v.start);
      setLook(v.look);
      setShown(v.shown);
      setRate(v.rate);
      setNoise(v.noise);
      go(v.step);
      turn(v.angle);
      setPlan(v.plan);
      setSpeed(v.speed);
      setFlat(v.flat);
      setKind(v.kind);
      setLevel(v.level);
      setCount(v.count);
      setDotNoise(v.dotNoise);
      setSeed(v.seed);
      setBump(v.bump);
    },
  );
  const current = readAt(paths[look], step, start);
  const stalled = name === 'saddle' && start[0] === 0 && start[1] === 0 && noise === 0;
  const area = { step, land, paths, start, look, visible, zh };
  const dir = (p: Point) => `(${n3(p[0])}, ${n3(p[1])})`;
  const bumpX = middles[bump]!;
  const bumpW = fitted.w[bump]!;
  const dataError = error(fitted, data);
  const truth = error(
    fitted,
    line.map((x) => ({ x, y: hidden(x) })),
  );
  const currentLoss = lossMath(name, now?.at ?? current);
  const regularized = curveMath(fitted, kind, strength, dataError, bump, bumpX);
  return (
    <div className="tx op-lab">
      <div className="tx-examples op-lands" role="group" aria-label={t.land}>
        <b>{t.land}</b>
        {(Object.keys(lands) as LandName[]).map((l) => {
          const Icon = badges[l];
          return (
            <button
              key={l}
              type="button"
              aria-pressed={l === name}
              onClick={() => {
                setPlaying(false);
                setName(l);
                setStart(lands[l].start);
              }}
            >
              <Icon size={21} />
              {t.lands[l]}
            </button>
          );
        })}
        <button type="button" onClick={() => reset()}>
          <RotateCcw size={18} />
          {tr('Reset', '重置')}
        </button>
      </div>
      <div className="ex-field op-race">
        <div className="ex-side">
          <Landscape
            {...area}
            name={name}
            angle={angle}
            turn={turn}
            flat={flat}
            setFlat={setFlat}
            go={setStep}
            playing={playing}
            play={setPlaying}
            speed={speed}
            setSpeed={setSpeed}
            place={place}
          />
          <p className="tx-note">{t.map}</p>
          <p>
            <b>{t.lands[name]}</b> · {t.landSays[name]}
          </p>
        </div>
        <div className="ex-side">
          <div className="ex-table op-table">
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
                {walkers.map((w) => {
                  const p = readAt(paths[w], step, start);
                  const stopped = step > paths[w].length;
                  return (
                    <tr
                      key={w}
                      className={w === look ? 'is-on' : ''}
                      data-muted={!shown.includes(w)}
                    >
                      <th scope="row">
                        <div>
                          <input
                            type="checkbox"
                            aria-label={t.show + ' · ' + t.names[w]}
                            checked={shown.includes(w)}
                            disabled={shown.length === 1 && look === w}
                            onChange={(e) => {
                              if (e.target.checked) setShown([...shown, w]);
                              else {
                                const others = shown.filter((other) => other !== w);
                                if (w === look) setLook(others[0]!);
                                setShown(others);
                              }
                            }}
                          />
                          <button type="button" aria-pressed={look === w} onClick={() => select(w)}>
                            <i style={{ background: swatches[w] }} />
                            {t.names[w]}
                          </button>
                        </div>
                      </th>
                      <td>{stopped ? t.away : n3(land.f(p))}</td>
                      <td>
                        {stopped
                          ? '—'
                          : distance(land, p) === 0
                            ? '0'
                            : distance(land, p) < 0.01 || distance(land, p) > 1e4
                              ? n3(distance(land, p))
                              : show(distance(land, p), 2)}
                        {!stopped && gone(p) && ' ↗'}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
            <p>
              {tr(
                'Choose a name to follow it. The checkboxes hide trails. ↗ means off the map.',
                '点名称跟踪一种方法。取消勾选可隐藏轨迹。↗ 表示超出图外。',
              )}
            </p>
          </div>
          <div className="op-settings">
            <b>
              <SlidersHorizontal size={19} />
              {t.rate}
            </b>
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
          </div>
          <p className="tx-note">{t.fair}</p>
        </div>
      </div>
      <section className="ex-field op-take">
        <History {...area} go={go} />
        <div className="op-readout">
          <h3>
            <LocateFixed />
            {t.names[look]} · {zh ? '第 ' + step + ' 步' : 'Step ' + step}
          </h3>
          <p>{t.says[look]}</p>
          <div>
            {!cutoff && <b>{dir(current)}</b>}
            {now && <span>η = {showFine(now.rate, 5)}</span>}
          </div>
          <p>
            {cutoff
              ? tr('This run stopped after step ', '本次运行停止于第 ') +
                paths[look].length +
                tr(
                  ' when a coordinate reached a magnitude of at least one million. Lower the rate to try again.',
                  ' 步。某个坐标的绝对值达到了一百万或以上。试试调低学习率。',
                )
              : now
                ? tr('Loss before and after', '更新前后损失') +
                  ' · ' +
                  n3(land.f(now.at)) +
                  ' → ' +
                  n3(land.f(now.to))
                : tr('Take one step to inspect the arithmetic.', '前进一步，查看具体怎么算。')}
          </p>
          <button className="tx-add" type="button" onClick={() => go((step % STEPS) + 1)}>
            {tr('Take one step', '前进一步')}
          </button>
        </div>
      </section>
      <section className="ex-side is-wide op-math">
        <h2>
          <ListOrdered />
          {t.now(step)}
        </h2>
        <Choice
          name={t.look}
          options={walkers.map((w) => [w, t.names[w]] as const)}
          value={look}
          onChange={select}
        />
        {!cutoff && (
          <>
            <p>
              {tr(
                'The surface gives the loss L at a point (x, y). Its two partial derivatives measure how fast the loss changes when you move along just one axis.',
                '曲面上每一点 (x, y) 的高度对应损失 L。沿任一坐标轴移动一点，损失变化有多快？两个偏导数分别告诉你答案。',
              )}
            </p>
            <div className="op-expression">
              <MathLine
                zh={zh}
                compact
                label={tr('Loss before the move', '移动前的损失')}
                {...currentLoss.objective}
              />
              <MathLine
                zh={zh}
                compact
                label={tr('Slopes before adding noise', '加噪声前的坡度')}
                {...currentLoss.derivative}
              />
              {now && (
                <MathLine
                  zh={zh}
                  compact
                  label={tr('Rate for this update', '本步学习率')}
                  {...scheduleMath(plan, rate, step, STEPS)}
                />
              )}
            </div>
          </>
        )}
        {now && (gone(now.at) || gone(now.to)) && <p>{t.lost}</p>}
        {cutoff && (
          <p>
            {tr(
              'The method stopped early. Return to the last recorded update.',
              '该方法提前停止，回到最后一次有记录的更新。',
            )}{' '}
            <button type="button" onClick={() => go(paths[look].length)}>
              {t.step} {paths[look].length}
            </button>
          </p>
        )}
        {step === 0 && (
          <p>
            {tr('All six start at ', '共同起点为 ')}
            {dir(start)}. {tr('The gradient here is ', '这里的梯度为 ')}
            {dir(land.slope(start))}.
          </p>
        )}
        {now && (
          <p>
            {tr(
              'For each coordinate, g is its slope with any simulated noise added. Multiply the direction by the learning rate η and reverse its sign. Add the resulting change Δ to the old coordinate.',
              '下面按坐标拆开计算。g 是该方向加上模拟噪声后的坡度。把更新方向乘以学习率 η，再取相反数，得到位移 Δ。把它加回原坐标。',
            )}
          </p>
        )}
        {now && ['adagrad', 'adam', 'rmsprop'].includes(look) && (
          <p className="tx-note">
            {tr(
              'The denominator d adds ε = 10⁻⁸ after taking the square root. This prevents division by zero when the squared gradient history is empty.',
              '计算分母 d 时，先开平方，再加 ε = 10⁻⁸。即使之前的坡度全为零，也不会除以零。',
            )}
          </p>
        )}
        {now && (
          <div className="ex-two">
            {([0, 1] as const).map((i) => {
              const g = now.slope[i];
              const n = Math.min(step, paths[look].length);
              const old = n > 1 ? paths[look][n - 2]! : undefined;
              const calc = updateMath(look, now, old, n, i);
              return (
                <div key={i}>
                  <b>
                    {t.dirs[i]} · {n3(now.at[i])} → {n3(now.to[i])}
                  </b>
                  <p>
                    {t.slope}: {n3(g)}
                    {noise > 0 && ` (${t.noisy})`}
                  </p>
                  {calc.speed && (
                    <MathLine
                      zh={zh}
                      label={look === 'adam' ? t.avg : t.speed}
                      compact
                      {...calc.speed}
                    />
                  )}
                  {calc.acc && (
                    <MathLine
                      zh={zh}
                      label={look === 'adagrad' ? t.sum : t.avg2}
                      compact
                      {...calc.acc}
                    />
                  )}
                  {calc.correctM && (
                    <MathLine
                      zh={zh}
                      label={tr('Correct the first moment', '一阶矩偏差修正')}
                      compact
                      {...calc.correctM}
                    />
                  )}
                  {calc.correctV && (
                    <MathLine
                      zh={zh}
                      label={tr('Correct the second moment', '二阶矩偏差修正')}
                      compact
                      {...calc.correctV}
                    />
                  )}
                  <MathLine zh={zh} label={t.move} compact {...calc.move} />
                  <MathLine
                    zh={zh}
                    label={tr('New coordinate', '新的坐标')}
                    compact
                    {...calc.position}
                  />
                </div>
              );
            })}
          </div>
        )}
      </section>

      <section className="op-challenge">
        <div>
          <h3>{tr('Can you get stuck on a saddle?', '站在鞍点上，还能下山吗？')}</h3>
          <p>
            {tr(
              'At (0, 0) the gradient is zero. With empty momentum and no noise, what happens after 30 updates?',
              '在 (0, 0) 处梯度为零。动量从零开始，也没有噪声。30 步后会怎样？',
            )}
          </p>
        </div>
        <div>
          <div className="tx-examples">
            {[tr('Stay put', '留在原地'), tr('Reach a minimum', '到达最低点')].map((v, i) => (
              <button
                key={i}
                aria-pressed={quiz === i}
                type="button"
                onClick={() => {
                  reset('saddle');
                  setStart([0, 0]);
                  answer(i);
                }}
              >
                {v}
              </button>
            ))}
          </div>
          {quiz !== undefined && (
            <p role="status">
              {quiz === 0
                ? tr('Yes. ', '对。')
                : tr('Check the x slope again. ', '再看一下 x 方向的坡度。')}
              {tr(
                'Every move is zero. Yet at (0.1, 0) the loss is −0.004992, lower than zero. The flat point cannot be a minimum.',
                '每一步的位移都是零。在 (0.1, 0) 处损失为 −0.004992，低于零。所以这里并非最低点。',
              )}
            </p>
          )}
          {stalled && (
            <button
              className="tx-add"
              type="button"
              onClick={() => {
                document.querySelector('.op-canvas')?.scrollIntoView({ block: 'center' });
                setStart([0.1, 0]);
                setStep(0);
                setPlaying(true);
              }}
            >
              {tr('Move x by 0.1 and play', '把 x 移动 0.1，再播放')}
            </button>
          )}
        </div>
      </section>
      <section className="ex-field ex-bare op-reg">
        <div className="ex-side">
          <h2>{t.reg}</h2>
          <p>{t.regText}</p>
          <div className="op-fit">
            <svg viewBox="0 0 480 300" className="ex-curve ex-flat" role="img" aria-label={t.plot}>
              <defs>
                <clipPath id="op-window">
                  <rect x="17" y="8" width="446" height="279" />
                </clipPath>
              </defs>
              {[-1, 0, 1].map((v) => (
                <g key={v}>
                  <path d={`M20 ${PY(v)}H460`} stroke="#3a6191" />
                  <text x="3" y={Number(PY(v)) + 4} fill="#aed4ff" fontSize="13">
                    {v}
                  </text>
                </g>
              ))}
              <g clipPath="url(#op-window)">
                <path
                  d={`M${line.map((x) => `${PX(x)} ${PY(hidden(x))}`).join('L')}`}
                  fill="none"
                  stroke="#fff"
                  strokeWidth="2.5"
                  strokeDasharray="7 6"
                />
                <path
                  d={`M${line.map((x) => `${PX(x)} ${PY(curve(fitted, x))}`).join('L')}`}
                  fill="none"
                  stroke="#41dafd"
                  strokeWidth="3.5"
                />
                {data.map((d, i) => (
                  <circle
                    key={i}
                    cx={PX(d.x)}
                    cy={PY(d.y)}
                    r="5"
                    fill="#ffd356"
                    stroke="#6b4c0f"
                    strokeWidth="1.1"
                  />
                ))}
                <path
                  d={`M${PX(bumpX)} 8V287`}
                  stroke="#ff9cd1"
                  strokeWidth="2"
                  strokeDasharray="4 6"
                />
              </g>
              <text x="18" y="299" fill="#c3dfff">
                −1
              </text>
              <text x="240" y="299" fill="#c3dfff">
                0
              </text>
              <text x="452" y="299" fill="#c3dfff">
                1
              </text>
            </svg>
            <p>{t.plot}</p>
            <p>
              {tr(
                'Points outside the visible y range of about ±1.85 are clipped.',
                '纵轴显示范围约为 ±1.85，超出部分会被截去。',
              )}
            </p>
            <b>
              {t.weights} · {tr('Pick a bar to locate its centre', '点一根柱子看它的中心位置')}
            </b>
            <div className="op-bars">
              {fitted.w.map((w, i) => (
                <button
                  type="button"
                  key={i}
                  aria-pressed={i === bump}
                  aria-label={tr('Weight ', '权重 ') + (i + 1) + ' · ' + n3(w)}
                  onClick={() => setBump(i)}
                >
                  <i
                    style={{
                      height: Number(((Math.abs(w) / widest) * 45).toFixed(3)) + '%',
                      background: w < 0 ? '#ffc65e' : '#50deff',
                      ...(w < 0 ? { top: '50%' } : { bottom: '50%' }),
                    }}
                  />
                  <small>{i + 1}</small>
                </button>
              ))}
            </div>
            <p>
              {tr('Bump ', '第 ')}
              {bump + 1}
              {tr(' peaks at x = ', ' 个鼓包的中心为 x = ')}
              {n3(bumpX)}. {tr('Its contribution there is ', '在中心处，对输出的贡献为 ')}
              {n3(bumpW)}.
            </p>
          </div>
          <MathLine
            zh={zh}
            label={tr('Why the peak contributes its own weight', '为什么峰顶的贡献正好是权重')}
            compact
            {...regularized.kernel}
          />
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
          <div className="op-error" aria-live="polite">
            <p>
              {t.trained}
              <b>{n3(dataError)}</b>
            </p>
            <p>
              {t.tested}
              <b>{n3(truth)}</b>
            </p>
          </div>
          <p className="tx-note">
            {tr(
              'The fit uses the mean squared error on the dots plus a penalty R on the 15 weights. The intercept b is free. The reference curve is only for evaluation.',
              '拟合时，把样本点上的均方误差与 15 个权重的惩罚项 R 相加。截距 b 不受惩罚。真实曲线只用来检验拟合结果。',
            )}
          </p>
          <MathLine
            zh={zh}
            compact
            label={tr('What the fit minimizes', '拟合要最小化的量')}
            {...regularized.objective}
          />
          <p>
            {tr(
              'The second error uses 121 equally spaced points on the noiseless curve. With the original data, try L2 at level 6 and compare the errors.',
              '第二项误差取自无噪声曲线上的 121 个等距点。用初始数据试试 6 档 L2，对照两项误差。',
            )}
          </p>
          <button
            type="button"
            onClick={() => {
              setSeed(2);
              setCount(14);
              setDotNoise(0.25);
              setKind('none');
              setLevel(4);
              setBump(7);
            }}
          >
            {tr('Restore the original dots and fit', '还原原始样本和拟合')}
          </button>
          <p className="tx-note">{t.best}</p>
          <p className="tx-note">{t.decay}</p>
        </div>
      </section>
    </div>
  );
}

export default withReadyControls(DescentExplainer);

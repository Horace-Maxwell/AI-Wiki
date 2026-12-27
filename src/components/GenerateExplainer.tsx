import { withReadyControls } from './withReadyControls';
import { useEffect, useMemo, useState } from 'react';
import { layouts, makeMarks, type Layout, type Mark, type Spot } from '../lib/classic-ml';
import {
  bell,
  betterWay,
  contestRound,
  covered,
  forge,
  generate,
  judge,
  newContest,
  noiseIn,
  schedule,
  steered,
  type Schedule,
} from '../lib/generate-lab';
import { AddNoiseMath, CloudMath, PixelMath } from './studio/GenerationMath';
import Formula from './lesson/Formula';
import { MathLine } from './studio/MathLine';
import { latentOffset } from '../lib/generation-equations';
import { seeded } from '../lib/lesson-nets';
import { show, showFine } from '../lib/lesson-math';
import {
  decode,
  encode,
  facts,
  filled,
  places,
  redrawLoss,
  SIZE as SIDE,
  tidyLoss,
  type Filled,
} from '../lib/shape-vae';
import type { Locale } from '../lib/types';
import { Choice, Slider } from './lesson/kit';
import Plane from './Plane';
import '../styles/transformer-explainer.css';
import '../styles/explainers.css';

import { useLocaleCarry } from './studio/useLocaleCarry';
import {
  forwardCloud,
  COUNT as MANY,
  packGAN,
  unpackGAN,
  encodedTrip,
  choices,
  validGen,
  type Colour as Want,
  type Way,
} from '../lib/generation-study';
import {
  ScatterGrid,
  FocusTrace,
  DataPoints as Data,
  Strip,
  ReverseMath,
  GeneratorPath,
  LatentTravel,
  tint,
  planeX as X,
  planeY as Y,
} from './studio/GenerationViews';
import {
  Dices,
  Play,
  Pause,
  ChevronLeft,
  ChevronRight,
  Waves,
  Network,
  Shapes,
} from 'lucide-react';
import '../styles/generation-study.css';
const BOX = 480,
  REACH = 2.4;
const BLUE = 'var(--blue)';
const ORANGE = 'var(--rust)';
const INK = 'var(--ink)';
const n2 = (v: number) => showFine(v, 2);
const spot = (s: Spot) => `(${n2(s[0])}, ${n2(s[1])})`;

const copy = {
  en: {
    data: 'Data',
    layouts: {
      groups: 'Two groups',
      moons: 'Two moons',
      ring: 'Ring',
      corners: 'Opposite corners',
    } as Record<Layout, string>,
    clear: 'Clear',
    tool: 'Press the square to',
    tools: { pick: 'Follow a dot', blue: 'Add blue data', orange: 'Add orange data' },
    parts: ['Diffusion: removing noise', 'GAN: forger against judge', 'VAE: a map of pictures'],
    intro: [
      'Adding noise hides a pattern. Here the forward view reuses one random offset per dot across noise levels. The reverse view starts with a different draw and repeatedly estimates a clean dot.',
      'The generator turns two random numbers into a point. The discriminator sees real and generated points. It sends the generator a gradient. Try ten rounds with the same input selected.',
      'The encoder gives each drawing a distribution over two coordinates. Slide through that space to see what the decoder makes in between.',
    ],
    way: 'Direction',
    ways: { out: 'Add noise', back: 'Remove noise' } as Record<Way, string>,
    plane: 'Blue and orange training examples with white dots at the selected step',
    legend:
      'Coloured dots are training examples. White dots are current samples. The ring tracks one sample. If it leaves the plot, a pointer marks the edge.',
    legendBack: 'The trail connects earlier positions. A pink diamond marks the clean estimate.',
    step: 'Noise left (steps)',
    play: 'Play',
    pause: 'Pause',
    again: 'Other random numbers',
    steps: 'Number of steps',
    plan: 'Noise schedule',
    plans: { even: 'Linear', cosine: 'Cosine' } as Record<Schedule, string>,
    fresh: 'Use DDPM noise before the last step. Unchecked uses deterministic DDIM.',
    want: 'Wanted colour',
    wants: { any: 'Any', blue: 'Blue', orange: 'Orange' } as Record<Want, string>,
    strength: 'Guidance strength',
    strengthNote:
      'At 0 use all examples. At 1 use just the chosen colour. Higher values push the estimate further in that direction, sometimes beyond the cloud. Try 3 steps and compare the spread.',
    need: 'Add at least one data dot first.',
    mix: 'The dot you follow',
    share: (t: number) => `At step ${t}, the signal variance is scaled by `,
    guessNote:
      'Each example is the centre of a Gaussian cloud. A noisy point gives more weight to the clouds that explain it best. Each cloud’s estimate also shifts a little towards the observation. These are the largest weights before colour guidance.',
    weight: 'weight',
    guess: 'Guess of the clean dot',
    guided: (c: string) => [`Guess from all dots`, `Guess from ${c} dots only`, 'Guided guess'],
    noise: 'Estimated noise',
    next: 'Next position after mixing the estimate and the noise',
    nextNoise: 'This time some of the noise is fresh, so the path jitters.',
    clean: 'No noise is left: this is a new dot.',
    real: 'The data here define a mixture of tiny Gaussian clouds. Its conditional mean can be computed directly. With a known noise level, a clean estimate gives a noise estimate by rearranging the mixing equation. Image generators often learn one of these predictions. A new random starting point can give a new result even with an exact denoiser.',
    rounds: 'Training rounds',
    run: 'Train',
    reset: 'Start again',
    ten: '10 rounds',
    judgeSpeed: 'How fast the judge learns',
    speeds: ['Slowly', 'Normally', 'Very fast'],
    ganPlane: 'Training examples, generated points and a shaded discriminator score',
    ganLegend:
      'White dots come from the generator. Blue shading means the judge scores above ½. Orange means below ½. Coverage counts examples within 0.15 units of a generated point.',
    reach: 'Data dots with a made dot nearby',
    loss: 'Loss of judge and forger',
    judgeLoss: 'judge',
    forgerLoss: 'forger',
    ganDot: (d: string, p: string) =>
      `The ringed output is at ${d}. The discriminator gives it a score of ${p}.`,
    ganArrow:
      'Change the discriminator’s learning rate. Watch the coverage and the two loss curves. Can a lower loss go with worse coverage?',
    ganNote:
      'A constant score of ½ gives a loss of ln 2 ≈ 0.69. Similar loss alone cannot establish a good fit. If many noise inputs yield nearly the same point, the generator has collapsed onto too few modes.',
    draw: 'Draw here',
    shapes: { circle: 'Circle', square: 'Square', triangle: 'Triangle' } as Record<Filled, string>,
    size: 'Size',
    brush: 'Pen',
    brushes: ['Draw', 'Erase'],
    wipe: 'Wipe',
    middle: 'Place on the map',
    cloud: 'Width of its cloud',
    redrawn: 'Redrawn',
    map: 'The map: press anywhere to see the picture for that place',
    mapLegend:
      'The decoder draws 81 images on this map. Dots mark 60 held-out examples. Blue marks circles, orange squares and green triangles. The yellow ellipse shows one standard deviation on each axis, enlarged when very small. The cross marks the current coordinates.',
    mine: 'From your place',
    sample: 'Draw from its cloud',
    random: 'Random place',
    vaeLoss: ['Excess reconstruction loss at the mean', 'Distance to the prior (KL)'],
    vaeNote:
      'Training samples a position and minimises binary cross-entropy plus KL to a standard normal prior. Here we decode the mean and subtract the input’s own entropy to give an exact copy zero excess loss. KL encourages overlap. It cannot guarantee sensible pictures everywhere.',
    vaeStrange:
      'It has only ever seen single circles, squares and triangles in the middle. Draw something else, or nothing, and it will still answer with a centred shape, often not a similar one.',
    facts: (n: string, p: string) => `Trained on ${n} shapes drawn by a program; ${p} weights.`,
    across: 'Across',
    up: 'Up',
  },
  zh: {
    data: '数据',
    layouts: { groups: '两群', moons: '两个月牙', ring: '圆环', corners: '对角' } as Record<
      Layout,
      string
    >,
    clear: '清空',
    tool: '点方块时',
    tools: { pick: '跟踪一个点', blue: '添加蓝色数据', orange: '添加橙色数据' },
    parts: ['扩散模型：去掉噪声', 'GAN：造假者对鉴定者', 'VAE：图片地图'],
    intro: [
      '加入噪声能藏起图案。这里的正向演示给每个点固定一份随机偏移，改变噪声强度。反向生成从另一批随机数出发，反复估计干净点。',
      '生成器把两个随机数变成一个点。判别器看过真点和生成点后，把梯度传给生成器。选中同一个输入，训练十轮看看。',
      '编码器给每张图一个二维坐标分布。沿着两个均值之间的连线滑动，看看解码器在中间画出什么。',
    ],
    way: '方向',
    ways: { out: '加噪声', back: '去噪声' } as Record<Way, string>,
    plane: '蓝色和橙色代表训练样本，白色是当前步的点',
    legend: '彩色点是训练样本，白点是此刻的样本。圆圈标出跟踪点，超出画面时边缘会出现指针。',
    legendBack: '轨迹连起先前的位置。粉色菱形标出干净点估计。',
    step: '剩余的噪声（步）',
    play: '播放',
    pause: '暂停',
    again: '换一批随机数',
    steps: '一共几步',
    plan: '噪声时间表',
    plans: { even: '线性', cosine: '余弦' } as Record<Schedule, string>,
    fresh: '用 DDPM 在最后一步前加入新噪声。不勾选时使用确定性的 DDIM。',
    want: '想要的颜色',
    wants: { any: '都行', blue: '蓝色', orange: '橙色' } as Record<Want, string>,
    strength: '引导强度',
    strengthNote:
      '取 0 时使用全部样本，取 1 时只用所选颜色。更高的值会沿这个方向继续推，甚至跑到点群外面。试着只用三步生成，比较分布。',
    need: '请先添加至少一个数据点。',
    mix: '你跟踪的点',
    share: (t: number) => `第 ${t} 步，信号方差乘以 `,
    guessNote:
      '每个样本是一团高斯云的中心。越能解释当前噪声点的云，权重越大。各云的估计还会朝观测位置挪一点。这里列出加入颜色引导前最大的几项权重。',
    weight: '权重',
    guess: '猜测的干净点',
    guided: (c: string) => ['用所有点猜', `只用${c}点猜`, '引导后的猜测'],
    noise: '估计的噪声',
    next: '把估计和噪声再次混合，得到下一步位置',
    nextNoise: '这里有一部分噪声是新的，所以路线会抖动。',
    clean: '噪声已经去完：这就是一个新的点。',
    real: '这里每个样本代表一小团高斯云，可以直接算出混合分布的条件均值。已知噪声强度，把混合公式移项，便能从干净点的估计求出噪声估计。图像生成模型常学习其中一种预测。即使用精确的去噪公式，更换随机起点也能生成新样本。',
    rounds: '已训练几轮',
    run: '训练',
    reset: '重新开始',
    ten: '训练 10 轮',
    judgeSpeed: '鉴定者学得多快',
    speeds: ['很慢', '正常', '非常快'],
    ganPlane: '训练样本、生成点与背景上的判别器分数',
    ganLegend:
      '白点来自生成器。蓝色背景表示判别器打分高于 ½，橙色表示低于 ½。覆盖率统计距任一生成点不足 0.15 的样本占比。',
    reach: '附近有造出来的点的数据点',
    loss: '鉴定者和造假者的损失',
    judgeLoss: '鉴定者',
    forgerLoss: '造假者',
    ganDot: (d: string, p: string) => `带圈的输出位于 ${d}。判别器给它打了 ${p} 的分。`,
    ganArrow: '调整判别器的学习率，观察覆盖率和两条损失曲线。损失更低时，覆盖率可能更差吗？',
    ganNote:
      '如果始终打 ½ 分，损失是 ln 2 ≈ 0.69。仅凭损失接近这个数，无法判断拟合效果。许多噪声输入几乎生成同一个点时，就出现了模式崩溃。',
    draw: '在这里画',
    shapes: { circle: '圆', square: '方块', triangle: '三角形' } as Record<Filled, string>,
    size: '大小',
    brush: '画笔',
    brushes: ['画', '擦'],
    wipe: '清空',
    middle: '在地图上的位置',
    cloud: '它那团云的宽度',
    redrawn: '重新画出来',
    map: '地图：点任意位置，看那里对应的图',
    mapLegend:
      '解码器在 81 个位置画出图案。60 个留出样本中，蓝点代表圆，橙点代表方块，绿点代表三角形。黄色椭圆显示两轴各一倍标准差，太小时略放大。十字标出当前坐标。',
    mine: '回到我的画',
    sample: '从它的云里抽一个',
    random: '随机位置',
    vaeLoss: ['均值处的额外重建损失', '相对先验的 KL 散度'],
    vaeNote:
      '训练从分布中抽一个位置，最小化二元交叉熵与相对标准正态先验的 KL 散度之和。这里解码的是均值，减去输入本身的熵，完全重建时额外损失为零。KL 项鼓励分布重叠，但不能保证每处都能生成合理图案。',
    vaeStrange:
      '它只见过画在正中间的单个圆、方块和三角形。画点别的，或者什么都不画，它照样会给出一个居中的形状，而且往往并不像。',
    facts: (n: string, p: string) => `用程序画的 ${n} 个形状训练，共 ${p} 个权重。`,
    across: '横向',
    up: '纵向',
  },
};

function Picture({ v, label }: { v: readonly number[]; label: string }) {
  return (
    <svg
      viewBox={`0 0 ${SIDE} ${SIDE}`}
      className="ex-picture"
      role="img"
      aria-label={label}
      shapeRendering="crispEdges"
    >
      {v.map((p, i) => (
        <rect
          key={i}
          x={i % SIDE}
          y={Math.floor(i / SIDE)}
          width="1"
          height="1"
          fill={INK}
          fillOpacity={p.toFixed(3)}
        />
      ))}
    </svg>
  );
}

function GenerateExplainer({ locale }: { locale: Locale }) {
  const t = copy[locale],
    zh = locale === 'zh',
    tr = (en: string, cn: string) => (zh ? cn : en);
  const [mounted, setMounted] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [time, setTime] = useState(-1);
  const [to, setTo] = useState<Filled>('triangle');
  const [pixel, pickPixel] = useState(2 * SIDE + 6);
  const [showLoss, setLoss] = useState(false);
  const [magnify, zoom] = useState(false);
  const [part, setPart] = useState(0);
  const [layout, setLayout] = useState<Layout | undefined>('moons');
  const [marks, setMarks] = useState<Mark[]>(() => makeMarks('moons'));
  const [tool, setTool] = useState<'pick' | 'blue' | 'orange'>('pick');
  const ready = marks.length > 0;

  // Diffusion.
  const [way, setWay] = useState<Way>('back');
  const [steps, setSteps] = useState(40);
  const [plan, setPlan] = useState<Schedule>('cosine');
  const [fresh, setFresh] = useState(false);
  const [want, setWant] = useState<Want>('any');
  const [strength, setStrength] = useState(1);
  const [seed, setSeed] = useState(1);
  const [left, setLeft] = useState(20);
  const [playing, setPlaying] = useState(false);
  const [follow, setFollow] = useState(0);
  // A wish only means something while both colours are there.
  const twoColours = marks.some((m) => m.side) && marks.some((m) => !m.side);
  const wanted: Want = twoColours ? want : 'any';
  const keep = useMemo(() => schedule(plan, steps), [plan, steps]);
  const wish = useMemo(
    () => ({
      side: wanted === 'any' ? undefined : wanted === 'blue' ? (1 as const) : (0 as const),
      strength,
    }),
    [wanted, strength],
  );
  const back = useMemo(
    () => (ready ? generate(marks, keep, MANY, fresh, wish, seed) : undefined),
    [ready, marks, keep, fresh, wish, seed],
  );
  const noises = useMemo(() => {
    const random = seeded(seed + 100);
    return Array.from({ length: marks.length }, () => bell(random));
  }, [marks.length, seed]);
  const forward = useMemo(() => forwardCloud(marks, noises, keep), [marks, noises, keep]);
  const frames = way === 'back' ? back : forward;
  const now: Spot[] = frames?.[left] ?? [];
  const own = Math.min(follow, now.length - 1);
  const dot = now[own];
  const seen =
    dot && way === 'back' && left > 0 ? steered(marks, dot, keep[left]!, wish) : undefined;
  const heavy = seen
    ? seen.weights
        .map((w, i) => [w, i] as const)
        .sort((a, b) => b[0] - a[0])
        .slice(0, 5)
    : [];
  useEffect(() => {
    if (!playing || !ready || part !== 0) return;
    const end = way === 'back' ? 0 : steps;
    if (left === end) return setPlaying(false);
    const timer = setTimeout(
      () => setLeft(left + (way === 'back' ? -1 : 1)),
      4900 / (steps * speed),
    );
    return () => clearTimeout(timer);
  }, [playing, left, way, steps, speed, ready, part]);

  // The contest changes in place; the counter asks for a redraw.
  const [contest, setContest] = useState(() => newContest(1));
  const [training, setTraining] = useState(false);
  const [judgeRate, setJudgeRate] = useState(0.004);
  const [ganDot, setGanDot] = useState(0);
  const [, redraw] = useState(0);
  const restart = (s = contest.rounds + 7) => {
    setTraining(false);
    setContest(newContest(s));
  };
  const train = (rounds: number) => {
    for (let i = 0; i < rounds; i++) contestRound(contest, marks, judgeRate, 0.001);
    if (contest.losses.length > 4000) contest.losses.splice(0, contest.losses.length - 4000);
    redraw((n) => n + 1);
  };
  useEffect(() => {
    if (!training || part !== 1 || !ready) return;
    const timer = setInterval(() => {
      if (!document.hidden) train(5);
    }, 145);
    return () => clearInterval(timer);
  });
  const ganNoise = useMemo(() => {
    const random = seeded(5);
    return Array.from({ length: MANY }, () => bell(random));
  }, []);
  const made = part === 1 ? ganNoise.map((z) => forge(contest, z)) : [];
  const views =
    part === 1
      ? Array.from({ length: 900 }, (_, i) =>
          judge(contest, [
            ((i % 30) + 0.5) * ((2 * REACH) / 30) - REACH,
            REACH - (Math.floor(i / 30) + 0.5) * ((2 * REACH) / 30),
          ]),
        )
      : [];
  const fake = made[ganDot];
  const belief = fake ? judge(contest, fake) : 0;
  const hint = fake ? betterWay(contest, fake) : undefined;
  const losses = contest.losses;
  const every = Math.max(1, Math.ceil(losses.length / 200));
  const curve = (which: 0 | 1) =>
    Array.from({ length: Math.ceil(losses.length / every) }, (_, i) => {
      const part = losses.slice(i * every, (i + 1) * every);
      return part.reduce((s, l) => s + l[which], 0) / part.length;
    });
  const curves = [curve(0), curve(1)] as const;
  const highest = Math.max(1.5, ...curves.flat());

  // The picture map.
  const [kind, setKind] = useState<Filled | undefined>('square');
  const [size, setSize] = useState(4.5);
  const [picture, setPicture] = useState(() => filled('square', 4.5));
  const [pen, setPen] = useState(0);
  const [place, moveTo] = useState<[number, number]>();
  const setPlace = (p?: [number, number]) => {
    setTime(-1);
    moveTo(p);
  };
  const [draws, setDraws] = useState(() => seeded(12));
  const code = useMemo(() => encode(picture), [picture]);
  const atlas = useMemo(
    () =>
      part === 2
        ? Array.from({ length: 81 }, (_, i) =>
            decode([((i % 9) - 4) * 0.6, (4 - Math.floor(i / 9)) * 0.6]),
          )
        : [],
    [part],
  );
  const trip = useMemo(
    () => (time >= 0 ? encodedTrip(picture, to, size, time) : undefined),
    [time, picture, to, size],
  );
  const at = trip?.place ?? place ?? code.middle;
  const output = useMemo(() => decode(at), [at[0], at[1]]);
  const same = decode(code.middle);
  const paint = (x: number, y: number) => {
    setKind(undefined);
    setPlace(undefined);
    setPicture((p) =>
      p.map((v, i) => {
        const near = Math.min(
          1,
          Math.max(0, 1.6 - Math.hypot((i % SIDE) + 0.5 - x, Math.floor(i / SIDE) + 0.5 - y)),
        );
        return pen ? Math.min(v, 1 - near) : Math.max(v, near);
      }),
    );
  };
  const MX = (v: number) =>
    Number(((Math.min(2.7, Math.max(-2.7, v)) + 2.7) * (BOX / 5.4)).toFixed(1));
  const MY = (v: number) =>
    Number(((2.7 - Math.min(2.7, Math.max(-2.7, v))) * (BOX / 5.4)).toFixed(1));

  const press = (px: number, py: number) => {
    const extent = REACH / (magnify ? 2 : 1);
    const x = (px * 2 - 1) * extent;
    const y = (1 - py * 2) * extent;
    if (tool === 'pick') {
      const from = part === 1 ? made : now;
      let best = 0;
      from.forEach((d, i) => {
        if (Math.hypot(d[0] - x, d[1] - y) < Math.hypot(from[best]![0] - x, from[best]![1] - y))
          best = i;
      });
      setPlaying(false);
      setTraining(false);
      return (part === 1 ? setGanDot : setFollow)(best);
    }
    const c = (v: number) => Math.round(Math.min(1, Math.max(-1, v)) * 100) / 100;
    setLayout(undefined);
    if (marks.length >= 250) return;
    setTraining(false);
    setPlaying(false);
    setMarks([...marks, { x: c(x), y: c(y), side: tool === 'blue' ? 1 : 0, test: false }]);
  };
  const seek = (v: number) => {
    setPlaying(false);
    setLeft(Math.min(steps, Math.max(0, v)));
  };
  useEffect(() => {
    setMounted(true);
    const q = new URLSearchParams(location.search);
    const i = choices.indexOf(q.get('model') ?? '');
    if (i >= 0) setPart(i);
    if (choices[i] === 'vae') {
      const percent = q.get('mix'),
        index = q.get('pixel');
      if (percent && /^\d{1,3}$/.test(percent) && Number(percent) <= 100) setTime(Number(percent));
      if (index && /^[1-9]\d{0,2}$/.test(index) && Number(index) <= SIDE * SIDE) {
        pickPixel(Number(index) - 1);
        setLoss(true);
      }
    }
    const k = q.get('t');
    if (k && /^\d+$/.test(k)) seek(Number(k));
    if (q.get('sampler') === 'ddpm') setFresh(true);
    function pause() {
      if (document.hidden) {
        setPlaying(false);
        setTraining(false);
      }
    }
    document.addEventListener('visibilitychange', pause);
    return () => document.removeEventListener('visibilitychange', pause);
  }, []);
  useEffect(() => {
    if (part !== 2 || !showLoss || location.hash !== '#pixels') return;
    const id = requestAnimationFrame(() =>
      document.getElementById('pixels')?.scrollIntoView({ block: 'start' }),
    );
    return () => cancelAnimationFrame(id);
  }, [part, showLoss]);
  useLocaleCarry(
    'generate',
    () => ({
      part,
      layout,
      marks,
      tool,
      way,
      steps,
      plan,
      fresh,
      want,
      strength,
      seed,
      left,
      follow,
      speed,
      contest: packGAN(contest),
      judgeRate,
      ganDot,
      kind,
      size,
      picture,
      pen,
      place,
      draws: draws.state(),
      to,
      time,
      pixel,
      showLoss,
      magnify,
    }),
    (s) => {
      if (!validGen(s)) return;
      setPart(s.part);
      setLayout(s.layout);
      setMarks(s.marks);
      setTool(s.tool);
      setWay(s.way);
      setSteps(s.steps);
      setPlan(s.plan);
      setFresh(s.fresh);
      setWant(s.want);
      setStrength(s.strength);
      setSeed(s.seed);
      setLeft(s.left);
      setFollow(s.follow);
      setSpeed(s.speed);
      setContest(unpackGAN(s.contest));
      setJudgeRate(s.judgeRate);
      setGanDot(s.ganDot);
      setKind(s.kind);
      setSize(s.size);
      setPicture(s.picture);
      setPen(s.pen);
      moveTo(s.place);
      setDraws(() => seeded(s.draws));
      setTo(s.to);
      setTime(s.time);
      pickPixel(s.pixel ?? 2 * SIDE + 6);
      setLoss(s.showLoss);
      zoom(s.magnify);
    },
  );
  const dataBar = (
    <>
      <div className="tx-examples" role="group" aria-label={t.data}>
        {layouts.map((name) => (
          <button
            key={name}
            type="button"
            aria-pressed={name === layout}
            onClick={() => {
              setTool('pick');
              setPlaying(false);
              setFollow(0);
              setLayout(name);
              setMarks(makeMarks(name));
              restart(1);
            }}
          >
            {t.layouts[name]}
          </button>
        ))}
        <button
          type="button"
          onClick={() => {
            setLayout(undefined);
            setPlaying(false);
            setFollow(0);
            setMarks([]);
            setTool('blue');
            restart(1);
          }}
        >
          {t.clear}
        </button>
      </div>
    </>
  );
  const toolBar = (
    <>
      {marks.length >= 250 && (
        <p role="status">
          {tr(
            'The canvas has 250 examples. Choose a preset or clear it to start again.',
            '画板已有 250 个样本，请选预设或清空再试。',
          )}
        </p>
      )}
      <Choice
        name={t.tool}
        options={(['pick', 'blue', 'orange'] as const).map((x) => [x, t.tools[x]] as const)}
        value={tool}
        onChange={(v) => {
          setTool(v);
          setPlaying(false);
          setTraining(false);
        }}
      />
    </>
  );

  return (
    <div className="tx gn-lab" data-ready={mounted}>
      <div className="gn-toolbar">
        <div className="ex-steps" role="group" aria-label={tr('Model', '模型')}>
          {t.parts.map((name, i) => (
            <button
              key={name}
              aria-label={name}
              type="button"
              aria-pressed={i === part}
              onClick={() => {
                setTraining(false);
                setPlaying(false);
                setPart(i);
                setTool('pick');
              }}
            >
              {[<Waves key="d" />, <Network key="g" />, <Shapes key="v" />][i]}
              {[tr('Diffusion', '扩散模型'), 'GAN', 'VAE'][i]}
            </button>
          ))}
        </div>
        {part < 2 ? dataBar : <p>{t.intro[2]}</p>}
      </div>

      {part === 0 && (
        <div className="ex-field">
          <div className="ex-side gn-live">
            <div className="gn-board" data-zoom={magnify}>
              <Plane
                locale={locale}
                width={BOX}
                height={BOX}
                steps={[40, 40]}
                className="ex-plane ex-big"
                label={t.plane}
                onPress={press}
              >
                <g transform={magnify ? 'translate(-240 -240) scale(2)' : undefined}>
                  <ScatterGrid />
                  <Data marks={marks} />
                  {now.map((d, i) => (
                    <circle
                      key={i}
                      cx={X(d[0])}
                      cy={Y(d[1])}
                      r="3.2"
                      fill="#ebfaff"
                      opacity={0.86}
                    />
                  ))}
                  {seen &&
                    dot &&
                    heavy.map(([w, i]) => (
                      <path
                        key={i}
                        d={`M${X(dot[0])} ${Y(dot[1])}L${X(marks[i]!.x)} ${Y(marks[i]!.y)}`}
                        stroke={tint[marks[i]!.side]}
                        strokeWidth={(1 + 4 * w).toFixed(1)}
                        opacity={0.58}
                      />
                    ))}
                  {dot && frames && (
                    <FocusTrace
                      dot={dot}
                      guess={seen?.guess}
                      limit={magnify ? 1.2 : 2.4}
                      trail={(way === 'back'
                        ? frames.slice(left).reverse()
                        : frames.slice(0, left + 1)
                      ).map((s) => s[own]!)}
                    />
                  )}
                </g>
              </Plane>
              <div className="gn-key">
                <button type="button" aria-pressed={magnify} onClick={() => zoom(!magnify)}>
                  {tr('Zoom', '放大')} 2×
                </button>
                <span>
                  <i />
                  {tr('Examples', '样本')}
                </span>
                <span>
                  <i />
                  {tr('Current dots', '当前点')}
                </span>
                <span>
                  <i />
                  {tr('Track', '跟踪')}
                </span>
                {way === 'back' && (
                  <span>
                    <i />
                    {tr('Estimate', '估计')}
                  </span>
                )}
              </div>
              {ready && (
                <div className="gn-transport">
                  <button
                    type="button"
                    className="gn-play"
                    aria-label={playing ? t.pause : t.play}
                    onClick={() => {
                      const end = way === 'back' ? 0 : steps;
                      if (!playing && left === end) setLeft(steps - end);
                      setPlaying(!playing);
                    }}
                  >
                    {playing ? (
                      <Pause size={18} fill="currentColor" />
                    ) : (
                      <Play size={18} fill="currentColor" />
                    )}
                    {playing ? t.pause : t.play}
                  </button>
                  <button
                    type="button"
                    disabled={left === (way === 'back' ? steps : 0)}
                    aria-label={tr('Previous frame', '上一帧')}
                    onClick={() => seek(left + (way === 'back' ? 1 : -1))}
                  >
                    <ChevronLeft />
                  </button>
                  <button
                    type="button"
                    disabled={left === (way === 'back' ? 0 : steps)}
                    aria-label={tr('Next frame', '下一帧')}
                    onClick={() => seek(left + (way === 'back' ? -1 : 1))}
                  >
                    <ChevronRight />
                  </button>
                  <input
                    type="range"
                    aria-label={t.step}
                    value={left}
                    min="0"
                    max={steps}
                    step="1"
                    onChange={(e) => seek(e.target.valueAsNumber)}
                  />
                  <b>t = {left}</b>
                  <select
                    aria-label={tr('Playback speed', '播放速度')}
                    value={speed}
                    onChange={(e) => setSpeed(Number(e.target.value))}
                  >
                    {[0.5, 1, 2].map((v) => (
                      <option key={v} value={v}>
                        {v}×
                      </option>
                    ))}
                  </select>
                </div>
              )}
            </div>
            {ready && (
              <Slider
                name={tr('Tracked dot', '跟踪点编号')}
                value={own + 1}
                min={1}
                max={now.length}
                step={1}
                digits={0}
                onChange={(i) => {
                  setFollow(i - 1);
                  setTool('pick');
                  setPlaying(false);
                }}
              />
            )}
            {toolBar}
            <p>{t.intro[part]}</p>
            <p className="tx-note">
              {t.legend} {way === 'back' && t.legendBack}
            </p>
          </div>
          <div className="ex-side">
            {!ready ? (
              <p>{t.need}</p>
            ) : (
              <>
                {frames && (
                  <Strip frames={frames} own={own} left={left} way={way} seek={seek} zh={zh} />
                )}
                {dot && (
                  <section className="gn-follow">
                    <div>
                      <b>{tr('Current position', '当前位置')}</b>
                      <strong>{spot(dot)}</strong>
                    </div>
                    {seen && (
                      <div>
                        <b>{tr('Clean estimate', '干净点估计')}</b>
                        <strong>{spot(seen.guess)}</strong>
                      </div>
                    )}
                    <div className="gn-mix">
                      <b>{tr('Signal scale √ᾱ', '信号系数 √ᾱ')}</b>
                      <span>
                        <i style={{ width: 100 * Math.sqrt(keep[left]!) + '%' }} />
                      </span>
                      <strong>{Math.sqrt(keep[left]!).toFixed(3)}</strong>
                    </div>
                    {now.some(
                      (p) => Math.max(Math.abs(p[0]), Math.abs(p[1])) > (magnify ? 1.2 : 2.4),
                    ) && (
                      <p className="tx-note">
                        {tr('Outside the window', '超出画面')} ·{' '}
                        {
                          now.filter(
                            (p) => Math.max(Math.abs(p[0]), Math.abs(p[1])) > (magnify ? 1.2 : 2.4),
                          ).length
                        }
                        /{now.length}
                      </p>
                    )}
                    {seen && (
                      <ReverseMath
                        step={left}
                        own={own}
                        fresh={fresh}
                        dot={dot}
                        guess={seen.guess}
                        next={back![left - 1]![own]!}
                        keep={keep}
                        seed={seed}
                        zh={zh}
                      />
                    )}
                  </section>
                )}
                <div className="gn-mode">
                  <Choice
                    name={t.way}
                    options={(['out', 'back'] as const).map((w) => [w, t.ways[w]] as const)}
                    value={way}
                    onChange={(v) => {
                      setPlaying(false);
                      setWay(v);
                    }}
                  />
                  <button
                    type="button"
                    onClick={() => {
                      setSeed(seed + 1);
                      setPlaying(false);
                    }}
                  >
                    <Dices size={18} />
                    {t.again}
                  </button>
                </div>
                <div className="gn-config">
                  {way === 'back' && (
                    <>
                      <b>{t.want}</b>
                      <Choice
                        name={t.want}
                        options={(['any', 'blue', 'orange'] as const)
                          .filter((w) => w === 'any' || twoColours)
                          .map((w) => [w, t.wants[w]] as const)}
                        value={wanted}
                        onChange={setWant}
                      />
                      {wanted !== 'any' && (
                        <>
                          <Slider
                            name={t.strength}
                            value={strength}
                            min={0}
                            max={4}
                            step={0.5}
                            digits={1}
                            onChange={setStrength}
                          />
                          <p className="tx-note">{t.strengthNote}</p>
                        </>
                      )}
                      <label className="ex-tick">
                        <input
                          type="checkbox"
                          checked={fresh}
                          onChange={(e) => setFresh(e.target.checked)}
                        />{' '}
                        {t.fresh}
                      </label>
                    </>
                  )}
                  <b>{t.steps}</b>
                  <Choice
                    name={t.steps}
                    options={[3, 10, 40].map((n) => [n, String(n)] as const)}
                    value={steps}
                    onChange={(n) => {
                      setLeft(Math.round((left / steps) * n));
                      setSteps(n);
                      setPlaying(false);
                    }}
                  />
                  <b>{t.plan}</b>
                  <Choice
                    name={t.plan}
                    options={(['cosine', 'even'] as const).map((p) => [p, t.plans[p]] as const)}
                    value={plan}
                    onChange={setPlan}
                  />
                </div>
                <h2>{t.mix}</h2>
                <p>
                  {t.share(left)}
                  <Formula
                    tex={String.raw`A=\bar\alpha_t\approx ${Number(keep[left]!.toFixed(5))}`}
                  />
                  {tr('. Each coordinate is scaled by ', '。每个坐标乘以 ')}
                  <Formula tex={String.raw`\sqrt A`} />
                  {zh ? '。' : '.'}
                </p>
                {way === 'out' && dot && (
                  <>
                    <AddNoiseMath
                      zh={zh}
                      k={keep[left]!}
                      m={marks[own]!}
                      noise={noises[own]!}
                      dot={dot}
                    />
                  </>
                )}
                {way === 'back' && dot && !seen && <p>{t.clean}</p>}
                {seen && dot && (
                  <>
                    <p>{t.guessNote}</p>
                    <ul className="ex-votes">
                      {heavy.map(([w, i]) => (
                        <li key={i}>
                          <i style={{ background: marks[i]!.side ? BLUE : ORANGE }} />{' '}
                          {spot([marks[i]!.x, marks[i]!.y])} {t.weight} {(w * 100).toFixed(0)}%
                        </li>
                      ))}
                    </ul>
                    {heavy[0] && (
                      <CloudMath
                        zh={zh}
                        k={keep[left]!}
                        m={marks[heavy[0][1]]!}
                        dot={dot}
                        index={heavy[0][1]}
                        seen={seen}
                        strength={strength}
                      />
                    )}
                    <p>
                      {seen.own ? (
                        <>
                          {t.guided(t.wants[wanted].toLowerCase())[0]}: {spot(seen.plain)}
                          <br />
                          {t.guided(t.wants[wanted].toLowerCase())[1]}: {spot(seen.own)}
                          <br />
                          {t.guided('')[2]}: <b>{spot(seen.guess)}</b>
                        </>
                      ) : (
                        <>
                          {t.guess}: <b>{spot(seen.guess)}</b>
                        </>
                      )}
                      <br />
                      {t.noise}: <b>{spot(noiseIn(dot, seen.guess, keep[left]!))}</b>
                    </p>
                    <p>
                      {t.next}: <b>{spot(back![left - 1]![own]!)}</b>.{' '}
                      {fresh && left > 1 && t.nextNoise}
                    </p>
                  </>
                )}
                <p className="tx-note">{t.real}</p>
              </>
            )}
          </div>
        </div>
      )}

      {part === 1 && (
        <div className="ex-field">
          <div className="ex-side gn-live">
            <div className="gn-board" data-zoom={magnify}>
              <Plane
                locale={locale}
                width={BOX}
                height={BOX}
                steps={[40, 40]}
                className="ex-plane ex-big"
                label={t.ganPlane}
                onPress={press}
              >
                <g transform={magnify ? 'translate(-240 -240) scale(2)' : undefined}>
                  <ScatterGrid />
                  {views.map((p, i) => (
                    <rect
                      key={i}
                      x={(i % 30) * 16}
                      y={Math.floor(i / 30) * 16}
                      width="16"
                      height="16"
                      fill={p > 0.5 ? '#1269f8' : '#ff7200'}
                      fillOpacity={(Math.abs(p - 0.5) * 0.6).toFixed(3)}
                    />
                  ))}
                  <Data marks={marks} />
                  {made.map((d, i) => (
                    <circle key={i} cx={X(d[0])} cy={Y(d[1])} r="3" fill="#fff" />
                  ))}
                  {fake && hint && (
                    <>
                      <path
                        d={`M${X(fake[0])} ${Y(fake[1])}l${((hint[0] / (Math.hypot(...hint) || 1)) * 36).toFixed(1)} ${((-hint[1] / (Math.hypot(...hint) || 1)) * 36).toFixed(1)}`}
                        stroke="var(--yellow)"
                        strokeWidth="5"
                      />
                      <circle
                        cx={X(fake[0])}
                        cy={Y(fake[1])}
                        r="9"
                        fill="none"
                        stroke="white"
                        strokeWidth="3"
                      />
                    </>
                  )}
                </g>
              </Plane>
              <div className="gn-key">
                <button type="button" aria-pressed={magnify} onClick={() => zoom(!magnify)}>
                  {tr('Zoom', '放大')} 2×
                </button>
                <span>
                  <i />
                  {tr('Data', '数据')}
                </span>
                <span>
                  <i />
                  {tr('Generated', '生成')}
                </span>
                <span>
                  <i />
                  {tr('Tracked', '跟踪点')}
                </span>
              </div>
            </div>
            <Slider
              name={tr('Tracked generator input', '跟踪生成器输入')}
              value={ganDot + 1}
              min={1}
              max={MANY}
              step={1}
              digits={0}
              onChange={(v) => {
                setGanDot(v - 1);
                setTraining(false);
                setTool('pick');
              }}
            />
            {toolBar}
            <p>{t.intro[part]}</p>
            <p className="tx-note">{t.ganLegend}</p>
          </div>
          <div className="ex-side">
            {!ready ? (
              <p>{t.need}</p>
            ) : (
              <>
                <div className="tx-examples">
                  <button type="button" className="tx-add" onClick={() => setTraining(!training)}>
                    {training ? t.pause : t.run}
                  </button>
                  <button type="button" disabled={training} onClick={() => train(10)}>
                    {t.ten}
                  </button>
                  <button type="button" onClick={() => restart()}>
                    {t.reset}
                  </button>
                </div>
                <div className="gn-tally">
                  <p>
                    {t.rounds}: <b>{contest.rounds.toLocaleString('en-US')}</b>
                  </p>
                  <p>
                    {t.reach} (d &lt; 0.15) · <b>{Math.round(covered(marks, made) * 100)}%</b>
                  </p>
                </div>
                <button type="button" className="gn-same" onClick={() => restart(1)}>
                  {tr('Replay from original weights', '从最初权重重来')}
                </button>
                <b>{t.judgeSpeed}</b>
                <Choice
                  name={t.judgeSpeed}
                  options={[0.0003, 0.004, 0.03].map((r, i) => [r, t.speeds[i]!] as const)}
                  value={judgeRate}
                  onChange={setJudgeRate}
                />
                {fake && (
                  <>
                    <GeneratorPath c={contest} z={ganNoise[ganDot]!} zh={zh} />
                    <p>
                      {t.ganDot(spot(fake), `${(belief * 100).toFixed(1)}%`)}
                      {Math.max(Math.abs(fake[0]), Math.abs(fake[1])) > (magnify ? 1.2 : 2.4) &&
                        tr(' This point is outside the plot.', ' 这个点在画面外。')}
                    </p>

                    <p className="tx-note">{t.ganArrow}</p>
                  </>
                )}
                {curves[0].length > 1 && (
                  <>
                    <b>{t.loss}</b>
                    <svg viewBox="0 0 460 160" className="ex-curve" role="img" aria-label={t.loss}>
                      <path
                        d={`M44 ${(150 - (0.693 / highest) * 140).toFixed(1)}H455`}
                        stroke="var(--line-strong)"
                        strokeDasharray="5 5"
                      />
                      <text
                        x="38"
                        y={Number((155 - (0.693 / highest) * 140).toFixed(1))}
                        textAnchor="end"
                        fontSize="13"
                        fill="var(--muted)"
                      >
                        0.69
                      </text>
                      {curves.map((c, k) => (
                        <path
                          key={k}
                          d={`M${c.map((v, i) => `${(44 + (411 * i) / (c.length - 1)).toFixed(1)} ${(150 - (v / highest) * 140).toFixed(1)}`).join('L')}`}
                          fill="none"
                          stroke={k ? 'var(--purple)' : 'var(--green)'}
                          strokeWidth="2.5"
                        />
                      ))}
                    </svg>
                    <p>
                      <b style={{ color: 'var(--green)' }}>
                        {t.judgeLoss} {show(curves[0].at(-1)!)}
                      </b>{' '}
                      ·{' '}
                      <b style={{ color: 'var(--purple)' }}>
                        {t.forgerLoss} {show(curves[1].at(-1)!)}
                      </b>
                    </p>
                  </>
                )}
                <p className="tx-note">{t.ganNote}</p>
                {contest.rounds > 4000 && (
                  <p>{tr('Plot shows the latest 4,000 rounds.', '曲线显示最近 4,000 轮。')}</p>
                )}
              </>
            )}
          </div>
        </div>
      )}

      {part === 2 && (
        <div className="ex-vae">
          <div className="ex-side">
            <b>{t.draw}</b>
            <Plane
              locale={locale}
              width={SIDE}
              height={SIDE}
              steps={[SIDE, SIDE]}
              className="ex-picture is-canvas"
              label={t.draw}
              drag
              onPress={(x, y) => paint(x * SIDE, y * SIDE)}
            >
              <rect width={SIDE} height={SIDE} fill="var(--paper)" />
              {picture.map((p, i) => (
                <rect
                  key={i}
                  x={i % SIDE}
                  y={Math.floor(i / SIDE)}
                  width="1"
                  height="1"
                  fill={INK}
                  fillOpacity={p.toFixed(3)}
                  stroke="var(--soft)"
                  strokeWidth="0.04"
                />
              ))}
            </Plane>
            <div className="tx-examples">
              {(Object.keys(t.shapes) as Filled[]).map((k) => (
                <button
                  key={k}
                  type="button"
                  aria-pressed={k === kind}
                  onClick={() => {
                    setKind(k);
                    setPlace(undefined);
                    setPicture(filled(k, size));
                  }}
                >
                  {t.shapes[k]}
                </button>
              ))}
              <button
                type="button"
                onClick={() => {
                  setKind(undefined);
                  setPlace(undefined);
                  setPicture(picture.map(() => 0));
                }}
              >
                {t.wipe}
              </button>
            </div>
            <Slider
              name={t.size}
              value={size}
              min={2.5}
              max={6.5}
              step={0.1}
              digits={1}
              onChange={(v) => {
                setSize(v);
                setPlace(undefined);
                const k = kind ?? 'square';
                setKind(k);
                setPicture(filled(k, v));
              }}
            />
            <b>{t.brush}</b>
            <Choice
              name={t.brush}
              options={t.brushes.map((b, i) => [i, b] as const)}
              value={pen}
              onChange={setPen}
            />
          </div>
          <div className="ex-side">
            <b>{t.map}</b>
            <Plane
              locale={locale}
              width={BOX}
              height={BOX}
              steps={[27, 27]}
              className="ex-plane ex-big"
              label={t.map}
              drag
              onPress={(x, y) => setPlace([x * 5.4 - 2.7, 2.7 - y * 5.4])}
            >
              {atlas.map((v, i) => (
                <g
                  key={i}
                  transform={`translate(${((i % 9) * BOX) / 9 + 3} ${(Math.floor(i / 9) * BOX) / 9 + 3})`}
                >
                  {v.map((p, j) =>
                    p > 0.04 ? (
                      <rect
                        key={j}
                        x={((j % SIDE) * 3.38).toFixed(2)}
                        y={(Math.floor(j / SIDE) * 3.38).toFixed(2)}
                        width="3.4"
                        height="3.4"
                        fill="#9ed0ff"
                        fillOpacity={(p * 0.56).toFixed(2)}
                      />
                    ) : null,
                  )}
                </g>
              ))}
              {trip && (
                <path
                  stroke="#fcfdff"
                  strokeWidth="2.7"
                  strokeDasharray="6 4"
                  fill="none"
                  d={`M${MX(trip.from[0])} ${MY(trip.from[1])}L${MX(trip.end[0])} ${MY(trip.end[1])}`}
                />
              )}
              {places.map(([k, x, y], i) => (
                <circle
                  key={i}
                  cx={MX(x)}
                  cy={MY(y)}
                  r="5"
                  fill={[tint[1], tint[0], tint[2]][k]}
                  stroke="var(--paper)"
                />
              ))}
              <ellipse
                cx={MX(code.middle[0])}
                cy={MY(code.middle[1])}
                rx={Math.max(7, (code.spread[0] * BOX) / 5.4).toFixed(1)}
                ry={Math.max(7, (code.spread[1] * BOX) / 5.4).toFixed(1)}
                fill="var(--yellow)"
                fillOpacity="0.4"
                stroke="#fdd841"
                strokeWidth="2"
              />
              <path
                d={`M${MX(at[0]) - 10} ${MY(at[1])}h20M${MX(at[0])} ${MY(at[1]) - 10}v20`}
                stroke="white"
                strokeWidth="4"
              />
            </Plane>
            <p className="tx-note">{t.mapLegend}</p>
            {(Math.abs(at[0]) > 2.7 || Math.abs(at[1]) > 2.7) && (
              <p role="status">
                {tr(
                  'Outside the map. The cross stops at the edge. The decoder still uses the full coordinates.',
                  '坐标超出地图，十字停在边缘。解码器仍使用原坐标。',
                )}
              </p>
            )}
          </div>
          <div className="ex-side">
            <b>{t.redrawn}</b>
            <Picture v={output} label={t.redrawn} />
            <b>
              {tr('Decoded at', '解码位置')} {spot(at)}
            </b>
            <label className="ex-tick">
              <input
                type="checkbox"
                checked={showLoss}
                onChange={(e) => setLoss(e.target.checked)}
              />{' '}
              {tr('Compare with your input', '对比输入图案')}
            </label>
            {showLoss && (
              <div className="gn-diff">
                <Picture
                  v={output.map((v, i) => Math.abs(v - picture[i]!))}
                  label={tr('Absolute difference', '像素绝对差')}
                />
                <p>
                  {tr('Mean absolute pixel difference', '像素绝对差的平均值')}{' '}
                  <b>
                    {showFine(
                      output.reduce((s, v, i) => s + Math.abs(v - picture[i]!), 0) / picture.length,
                      4,
                    )}
                  </b>
                </p>
              </div>
            )}
            <div className="tx-examples">
              <button
                type="button"
                aria-pressed={!place && time < 0}
                onClick={() => setPlace(undefined)}
              >
                {t.mine}
              </button>
              <button
                type="button"
                onClick={() => {
                  const z = bell(draws);
                  setPlace([
                    code.middle[0] + code.spread[0] * z[0],
                    code.middle[1] + code.spread[1] * z[1],
                  ]);
                }}
              >
                {t.sample}
              </button>
              <button type="button" onClick={() => setPlace(bell(draws))}>
                {t.random}
              </button>
            </div>
            <Slider
              name={t.across}
              value={at[0]}
              min={-2.7}
              max={2.7}
              step={0.05}
              digits={2}
              onChange={(v) => setPlace([v, at[1]])}
            />
            <Slider
              name={t.up}
              value={at[1]}
              min={-2.7}
              max={2.7}
              step={0.05}
              digits={2}
              onChange={(v) => setPlace([at[0], v])}
            />
            <p>
              {t.middle}: <b>{spot(code.middle)}</b>
              <br />
              {t.cloud}: <b>{spot(code.spread)}</b>
              <br />
              {t.vaeLoss[0]}:{' '}
              <b>{show(redrawLoss(picture, same) - redrawLoss(picture, picture), 1)}</b>
              <br />
              {t.vaeLoss[1]}: <b>{show(tidyLoss(code.middle, code.spread), 1)}</b>
            </p>
            <MathLine
              zh={zh}
              compact
              label={tr('Distance from the mean in standard deviations', '离均值几个标准差？')}
              {...latentOffset(at, code.middle, code.spread)}
            />
            <p className="tx-note">
              {tr(
                'Move the cross. Each offset is measured in the encoder’s own units of spread. At the centre both are zero.',
                '移动十字。两个方向的偏移分别除以各自的标准差。回到中心时它们都为零。',
              )}
            </p>
          </div>
          <LatentTravel
            zh={zh}
            to={to}
            setTo={(k) => {
              setTo(k);
              setTime(time < 0 ? 50 : time);
            }}
            size={size}
            start={code.middle}
            time={time}
            seek={setTime}
            names={t.shapes}
          />
          {showLoss && (
            <PixelMath
              zh={zh}
              input={picture}
              out={output}
              mean={same}
              code={code}
              pixel={pixel}
              pick={pickPixel}
            />
          )}
          <p className="tx-note">
            {t.vaeNote} {t.vaeStrange}{' '}
            {t.facts(facts.trained.toLocaleString('en-US'), facts.params.toLocaleString('en-US'))}
          </p>
        </div>
      )}
    </div>
  );
}

export default withReadyControls(GenerateExplainer);

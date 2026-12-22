import { useEffect, useMemo, useState } from 'react';
import { layouts, makeMarks, type Layout, type Mark, type Spot } from '../lib/classic-ml';
import {
  addNoise,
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
  softLoss,
  steered,
  type Schedule,
} from '../lib/generate-lab';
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

const BOX = 480;
const REACH = 2.4;
const BLUE = 'var(--blue)';
const ORANGE = 'var(--rust)';
const INK = 'var(--ink)';
const X = (v: number) => Number((((v + REACH) * BOX) / (2 * REACH)).toFixed(1));
const Y = (v: number) => Number((((REACH - v) * BOX) / (2 * REACH)).toFixed(1));
const n2 = (v: number) => showFine(v, 2);
const spot = (s: Spot) => `(${n2(s[0])}, ${n2(s[1])})`;
const MANY = 160;
type Way = 'out' | 'back';
type Want = 'any' | 'blue' | 'orange';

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
      'Mix a little noise into a dot again and again and it ends up anywhere. That direction is easy. The trick is to learn the way back: look at a noisy dot, guess the clean dot behind it, and move a small step that way. Starting from pure noise, this makes new dots that fit the data.',
      'Two networks train against each other. The forger turns random numbers into dots. The judge sees real and made dots and says how likely each is to be real. The judge learns to spot fakes, the forger learns to fool the judge. Nobody ever shows the forger the data.',
      'An encoder turns a picture into a place on a map with only two numbers. A decoder turns any place back into a picture. Training keeps the map without gaps, so a place nobody has used before still gives a sensible picture.',
    ],
    way: 'Direction',
    ways: { out: 'Add noise', back: 'Remove noise' } as Record<Way, string>,
    plane: 'Data dots in pale colours, and the dots at the current step in the text colour',
    legend:
      'Pale dots are the data. Strong dots are the ones being made noisy, or being made. The large ring is the dot you follow.',
    legendBack: 'The line shows its way so far, the star its best guess of the clean dot.',
    step: 'Noise left (steps)',
    play: 'Play',
    pause: 'Pause',
    again: 'Other random numbers',
    steps: 'Number of steps',
    plan: 'Noise schedule',
    plans: { even: 'Linear', cosine: 'Cosine' } as Record<Schedule, string>,
    fresh: 'Add fresh noise at each step back (DDPM). Without it: DDIM',
    want: 'Wanted colour',
    wants: { any: 'Any', blue: 'Blue', orange: 'Orange' } as Record<Want, string>,
    strength: 'Guidance strength',
    strengthNote:
      'At 0 the wish is ignored, at 1 it is followed exactly. Above 1 it is exaggerated: the dots usually fit the wish more surely but become less varied. Pushed too far, especially with few steps, they can miss the data altogether.',
    need: 'Add at least one data dot first.',
    mix: 'The dot you follow',
    share: (t: number, k: string) =>
      `After ${t} steps, ${k} of the original’s variance is left (ᾱ).`,
    out: '√ᾱ × original + √(1 − ᾱ) × noise:',
    guessNote:
      'The best guess is roughly a weighted average of all data dots. A dot counts more the better it explains this noisy dot. It is shifted slightly towards the noisy dot, because each data dot stands for a small cloud. The five largest weights:',
    weight: 'weight',
    guess: 'Guess of the clean dot',
    guided: (c: string) => [
      `Guess from all dots`,
      `Guess from ${c} dots only`,
      'Guided guess = all + strength × (wanted − all)',
    ],
    noise: 'So the noise in it must be',
    next: 'One step back: mix the guess and that noise again, with a little less noise',
    nextNoise: 'This time some of the noise is fresh, so the path jitters.',
    clean: 'No noise is left: this is a new dot.',
    real: 'Here the data is small enough to work out the best guess exactly. Image models cannot do that. A large neural network is trained to predict the noise, which comes to the same thing; because it only learns approximately, it makes pictures that were not in its training data.',
    rounds: 'Training rounds',
    run: 'Train',
    reset: 'Start again',
    ten: '10 rounds',
    judgeSpeed: 'How fast the judge learns',
    speeds: ['Slowly', 'Normally', 'Very fast'],
    ganPlane: 'Pale data dots, strong made dots, and the judge’s opinion as background',
    ganLegend:
      'The background is the judge’s opinion: blue where it thinks dots are real, orange where it thinks they are made, no colour where it cannot tell.',
    reach: 'Data dots with a made dot nearby',
    loss: 'Loss of judge and forger',
    judgeLoss: 'judge',
    forgerLoss: 'forger',
    ganDot: (d: string, p: string) =>
      `The ringed dot was made at ${d}. The judge gives it a ${p} chance of being real.`,
    ganLoss: 'The forger’s loss for it is −ln of that chance:',
    ganArrow:
      'The arrow shows which way the dot should move to look more real. The forger gets this hint from the judge and adjusts its weights.',
    ganNote:
      'When the two are evenly matched, the judge’s loss is close to 0.69: it is only guessing. Falling losses do not mean better dots here, so look at the picture. The forger often leaves out part of the data; this is called mode collapse.',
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
      'Pictures made by the decoder at 81 places. The coloured dots are 60 shapes it had not seen: blue circles, orange squares, green triangles. The encoder gives your drawing a small cloud of places, not a single point: the yellow oval. The cross is the place being decoded.',
    mine: 'From your place',
    sample: 'Draw from its cloud',
    random: 'Random place',
    vaeLoss: ['Redrawing error (0 = exact copy)', 'Tidiness (KL)'],
    vaeNote:
      'Training lowers the sum of the two. The first wants an exact copy. The second pulls every cloud towards the middle, with width 1, so clouds overlap and leave no gaps. That is also why the pictures look a little soft.',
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
      '给一个点一次次掺进一点噪声，最后它可能跑到任何地方。这个方向很容易。关键是学会往回走：看着一个带噪声的点，猜出它背后干净的点，再朝那边挪一小步。从纯噪声出发这样走，就能造出和数据相符的新点。',
      '两个网络互相较劲。造假者把随机数变成点。鉴定者既看真点也看造出来的点，说出每个点有多大可能是真的。鉴定者学着识破假的，造假者学着骗过鉴定者。造假者自己从来没看过数据。',
      '编码器把一张图变成地图上的一个位置，只用两个数。解码器把任意位置变回一张图。训练会让地图不留空洞，所以就算是没人用过的位置，也能给出像样的图。',
    ],
    way: '方向',
    ways: { out: '加噪声', back: '去噪声' } as Record<Way, string>,
    plane: '浅色的是数据点，颜色最重的是当前这一步的点',
    legend: '浅色点是数据。颜色重的点是正在被加噪声的点，或正在生成的点。大圆圈是你跟踪的点。',
    legendBack: '线是它走过的路，星号是它对干净点的最佳猜测。',
    step: '剩余的噪声（步）',
    play: '播放',
    pause: '暂停',
    again: '换一批随机数',
    steps: '一共几步',
    plan: '噪声时间表',
    plans: { even: '线性', cosine: '余弦' } as Record<Schedule, string>,
    fresh: '往回走时每步加一点新噪声（DDPM）。不加就是 DDIM',
    want: '想要的颜色',
    wants: { any: '都行', blue: '蓝色', orange: '橙色' } as Record<Want, string>,
    strength: '引导强度',
    strengthNote:
      '0 表示不理会要求，1 表示完全按要求。超过 1 就是夸大要求：点通常更稳地符合要求，但花样变少。推得太猛，尤其步数很少时，点会完全偏离数据。',
    need: '请先添加至少一个数据点。',
    mix: '你跟踪的点',
    share: (t: number, k: string) => `${t} 步之后，原来的方差还剩 ${k}（ᾱ）。`,
    out: '√ᾱ × 原来的点 + √(1 − ᾱ) × 噪声：',
    guessNote:
      '最佳猜测大致是所有数据点的加权平均。哪个数据点更能解释这个带噪声的点，它的权重就越大。结果会稍微偏向这个带噪声的点，因为每个数据点代表一小团云。权重最大的五个：',
    weight: '权重',
    guess: '猜测的干净点',
    guided: (c: string) => [
      '用所有点猜',
      `只用${c}点猜`,
      '引导后的猜测 = 所有点 + 强度 ×（想要的 − 所有点）',
    ],
    noise: '那么里面的噪声应该是',
    next: '往回走一步：把猜测和这份噪声重新混合，噪声少放一点',
    nextNoise: '这里有一部分噪声是新的，所以路线会抖动。',
    clean: '噪声已经去完：这就是一个新的点。',
    real: '这里数据很少，可以直接算出最佳猜测。图像模型做不到，所以要训练一个很大的神经网络去预测噪声，其实是同一件事。网络学到的只是近似，也正因为这样，它能画出训练数据里没有的图。',
    rounds: '已训练几轮',
    run: '训练',
    reset: '重新开始',
    ten: '训练 10 轮',
    judgeSpeed: '鉴定者学得多快',
    speeds: ['很慢', '正常', '非常快'],
    ganPlane: '浅色数据点、颜色重的造出来的点，背景是鉴定者的看法',
    ganLegend:
      '背景是鉴定者的看法：蓝色表示它觉得是真的，橙色表示它觉得是造的，没有颜色表示分不清。',
    reach: '附近有造出来的点的数据点',
    loss: '鉴定者和造假者的损失',
    judgeLoss: '鉴定者',
    forgerLoss: '造假者',
    ganDot: (d: string, p: string) => `带圈的点造在 ${d}。鉴定者认为它有 ${p} 的可能是真的。`,
    ganLoss: '造假者在这个点上的损失，是这个概率取 −ln：',
    ganArrow:
      '箭头表示这个点往哪边挪会更像真的。造假者从鉴定者那里得到这个提示，再调整自己的权重。',
    ganNote:
      '两边势均力敌时，鉴定者的损失接近 0.69，也就是只能乱猜。在这里，损失下降不代表点造得更好，要看图。造假者常常漏掉一部分数据，这叫模式崩溃。',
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
      '解码器在 81 个位置画出的图。彩色小点是 60 个它没见过的形状：蓝色是圆，橙色是方块，绿色是三角形。编码器给你的画的不是一个点，而是一小团位置，叫作“云”，就是黄色椭圆。十字是正在解码的位置。',
    mine: '回到我的画',
    sample: '从它的云里抽一个',
    random: '随机位置',
    vaeLoss: ['重画的误差（0 = 一模一样）', '整齐程度（KL）'],
    vaeNote:
      '训练要让两者之和变小。第一项要求照原样画出来。第二项把每团云往中间拉，并让宽度接近 1，这样云和云会重叠，不留空洞。图看起来有点软，也有这个原因。',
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
const Data = ({ marks }: { marks: readonly Mark[] }) =>
  marks.map((m, i) => (
    <circle
      key={i}
      cx={X(m.x)}
      cy={Y(m.y)}
      r="5"
      fill={m.side ? BLUE : ORANGE}
      fillOpacity="0.35"
    />
  ));

export default function GenerateExplainer({ locale }: { locale: Locale }) {
  const t = copy[locale];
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
  const now: Spot[] =
    way === 'back'
      ? (back?.[left] ?? [])
      : marks.map((m, i) => addNoise([m.x, m.y], noises[i]!, keep[left]!));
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
    if (!playing) return;
    const end = way === 'back' ? 0 : steps;
    if (left === end) return setPlaying(false);
    const timer = setTimeout(() => setLeft(left + (way === 'back' ? -1 : 1)), 2800 / steps);
    return () => clearTimeout(timer);
  }, [playing, left, way, steps]);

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
    redraw((n) => n + 1);
  };
  useEffect(() => {
    if (!training || part !== 1 || !ready) return;
    const timer = setInterval(() => train(15), 50);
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
    Array.from({ length: Math.floor(losses.length / every) }, (_, i) => {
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
  const [place, setPlace] = useState<[number, number]>();
  const [draws] = useState(() => seeded(12));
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
  const at = place ?? code.middle;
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
    const x = px * 2 * REACH - REACH;
    const y = REACH - py * 2 * REACH;
    if (tool === 'pick') {
      const from = part === 1 ? made : now;
      let best = 0;
      from.forEach((d, i) => {
        if (Math.hypot(d[0] - x, d[1] - y) < Math.hypot(from[best]![0] - x, from[best]![1] - y))
          best = i;
      });
      return (part === 1 ? setGanDot : setFollow)(best);
    }
    const c = (v: number) => Math.round(Math.min(1, Math.max(-1, v)) * 100) / 100;
    setLayout(undefined);
    setMarks([...marks, { x: c(x), y: c(y), side: tool === 'blue' ? 1 : 0, test: false }]);
  };
  const dataBar = (
    <>
      <div className="tx-examples" role="group" aria-label={t.data}>
        {layouts.map((name) => (
          <button
            key={name}
            type="button"
            aria-pressed={name === layout}
            onClick={() => {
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
      <b>{t.tool}</b>
      <Choice
        name={t.tool}
        options={(['pick', 'blue', 'orange'] as const).map((x) => [x, t.tools[x]] as const)}
        value={tool}
        onChange={setTool}
      />
    </>
  );

  return (
    <div className="tx">
      <div className="ex-steps" role="group">
        {t.parts.map((name, i) => (
          <button key={name} type="button" aria-pressed={i === part} onClick={() => setPart(i)}>
            {name}
          </button>
        ))}
      </div>
      <p className="ex-task">{t.intro[part]}</p>
      {part < 2 && dataBar}

      {part === 0 && (
        <div className="ex-field">
          <div className="ex-side">
            <Plane
              locale={locale}
              width={BOX}
              height={BOX}
              steps={[40, 40]}
              className="ex-plane ex-big"
              label={t.plane}
              onPress={press}
            >
              <Data marks={marks} />
              {now.map((d, i) => (
                <circle key={i} cx={X(d[0])} cy={Y(d[1])} r="3" fill={INK} />
              ))}
              {dot && (
                <>
                  {seen &&
                    heavy.map(([w, i]) => (
                      <path
                        key={i}
                        d={`M${X(dot[0])} ${Y(dot[1])}L${X(marks[i]!.x)} ${Y(marks[i]!.y)}`}
                        stroke={marks[i]!.side ? BLUE : ORANGE}
                        strokeWidth={(1 + 5 * w).toFixed(1)}
                        strokeOpacity="0.5"
                      />
                    ))}
                  {way === 'back' && left < steps && (
                    <path
                      d={`M${back!
                        .slice(left)
                        .map((s) => `${X(s[own]![0])} ${Y(s[own]![1])}`)
                        .join('L')}`}
                      fill="none"
                      stroke={INK}
                      strokeWidth="2"
                    />
                  )}
                  {way === 'out' && (
                    <path
                      d={`M${X(marks[own]!.x)} ${Y(marks[own]!.y)}L${X(dot[0])} ${Y(dot[1])}`}
                      stroke={INK}
                      strokeWidth="2"
                    />
                  )}
                  {seen && (
                    <path
                      d="M0 -11L3 -3L11 -3L5 3L7 11L0 6L-7 11L-5 3L-11 -3L-3 -3Z"
                      transform={`translate(${X(seen.guess[0])} ${Y(seen.guess[1])})`}
                      fill="var(--yellow)"
                      stroke={INK}
                      strokeWidth="1.5"
                    />
                  )}
                  <circle
                    cx={X(dot[0])}
                    cy={Y(dot[1])}
                    r="9"
                    fill="none"
                    stroke={INK}
                    strokeWidth="3"
                  />
                </>
              )}
            </Plane>
            {toolBar}
            <p className="tx-note">
              {t.legend} {way === 'back' && t.legendBack}
            </p>
          </div>
          <div className="ex-side">
            {!ready ? (
              <p>{t.need}</p>
            ) : (
              <>
                <Choice
                  name={t.way}
                  options={(['out', 'back'] as const).map((w) => [w, t.ways[w]] as const)}
                  value={way}
                  onChange={(w) => {
                    setWay(w);
                    setPlaying(false);
                  }}
                />
                <Slider
                  name={t.step}
                  value={left}
                  min={0}
                  max={steps}
                  step={1}
                  digits={0}
                  onChange={(v) => {
                    setPlaying(false);
                    setLeft(v);
                  }}
                />
                <div className="tx-examples">
                  <button
                    type="button"
                    className="tx-add"
                    onClick={() => {
                      const end = way === 'back' ? 0 : steps;
                      if (!playing && left === end) setLeft(steps - end);
                      setPlaying(!playing);
                    }}
                  >
                    {playing ? t.pause : t.play}
                  </button>
                  <button type="button" onClick={() => setSeed(seed + 1)}>
                    {t.again}
                  </button>
                </div>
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
                <h2>{t.mix}</h2>
                <p>{t.share(left, `${(keep[left]! * 100).toFixed(1)}%`)}</p>
                {way === 'out' && dot && (
                  <>
                    <p>{t.out}</p>
                    <p className="ex-math">
                      {n2(Math.sqrt(keep[left]!))} × {spot([marks[own]!.x, marks[own]!.y])} +{' '}
                      {n2(Math.sqrt(1 - keep[left]!))} × {spot(noises[own]!)} = <b>{spot(dot)}</b>
                    </p>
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
          <div className="ex-side">
            <Plane
              locale={locale}
              width={BOX}
              height={BOX}
              steps={[40, 40]}
              className="ex-plane ex-big"
              label={t.ganPlane}
              onPress={press}
            >
              {views.map((p, i) => (
                <rect
                  key={i}
                  x={(i % 30) * 16}
                  y={Math.floor(i / 30) * 16}
                  width="16"
                  height="16"
                  fill={p > 0.5 ? BLUE : ORANGE}
                  fillOpacity={(Math.abs(p - 0.5) * 0.6).toFixed(3)}
                />
              ))}
              <Data marks={marks} />
              {made.map((d, i) => (
                <circle key={i} cx={X(d[0])} cy={Y(d[1])} r="3" fill={INK} />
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
                    stroke={INK}
                    strokeWidth="3"
                  />
                </>
              )}
            </Plane>
            {toolBar}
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
                <p>
                  {t.rounds}: <b>{contest.rounds.toLocaleString('en-US')}</b>
                  <br />
                  {t.reach}: <b>{Math.round(covered(marks, made) * 100)}%</b>
                </p>
                <b>{t.judgeSpeed}</b>
                <Choice
                  name={t.judgeSpeed}
                  options={[0.0003, 0.004, 0.03].map((r, i) => [r, t.speeds[i]!] as const)}
                  value={judgeRate}
                  onChange={setJudgeRate}
                />
                {fake && (
                  <>
                    <p>{t.ganDot(spot(fake), `${(belief * 100).toFixed(1)}%`)}</p>
                    <p>
                      {t.ganLoss} <b>{n2(softLoss(Math.log(belief / (1 - belief))))}</b>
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
                        fill="var(--muted)"
                        fillOpacity={(p * 0.6).toFixed(2)}
                      />
                    ) : null,
                  )}
                </g>
              ))}
              {places.map(([k, x, y], i) => (
                <circle
                  key={i}
                  cx={MX(x)}
                  cy={MY(y)}
                  r="5"
                  fill={[BLUE, ORANGE, 'var(--green)'][k]}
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
                stroke={INK}
                strokeWidth="3"
              />
              <path
                d={`M${MX(at[0]) - 10} ${MY(at[1])}h20M${MX(at[0])} ${MY(at[1]) - 10}v20`}
                stroke={INK}
                strokeWidth="4"
              />
            </Plane>
            <p className="tx-note">{t.mapLegend}</p>
          </div>
          <div className="ex-side">
            <b>{t.redrawn}</b>
            <Picture v={output} label={t.redrawn} />
            <div className="tx-examples">
              <button type="button" aria-pressed={!place} onClick={() => setPlace(undefined)}>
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
          </div>
          <p className="tx-note">
            {t.vaeNote} {t.vaeStrange}{' '}
            {t.facts(facts.trained.toLocaleString('en-US'), facts.params.toLocaleString('en-US'))}
          </p>
        </div>
      )}
    </div>
  );
}

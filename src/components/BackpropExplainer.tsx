import { useEffect, useMemo, useState } from 'react';
import {
  backward,
  bends,
  correct,
  forward,
  layerSize,
  lossOf,
  makeMlp,
  meanLoss,
  lossPoints,
  singleStep,
  changeWeight,
  slopeAt,
  slopes,
  START,
  withWeight,
  type Bend,
} from '../lib/backprop-net';
import { dots, sideOf, type Pattern } from '../lib/lesson-nets';
import { show } from '../lib/lesson-math';
import type { Locale } from '../lib/types';
import { Choice, Slider } from './lesson/kit';
import '../styles/transformer-explainer.css';
import '../styles/explainers.css';
import GradientGraph, { short, paramName, weightName, nodeName } from './studio/GradientGraph';
import { Milestones, Playback } from './studio/ExperimentSteps';
import GradientAudit from './studio/GradientAudit';
import '../styles/backprop-lab.css';
import { useLocaleCarry } from './studio/useLocaleCarry';
import { validSnapshot } from '../lib/backprop-lab';

const COUNT = 60;
const LIMIT = 4000;
const NUDGE = 0.001;
const steps = ['h', 'g', 'output', 'loss', 'dp', 'dg', 'dh'];
const n3 = (v: number) => short(v, 3);
const par = (v: number) => (n3(v).startsWith('−') ? `(${n3(v)})` : n3(v));
const xCaption = ['x₁', 'x₂'];
const cells = Array.from({ length: 24 }, (_, i) => -1 + (i + 0.5) / 12);
/** What each step brings into focus. */
const focus = ['n-0-0', 'n-1-0', 'n-2-0', 'loss', 'n-2-0', 'n-1-0', 'n-0-0'];

const copy = {
  en: {
    steps: ['Layer h', 'Layer g', 'Output p', 'Loss', 'Back to p', 'Back to g', 'Back to h'],
    says: [
      'Each h neuron multiplies the two inputs by its weights, adds its bias, and bends the result.',
      'Each g neuron does the same, reading the three h values instead of the inputs.',
      'The output neuron squeezes its sum into a number between 0 and 1: the predicted chance that the answer is 1.',
      'Loss measures the cost of the prediction. Flip the target below the plot. Which number changes, the prediction or the loss?',
      'How fast does the loss change when p changes? This is the first slope. It also gives a slope to every weight going into p.',
      'Each g neuron gets its slope from p, through the weight that joins them. Now the weights into g have slopes too.',
      'Each h neuron reaches the loss through all three g neurons, so its three shares are added. Every weight now has a slope.',
    ],
    stepNames: 'Steps',
    back: 'Back',
    next: 'Next',
    linesW: 'Read the connections as weights. Cyan is positive and amber is negative.',
    linesS:
      'Cyan and amber lines show positive and negative weight gradients. Gray lines await their turn. The derivative beneath a neuron refers to its output.',
    stage: 'The network, with the values and slopes found so far',
    slopeAt: 'slope',
    miss: 'loss',
    answer: 'Right answer',
    blue: 'Blue (1)',
    orange: 'Orange (0)',
    input: 'The input',
    inputHint:
      'Press anywhere in the square to move the input. The colour behind is what the network predicts there.',
    plane: 'Training dots, the chosen input, and the prediction across the square',
    part: 'Look inside',
    neurons: 'Neurons',
    weights: 'Weights',
    forwardHead: 'Going forward',
    backHead: 'Going backward',
    later: 'Keep pressing Next until the backward pass reaches this parameter.',
    bendWord: 'bend',
    lossRule: (side: number) =>
      side
        ? 'The right answer is 1, so the loss is −ln of p. (ln is the log used in the lessons.)'
        : 'The right answer is 0, so the loss is −ln of 1 − p, the chance given to 0. (ln is the log used in the lessons.)',
    shares: (name: string) =>
      `${name} feeds the next layer, so add what comes back along each line. Each share is (slope at the next neuron’s sum z, not the one under its circle) × weight:`,
    through:
      'That is the slope shown under the circle. To reach the sum z inside it, multiply by how steep the bend is here:',
    flat: 'ReLU is flat here, so the slope is 0: for this input, nothing before this neuron learns through it.',
    bias: 'Nudging the bias moves this sum one for one, so the bias has this same slope.',
    outSlope: 'Slope of the loss at p:',
    outBend:
      'To reach the sum z before the sigmoid, multiply by p × (1 − p). It always simplifies to p − right answer:',
    weightForward: 'Multiply this weight by the incoming value.',
    weightBack:
      'Multiply the gradient at the receiving neuron’s sum z by the incoming value. Select that neuron to compare the gradients before and after activation.',
    check: 'Check it by adding 0.001 to this weight and running the prediction again.',
    checkLine: (a: string, b: string, s: string) => `Loss ${a} → ${b}. Change ÷ 0.001 = ${s}.`,
    weight: 'Change this weight',
    learn: 'Use the slopes to learn',
    learnHint:
      'Subtract the learning rate times the gradient from each parameter. Try one dot first. Train uses all 60 dots on every step.',
    rate: 'Learning rate',
    one: 'One step on this dot',
    all: `One step on all ${COUNT} dots`,
    train: 'Train',
    pause: 'Pause',
    fresh: 'New random weights',
    pattern: 'Pattern',
    patterns: ['Two halves', 'Opposite corners', 'Circle'],
    bend: 'Bend used by h and g',
    stepsDone: (n: number) => `${n} steps taken`,
    right: (n: number) => `${n} of ${COUNT} dots right`,
    mean: 'Average loss',
    curve: 'Average loss after each step',
    moved: (a: string, b: string) => `This dot’s loss: ${a} → ${b}.`,
    sizes: 'Mean absolute weight gradient after averaging over dots',
    into: (name: string) => `into ${name}`,
    sizesHint:
      'Choose sigmoid, then New random weights a few times: slopes usually shrink on the way back, so the first layer learns slowly. This is the vanishing gradient problem.',
  },
  zh: {
    steps: ['h 层', 'g 层', '输出 p', '损失', '回到 p', '回到 g', '回到 h'],
    says: [
      '每个 h 神经元把两个输入乘上各自的权重，加上偏置，再把结果弯折一下。',
      '每个 g 神经元做同样的事，只是读的是三个 h 的值，不再是输入。',
      '输出神经元把总和压到 0 和 1 之间，表示“答案是 1”的预测概率。',
      '损失衡量预测的代价。把图下方的目标类别换掉。预测和损失，哪个会变？',
      'p 变一点，损失会变多快？这是第一个斜率。连到 p 的每个权重也随之有了斜率。',
      '斜率从 p 沿着权重传回每个 g 神经元。连到 g 的权重现在也有斜率了。',
      '每个 h 神经元经过三个 g 神经元影响损失，所以要把三份加起来。现在每个权重都有斜率了。',
    ],
    stepNames: '步骤',
    back: '上一步',
    next: '下一步',
    linesW: '连线表示权重。青色为正，橙色为负。',
    linesS: '连线上的青色和橙色对应正负权重梯度，灰色线尚未轮到。神经元下的导数是对它的输出求的。',
    stage: '网络，以及目前算出的数值和斜率',
    slopeAt: '斜率',
    miss: '损失',
    answer: '正确答案',
    blue: '1（蓝）',
    orange: '0（橙）',
    input: '输入',
    inputHint: '点方块里的任意位置，就能移动输入。背景颜色是网络在那个位置的预测。',
    plane: '训练点、当前输入，以及整个方块上的预测',
    part: '看看里面',
    neurons: '神经元',
    weights: '权重',
    forwardHead: '前向',
    backHead: '反向',
    later: '继续点“下一步”，往回走到这里时，就会显示它的斜率。',
    bendWord: '弯折',
    lossRule: (side: number) =>
      side
        ? '正确答案是 1，损失就是 p 的 −ln。（ln 就是课程里的 log。）'
        : '正确答案是 0，损失就是 1 − p（给 0 的概率）的 −ln。（ln 就是课程里的 log。）',
    shares: (name: string) =>
      `${name} 连着下一层，所以把每条线传回来的份额加起来。每份 =（下一个神经元总和 z 处的斜率，不是圆圈下方那个数）× 权重：`,
    through: '这就是圆圈下方显示的斜率。要传到圆圈里的总和 z，再乘以弯折在这里的陡度：',
    flat: 'ReLU 在这里是平的，所以斜率是 0：对这个输入来说，前面的部分没法通过这个神经元学到东西。',
    bias: '偏置变多少，这个总和就变多少，所以偏置的斜率也是这个数。',
    outSlope: '损失在 p 处的斜率：',
    outBend: '要传到 sigmoid 之前的总和 z，再乘以 p × (1 − p)。化简后总是等于 p − 正确答案：',
    weightForward: '这个权重乘以来自上一层的数值。',
    weightBack: '用接收端神经元在加权和 z 处的梯度乘以传入值。选中该神经元可比较激活前后的梯度。',
    check: '给这个权重加 0.001，重新算一次预测就能核对。',
    checkLine: (a: string, b: string, s: string) => `损失 ${a} → ${b}。变化 ÷ 0.001 = ${s}。`,
    weight: '改变这个权重',
    learn: '用斜率来学习',
    learnHint:
      '每个参数减去学习率与自身梯度的乘积。先试试只用一个点。点「开始训练」后，每一步都会用到全部 60 个点。',
    rate: '学习率',
    one: '只用这个点走一步',
    all: `用全部 ${COUNT} 个点走一步`,
    train: '开始训练',
    pause: '暂停',
    fresh: '换一组随机权重',
    pattern: '图案',
    patterns: ['两半', '对角', '圆圈'],
    bend: 'h 和 g 用的弯折',
    stepsDone: (n: number) => `已走 ${n} 步`,
    right: (n: number) => `${COUNT} 个点答对 ${n} 个`,
    mean: '平均损失',
    curve: '每一步之后的平均损失',
    moved: (a: string, b: string) => `这个点的损失：${a} → ${b}。`,
    sizes: '先对样本平均，再看各层权重梯度的平均绝对值',
    into: (name: string) => `连到 ${name}`,
    sizesHint:
      '选 sigmoid，再换几次随机权重：斜率往回传时通常越来越小，所以第一层学得很慢。这就是梯度消失问题。',
  },
};

export default function BackpropExplainer({ locale, code }: { locale: Locale; code: string }) {
  const t = copy[locale];
  const [pattern, setPattern] = useState<Pattern>('xor');
  const [bend, setBend] = useState<Bend>('tanh');
  const [seed, setSeed] = useState(START);
  const [net, setNet] = useState(() => makeMlp('tanh', START));
  const [input, setInput] = useState<[number, number]>([0.6, -0.4]);
  const [side, setSide] = useState<0 | 1>(1);
  const [stage, setStage] = useState(3);
  const [picked, setPicked] = useState('loss');
  const [rate, setRate] = useState(0.5);
  const [running, setRunning] = useState(false);
  const [count, setCount] = useState(0);
  const [reading, scrub] = useState<number>();
  const [note, setNote] = useState('');

  const data = useMemo(() => dots(pattern, COUNT), [pattern]);
  const [history, setHistory] = useState<number[]>([]);
  const pass = useMemo(() => backward(net, input, side), [net, input, side]);
  const all = useMemo(() => slopes(net, data), [net, data]);
  const loss = meanLoss(net, data);
  const line = [...history, loss];

  const restart = (b = bend, s = seed) => {
    stop();
    remember(undefined);
    warn(false);
    setNet(makeMlp(b, s));
    setHistory([]);
    scrub(undefined);
    setCount(0);
    setNote('');
    setRunning(false);
  };
  const place = (x: number, y: number) => {
    const clip = (v: number) => Math.round(Math.min(1, Math.max(-1, v)) * 100) / 100;
    play(false);
    setInput([clip(x), clip(y)]);
    setSide(sideOf(pattern, clip(x), clip(y)));
    setNote('');
  };
  const [playing, play] = useState(false);
  const [issue, warn] = useState(false);
  const [past, remember] = useState<{ net: typeof net; history: number[]; count: number }>();
  const [pinned, pin] = useState(false);
  const stop = () => {
    play(false);
    setRunning(false);
  };
  const select = (key: string) => {
    stop();
    setPicked(key);
    pin(true);
  };
  const inspect = (key: string) => {
    const a = Number(key.split('-')[1]);
    setStage(6 - a);
    select(key);
  };
  const go = (s: number) => {
    setStage(s);
    if (!pinned) setPicked(focus[s]!);
  };
  const jump = (s: number) => {
    stop();
    go(s);
  };
  const undo = () => {
    if (!past) return;
    stop();
    setNet(past.net);
    setHistory(past.history);
    scrub(undefined);
    setCount(past.count);
    remember(undefined);
    warn(false);
    setNote('');
  };
  const save = () => remember({ net, history, count });
  const edit = (a: number, b: number, c: number | undefined, value: number) => {
    stop();
    setNote('');
    setHistory([]);
    scrub(undefined);
    setCount(0);
    warn(false);
    remember(undefined);
    setNet(changeWeight(net, { l: a, j: b, i: c }, value));
  };
  const step = (set: typeof data, times: number) => {
    let next = net;
    const losses: number[] = [];
    if (!running) {
      save();
      play(false);
    }
    warn(false);
    for (let n = 0; n < Math.min(times, LIMIT - count); n++) {
      const update = singleStep(next, set, rate);
      if (!update) {
        warn(true);
        setRunning(false);
        break;
      }
      losses.push(meanLoss(next, data));
      next = update;
    }
    if (!losses.length) return;
    setNet(next);
    scrub(undefined);
    setHistory((h) => [...h, ...losses]);
    setCount((c) => c + losses.length);
    setNote(t.moved(n3(pass.loss), n3(lossOf(next, input, side))));
  };
  useEffect(() => {
    if (!running) return;
    if (count >= LIMIT || document.hidden) return setRunning(false);
    const timer = setTimeout(() => step(data, 10), 65);
    return () => clearTimeout(timer);
  });
  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const n = steps.indexOf(params.get('step') ?? '');
    if (n >= 0) {
      setStage(n);
      setPicked(focus[n]!);
    }
    const stop = () => {
      if (document.hidden) {
        setRunning(false);
        play(false);
      }
    };
    document.addEventListener('visibilitychange', stop);
    return () => document.removeEventListener('visibilitychange', stop);
  }, []);
  useLocaleCarry(
    'backprop',
    () => ({ net, input, side, pattern, rate, history, count, pinned, selected: picked, seed }),
    (v) => {
      if (!validSnapshot(v)) return;
      setNet(v.net);
      setBend(v.net.bend);
      setInput(v.input);
      setSide(v.side as 0 | 1);
      setPattern(v.pattern);
      setRate(v.rate);
      scrub(undefined);
      setHistory(v.history);
      setCount(v.count);
      pin(v.pinned);
      setPicked(v.selected);
      setSeed(v.seed);
    },
  );
  const [synced, mounted] = useState(false);
  useEffect(() => mounted(true), []);
  useEffect(() => {
    if (!synced) return;
    const u = new URL(location.href);
    u.searchParams.set('step', steps[stage]!);
    if (u.href !== location.href) window.history.replaceState(window.history.state, '', u.href);
  }, [synced, stage]);

  const surface = useMemo(
    () => cells.flatMap((y) => cells.map((x) => forward(net, [x, y]).out)),
    [net],
  );
  const [kind, ...at] = picked.split('-');
  const [l, j, i] = at.map(Number) as [number, number, number];
  const slopeKnown = (layer: number) => stage >= 6 - layer;
  const sizes = layerSize(all);
  const tall = Math.ceil(10 * Math.max(...line, 0.1)) / 10;
  const tick = reading === undefined ? count : Math.min(reading, count);
  const svgX = (v: number) => (v + 1) * 120;
  const svgY = (v: number) => (1 - v) * 120;
  const p =
    kind === 'w' ? { l, j, i } : kind === 'b' || kind === 'n' ? { l, j } : { l: 0, j: 1, i: 0 };
  const zh = locale === 'zh';
  const slides = { names: t.steps, at: stage, go, zh };
  const label = side ? (zh ? '蓝色' : 'blue') : zh ? '橙色' : 'orange';
  const prob = Math.exp(-pass.loss);
  const probText = prob < 1e-99 ? (zh ? '小于 10⁻⁹⁹' : '< 10⁻⁹⁹') : n3(prob);
  const logText =
    prob < 1e-99
      ? '−ln(' + (zh ? '目标概率' : 'target probability') + ')'
      : '−ln(' + probText + ')';
  const detail = [
    zh
      ? `两个数进入 h 层。h₁ 把两次乘积相加，再加偏置，经过 ${bend} 得到 ${n3(pass.a[1]![0]!)}。`
      : `The two inputs feed h. For h₁, add two products and a bias, then apply ${bend} to get ${n3(pass.a[1]![0]!)}.`,
    zh
      ? `g₁ 这次有三个输入。三个乘积加上偏置得到 ${n3(pass.z[1]![0]!)}，经 ${bend} 变成 ${n3(pass.a[2]![0]!)}。`
      : `Now g₁ has three inputs. Its three products and a bias give ${n3(pass.z[1]![0]!)}. Applying ${bend} gives ${n3(pass.a[2]![0]!)}.`,
    zh
      ? `把 g 层的三个输出加权相加，再加上偏置。sigmoid 把结果转成蓝色的预测概率 ${short(100 * pass.out, 1)}%。`
      : `Weight the three outputs from g and add a bias. The sigmoid turns this into a ${short(100 * pass.out, 1)}% chance of blue.`,
    zh
      ? `目标是${label}。模型给它的概率${prob < 1e-4 ? '不到 0.01' : '约为 ' + short(prob * 100, 2)}%。概率越低，损失越大。点“下一步”往回算。`
      : `The target is ${label}. The model gives it ${prob < 1e-4 ? 'under 0.01' : short(prob * 100, 2)}%. Lower probability gives a higher loss. Choose Next to trace it back.`,
    zh
      ? `把损失对 p 的斜率乘以 sigmoid 的斜率，得到 p − ${side} ≈ ${n3(pass.dz[2]![0]!)}。这是对输出层加权和的导数。`
      : `Multiply the loss slope at p by the sigmoid slope. The result, p − ${side} ≈ ${n3(pass.dz[2]![0]!)}, is the gradient at the output sum.`,
    zh
      ? `从输出层加权和往回走。沿连到 g₁ 的权重乘一次，得到 g₁ 输出的斜率 ${n3(pass.da[1]![0]!)}。`
      : `Work back from the output sum. Multiply by the weight connecting g₁ to p to get ${n3(pass.da[1]![0]!)}, the slope at g₁’s output.`,
    zh
      ? `h₁ 沿三条路径影响损失。三项相加得到 ${n3(pass.da[0]![0]!)}。现在可以逐一查看 18 个权重和 7 个偏置的梯度。`
      : `Three paths connect h₁ to the loss. Their slopes add to ${n3(pass.da[0]![0]!)}. Inspect any of the 18 weights and 7 biases below.`,
  ];
  return (
    <>
      <div className="tx bp-lab">
        <Milestones {...slides} go={jump} />
        <div className="bp-layout">
          <div className="bp-stage">
            <GradientGraph
              net={net}
              pass={pass}
              stage={stage}
              picked={picked}
              select={select}
              zh={zh}
              label={t.stage}
              playing={playing}
            />
            <div className="bp-narrator" role="status">
              <strong>
                {stage + 1} · {t.steps[stage]}
              </strong>{' '}
              {detail[stage]}
            </div>
            <Playback
              {...slides}
              playing={playing}
              play={(x) => {
                if (x) setRunning(false);
                play(x);
              }}
              duration={5650}
            />
          </div>
          <div className="bp-controls">
            <h2>
              {t.input}
              <span>p ≈ {short(pass.out, 4)}</span>
            </h2>
            <svg
              viewBox="-32 -10 284 282"
              className="bp-plane"
              role="img"
              aria-label={t.plane}
              onClick={(e) => {
                const box = e.currentTarget.getBoundingClientRect();
                const a = ((e.clientX - box.left) / box.width) * 284 - 32,
                  b = ((e.clientY - box.top) / box.height) * 282 - 10;
                if (a >= -5 && a <= 245 && b >= -5 && b <= 245) place(a / 120 - 1, 1 - b / 120);
              }}
            >
              <rect x="0" y="0" width="240" height="240" fill="var(--raised)" />
              <g shapeRendering="crispEdges">
                {surface.map((p, c) => (
                  <rect
                    key={c}
                    x={(c % 24) * 10}
                    y={230 - Math.floor(c / 24) * 10}
                    width="10"
                    height="10"
                    fill={p > 0.5 ? 'var(--blue)' : 'var(--rust)'}
                    fillOpacity={(Math.abs(p - 0.5) * 0.7).toFixed(3)}
                  />
                ))}
              </g>
              {[-1, -0.5, 0, 0.5, 1].map((v, n) => (
                <g key={n}>
                  <path
                    d={`M0 ${svgY(v)}h240M${svgX(v)} 0v240`}
                    fill="none"
                    stroke={v === 0 ? 'var(--muted)' : 'var(--line-strong)'}
                    strokeWidth={v === 0 ? 1 : 0.65}
                    opacity=".8"
                  />
                  <text textAnchor="middle" x={svgX(v)} y="256">
                    {show(v)}
                  </text>
                  <text textAnchor="end" x="-5" y={svgY(v) + 4}>
                    {show(v)}
                  </text>
                </g>
              ))}
              {data.map((d, n) => (
                <circle
                  key={n}
                  cx={svgX(d.x).toFixed(1)}
                  cy={svgY(d.y).toFixed(1)}
                  r="4.7"
                  fill={d.side ? '#0655ff' : '#f77500'}
                  stroke="var(--paper)"
                />
              ))}
              <g transform={`translate(${svgX(input[0])} ${svgY(input[1])})`}>
                <path d="M-15 0H15M0 -15V15" stroke="var(--ink)" strokeWidth="1.7" />
                <circle r="9" fill="var(--paper)" stroke="var(--ink)" strokeWidth="2" />
                <circle r="5.8" fill={side ? '#0655ff' : '#f77500'} />
              </g>
            </svg>
            <p className="tx-note">
              {zh
                ? '点图或拉动滑块。背景显示预测，圆点表示样本类别。'
                : 'Place the ring with a tap or a slider. The background shows the prediction. Dots show the labels.'}
            </p>
            <div className="bp-position">
              {xCaption.map((name, n) => (
                <label key={n}>
                  {name}
                  <input
                    aria-label={name}
                    type="range"
                    min="-1"
                    max="1"
                    step=".01"
                    value={input[n]!}
                    onChange={(e) =>
                      n ? place(input[0], +e.target.value) : place(+e.target.value, input[1])
                    }
                  />
                  <b>{show(input[n]!, 2)}</b>
                </label>
              ))}
            </div>
            <div className="bp-target">
              <b>{zh ? '目标 y' : 'Target y'}</b>
              <Choice
                name={t.answer}
                options={[
                  [1, t.blue],
                  [0, t.orange],
                ]}
                value={side}
                onChange={(v: 0 | 1) => {
                  setSide(v);
                  setNote('');
                  play(false);
                }}
              />
            </div>
          </div>
        </div>
        <section className="bp-how">
          <b>
            {stage < 4
              ? zh
                ? '沿箭头算数值'
                : 'Forward values'
              : zh
                ? '沿连接反传梯度'
                : 'Backward gradients'}
          </b>
          <p>
            {t.says[stage]} {stage < 4 ? t.linesW : t.linesS}
          </p>
        </section>

        <section className="ex-inside">
          <div className="ex-pick">
            <h2>
              <label htmlFor="ex-part">{t.part}</label>
            </h2>
            <select id="ex-part" value={picked} onChange={(e) => select(e.target.value)}>
              <option value="loss">{t.miss}</option>
              <optgroup label={t.neurons}>
                {net.b.flatMap((row, a) =>
                  row.map((_, n) => (
                    <option key={`${a}${n}`} value={`n-${a}-${n}`}>
                      {nodeName(a, n)}
                    </option>
                  )),
                )}
              </optgroup>
              <optgroup label={t.weights}>
                {net.w.flatMap((rows, a) =>
                  rows.flatMap((row, to) =>
                    row.map((_, from) => (
                      <option key={`${a}${to}${from}`} value={`w-${a}-${to}-${from}`}>
                        {weightName(a, to, from)}
                      </option>
                    )),
                  ),
                )}
              </optgroup>
              <optgroup label={zh ? '偏置' : 'Biases'}>
                {net.b.flatMap((row, a) =>
                  row.map((_, n) => (
                    <option key={a + '-' + n} value={'b-' + a + '-' + n}>
                      {paramName(a, n)}
                    </option>
                  )),
                )}
              </optgroup>
            </select>
            <button
              type="button"
              disabled={!pinned}
              className="tx-reset"
              onClick={() => {
                pin(false);
                setPicked(focus[stage]!);
              }}
            >
              {pinned
                ? zh
                  ? '跟随讲解'
                  : 'Follow the steps'
                : zh
                  ? '跟随讲解中'
                  : 'Following steps'}
            </button>
            <p className="tx-note">
              {pinned
                ? zh
                  ? '已固定选择，切换步骤后也能继续观察。'
                  : 'This selection stays in place as you step.'
                : zh
                  ? '点图中的线或神经元，也可从下拉列表选。'
                  : 'Choose any connection or neuron in the diagram or this list.'}
            </p>
          </div>
          <div className="ex-sums">
            {kind === 'loss' && (
              <div>
                <h3>{t.forwardHead}</h3>
                <p>{t.lossRule(side)}</p>
                <p className="ex-math">
                  {logText} ≈ <b>{n3(pass.loss)}</b>
                </p>
              </div>
            )}
            {kind === 'n' && (
              <>
                <div>
                  <h3>{t.forwardHead}</h3>
                  <p className="ex-math">
                    z ={' '}
                    {net.w[l]![j]!.map((w, from) => `${par(w)} × ${par(pass.a[l]![from]!)}`).join(
                      ' + ',
                    )}{' '}
                    + {par(net.b[l]![j]!)} = <b>{n3(pass.z[l]![j]!)}</b>
                  </p>
                  <p className="ex-math">
                    {nodeName(l, j)} = {l === 2 ? 'sigmoid' : bend === 'relu' ? 'ReLU' : bend}(
                    {n3(pass.z[l]![j]!)}) = <b>{n3(pass.a[l + 1]![j]!)}</b>
                  </p>
                </div>
                <div>
                  <h3>{t.backHead}</h3>
                  {!slopeKnown(l) ? (
                    <p>{t.later}</p>
                  ) : l === 2 ? (
                    <>
                      <p>{t.outSlope}</p>
                      <p className="ex-math">
                        {side ? '−1 / p' : '1 / (1 − p)'} ≈ <b>{n3(pass.da[2]![0]!)}</b>
                      </p>
                      <p>{t.outBend}</p>
                      <p className="ex-math">
                        {n3(pass.out)} − {side} = <b>{n3(pass.dz[2]![0]!)}</b>
                      </p>
                      <p className="tx-note">{t.bias}</p>
                    </>
                  ) : (
                    <>
                      <p>{t.shares(nodeName(l, j))}</p>
                      <p className="ex-math">
                        {pass.dz[l + 1]!.map(
                          (d, k) => `${par(d)} × ${par(net.w[l + 1]![k]![j]!)}`,
                        ).join(' + ')}{' '}
                        = <b>{n3(pass.da[l]![j]!)}</b>
                      </p>
                      <p>{t.through}</p>
                      <p className="ex-math">
                        {par(pass.da[l]![j]!)} × {n3(bends[bend].slope(pass.z[l]![j]!))} ={' '}
                        <b>{n3(pass.dz[l]![j]!)}</b>
                      </p>
                      <p className="tx-note">
                        {bend === 'relu' && pass.z[l]![j]! <= 0 ? t.flat : t.bias}
                      </p>
                    </>
                  )}
                </div>
              </>
            )}
            {kind === 'b' && (
              <>
                <div>
                  <h3>{zh ? '偏置加在哪里？' : 'Where does the bias enter?'}</h3>
                  <p>
                    {zh
                      ? '偏置是加权输入之外单独加上的数。即使输入全为零，仍然要加上它。'
                      : 'Add the bias after the weighted inputs. Even when every input is zero, this term remains.'}
                  </p>
                  <p className="ex-math">
                    z = {n3(pass.z[l]![j]! - net.b[l]![j]!)} + {par(net.b[l]![j]!)} ≈{' '}
                    <b>{n3(pass.z[l]![j]!)}</b>
                  </p>
                  <Slider
                    name={zh ? '调整偏置' : 'Change this bias'}
                    value={net.b[l]![j]!}
                    min={Math.min(-4, Math.floor(net.b[l]![j]!))}
                    max={Math.max(4, Math.ceil(net.b[l]![j]!))}
                    step={0.005}
                    digits={3}
                    onChange={(v) => edit(l, j, undefined, v)}
                  />
                </div>
                <div>
                  <h3>{t.backHead}</h3>
                  {slopeKnown(l) ? (
                    <>
                      <p>{t.bias}</p>
                      <p className="ex-math">
                        ∂L/∂b = ∂L/∂z × 1 ≈ <b>{n3(pass.dz[l]![j]!)}</b>
                      </p>
                    </>
                  ) : (
                    <p>{t.later}</p>
                  )}
                </div>
              </>
            )}
            {kind === 'w' && (
              <>
                <div>
                  <h3>{t.forwardHead}</h3>
                  <p>{t.weightForward}</p>
                  <p className="ex-math">
                    {par(net.w[l]![j]![i]!)} × {par(pass.a[l]![i]!)} ={' '}
                    <b>{n3(net.w[l]![j]![i]! * pass.a[l]![i]!)}</b>
                  </p>
                  <Slider
                    name={t.weight}
                    value={net.w[l]![j]![i]!}
                    min={Math.min(-4, Math.floor(net.w[l]![j]![i]!))}
                    max={Math.max(4, Math.ceil(net.w[l]![j]![i]!))}
                    step={0.01}
                    digits={3}
                    onChange={(v) => edit(l, j, i, v)}
                  />
                </div>
                <div>
                  <h3>{t.backHead}</h3>
                  {!slopeKnown(l) ? (
                    <p>{t.later}</p>
                  ) : (
                    <>
                      <p>{t.weightBack}</p>
                      <p className="ex-math">
                        {par(pass.dz[l]![j]!)} × {par(pass.a[l]![i]!)} ={' '}
                        <b>{n3(pass.dw[l]![j]![i]!)}</b>
                      </p>
                      <p>{t.check}</p>
                      <p className="ex-math">
                        {(() => {
                          const after = lossOf(
                            withWeight(net, l, j, i, net.w[l]![j]![i]! + NUDGE),
                            input,
                            side,
                          );
                          return t.checkLine(
                            show(pass.loss, 8),
                            show(after, 8),
                            n3((after - pass.loss) / NUDGE),
                          );
                        })()}
                      </p>
                    </>
                  )}
                </div>
              </>
            )}
          </div>
        </section>
        <section className="ex-learn">
          <div>
            <h2>{t.learn}</h2>
            <p>{t.learnHint}</p>
            <div className="tx-examples">
              <button
                type="button"
                disabled={running || count >= LIMIT}
                onClick={() => step([{ x: input[0], y: input[1], side }], 1)}
              >
                {t.one}
              </button>
              <button
                type="button"
                disabled={running || count >= LIMIT}
                onClick={() => step(data, 1)}
              >
                {t.all}
              </button>
              <button
                type="button"
                className="tx-add"
                disabled={count >= LIMIT}
                onClick={() => {
                  play(false);
                  if (!running) save();
                  setRunning(!running);
                }}
              >
                {running ? t.pause : t.train}
              </button>
              <button
                type="button"
                onClick={() => {
                  setSeed(seed + 1);
                  restart(bend, seed + 1);
                }}
              >
                {t.fresh}
              </button>
              <button type="button" disabled={!past} onClick={undo}>
                {zh ? '撤销这轮训练' : 'Undo training'}
              </button>
            </div>
            {issue && (
              <p role="alert">
                {zh
                  ? '这一步会把参数绝对值推到 100 以上或产生非有限值。保留上一步的参数，请调低学习率。'
                  : 'A parameter would exceed 100 in magnitude or become nonfinite. The graph kept the last valid step. Lower the learning rate.'}
              </p>
            )}
            {note && !running && <p className="ex-moved">{note}</p>}
            <Slider
              name={t.rate}
              value={rate}
              min={0.05}
              max={2}
              step={0.05}
              digits={2}
              onChange={setRate}
            />
            <b>{t.pattern}</b>
            <Choice
              name={t.pattern}
              options={(['halves', 'xor', 'ring'] as const).map(
                (p, n) => [p, t.patterns[n]!] as const,
              )}
              value={pattern}
              onChange={(p) => {
                setPattern(p);
                setSide(sideOf(p, ...input));
                restart();
              }}
            />
            <b>{t.bend}</b>
            <Choice
              name={t.bend}
              options={[
                ['tanh', 'tanh'],
                ['relu', 'ReLU'],
                ['sigmoid', 'sigmoid'],
              ]}
              value={bend}
              onChange={(b) => {
                setBend(b);
                restart(b);
              }}
            />
          </div>
          <div>
            <h2>{zh ? '学习曲线' : 'Training curve'}</h2>
            <p className="ex-tally">
              <span>{t.stepsDone(count)}</span>
              <span>
                {t.mean} <b>{n3(loss)}</b>
              </span>
              <span>{t.right(correct(net, data))}</span>
            </p>
            <svg viewBox="0 0 400 150" className="ex-curve" role="img" aria-label={t.curve}>
              <path d="M34 8V126H396" className="ex-axis" />
              {[0.25, 0.5, 0.75, 1].map((y) => (
                <path
                  key={y}
                  d={`M34 ${126 - y * 118}H396`}
                  stroke="var(--line-strong)"
                  strokeDasharray="3 4"
                  opacity=".7"
                />
              ))}
              {count > 0 && (
                <path
                  d={`M${34 + (tick / count) * 362} 8V126`}
                  stroke="var(--purple)"
                  strokeDasharray="4 3"
                />
              )}
              {count === 0 && (
                <text x="218" y="82" textAnchor="middle">
                  {zh ? '走一步，看看损失怎么变。' : 'Take a step to start the curve.'}
                </text>
              )}
              <text x="28" y="14" textAnchor="end">
                {short(tall, 1)}
              </text>
              <text x="28" y="130" textAnchor="end">
                0
              </text>
              <text x="396" y="145" textAnchor="end">
                {t.curve}
              </text>
              <path
                className="ex-line"
                d={`M${lossPoints(line)
                  .map(
                    (v) =>
                      `${(34 + (v.step / Math.max(1, line.length - 1)) * 362).toFixed(2)} ${(126 - (v.loss / tall) * 118).toFixed(2)}`,
                  )
                  .join('L')}`}
              />
              <circle
                cx={34 + (tick / Math.max(count, 1)) * 362}
                cy={126 - (line[tick]! / tall) * 118}
                r="4"
                fill="var(--blue)"
              />
            </svg>
            {count > 0 && (
              <label className="bp-scrub">
                <span>
                  {zh ? '查看第' : 'Read step'} {tick} / {count} · {t.mean}{' '}
                  <b>{short(line[tick]!, 6)}</b>
                </span>
                <input
                  type="range"
                  value={tick}
                  min="0"
                  max={count}
                  onChange={(e) => {
                    stop();
                    scrub(+e.target.value);
                  }}
                />
                {reading !== undefined && (
                  <span className="tx-note">
                    {zh
                      ? '只移动读数标记，模型保留最新参数。'
                      : 'Only the cursor moves. The network keeps its latest weights.'}
                  </span>
                )}
              </label>
            )}
            <p className="bp-rate">
              {paramName(p.l, p.j, p.i)} · {zh ? '全批梯度' : 'batch gradient'}{' '}
              {short(slopeAt(all, p), 6)}
            </p>
            <h3>{t.sizes}</h3>
            <ul className="ex-sizes">
              {sizes.map((v, n) => (
                <li key={n}>
                  <span>{t.into(['h', 'g', 'p'][n]!)}</span>
                  <i style={{ width: `${((v / Math.max(...sizes, 1e-9)) * 100).toFixed(1)}%` }} />
                  <span>{show(v, 4)}</span>
                </li>
              ))}
            </ul>
            <p className="tx-note">{t.sizesHint}</p>
            <p className="tx-note">
              {zh
                ? '最多 4,000 步。图中画的是 60 个训练点上的平均损失，修改单个权重或偏置会重开曲线。'
                : 'Up to 4,000 steps. The curve averages loss over all 60 training dots. Editing a parameter starts a new curve.'}
            </p>
          </div>
        </section>
      </div>
      <GradientAudit
        net={net}
        input={input}
        side={side}
        selected={p}
        batch={all}
        rate={rate}
        zh={zh}
        code={code}
        inspect={inspect}
        pause={stop}
      />
    </>
  );
}

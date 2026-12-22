import { useEffect, useMemo, useRef, useState } from 'react';
import {
  backward,
  bends,
  correct,
  forward,
  layerSize,
  lossOf,
  makeMlp,
  meanLoss,
  move,
  slopes,
  START,
  withWeight,
  type Bend,
} from '../lib/backprop-net';
import { dots, sideOf, type Pattern } from '../lib/lesson-nets';
import { show, showFine } from '../lib/lesson-math';
import type { Locale } from '../lib/types';
import { Choice, Slider } from './lesson/kit';
import '../styles/transformer-explainer.css';
import '../styles/explainers.css';

const COUNT = 60;
const LIMIT = 4000;
const NUDGE = 0.001;
const X = [58, 240, 422, 600];
const LOSS_X = 715;
const Y = (count: number, i: number) => 200 + (i - (count - 1) / 2) * 118;
const sub = (i: number) => '₁₂₃'[i]!;
/** Node names: layer −1 is the input. */
const nodeName = (l: number, j: number) =>
  l < 0 ? `x${sub(j)}` : l === 2 ? 'p' : `${l ? 'g' : 'h'}${sub(j)}`;
const weightName = (l: number, j: number, i: number) => `${nodeName(l - 1, i)} → ${nodeName(l, j)}`;
const n3 = (v: number) => showFine(v, 3);
const par = (v: number) => (n3(v).startsWith('−') ? `(${n3(v)})` : n3(v));
const ink = (v: number) => (v < 0 ? 'var(--rust)' : 'var(--blue)');
const cells = Array.from({ length: 24 }, (_, i) => -1 + (i + 0.5) / 12);
/** What each step brings into focus. */
const focus = ['n-0-0', 'n-1-0', 'n-2-0', 'loss', 'n-2-0', 'n-1-0', 'n-0-0'];

const copy = {
  en: {
    steps: ['Layer h', 'Layer g', 'Output p', 'Loss', 'Back to p', 'Back to g', 'Back to h'],
    says: [
      'Forward. Each h neuron multiplies the two inputs by its weights, adds its bias, and bends the result.',
      'Forward. Each g neuron does the same, reading the three h values instead of the inputs.',
      'Forward. The output neuron squeezes its sum into a number between 0 and 1: the predicted chance that the answer is 1.',
      'The loss measures the miss: the lower the chance given to the right answer, the bigger it is. Now we can go backwards.',
      'Backward. How fast does the loss change when p changes? This is the first slope. It also gives a slope to every weight going into p.',
      'Backward. Each g neuron gets its slope from p, through the weight that joins them. Now the weights into g have slopes too.',
      'Backward. Each h neuron reaches the loss through all three g neurons, so its three shares are added. Every weight now has a slope.',
    ],
    stepNames: 'Steps',
    back: 'Back',
    next: 'Next',
    linesW: 'Lines show weights: thicker is larger. Blue is positive, orange is negative.',
    linesS:
      'Coloured lines show slopes: thicker means this weight moves the loss more. Blue is positive, orange is negative. Grey lines have no slope yet.',
    stage: 'The network, with the values and slopes found so far',
    slopeAt: 'slope',
    miss: 'loss',
    answer: 'Right answer',
    blue: '1 (blue)',
    orange: '0 (orange)',
    input: 'The input',
    inputHint:
      'Press anywhere in the square to move the input. The colour behind is what the network predicts there.',
    plane: 'Training dots, the chosen input, and the prediction across the square',
    part: 'Look inside',
    neurons: 'Neurons',
    weights: 'Weights',
    forwardHead: 'Going forward',
    backHead: 'Going backward',
    later: 'Keep pressing Next: its slope appears when the backward walk gets here.',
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
    weightForward: 'This weight multiplies the value at its left end:',
    weightBack:
      'Its slope is the slope at the sum z of the neuron on its right × the value at its left end. (The slope at z is not the one under the circle. Select that neuron to see both.)',
    check: 'Check it without backpropagation: raise this weight by 0.001 and run forward again.',
    checkLine: (a: string, b: string, s: string) => `Loss ${a} → ${b}. Change ÷ 0.001 = ${s}.`,
    weight: 'Change this weight',
    learn: 'Use the slopes to learn',
    learnHint:
      'Every weight moves against its slope: new weight = weight − learning rate × slope. The network above changes as it learns.',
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
    sizes: 'Average slope size in each layer, over all dots',
    into: (name: string) => `into ${name}`,
    sizesHint:
      'Choose sigmoid, then New random weights a few times: slopes usually shrink on the way back, so the first layer learns slowly. This is the vanishing gradient problem.',
  },
  zh: {
    steps: ['h 层', 'g 层', '输出 p', '损失', '回到 p', '回到 g', '回到 h'],
    says: [
      '前向。每个 h 神经元把两个输入乘上各自的权重，加上偏置，再把结果弯折一下。',
      '前向。每个 g 神经元做同样的事，只是读的是三个 h 的值，不再是输入。',
      '前向。输出神经元把总和压到 0 和 1 之间，表示“答案是 1”的预测概率。',
      '损失衡量错得有多厉害：给正确答案的概率越低，损失越大。接下来可以往回走了。',
      '反向。p 变一点，损失会变多快？这是第一个斜率。连到 p 的每个权重也随之有了斜率。',
      '反向。斜率从 p 沿着权重传回每个 g 神经元。连到 g 的权重现在也有斜率了。',
      '反向。每个 h 神经元经过三个 g 神经元影响损失，所以要把三份加起来。现在每个权重都有斜率了。',
    ],
    stepNames: '步骤',
    back: '上一步',
    next: '下一步',
    linesW: '线条表示权重：越粗，权重越大。蓝色为正，橙色为负。',
    linesS:
      '彩色线条表示斜率：越粗，这个权重对损失的影响越大。蓝色为正，橙色为负。灰色的线还没算出斜率。',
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
    weightForward: '这个权重乘以它左端的数值：',
    weightBack:
      '它的斜率 = 右边神经元总和 z 处的斜率 × 左端的数值。（z 处的斜率不是圆圈下方那个数；选中该神经元可以看到两者。）',
    check: '不用反向传播，也能核对：把这个权重加 0.001，再前向算一遍。',
    checkLine: (a: string, b: string, s: string) => `损失 ${a} → ${b}。变化 ÷ 0.001 = ${s}。`,
    weight: '改变这个权重',
    learn: '用斜率来学习',
    learnHint:
      '每个权重都朝斜率的反方向移动：新权重 = 权重 − 学习率 × 斜率。学习时，上面的网络会跟着变。',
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
    sizes: '各层斜率的平均大小（全部点）',
    into: (name: string) => `连到 ${name}`,
    sizesHint:
      '选 sigmoid，再换几次随机权重：斜率往回传时通常越来越小，所以第一层学得很慢。这就是梯度消失问题。',
  },
};

export default function BackpropExplainer({ locale }: { locale: Locale }) {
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
  const [note, setNote] = useState('');
  const scroller = useRef<HTMLDivElement>(null);
  const data = useMemo(() => dots(pattern, COUNT), [pattern]);
  const [history, setHistory] = useState<number[]>([]);
  const pass = useMemo(() => backward(net, input, side), [net, input, side]);
  const all = useMemo(() => slopes(net, data), [net, data]);
  const loss = meanLoss(net, data);
  const line = [...history, loss];

  const restart = (b = bend, s = seed) => {
    setNet(makeMlp(b, s));
    setHistory([]);
    setCount(0);
    setNote('');
    setRunning(false);
  };
  const place = (x: number, y: number) => {
    const clip = (v: number) => Math.round(Math.min(1, Math.max(-1, v)) * 100) / 100;
    setInput([clip(x), clip(y)]);
    setSide(sideOf(pattern, clip(x), clip(y)));
    setNote('');
  };
  const go = (s: number) => {
    setStage(s);
    setPicked(focus[s]!);
    // On a phone the network is wider than the screen: bring the layer in question into view.
    const box = scroller.current;
    const column = X[[1, 2, 3, 3, 3, 2, 1][s]!]!;
    if (box) box.scrollLeft = (column / 770) * box.scrollWidth - box.clientWidth / 2;
  };
  const step = (set: typeof data, times: number) => {
    let next = net;
    const losses: number[] = [];
    for (let i = 0; i < times; i++) {
      losses.push(meanLoss(next, data));
      next = move(next, slopes(next, set), rate);
    }
    setNet(next);
    setHistory((h) => [...h, ...losses]);
    setCount((c) => c + times);
    setNote(t.moved(n3(pass.loss), n3(lossOf(next, input, side))));
  };
  useEffect(() => {
    if (!running) return;
    if (count >= LIMIT) return setRunning(false);
    const timer = setTimeout(() => step(data, 10), 40);
    return () => clearTimeout(timer);
  });

  const surface = useMemo(
    () => cells.flatMap((y) => cells.map((x) => forward(net, [x, y]).out)),
    [net],
  );
  const [kind, ...at] = picked.split('-');
  const [l, j, i] = at.map(Number) as [number, number, number];
  const slopeKnown = (layer: number) => stage >= 6 - layer;
  const valueKnown = (layer: number) => stage >= layer;
  const most = Math.max(...pass.dw.flat(2).map(Math.abs), 1e-9);
  const sizes = layerSize(all);
  const tall = Math.max(...line, 0.8);
  const svgX = (v: number) => (v + 1) * 120;
  const svgY = (v: number) => (1 - v) * 120;

  return (
    <div className="tx">
      <div className="ex-steps" role="group" aria-label={t.stepNames}>
        {t.steps.map((name, s) => (
          <button
            key={s}
            type="button"
            aria-pressed={s === stage}
            className={s < stage ? 'is-done' : ''}
            onClick={() => go(s)}
          >
            {s + 1}. {name}
          </button>
        ))}
      </div>
      <div className="ex-say">
        <p aria-live="polite">{t.says[stage]}</p>
        <button type="button" disabled={stage === 0} onClick={() => go(stage - 1)}>
          {t.back}
        </button>
        <button
          type="button"
          className="tx-add"
          disabled={stage === 6}
          onClick={() => go(stage + 1)}
        >
          {t.next}
        </button>
      </div>
      <div className="tx-main">
        <div>
          <div className="tx-scroll" ref={scroller}>
            <svg viewBox="0 0 770 400" className="ex-net" role="img" aria-label={t.stage}>
              {net.w.map((rows, a) =>
                rows.map((row, to) =>
                  row.map((w, from) => {
                    const known = slopeKnown(a);
                    const size = known ? Math.abs(pass.dw[a]![to]![from]!) / most : Math.abs(w) / 2;
                    const colour =
                      stage < 4 ? ink(w) : known ? ink(pass.dw[a]![to]![from]!) : 'var(--line-strong)';
                    const key = `w-${a}-${to}-${from}`;
                    const d = `M${X[a]! + 27} ${Y(row.length, from)}L${X[a + 1]! - 27} ${Y(rows.length, to)}`;
                    return (
                      <g key={key} className="ex-edge" onClick={() => setPicked(key)}>
                        <path d={d} stroke="transparent" strokeWidth="13" />
                        {key === picked && <path d={d} stroke="var(--yellow)" strokeWidth="12" />}
                        <path
                          d={d}
                          stroke={colour}
                          strokeOpacity={stage < 4 && !valueKnown(a) ? 0.22 : 0.85}
                          strokeWidth={(0.8 + Math.min(1.2, size) * 6).toFixed(2)}
                        />
                      </g>
                    );
                  }),
                ),
              )}
              <path d={`M${X[3]! + 27} 200H${LOSS_X - 34}`} stroke="var(--faint)" strokeWidth="2" />
              {pass.a.map((values, a) =>
                values.map((v, n) => {
                  const layer = a - 1;
                  const known = layer < 0 || valueKnown(layer);
                  const key = `n-${layer}-${n}`;
                  const y = Y(values.length, n);
                  return (
                    <g
                      key={key}
                      className={layer < 0 ? '' : 'ex-node'}
                      onClick={() => layer >= 0 && setPicked(key)}
                    >
                      <circle
                        cx={X[a]}
                        cy={y}
                        r="27"
                        className={key === picked ? 'is-on' : known ? '' : 'is-wait'}
                      />
                      <text x={X[a]} y={y - 33} textAnchor="middle" className="ex-name">
                        {nodeName(layer, n)}
                      </text>
                      <text x={X[a]} y={y + 5} textAnchor="middle">
                        {known ? show(v) : '?'}
                      </text>
                      {layer >= 0 && slopeKnown(layer) && (
                        <text
                          x={X[a]}
                          y={y + 44}
                          textAnchor="middle"
                          className="ex-slope"
                          style={{ fill: ink(pass.da[layer]![n]!) }}
                        >
                          {t.slopeAt} {n3(pass.da[layer]![n]!)}
                        </text>
                      )}
                    </g>
                  );
                }),
              )}
              <g className="ex-node" onClick={() => setPicked('loss')}>
                <rect
                  x={LOSS_X - 34}
                  y="173"
                  width="68"
                  height="54"
                  className={picked === 'loss' ? 'is-on' : stage >= 3 ? '' : 'is-wait'}
                />
                <text x={LOSS_X} y="164" textAnchor="middle" className="ex-name">
                  {t.miss}
                </text>
                <text x={LOSS_X} y="205" textAnchor="middle">
                  {stage >= 3 ? n3(pass.loss) : '?'}
                </text>
              </g>
            </svg>
          </div>
          <p className="tx-note">{stage < 4 ? t.linesW : t.linesS}</p>
        </div>
        <div className="ex-side">
          <h2>{t.input}</h2>
          <svg
            viewBox="0 0 240 240"
            className="ex-plane"
            role="img"
            aria-label={t.plane}
            onClick={(e) => {
              const box = e.currentTarget.getBoundingClientRect();
              place(
                ((e.clientX - box.left) / box.width) * 2 - 1,
                1 - ((e.clientY - box.top) / box.height) * 2,
              );
            }}
          >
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
            {data.map((d, n) => (
              <circle
                key={n}
                cx={svgX(d.x).toFixed(1)}
                cy={svgY(d.y).toFixed(1)}
                r="4"
                fill={d.side ? 'var(--blue)' : 'var(--rust)'}
                stroke="var(--paper)"
              />
            ))}
            <circle
              cx={svgX(input[0]).toFixed(1)}
              cy={svgY(input[1]).toFixed(1)}
              r="8"
              fill={side ? 'var(--blue)' : 'var(--rust)'}
              stroke="var(--ink)"
              strokeWidth="3"
            />
          </svg>
          <p className="tx-note">{t.inputHint}</p>
          <Slider
            name="x₁"
            value={input[0]}
            min={-1}
            max={1}
            step={0.05}
            digits={2}
            onChange={(v) => place(v, input[1])}
          />
          <Slider
            name="x₂"
            value={input[1]}
            min={-1}
            max={1}
            step={0.05}
            digits={2}
            onChange={(v) => place(input[0], v)}
          />
          <b>{t.answer}</b>
          <Choice
            name={t.answer}
            options={[
              [1, t.blue],
              [0, t.orange],
            ]}
            value={side}
            onChange={(v: 0 | 1) => setSide(v)}
          />
        </div>
      </div>

      <section className="ex-inside">
        <div className="ex-pick">
          <h2>
            <label htmlFor="ex-part">{t.part}</label>
          </h2>
          <select id="ex-part" value={picked} onChange={(e) => setPicked(e.target.value)}>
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
          </select>
        </div>
        <div className="ex-sums">
          {kind === 'loss' && (
            <div>
              <h3>{t.forwardHead}</h3>
              <p>{t.lossRule(side)}</p>
              <p className="ex-math">
                −ln({n3(side ? pass.out : 1 - pass.out)}) = <b>{n3(pass.loss)}</b>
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
                      {side ? `−1 ÷ ${n3(pass.out)}` : `1 ÷ (1 − p) = 1 ÷ ${n3(1 - pass.out)}`} ={' '}
                      <b>{n3(pass.da[2]![0]!)}</b>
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
                  min={-4}
                  max={4}
                  step={0.05}
                  digits={2}
                  onChange={(v) => {
                    setRunning(false);
                    setNote('');
                    setNet(withWeight(net, l, j, i, v));
                  }}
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
              disabled={running}
              onClick={() => step([{ x: input[0], y: input[1], side }], 1)}
            >
              {t.one}
            </button>
            <button type="button" disabled={running} onClick={() => step(data, 1)}>
              {t.all}
            </button>
            <button
              type="button"
              className="tx-add"
              disabled={count >= LIMIT}
              onClick={() => setRunning(!running)}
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
          </div>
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
          <p className="ex-tally">
            <span>{t.stepsDone(count)}</span>
            <span>
              {t.mean} <b>{n3(loss)}</b>
            </span>
            <span>{t.right(correct(net, data))}</span>
          </p>
          <svg viewBox="0 0 400 150" className="ex-curve" role="img" aria-label={t.curve}>
            <path d="M34 8V126H396" className="ex-axis" />
            <text x="28" y="14" textAnchor="end">
              {show(tall, 1)}
            </text>
            <text x="28" y="130" textAnchor="end">
              0
            </text>
            <text x="396" y="145" textAnchor="end">
              {t.curve}
            </text>
            <path
              className="ex-line"
              d={`M${line
                .filter((_, n) => n === line.length - 1 || n % Math.ceil(line.length / 300) === 0)
                .map(
                  (v, n, some) =>
                    `${(34 + (n / Math.max(1, some.length - 1)) * 362).toFixed(1)} ${(126 - (v / tall) * 118).toFixed(1)}`,
                )
                .join('L')}`}
            />
          </svg>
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
        </div>
      </section>
    </div>
  );
}

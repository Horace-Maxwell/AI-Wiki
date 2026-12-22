import { useMemo, useRef, useState } from 'react';
import {
  chain,
  listens,
  LONGEST,
  reader,
  run,
  truth,
  UNITS,
  type Item,
  type Kind,
  type Part,
  type Sum,
} from '../lib/memory-nets';
import { seeded } from '../lib/lesson-nets';
import { show, showFine } from '../lib/lesson-math';
import type { Locale } from '../lib/types';
import { Choice, Slider } from './lesson/kit';
import '../styles/transformer-explainer.css';
import '../styles/explainers.css';

const kinds: Kind[] = ['rnn', 'gru', 'lstm'];
const label: Record<Kind, string> = { rnn: 'RNN', gru: 'GRU', lstm: 'LSTM' };
const colour: Record<Kind, string> = { rnn: 'var(--rust)', gru: 'var(--purple)', lstm: 'var(--blue)' };
const LEFT = 128;
const TOP = 1.5;
const n3 = (v: number) => showFine(v, 3);
const par = (v: number) => (n3(v).startsWith('−') ? `(${n3(v)})` : n3(v));
const tint = (v: number) =>
  `rgb(${v < 0 ? '194 87 26' : '7 85 255'} / ${(Math.min(1, Math.abs(v)) * 0.75).toFixed(3)})`;
const sub = (i: number) => '₁₂₃₄'[i]!;

function makeItems(length: number, marks: readonly number[], first: number, seed: number): Item[] {
  const random = seeded(seed);
  return Array.from({ length }, (_, i) => {
    const value = Math.round((random() * 2 - 1) * 20) / 20;
    return { value: i ? value : first, mark: marks.includes(i) };
  });
}

const copy = {
  en: {
    task: 'Numbers arrive one at a time. After every step, each network must answer with the last marked number. Before any mark, the right answer is 0. The network cannot look back: all it carries forward is a small memory.',
    examples: 'Examples',
    example: ['Mark the first', 'Mark two', 'Mark none'],
    shuffle: 'Other numbers',
    length: 'Steps',
    inputs: 'Numbers',
    inputsHint: 'drag to change',
    answers: 'Answers',
    right: 'right answer',
    memory: 'Memory',
    listens: ['Pull on the', 'last answer'],
    stage: 'Numbers, answers and memory at every step',
    hint: 'Press any column to choose a step. Yellow columns are marked. The bottom row shows how far the last answer moves for each 1 that step’s number moves. A perfect memory has 1 at the last marked step and 0 elsewhere (all 0 if nothing is marked). In the memory, gate and bottom rows, blue is above 0 and orange is below; a stronger colour is further from 0.',
    both: 'Reading both ways',
    bothText:
      'A network that reads from left to right can only know the past. A bidirectional network adds a second reader that starts at the end. Here the same trained network simply reads the numbers again in reverse order, so its answer is the nearest marked number from this step on. If no mark follows, the right answer is 0. Together, the two readers know what lies on both sides of every step. Their answers are approximate.',
    bothRows: [
      'Number',
      'Forward reader: nearest mark up to here',
      'Backward reader: nearest mark from here on',
    ],
    bothNote:
      'A real bidirectional network trains two separate sets of weights and joins the two memories. It needs the whole sequence before it can answer, so it suits finished text but not live speech or writing the next word.',
    off: (n: string) => `Average miss here: ${n}`,
    inside: 'Look inside',
    step: 'Step',
    value: 'Number at this step',
    mark: 'Marked: remember this one',
    unit: 'Memory number',
    intro: {
      rnn: 'The plain RNN makes its whole memory anew at every step: it mixes the number, the mark and the old memory, then bends the sum. Nothing protects the old memory, so small errors can build up.',
      gru: 'The GRU first proposes a new memory; a reset gate sets how much old memory goes into that proposal. A keep gate between 0 and 1 then decides how much old memory stays and how much of the proposal replaces it.',
      lstm: 'The LSTM carries a long memory c. One gate decides how much of it to keep, another how much of the proposal to write. A third decides how much to show as the output h, which the answer is read from.',
    },
    table: ['Part', 'Weighted sum', 'After the bend'],
    parts: {
      new: 'Proposal (tanh)',
      keep: 'Keep gate (sigmoid)',
      reset: 'Reset gate (sigmoid)',
      write: 'Write gate (sigmoid)',
      show: 'Show gate (sigmoid)',
    } as Record<Part, string>,
    rnnNew: 'New memory (tanh)',
    names: {
      gru: 'The keep gate is the papers’ update gate. Some papers define it the other way round, so that 1 means replace.',
      lstm: 'Papers call the keep, write and show gates the forget, input and output gates.',
      rnn: '',
    },
    order:
      'Each sum is: weight × number + weight × mark + weights × old memory + bias. The mark counts as 1 or 0.',
    orderLstm:
      'Each sum is: weight × number + weight × mark + weights × old output h + bias. The mark counts as 1 or 0.',
    orderGru: ' In the proposal, the reset gate multiplies the part in brackets.',
    bends: ' tanh bends any number into the range −1 to 1; sigmoid bends it into 0 to 1.',
    pullNow: (n: string) => `Pull of this step’s number on the last answer: ${n}`,
    update: 'New memory',
    shown: 'Output',
    answer: (k: string) => `Answer of the ${k} after this step`,
    should: 'Right answer',
    slopes: 'Why long memory is hard to learn',
    slopesText:
      'In training, slopes walk backwards through the steps. Each step back multiplies the slope by one more number, called a link here. One memory number starts at 0.5 and is fed back with weight w, step after step. Without tanh, every link is w. With tanh, a link is w × the slope of tanh there, which is small where tanh is flat, so even a large w can make the slope vanish.',
    w: 'Weight w',
    steps: 'Steps to walk back',
    bent: 'Each step',
    bentOptions: ['× w only', '× w, then tanh'],
    bars: 'Slope of the final memory with respect to each earlier step',
    end: 'last step',
    start: 'first step',
    link: (n: number, v: string) => `Slope after walking back ${n} steps: ${v}`,
    states: {
      small: 'It has almost vanished: the first step can hardly teach the weight anything.',
      big: 'It has grown large: one training step could throw the weights far off. This is called exploding.',
      fine: 'It gets through at a usable size.',
    },
    gate: 'In an LSTM or GRU, one path back multiplies the slope by just the keep gate at each step. With the gate near 1, the slope fades only slowly along that path. Other paths, through the gates, also affect it.',
  },
  zh: {
    task: '数字一个一个地来。每走一步，每个网络都要报出最近一个做了标记的数。还没出现标记时，正确答案是 0。网络不能回头看，能带着走的只有一小份记忆。',
    examples: '示例',
    example: ['标记第一个', '标记两个', '都不标记'],
    shuffle: '换一组数字',
    length: '步数',
    inputs: '数字',
    inputsHint: '拖动可以改',
    answers: '回答',
    right: '正确答案',
    memory: '记忆',
    listens: ['对最后回答', '的影响'],
    stage: '每一步的数字、回答和记忆',
    hint: '点任意一列，选中那一步。黄色的列做了标记。最下面一行表示：那一步的数字每变 1，最后的回答变多少。完美的记忆在最后一个标记处是 1，其他地方是 0；没有标记时全是 0。在记忆、门和最下面一行里，蓝色大于 0，橙色小于 0；颜色越深，离 0 越远。',
    both: '两个方向都读',
    bothText:
      '从左往右读的网络只知道前面的内容。双向网络再加一个从末尾开始读的读者。这里直接让同一个训练好的网络把数字倒过来再读一遍，它的回答就成了从这一步起最近的标记数。后面没有标记时，正确答案是 0。两个读者合起来，就知道每一步两边各有什么。它们的回答只是近似值。',
    bothRows: ['数字', '正着读：到这一步为止最近的标记数', '倒着读：从这一步起最近的标记数'],
    bothNote:
      '真正的双向网络会训练两套不同的权重，再把两份记忆接在一起。它要拿到整段内容才能回答，所以适合已经写完的文字，不适合实时语音，也不适合预测下一个词。',
    off: (n: string) => `这里平均差 ${n}`,
    inside: '看看里面',
    step: '步骤',
    value: '这一步的数字',
    mark: '做标记：记住这个数',
    unit: '第几个记忆数',
    intro: {
      rnn: '普通 RNN 每一步都把整份记忆重新做一遍：把数字、标记和旧记忆混在一起，再弯折一下。旧记忆没有任何保护，小误差可能越积越多。',
      gru: 'GRU 先提出一份新记忆，重置门决定旧记忆有多少进入这份提议。再由一个 0 到 1 之间的保留门决定：旧记忆留多少，新提议换进来多少。',
      lstm: 'LSTM 带着一份长期记忆 c。一个门决定保留多少旧记忆，一个门决定写进多少新提议，还有一个门决定拿出多少作为输出 h，回答就从 h 读出来。',
    },
    table: ['部分', '加权和', '弯折之后'],
    parts: {
      new: '新提议（tanh）',
      keep: '保留门（sigmoid）',
      reset: '重置门（sigmoid）',
      write: '写入门（sigmoid）',
      show: '输出门（sigmoid）',
    } as Record<Part, string>,
    rnnNew: '新记忆（tanh）',
    names: {
      gru: '保留门就是论文里的更新门。有的论文定义相反，1 表示换成新的。',
      lstm: '论文里把保留门叫遗忘门，把写入门叫输入门。',
      rnn: '',
    },
    order:
      '每个加权和都是：权重 × 数字 + 权重 × 标记 + 权重 × 旧记忆 + 偏置。有标记算 1，没有算 0。',
    orderLstm:
      '每个加权和都是：权重 × 数字 + 权重 × 标记 + 权重 × 旧的输出 h + 偏置。有标记算 1，没有算 0。',
    orderGru: '在新提议里，重置门会乘以括号里的那一部分。',
    bends: 'tanh 把任何数压到 −1 和 1 之间，sigmoid 压到 0 和 1 之间。',
    pullNow: (n: string) => `这一步的数字对最后回答的影响：${n}`,
    update: '新记忆',
    shown: '输出',
    answer: (k: string) => `${k} 在这一步之后的回答`,
    should: '正确答案',
    slopes: '为什么长久的记忆很难学会',
    slopesText:
      '训练时，斜率要一步一步往回传。每往回一步，就再乘上一个数，这里叫“一环”。图中只有一个记忆数，从 0.5 开始，每一步都乘以权重 w 再传下去。不加 tanh，每一环就是 w；加了 tanh，每一环是 w × tanh 在那里的斜率。tanh 变平的地方斜率很小，所以 w 再大，斜率也可能消失。',
    w: '权重 w',
    steps: '往回走几步',
    bent: '每一步',
    bentOptions: ['只乘 w', '乘 w，再做 tanh'],
    bars: '最终记忆对前面每一步的斜率',
    end: '最后一步',
    start: '第一步',
    link: (n: number, v: string) => `往回走 ${n} 步之后的斜率：${v}`,
    states: {
      small: '斜率几乎消失了：第一步几乎教不了权重任何东西。',
      big: '斜率变得很大：训练走一步，权重就可能被甩出很远。这叫梯度爆炸。',
      fine: '斜率传到了开头，大小还能用。',
    },
    gate: 'LSTM 和 GRU 里有一条往回传的路，每一步只乘以保留门的值。保留门接近 1 时，斜率沿这条路只会慢慢变小。经过各个门的其他路也会影响斜率。',
  },
};

export default function MemoryExplainer({ locale }: { locale: Locale }) {
  const t = copy[locale];
  const [items, setItems] = useState(() => makeItems(LONGEST, [0], 0.8, 2));
  const [seed, setSeed] = useState(2);
  const [kind, setKind] = useState<Kind>('rnn');
  const [at, setAt] = useState(1);
  const [unit, setUnit] = useState(0);
  const [w, setW] = useState(0.8);
  const [back, setBack] = useState(20);
  const [bent, setBent] = useState(0);
  const dragging = useRef<number>(undefined);

  const all = useMemo(
    () => ({ rnn: run('rnn', items), gru: run('gru', items), lstm: run('lstm', items) }),
    [items],
  );
  const right = useMemo(() => truth(items), [items]);
  const reversed = useMemo(
    () =>
      run(kind, [...items].reverse())
        .map((s) => s.answer)
        .reverse(),
    [kind, items],
  );
  const pull = useMemo(() => listens(kind, items), [kind, items]);
  const off = (k: Kind) =>
    all[k].reduce((s, step, i) => s + Math.abs(step.answer - right[i]!), 0) / items.length;
  const now = all[kind][at]!;
  const old = all[kind][at - 1];
  const zeros = Array<number>(UNITS).fill(0);
  const oldMemory = old?.memory ?? zeros;
  const oldH = old?.h ?? zeros;
  const item = items[at]!;

  const resize = (length: number, marks: readonly number[], s = seed) => {
    setItems(makeItems(length, marks, 0.8, s));
    setAt(Math.min(at, length - 1));
  };
  const marked = items.flatMap((x, i) => (x.mark ? [i] : []));
  const change = (i: number, next: Partial<Item>) =>
    setItems((list) => list.map((x, n) => (n === i ? { ...x, ...next } : x)));

  // Rows of the big picture.
  const wide = Math.max(34, 800 / items.length);
  const width = LEFT + wide * items.length + 12;
  const X = (i: number) => LEFT + wide * (i + 0.5);
  const inputY = (v: number) => 62 - v * 42;
  const answerY = (v: number) => 210 - (Math.max(-TOP, Math.min(TOP, v)) / TOP) * 74;
  const gates = (Object.keys(now.parts) as Part[]).filter((p) => p !== 'new');
  const rows = [
    ...zeros.map((_, j) => ({
      name: `${t.memory} ${kind === 'lstm' ? 'c' : 'h'}${sub(j)}`,
      of: (s: (typeof all)['rnn'][number]) => s.memory[j]!,
    })),
    ...gates.flatMap((part) =>
      zeros.map((_, j) => ({
        name: `${t.parts[part].replace(/\s*[（(].*/, '')} ${sub(j)}`,
        of: (s: (typeof all)['rnn'][number]) => s.parts[part]![j]!.out,
      })),
    ),
  ];
  const rowsTop = 312;
  const pullTop = rowsTop + rows.length * 26 + 30;
  const pullScale = Math.max(1, ...pull.map(Math.abs));
  const line = (values: number[]) =>
    values.map((v, i) => `${i ? 'L' : 'M'}${X(i).toFixed(1)} ${answerY(v).toFixed(1)}`).join('');

  const setFromPointer = (e: React.PointerEvent<SVGRectElement>) => {
    const i = dragging.current;
    if (i === undefined) return;
    const b = e.currentTarget.getBoundingClientRect();
    const v = 1.2 - ((e.clientY - b.top) / b.height) * 2.4;
    change(i, { value: Math.round(Math.max(-1, Math.min(1, v)) * 20) / 20 });
  };

  const sumText = (s: Sum, part: Part) => {
    const input = `${par(s.x[0]!)} × ${par(item.value)} + ${par(s.x[1]!)} × ${item.mark ? 1 : 0}`;
    const memory = s.h.map((weight, i) => `${par(weight)} × ${par(oldH[i]!)}`).join(' + ');
    return kind === 'gru' && part === 'new'
      ? `${input} + ${par(s.b)} + ${n3(now.parts.reset![unit]!.out)} × [${memory} + ${par(s.b2)}]`
      : `${input} + ${memory} + ${par(s.b)}`;
  };

  const link = useMemo(() => chain(w, back, bent === 1), [w, back, bent]);
  const reached = link.slopes[0]!;
  const tall = Math.max(1, ...link.slopes);
  const state = reached < 0.05 ? 'small' : reached > 5 ? 'big' : 'fine';
  const short = (v: number) =>
    new Intl.NumberFormat(locale === 'zh' ? 'zh-CN' : 'en', {
      notation: 'compact',
      maximumSignificantDigits: 3,
    }).format(v);
  const barWide = 520 / link.slopes.length;

  return (
    <div className="tx">
      <p className="ex-task">{t.task}</p>
      <div className="tx-examples" role="group" aria-label={t.examples}>
        {t.example.map((name, n) => {
          const marks = [[0], [0, Math.floor(items.length / 2)], []][n]!;
          return (
            <button
              key={name}
              type="button"
              aria-pressed={marks.join() === marked.join()}
              onClick={() => resize(items.length, marks)}
            >
              {name}
            </button>
          );
        })}
        <button
          type="button"
          onClick={() => {
            setSeed(seed + 1);
            resize(items.length, marked, seed + 1);
          }}
        >
          {t.shuffle}
        </button>
        <span className="ex-inline">
          {t.length}
          <Choice
            name={t.length}
            options={
              [
                [10, '10'],
                [20, '20'],
                [40, '40'],
              ] as const
            }
            value={items.length}
            onChange={(n: number) =>
              resize(
                n,
                marked.filter((m) => m < n),
              )
            }
          />
        </span>
      </div>

      <div className="ex-nets">
        {kinds.map((k) => (
          <button
            key={k}
            type="button"
            aria-pressed={k === kind}
            style={{ borderBottomColor: colour[k] }}
            onClick={() => setKind(k)}
          >
            <b>{label[k]}</b> <span>{t.off(show(off(k), 3))}</span>
          </button>
        ))}
      </div>

      <div>
        <div className="tx-scroll">
          <svg
            viewBox={`0 0 ${width.toFixed(0)} ${pullTop + 66}`}
            className="ex-tape"
            style={{ minWidth: `${(width * 0.82).toFixed(0)}px` }}
            role="img"
            aria-label={t.stage}
          >
            {items.map((x, i) => (
              <g key={i}>
                {x.mark && (
                  <rect
                    x={X(i) - wide / 2}
                    y="12"
                    width={wide}
                    height={pullTop + 36}
                    fill="var(--yellow-soft)"
                  />
                )}
                {i === at && (
                  <rect
                    x={X(i) - wide / 2 + 1}
                    y="12"
                    width={wide - 2}
                    height={pullTop + 36}
                    className="ex-now"
                  />
                )}
                <rect
                  x={X(i) - wide * 0.3}
                  y={Math.min(inputY(x.value), inputY(0))}
                  width={wide * 0.6}
                  height={Math.max(1, Math.abs(inputY(x.value) - inputY(0)))}
                  fill={x.mark ? 'var(--ink)' : 'var(--line-strong)'}
                />
                {wide >= 34 && (
                  <text x={X(i)} y="126" textAnchor="middle" className="ex-tiny">
                    {show(x.value)}
                  </text>
                )}
                <rect
                  x={X(i) - wide / 2 + 1}
                  y={rowsTop}
                  width={wide - 2}
                  height={rows.length * 26 - 4}
                  fill="var(--paper)"
                />
                {rows.map((row, n) => {
                  const v = row.of(all[kind][i]!);
                  return (
                    <rect
                      key={row.name}
                      x={X(i) - wide / 2 + 1}
                      y={rowsTop + n * 26}
                      width={wide - 2}
                      height="22"
                      fill={tint(v)}
                    />
                  );
                })}
                <rect
                  x={X(i) - wide * 0.3}
                  y={(pullTop + 24 - (Math.max(0, pull[i]!) / pullScale) * 36).toFixed(1)}
                  width={wide * 0.6}
                  height={((Math.abs(pull[i]!) / pullScale) * 36).toFixed(1)}
                  fill={pull[i]! < 0 ? 'var(--rust)' : 'var(--blue)'}
                />
                <text x={X(i)} y={pullTop + 58} textAnchor="middle" className="ex-tiny">
                  {i + 1}
                </text>
              </g>
            ))}
            <path d={`M${LEFT} ${inputY(0)}H${width - 12}`} className="ex-zero" />
            <path d={`M${LEFT} ${answerY(0)}H${width - 12}`} className="ex-zero" />
            <path d={`M${LEFT} ${pullTop + 24}H${width - 12}`} className="ex-zero" />
            {[1, -1].map((v) => (
              <g key={v}>
                <path d={`M${LEFT} ${answerY(v)}H${width - 12}`} className="ex-faint" />
                <text x={LEFT - 8} y={answerY(v) + 4} textAnchor="end" className="ex-tiny">
                  {show(v)}
                </text>
              </g>
            ))}
            <path d={line(right)} className="ex-right" />
            {kinds
              .filter((k) => k !== kind)
              .concat(kind)
              .map((k) => (
                <path
                  key={k}
                  d={line(all[k].map((s) => s.answer))}
                  fill="none"
                  stroke={colour[k]}
                  strokeWidth={k === kind ? 3.5 : 1.5}
                />
              ))}
            <text x="0" y="54">
              {t.inputs}
            </text>
            <text x="0" y="72" className="ex-tiny">
              {t.inputsHint}
            </text>
            <text x="0" y="176">
              {t.answers}
            </text>
            {kinds.map((k, n) => (
              <g key={k}>
                <path d={`M0 ${190 + n * 18}h16`} stroke={colour[k]} strokeWidth="3" />
                <text x="22" y={194 + n * 18} className="ex-tiny">
                  {label[k]}
                </text>
              </g>
            ))}
            <path d="M0 244h16" className="ex-right" />
            <text x="22" y="248" className="ex-tiny">
              {t.right}
            </text>
            {rows.map((row, n) => (
              <text key={row.name} x="0" y={rowsTop + n * 26 + 16}>
                {row.name}
              </text>
            ))}
            <text x="0" y={pullTop + 18}>
              {t.listens[0]}
            </text>
            <text x="0" y={pullTop + 34}>
              {t.listens[1]}
            </text>
            <text x={LEFT - 8} y={pullTop + 58} textAnchor="end" className="ex-tiny">
              {t.step}
            </text>
            {items.map((_, i) => (
              <g key={i}>
                <rect
                  x={X(i) - wide / 2}
                  y="12"
                  width={wide}
                  height="100"
                  className="ex-drag"
                  onPointerDown={(e) => {
                    e.currentTarget.setPointerCapture(e.pointerId);
                    dragging.current = i;
                    setAt(i);
                  }}
                  onPointerMove={setFromPointer}
                  onPointerUp={() => (dragging.current = undefined)}
                  onPointerCancel={() => (dragging.current = undefined)}
                />
                <rect
                  x={X(i) - wide / 2}
                  y="112"
                  width={wide}
                  height={pullTop - 46}
                  className="ex-column"
                  onClick={() => setAt(i)}
                />
              </g>
            ))}
          </svg>
        </div>
        <p className="tx-note">{t.hint}</p>
      </div>

      <section className="ex-inside is-wide">
        <div className="ex-pick">
          <h2>{t.inside}</h2>
          <Slider
            name={t.step}
            value={at + 1}
            min={1}
            max={items.length}
            step={1}
            digits={0}
            onChange={(v) => setAt(v - 1)}
          />
          <Slider
            name={t.value}
            value={item.value}
            min={-1}
            max={1}
            step={0.05}
            digits={2}
            onChange={(value) => change(at, { value })}
          />
          <label className="ex-tick">
            <input
              type="checkbox"
              checked={item.mark}
              onChange={(e) => change(at, { mark: e.target.checked })}
            />{' '}
            {t.mark}
          </label>
          <b>{t.unit}</b>
          <Choice
            name={t.unit}
            options={zeros.map((_, j) => [j, `${j + 1}`] as const)}
            value={unit}
            onChange={setUnit}
          />
        </div>
        <div className="ex-cell-sums">
          <p>{t.intro[kind]}</p>
          <div className="ex-table">
            <table>
              <thead>
                <tr>
                  {t.table.map((head) => (
                    <th key={head} scope="col">
                      {head}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {(Object.keys(now.parts) as Part[]).map((part) => {
                  const s = now.parts[part]![unit]!;
                  return (
                    <tr key={part}>
                      <th scope="row">{kind === 'rnn' ? t.rnnNew : t.parts[part]}</th>
                      <td>
                        {sumText(s, part)} = <b>{n3(s.z)}</b>
                      </td>
                      <td>
                        <b>{n3(s.out)}</b>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          {kind !== 'rnn' && (
            <p className="ex-math">
              {t.update} {kind === 'lstm' ? 'c' : 'h'}
              {sub(unit)} = {n3(now.parts.keep![unit]!.out)} × {par(oldMemory[unit]!)} +{' '}
              {kind === 'gru'
                ? `(1 − ${n3(now.parts.keep![unit]!.out)})`
                : n3(now.parts.write![unit]!.out)}{' '}
              × {par(now.parts.new![unit]!.out)} = <b>{n3(now.memory[unit]!)}</b>
            </p>
          )}
          {kind === 'lstm' && (
            <p className="ex-math">
              {t.shown} h{sub(unit)} = {n3(now.parts.show![unit]!.out)} × tanh(
              {n3(now.memory[unit]!)}) = <b>{n3(now.h[unit]!)}</b>
            </p>
          )}
          <p>
            {t.answer(label[kind])}:{' '}
            <span className="ex-math">
              {reader(kind)
                .w.map((weight, i) => `${par(weight)} × ${par(now.h[i]!)}`)
                .join(' + ')}{' '}
              + {par(reader(kind).b)} = <b>{n3(now.answer)}</b>
            </span>
            <br />
            {t.should}: <b>{show(right[at]!)}</b>
            <br />
            {t.pullNow(n3(pull[at]!))}
          </p>
          <p className="tx-note">
            {kind === 'lstm' ? t.orderLstm : t.order}
            {kind === 'gru' && t.orderGru}
            {t.bends} {t.names[kind]}
          </p>
        </div>
      </section>

      <section className="ex-side is-full">
        <h2>{t.both}</h2>
        <p>{t.bothText}</p>
        <div className="ex-table">
          <table>
            <tbody>
              {t.bothRows.map((name, r) => (
                <tr key={name}>
                  <th scope="row">{name}</th>
                  {items.map((x, i) => (
                    <td key={i} className={x.mark ? 'is-marked' : ''}>
                      {show(r === 0 ? x.value : r === 1 ? all[kind][i]!.answer : reversed[i]!)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="tx-note">{t.bothNote}</p>
      </section>

      <section className="ex-learn">
        <div>
          <h2>{t.slopes}</h2>
          <p>{t.slopesText}</p>
          <Slider name={t.w} value={w} min={0.5} max={1.5} step={0.05} digits={2} onChange={setW} />
          <Slider
            name={t.steps}
            value={back}
            min={2}
            max={40}
            step={1}
            digits={0}
            onChange={setBack}
          />
          <b>{t.bent}</b>
          <Choice
            name={t.bent}
            options={t.bentOptions.map((name, n) => [n, name] as const)}
            value={bent}
            onChange={setBent}
          />
        </div>
        <div>
          <svg viewBox="0 0 580 210" className="ex-curve" role="img" aria-label={t.bars}>
            <text x="50" y="14">
              {t.bars}
            </text>
            <text x="44" y="38" textAnchor="end">
              {tall < 1000 ? show(tall, 1) : short(tall)}
            </text>
            <text x="44" y="184" textAnchor="end">
              0
            </text>
            <path d="M50 28V180H576" className="ex-axis" />
            {link.slopes.map((v, i) => (
              <rect
                key={i}
                x={(54 + i * barWide).toFixed(1)}
                y={(180 - (v / tall) * 148).toFixed(1)}
                width={(barWide * 0.75).toFixed(1)}
                height={((v / tall) * 148).toFixed(1)}
                fill={i ? 'var(--blue-mid)' : 'var(--blue)'}
              />
            ))}
            <text x="54" y="202">
              {t.start}
            </text>
            <text x="574" y="202" textAnchor="end">
              {t.end}
            </text>
          </svg>
          <p aria-live="polite" className="ex-chain">
            <b>{t.link(back, reached < 10000 ? n3(reached) : short(reached))}</b>
            <br />
            {t.states[state]}
          </p>
          <p className="tx-note">{t.gate}</p>
        </div>
      </section>
    </div>
  );
}

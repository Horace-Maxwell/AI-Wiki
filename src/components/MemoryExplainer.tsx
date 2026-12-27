import { withReadyControls } from './withReadyControls';
import { useMemo, useEffect, useState } from 'react';
import {
  chain,
  listens,
  LONGEST,
  run,
  truth,
  UNITS,
  type Item,
  type Kind,
  type Part,
} from '../lib/memory-nets';
import { seeded } from '../lib/lesson-nets';
import { gateMath, recurrentMath, memorySymbol, feedbackSlope } from '../lib/recurrent-equations';
import { MathLine, probTex, numberTex as v } from './studio/MathLine';
import Formula from './lesson/Formula';
import { show, showFine } from '../lib/lesson-math';
import type { Locale } from '../lib/types';
import { Choice, Slider } from './lesson/kit';
import '../styles/transformer-explainer.css';
import '../styles/explainers.css';
import MemoryTape, { ErrorLine } from './studio/MemoryTape';
import GateOverride from './studio/GateOverride';
import MemoryCell from './studio/MemoryCell';
import { sensitivity, memorySession } from '../lib/memory-trace';
import { useLocaleCarry } from './studio/useLocaleCarry';
import '../styles/memory-trace.css';

const kinds: Kind[] = ['rnn', 'gru', 'lstm'];
const label: Record<Kind, string> = { rnn: 'RNN', gru: 'GRU', lstm: 'LSTM' };

const n3 = (v: number) =>
  v !== 0 && Math.abs(v) < 1e-4 ? v.toExponential(2).replaceAll('-', '−') : showFine(v, 3);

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
    task: 'Numbers arrive one at a time. After every step, each network must answer with the last marked number. Before any mark, the right answer is 0. Only a small state carries information between steps.',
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
    hint: 'Select a column, drag a bar or edit the number below. Gold marks an input to remember. A brighter cyan or orange cell means a larger positive or negative value. Colors saturate at magnitude 1. The bottom bars show the local derivative of the final answer for each input. A perfect memory would give 1 at the last mark and 0 everywhere else, including when there are no marks.',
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
      gru: 'The GRU forms a new proposal. A reset gate scales the old-state contribution to it. A keep gate between 0 and 1 then decides how much old memory stays and how much of the proposal replaces it.',
      lstm: 'The LSTM carries a long memory c. One gate decides how much of it to keep, another how much of the proposal to write. A third decides how much to show as the output h, which the answer is read from.',
    },
    table: ['Select a row', 'Sum', 'Output'],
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
      'A includes the current value x, the mark m (0 or 1) and a bias. B uses both previous outputs. Each row has its own weights.',
    orderGru:
      ' For a GRU proposal the reset gate scales the entire bracket, including the second bias.',
    bends:
      ' The tanh function maps inputs to values between −1 and 1. Sigmoid maps them between 0 and 1.',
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
      small:
        'The final state barely responds to the starting value. This is vanishing sensitivity.',
      big: 'Small changes to the starting value grow substantially. Repeated amplification can cause exploding gradients.',
      fine: 'The final state still responds to a small change in the starting value.',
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
    hint: '点一列选中一步，拖动柱子或在下方修改数字。金色表示要记住的输入。青色代表正值，橙色代表负值。颜色越亮，绝对值越大，到 1 时饱和。底部柱子显示最后的回答对每个输入的局部导数。完美记忆在最后一个标记处为 1，其余为 0。没有标记时全部为 0。',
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
    table: ['选一行', '加权和', '输出'],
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
      'A 来自这一步的数值 x、标记 m（0 或 1）和偏置。B 用到两个单元上一步的输出。每行都有自己的一组权重。',
    orderGru: '计算 GRU 的候选值时，重置门乘的是整个括号，里面还包括第二个偏置。',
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
      small: '起始值的小变化几乎影响不到末步，传回去的梯度快消失了。',
      big: '起始值的一点变化传到末步时被大幅放大。反复放大可能造成梯度爆炸。',
      fine: '起始值稍有改变，末步仍有可见响应。',
    },
    gate: 'LSTM 和 GRU 里有一条往回传的路，每一步只乘以保留门的值。保留门接近 1 时，斜率沿这条路只会慢慢变小。经过各个门的其他路也会影响斜率。',
  },
};

function MemoryExplainer({ locale }: { locale: Locale }) {
  const t = copy[locale];
  const [items, setItems] = useState(() => makeItems(LONGEST, [0], 0.8, 2));
  const [seed, setSeed] = useState(2);
  const [kind, setKind] = useState<Kind>('gru');
  const [at, setAt] = useState(5);
  const [unit, setUnit] = useState(0);
  const [w, setW] = useState(0.8);
  const [back, setBack] = useState(20);
  const [bent, setBent] = useState(0);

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
  const [focusPart, selectPart] = useState<Part>('new');
  const selectedPart: Part = now.parts[focusPart] ? focusPart : 'new';
  const gate = gateMath(kind, now, old, items[at]!, unit, selectedPart);
  const stateRead = recurrentMath(kind, now, old, unit);
  const rowName = (p: Part) => (kind === 'rnn' ? t.rnnNew : t.parts[p]);
  const item = items[at]!;

  const resize = (length: number, marks: readonly number[], s = seed) => {
    play(false);
    setItems(makeItems(length, marks, 0.8, s));
    setAt(Math.min(at, length - 1));
  };
  const marked = items.flatMap((x, i) => (x.mark ? [i] : []));
  const change = (i: number, next: Partial<Item>) =>
    setItems((list) => list.map((x, n) => (n === i ? { ...x, ...next } : x)));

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
  const [playing, play] = useState(false);
  const [showTrace, trace] = useState(false);
  const zh = locale === 'zh';
  const f = (en: string, cn: string) => (zh ? cn : en);
  const choose = (i: number) => {
    play(false);
    setAt(i);
  };
  const mark = (i: number) => {
    play(false);
    change(i, { mark: !items[i]!.mark });
  };
  const nr = useMemo(() => sensitivity(kind, all[kind], at), [all, kind, at]);
  const response = nr.at(-1)!.answer;
  const radius = Math.max(1e-7, ...nr.map((v) => Math.abs(v.answer)));
  const lastMark = marked.at(-1);
  const [synced, start] = useState(false);
  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const selected = params.get('gate');
    if (
      selected === 'new' ||
      selected === 'keep' ||
      selected === 'show' ||
      selected === 'reset' ||
      selected === 'write'
    )
      selectPart(selected);
    const unit = Number(params.get('unit')),
      step = Number(params.get('step')),
      model = params.get('net') as Kind;
    const n = Number(params.get('length'));
    const count = [10, 20, 40].includes(n) ? n : LONGEST;
    if (count !== LONGEST) resize(count, [0]);
    if (kinds.includes(model)) setKind(model);
    if (Number.isInteger(step) && step >= 1 && step <= count) setAt(step - 1);
    if (Number.isInteger(unit) && unit > 0 && unit <= UNITS) setUnit(unit - 1);
    start(true);
  }, []);
  useLocaleCarry(
    'memory',
    () => ({ items, kind, unit, at, w, bent, back, seed }),
    (s) => {
      if (!memorySession(s)) return;
      setItems(s.items);
      setKind(s.kind);
      setUnit(s.unit);
      setAt(s.at);
      setW(s.w);
      setBent(s.bent);
      setBack(s.back);
      setSeed(s.seed);
    },
  );
  useEffect(() => {
    if (!synced || playing) return;
    const u = new URL(location.href);
    u.searchParams.set('step', String(at + 1));
    u.searchParams.set('net', kind);
    u.searchParams.set('length', String(items.length));
    u.searchParams.set('unit', String(unit + 1));
    if (selectedPart === 'new') u.searchParams.delete('gate');
    else u.searchParams.set('gate', selectedPart);
    if (u.href !== location.href) history.replaceState(history.state, '', u.href);
  }, [at, kind, items.length, unit, synced, playing, selectedPart]);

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
    <div className="tx rec-lab">
      <div className="tx-examples" role="group" aria-label={t.examples}>
        {t.example.map((name, n) => {
          const marks = [[0], [0, Math.floor(items.length / 2)], []][n]!;
          return (
            <button
              key={name}
              type="button"
              aria-pressed={marks.join() === marked.join()}
              onClick={() => {
                play(false);
                setItems(items.map((q, i) => ({ ...q, mark: marks.includes(i) })));
              }}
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
            onChange={(n: number) => {
              play(false);
              setItems(makeItems(n, marked, items[0]!.value, seed).map((q, i) => items[i] ?? q));
              setAt(Math.min(at, n - 1));
            }}
          />
        </span>
      </div>

      <div className="ex-nets">
        {kinds.map((k) => (
          <button
            key={k}
            type="button"
            aria-pressed={k === kind}
            data-model={k}
            aria-label={label[k] + ' ' + t.off(show(off(k), 3))}
            onClick={() => {
              play(false);
              setKind(k);
            }}
          >
            <b>{label[k]}</b>
            <ErrorLine target={right} kind={k} answers={all[k]} />
            <span>
              {f('Mean abs. error', '平均绝对误差')}
              <strong>{show(off(k), 3)}</strong>
            </span>
          </button>
        ))}
      </div>

      <div className="rec-layout">
        <MemoryTape
          zh={zh}
          kind={kind}
          items={items}
          all={all}
          at={at}
          target={right}
          go={setAt}
          set={(i, value) => {
            play(false);
            change(i, { value });
          }}
          mark={mark}
          pull={pull}
          playing={playing}
          play={play}
          rows={rows}
        />
        <MemoryCell
          zh={zh}
          kind={kind}
          current={now}
          old={old}
          at={at}
          unit={unit}
          item={item}
          truth={right[at]!}
          change={setUnit}
        />
      </div>
      <div className="rec-info">
        <p>{t.task}</p>
        <p>
          {f(
            'The small lines track absolute error. Each has a separate scale with a minimum range of 0.01. The numbers show mean absolute error on this sequence.',
            '三条小曲线表示每一步的绝对误差，各自缩放，纵轴范围至少为 0.01。数字是整个序列的平均绝对误差。',
          )}
        </p>
      </div>
      <details className="rec-hint-box">
        <summary>{f('How to read the colors and slopes', '颜色和斜率怎么看')}</summary>
        <p>{t.hint}</p>
        <p>
          {f(
            'Each column shows one step. The circuit isolates the highlighted unit’s update. The proposal uses all previous outputs, the input and its mark. See the weighted sums below for every term.',
            '一列是一步。右侧图解只画出选中单元的更新。候选值取决于上一步所有输出、当前数字和标记。下面展开了每个加权和。',
          )}
        </p>
      </details>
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
            onChange={(v) => choose(v - 1)}
          />
          <Slider
            name={t.value}
            value={item.value}
            min={-1}
            max={1}
            step={0.05}
            digits={2}
            onChange={(value) => {
              play(false);
              change(at, { value });
            }}
          />
          <label className="ex-tick">
            <input type="checkbox" checked={item.mark} onChange={() => mark(at)} /> {t.mark}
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
          <div className="ex-table rec-parts">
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
                    <tr key={part} data-active={part === selectedPart}>
                      <th scope="row">
                        <button
                          type="button"
                          data-gate={part}
                          aria-controls="gate-calculation"
                          aria-pressed={part === selectedPart}
                          onClick={() => {
                            play(false);
                            selectPart(part);
                          }}
                        >
                          <Formula tex={memorySymbol(kind, part) + '_t'} />
                          <span>{rowName(part)}</span>
                        </button>
                      </th>
                      <td>
                        <Formula tex={v(s.z, 4)} />
                      </td>
                      <td>
                        <Formula tex={part === 'new' ? v(s.out, 5) : probTex(s.out, 5)} />
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          <div className="rec-derive" id="gate-calculation">
            <p className="rec-caption">
              {f(`Step ${at + 1}, unit ${unit + 1}`, `第 ${at + 1} 步，第 ${unit + 1} 个单元`)} ·{' '}
              {rowName(selectedPart)}
            </p>
            <p className="tx-note">
              {t.order}
              {kind === 'gru' && selectedPart === 'new' && t.orderGru}
            </p>
            <details>
              <summary>
                {f('Show the inputs and both previous units', '展开输入项和两个旧状态的乘法')}
              </summary>
              <MathLine
                zh={zh}
                compact
                label={f('A from this step', '当前输入贡献 A')}
                {...gate.input}
              />
              <MathLine
                zh={zh}
                compact
                label={f('B from the previous step', '上一步贡献 B')}
                {...gate.history}
              />
            </details>
            <MathLine zh={zh} compact label={f('Weighted sum', '加权和')} {...gate.combine} />
            <MathLine zh={zh} compact label={rowName(selectedPart)} {...gate.activate} />
          </div>
          <p className="tx-note">
            {t.bends} {t.names[kind]}
          </p>
          {kind !== 'rnn' && <MathLine zh={zh} compact label={t.update} {...stateRead.update} />}
          {stateRead.output && <MathLine zh={zh} compact label={t.shown} {...stateRead.output} />}
          <MathLine zh={zh} compact label={t.answer(label[kind])} {...stateRead.answer} />
          <p>
            {t.should}: <b>{show(right[at]!)}</b>
            <br />
            {t.pullNow(n3(pull[at]!))}
          </p>
          <p className="tx-note">
            {f(
              'The prediction uses the outputs of both units. Each calculation keeps the full values and rounds only what you see.',
              '两个单元的输出一起决定预测值。计算时保留原值，只在显示时四舍五入。',
            )}
          </p>
        </div>
      </section>

      {kind !== 'rnn' && (
        <GateOverride
          key={kind + '.' + unit + '.' + at}
          items={items}
          steps={all[kind]}
          at={at}
          zh={zh}
          kind={kind}
          unit={unit}
          target={right}
          pause={() => play(false)}
        />
      )}
      <section className="rec-trace">
        <header>
          <h2>{f('Does this input reach the last step?', '这个数能影响最后一步吗？')}</h2>
          <button
            type="button"
            className="tx-add"
            aria-expanded={showTrace}
            onClick={() => {
              play(false);
              trace(!showTrace);
            }}
          >
            {showTrace
              ? f('Hide the derivatives', '收起导数')
              : f('Trace the derivatives', '追踪导数')}
          </button>
        </header>
        <p>
          {zh
            ? '固定所有标记，稍微改变第 ' + (at + 1) + ' 步的数。最后一步的预测会跟着变多少？'
            : 'Keep all marks fixed. If the input at step ' +
              (at + 1) +
              ' moves just a little, how much does the final answer move?'}
        </p>
        <div className="rec-gradient">
          <span>
            {f('Ideal slope', '理想斜率')}
            <b>{lastMark === at ? 1 : 0}</b>
          </span>
          <span>
            {f('Through the cell equations', '逐步求导')}
            <b>{n3(response)}</b>
          </span>
          <span>
            {f('Nudge by ±0.0001', '向两侧各挪 0.0001')}
            <b>{n3(pull[at]!)}</b>
          </span>
          <span>
            {f('Absolute difference', '两者相差')}
            <b>{Math.abs(response - pull[at]!).toExponential(2)}</b>
          </span>
        </div>
        <p>
          {lastMark === undefined
            ? f(
                'No number is marked. The desired answer stays at zero.',
                '没有标记。目标始终是 0。',
              )
            : lastMark === at
              ? f(
                  'This is the last mark. Perfect recall would carry a small change through one for one.',
                  '这是最后一个标记。完美记忆会把此处的小变化原样传到最后。',
                )
              : f(
                  'This number is not the last mark. A perfect reader would ignore a change here when giving its final answer.',
                  '这个数没有最后一个标记。理想模型给出最后的答案时，应忽略这里的变化。',
                )}
        </p>
        {showTrace && (
          <>
            <div className="rec-sens-grid">
              {nr.map((v, i) => (
                <span key={i} data-active={i === at} data-final={i === nr.length - 1}>
                  <b>{i + 1}</b>
                  <i
                    style={{ width: (100 * Math.abs(v.answer)) / radius + '%' }}
                    data-negative={v.answer < 0}
                  />
                  <output>{n3(v.answer)}</output>
                </span>
              ))}
            </div>
            <p>
              {f(
                'Each number is the derivative of that step’s answer with respect to your selected input. Earlier values are exactly zero. Blue means the changes have the same sign and orange means they have opposite signs.',
                '每格是这一步输出对所选输入的导数。更早的格子一定为零。蓝色表示同向变化，橙色表示反向变化。',
              )}
            </p>
            <MathLine
              zh={zh}
              label={f('A second check with two predictions', '再用两次预测核对')}
              compact
              rule={String.raw`\dfrac{\partial\hat y_T}{\partial x_t}\approx \dfrac{F(+\delta)-F(-\delta)}{2\delta}`}
              value={String.raw`\begin{aligned}t&=${at + 1},\quad T=${items.length}\\\delta&=10^{-4}\\D&\approx ${v(pull[at]!, 7)}\end{aligned}`}
            />
            <p>
              {f(
                'F adds the amount in parentheses to this one input and returns the last prediction. D is the estimate from that fraction.',
                'F 把括号里的数加到选中的输入上，再算出最后一步的预测。D 是用这个分式估出的导数。',
              )}
            </p>
            <p>
              {f(
                'The first calculation applies the chain rule in time order. A change to the selected input starts at 1. All other direct input changes are 0. At a product a × b the change is b × da + a × db. At a sum, add the changes. The second calculation runs two whole predictions.',
                '第一种算法按时间顺序用链式法则。所选输入的初始变化率为 1，其他输入为 0。遇到 a × b 就算 b × da + a × db，遇到加法就把导数相加。第二种算法完整运行两次预测。',
              )}
            </p>
          </>
        )}
      </section>
      <section className="ex-side is-full">
        <h2>{t.both}</h2>
        <p>{t.bothText}</p>
        <div className="rec-both">
          <span>
            {f('From the start →', '从开头读 →')} <b>{n3(now.answer)}</b>
          </span>
          <span>
            {f('Step', '第')} {at + 1}
            {zh ? ' 步' : ''}
          </span>
          <span>
            {f('← From the end', '← 从结尾读')} <b>{n3(reversed[at]!)}</b>
          </span>
        </div>
        <div className="ex-table">
          <table>
            <tbody>
              {t.bothRows.map((name, r) => (
                <tr key={name}>
                  <th scope="row">{name}</th>
                  {items.map((x, i) => (
                    <td key={i} data-step={at === i} className={x.mark ? 'is-marked' : ''}>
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
            <b>
              {t.link(
                back,
                reached < 0.001 || reached >= 10000 ? reached.toExponential(3) : n3(reached),
              )}
            </b>
            <br />
            {t.states[state]}
          </p>
          <MathLine
            zh={zh}
            compact
            label={f('How much of a change reaches the end?', '起点变化一点，终点变多少？')}
            {...feedbackSlope(w, back, bent === 1, reached)}
          />
          <p className="tx-note">{t.gate}</p>
          <p className="tx-note">
            {f(
              'The chart uses 0.05 and 5 as guide marks for this one-number example. It measures the derivative with respect to the starting value. Training a shared weight also adds contributions from every time it was used.',
              '这里用 0.05 和 5 作为这个单变量示例的提示线。图中求的是对起始值的导数。计算共享权重的梯度还要加上它每次参与计算时的贡献。',
            )}
          </p>
          <button
            type="button"
            className="tx-reset"
            onClick={() => {
              setW(0.8);
              setBack(20);
              setBent(0);
            }}
          >
            {f('Reset the chain', '重置连乘实验')}
          </button>
        </div>
      </section>
    </div>
  );
}

export default withReadyControls(MemoryExplainer);

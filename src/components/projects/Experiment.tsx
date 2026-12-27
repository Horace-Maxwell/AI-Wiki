import { withReadyControls } from '../withReadyControls';
import { useEffect, useRef, useState, useMemo, type ReactNode, type CSSProperties } from 'react';
import {
  SlidersHorizontal,
  RotateCcw,
  ArrowLeft,
  ArrowRight,
  Pause,
  Play,
  Search,
  PenLine,
  Mail,
  Plus,
  Star,
  FileJson,
  Check,
  X,
} from 'lucide-react';
import { MathLine } from '../studio/MathLine';
import * as trace from '../../lib/project-equations';
import { useLocaleCarry } from '../studio/useLocaleCarry';
import {
  spam,
  forecast,
  recommend,
  classify,
  generateNames,
  retrieve,
  trainRobot,
  fruit,
  school,
  faces,
  matchStats,
  service,
  motion,
  type ProjectData,
  type ProjectId,
} from '../../lib/project-lab';
import type { Locale } from '../../lib/types';
import './experiment.css';

const round = (x: number, d = 2) => String(+x.toFixed(d)).replace('-', '−');
const percent = (x: number, d = 1) => round(x * 100, d) + '%';
const indices = (n: number) => Array.from({ length: n }, (_, i) => i);

const palette = ['#50e3ff', '#ba9dff', '#ffcb58', '#57f0b5', '#ffa2a0', '#d0deff'];

type Mode = {
  a: number;
  b: number;
  c: number;
  d: number;
  step: number;
  pixels: number[];
  text: string;
};
function start(id: ProjectId, zh: boolean): Mode {
  const base = { a: 0, b: 0, c: 0, d: 0, step: 0, pixels: [], text: '' };
  switch (id) {
    case 'text-classification':
      return { ...base, text: zh ? '免费 手机' : 'free phone' };
    case 'time-series':
      return { ...base, a: 2 };
    case 'recommendation':
      return { ...base, b: 5 };
    case 'image-classification':
      return { ...base, a: 3, b: 6 };
    case 'small-language-model':
      return { ...base, a: 1 };
    case 'retrieval':
      return { ...base, text: zh ? '仙人掌 在 哪里' : 'where is the cactus', a: 1, b: 1 };
    case 'reinforcement-learning':
      return { ...base, a: 300, b: -10 };
    case 'tabular':
      return { ...base, a: 200, b: 8, c: 5 };
    case 'causal':
      return { ...base, a: 1 };
    case 'generative':
      return { ...base, step: 6, b: 7 };
    case 'reproduction':
      return { ...base, step: 0, a: 13 };
    case 'model-service':
      return { ...base, text: '{"soft": 8, "smell": 7}' };
  }
}
type Group = keyof Pick<Mode, 'a' | 'b' | 'c' | 'd' | 'step'>;
const limits: Record<ProjectId, number[][]> = {
  'text-classification': [],
  'time-series': [[0, 2]],
  recommendation: [
    [0, 1],
    [1, 5],
    [0, 1],
  ],
  'image-classification': [
    [0, 4],
    [0, 35],
  ],
  'small-language-model': [
    [1, 2],
    [0, 9],
  ],
  retrieval: [
    [0, 1],
    [0, 4, 0.25],
  ],
  'reinforcement-learning': [
    [0, 300],
    [-10, 0],
  ],
  tabular: [
    [0, 200],
    [0, 10],
    [0, 10],
  ],
  causal: [
    [0, 1],
    [0, 1],
    [0, 2, 0.25],
  ],
  generative: [
    [0, 11],
    [1, 7],
  ],
  reproduction: [[0, 20]],
  'model-service': [[0, 1]],
};
export function restoreTrial(id: ProjectId, zh: boolean, value: unknown) {
  const state = start(id, zh);
  if (!value || typeof value !== 'object') return state;
  const data = value as Mode & { edited?: boolean };
  for (const [i, k] of (['a', 'b', 'c', 'd'] as const).entries()) {
    const rule = limits[id][i];
    if (!rule) continue;
    const n = data[k];
    if (
      Number.isFinite(n) &&
      n >= rule[0]! &&
      n <= rule[1]! &&
      Number.isInteger((n - rule[0]!) / (rule[2] ?? 1))
    )
      state[k] = n;
  }
  if (Number.isInteger(data.step) && data.step >= 0 && data.step <= 150) state.step = data.step;
  if (
    Array.isArray(data.pixels) &&
    data.pixels.length <= 35 &&
    data.pixels.every((n) => Number.isInteger(n) && n >= 0 && n < 35)
  )
    state.pixels = [...new Set(data.pixels)];
  if (data.edited && typeof data.text === 'string' && data.text.length <= 150)
    state.text = data.text;
  return state;
}

function Scale({ rows, limit }: { rows: [string, number, string?][]; limit: number }) {
  return (
    <div className="pt-scale">
      {rows.map(([key, value, label], i) => (
        <div key={i} style={{ '--color': palette[i % palette.length] } as CSSProperties}>
          <span>{key}</span>
          <i>
            <b style={{ width: Math.min(100, (100 * value) / (limit || 1)) + '%' }} />
          </i>
          <strong>{label ?? round(value)}</strong>
        </div>
      ))}
    </div>
  );
}
function PixelArt({
  pixels,
  accent = -1,
  column = -1,
}: {
  pixels: string[];
  accent?: number;
  column?: number;
}) {
  return (
    <div className="pt-face" aria-hidden="true">
      {pixels.map((row, i) => (
        <div key={i} data-line={accent === i}>
          {[...row].map((v, k) => (
            <i key={k} data-on={v === '#'} data-cursor={i === accent && k === column} />
          ))}
        </div>
      ))}
    </div>
  );
}
function Line({
  title,
  past,
  pred,
  truth,
  step,
  days,
}: {
  title: string;
  past: number[];
  pred: number[];
  truth: number[];
  step: number;
  days: string[];
}) {
  const px = (i: number) => 34 + i * 31.1,
    py = (y: number) => 220 - 2.65 * y;
  const coords = (d: number[], start: number) =>
    d.map((n, i) => px(i + start) + ',' + py(n)).join(' ');
  return (
    <svg
      className="pt-line"
      width="475"
      height="265"
      viewBox="0 0 475 265"
      role="img"
      aria-label={title}
    >
      <rect x={px(6) + 17} y={19} height={202} width={219} rx={11} fill="#7152ff22" />
      {[0, 20, 40, 60].map((y) => (
        <g key={y}>
          <path d={`M31 ${py(y)}H460`} stroke="#bedcff42" />
          <text x="18" y={py(y) + 5}>
            {y}
          </text>
        </g>
      ))}
      <polyline
        className="pt-history"
        points={coords(past.slice(-7), 0)}
        fill="none"
        stroke={palette[0]}
        strokeWidth="3"
      />
      <polyline
        points={coords(pred, 7)}
        fill="none"
        stroke={palette[2]}
        strokeWidth="3"
        strokeDasharray="7 4"
      />
      <polyline
        points={coords(truth.slice(0, step + 1), 7)}
        fill="none"
        stroke={palette[3]}
        strokeWidth="3"
      />
      {past.slice(-7).map((v, i) => (
        <circle key={i} cx={px(i)} cy={py(v)} r="5" fill={palette[0]} />
      ))}
      {pred.map((v, i) => (
        <g key={i}>
          {step === i && (
            <rect x={px(7 + i) - 12} y="19" width="24" height="203" fill="#fff2" rx="8" />
          )}
          <circle cx={px(7 + i)} cy={py(v)} r={5} fill={palette[2]} />
          {i <= step && (
            <circle
              cx={px(7 + i)}
              cy={py(truth[i]!)}
              r="4.8"
              fill={palette[3]}
              stroke="#0d2147"
              strokeWidth="1.6"
            />
          )}
          {i % 2 === 0 &&
            [i, 7 + i].map((j) => (
              <text key={j} x={px(j) + (j === 6 ? -8 : j === 7 ? 8 : 0)} y="246">
                {days[i]}
              </text>
            ))}
        </g>
      ))}
    </svg>
  );
}
function Boundary({
  model,
  x,
  y,
  data,
  zh,
}: {
  model: ReturnType<typeof fruit>;
  x: number;
  y: number;
  data: ProjectData<'tabular'>;
  zh: boolean;
}) {
  const { w, v, b } = model,
    X = (n: number) => +(43 + 36 * n).toFixed(4),
    Y = (n: number) => +(254 - 22.2 * n).toFixed(4);
  const endpoints: number[][] = [];
  if (v !== 0 && w !== 0) {
    for (const [a, c] of [
      [0, -b / v],
      [10, (-b - 10 * w) / v],
      [-b / w, 0],
      [(-b - 10 * v) / w, 10],
    ]) {
      if (
        a! >= 0 &&
        a! <= 10 &&
        c! >= 0 &&
        c! <= 10 &&
        !endpoints.some((e) => Math.abs(e[0]! - a!) < 1e-7)
      )
        endpoints.push([a!, c!]);
    }
  }
  return (
    <svg
      className="pt-line"
      viewBox="0 0 460 310"
      role="img"
      aria-label={
        zh
          ? '横轴是软硬度，纵轴是香味。圆点为熟，方块为未熟。'
          : 'Softness horizontally and smell vertically. Circles are ripe and squares unripe.'
      }
    >
      {indices(10).flatMap((i) =>
        indices(10).map((j) => (
          <rect
            key={i + '-' + j}
            x={X(i)}
            y={Y(j + 1)}
            width={35.5}
            height={21.7}
            rx="2"
            fill={model.chance(i + 0.5, j + 0.5) >= 0.5 ? palette[2] : palette[0]}
            opacity={(0.06 + 0.16 * Math.abs(model.chance(i + 0.5, j + 0.5) - 0.5) * 2).toFixed(4)}
          />
        )),
      )}
      {[0, 2, 4, 6, 8, 10].map((i) => (
        <g key={i}>
          <path d={`M43 ${Y(i)}H403M${X(i)} 32V254`} stroke="#b9daff40" />
          <text x="24" y={Y(i) + 5}>
            {i}
          </text>
          <text x={X(i)} y="277">
            {i}
          </text>
        </g>
      ))}
      {endpoints.length === 2 && (
        <line
          x1={X(endpoints[0]![0]!)}
          x2={X(endpoints[1]![0]!)}
          y1={Y(endpoints[0]![1]!)}
          y2={Y(endpoints[1]![1]!)}
          stroke="white"
          strokeWidth="2.8"
          strokeDasharray="7 4"
        />
      )}
      {data.mangoes.map(([i, j, k], index) =>
        k ? (
          <circle
            key={index}
            cx={X(i!)}
            cy={Y(j!)}
            r="7"
            fill={palette[2]}
            stroke="#16254c"
            strokeWidth={1.5}
          />
        ) : (
          <rect
            key={index}
            x={X(i!) - 6}
            y={Y(j!) - 6}
            height={12}
            width={12}
            rx="2"
            fill={palette[0]}
            stroke="#16254c"
            strokeWidth={1.5}
          />
        ),
      )}
      <circle r="12" cx={X(x)} cy={Y(y)} fill="#ff409e33" stroke={palette[4]} strokeWidth="3" />
      <path d={`M${X(x) - 7} ${Y(y)}h14M${X(x)} ${Y(y) - 7}v14`} stroke="#fff" strokeWidth={2} />
      <text x="226" y="302">
        {zh ? '软硬度' : 'Softness'}
      </text>
      <text x="64" y="19">
        {zh ? '香味' : 'Smell'}
      </text>
    </svg>
  );
}
interface Props {
  id: ProjectId;
  locale: Locale;
  input: ProjectData;
  aim: string;
}
function Experiment({ id, locale, input, aim }: Props) {
  const zh = locale === 'zh',
    t = (e: string, c: string) => (zh ? c : e);
  const defaults = start(id, zh);
  const [state, set] = useState(defaults);
  const [playing, play] = useState(false);
  const root = useRef<HTMLElement>(null);
  const [dirty, edited] = useState(false);
  const [ready, mount] = useState(false);
  useEffect(() => mount(true), []);
  useLocaleCarry(
    'build-' + id,
    () => ({ ...state, edited: dirty }),
    (v) => {
      const saved = restoreTrial(id, zh, v);
      set(saved);
      edited(typeof v === 'object' && v !== null && 'edited' in v && v.edited === true);
    },
  );
  const { a, b, c, text, pixels } = state;
  const robot = useMemo(
    () =>
      id === 'reinforcement-learning'
        ? trainRobot(input as ProjectData<'reinforcement-learning'>, a, b)
        : null,
    [a, b, id, input],
  );
  const model = useMemo(
    () => (id === 'tabular' ? fruit(input as ProjectData<'tabular'>, a) : null),
    [id, input, a],
  );
  const patch = (d: Partial<Mode>) => {
    play(false);
    set((s) => ({ ...s, ...d }));
  };
  let math: trace.Calculation | undefined;
  let read = '',
    second = '',
    how = '';

  const controls: ReactNode[] = [];
  let graphic: ReactNode,
    heading = '',
    formula = '',
    note = '',
    title = '',
    footer: ReactNode;
  let icon: ReactNode = <SlidersHorizontal size={20} />;
  let track: Group = 'step',
    low = 0,
    end = 0,
    inc = 1,
    pace = 750;
  const step = (max: number) => {
    end = max;
    return Math.min(state.step, max);
  };
  const current = () => Math.max(low, Math.min(end, state[track]));
  function trackAs(key: Group, min: number, max: number, jump = 1, delay = 700) {
    track = key;
    low = min;
    end = max;
    inc = jump;
    pace = delay;
  }
  function options(label: string, key: Group, names: string[], offset = 0, resetStep = false) {
    controls.push(
      <div role="group" aria-label={label} className="pt-options" key={label}>
        <strong>{label}</strong>
        <div>
          {names.map((name, i) => (
            <button
              key={i}
              type="button"
              aria-pressed={state[key] === i + offset}
              onClick={() => patch({ [key]: i + offset, ...(resetStep ? { step: 0 } : {}) })}
            >
              {name}
            </button>
          ))}
        </div>
      </div>,
    );
  }
  function slider(
    label: string,
    key: Group,
    min: number,
    max: number,
    stride = 1,
    display?: string,
  ) {
    controls.push(
      <label className="pt-slider" key={label}>
        <span>
          {label}
          <b>{display ?? state[key]}</b>
        </span>
        <input
          aria-label={label}
          aria-valuetext={display}
          type="range"
          min={min}
          max={max}
          step={stride}
          value={Math.min(max, state[key])}
          onChange={(e) => patch({ [key]: e.currentTarget.valueAsNumber })}
        />
      </label>,
    );
  }
  function entry(label: string, samples: string[], more?: string[]) {
    const send = (value: string, custom: boolean) => {
      edited(custom);
      patch({ text: value.slice(0, 150), step: 0 });
    };
    controls.push(
      <div className="pt-entry" key="entry">
        <label>
          {label}
          {id === 'model-service' ? (
            <textarea
              value={text}
              rows={2}
              maxLength={150}
              spellCheck={false}
              onChange={(e) => send(e.currentTarget.value, true)}
            />
          ) : (
            <input
              value={text}
              maxLength={150}
              spellCheck={false}
              autoComplete="off"
              onChange={(e) => send(e.currentTarget.value, true)}
            />
          )}
        </label>
        {more && (
          <div className="pt-add">
            {more.map((w) => (
              <button
                key={w}
                disabled={text.length + 1 + w.length > 150}
                onClick={() => send((text.trim() + ' ' + w).trim(), true)}
              >
                <Plus size={15} />
                {w}
              </button>
            ))}
          </div>
        )}
        <div className="pt-samples">
          <strong>{t('Try another example', '换个例子')}</strong>
          {samples.map((x) => (
            <button key={x} onClick={() => send(x, true)}>
              {id === 'model-service' ? (
                <FileJson size={16} />
              ) : id === 'retrieval' ? (
                <Search size={16} />
              ) : (
                <Mail size={16} />
              )}
              {x}
            </button>
          ))}
        </div>
      </div>,
    );
  }
  function stats(rows: [string, string][]) {
    return (
      <dl className="pt-stats">
        {rows.map(([name, value]) => (
          <div key={name}>
            <dt>{name}</dt>
            <dd>{value}</dd>
          </div>
        ))}
      </dl>
    );
  }
  function legend(rows: string[], colors = palette) {
    return (
      <div className="pt-legend">
        {rows.map((label, i) => (
          <span key={label}>
            <i style={{ background: colors[i] }} />
            {label}
          </span>
        ))}
      </div>
    );
  }
  switch (id) {
    case 'text-classification': {
      const ds = input as ProjectData<typeof id>;
      title = t('Write a message', '写条短信');
      icon = <PenLine size={22} />;
      entry(
        t('Use spaces between words', '词与词之间留空格'),
        [ds.test[5]![0]!, ds.test[3]![0]!, ds.test[0]![0]!],
        zh ? ['今天', '马上', '到家'] : ['today', 'now', 'home'],
      );
      const v = spam(text, ds);
      const pos = step(Math.max(0, v.rows.length - 1));
      const selected = v.rows[pos];
      const begin = Math.min(Math.max(0, v.rows.length - 4), Math.max(0, pos - 1));
      heading = t('How each word votes', '每个词怎么投票');
      const verdict = v.junk ? t('Junk', '垃圾') : t('Normal', '正常');
      const num = (x: number) => (x >= 10000 || x < 0.01 ? x.toExponential(2) : round(x, 3));
      const big = v.rows.slice(begin, begin + 4);
      graphic = selected ? (
        <div className="pt-sort" data-words={big.length}>
          <div className="pt-wordlist">
            {big.map((r, i) => (
              <button
                type="button"
                key={begin + i}
                aria-pressed={pos === begin + i}
                onClick={() => patch({ step: begin + i })}
                aria-label={r.word + ' × ' + num(r.ratio)}
              >
                <strong title={r.word}>{r.word}</strong>
                <i />
                <b>×{num(r.ratio)}</b>
              </button>
            ))}
          </div>
          <svg
            className="pt-converge"
            aria-hidden="true"
            preserveAspectRatio="none"
            viewBox="0 0 100 100"
          >
            {big.map((_, i) => {
              const y = ((i + 0.5) / big.length) * 100;
              return (
                <path
                  key={i}
                  fill="none"
                  stroke={pos === i + begin ? '#62edff' : '#baccf2'}
                  strokeWidth={pos === i + begin ? 3.2 : 2}
                  vectorEffect="non-scaling-stroke"
                  d={`M0 ${y} C45 ${y} 55 50 100 50`}
                />
              );
            })}
          </svg>
          <div className="pt-times">{v.rows.length > 1 ? '×' : '='}</div>
          <div className="pt-verdict" data-high={v.junk}>
            <strong>{num(v.product)}×</strong>
            <span>{verdict}</span>
          </div>
        </div>
      ) : (
        <p>{t('Enter one or more words.', '请写下一个或多个词。')}</p>
      );
      math = trace.wordMath(v, pos);
      read = t('Factor and running product', '单词的倍数与累计乘积');
      second = t('Score of the full message', '整条消息的分数');
      how = t(
        'J and N count the junk and normal messages that contain the word. Each message counts once. Repeating a word in your input multiplies by its ratio again. This score can exceed 1.',
        'J 和 N 分别是含这个词的垃圾消息数和正常消息数。一条消息只计一次。输入里重复一个词，就再乘一次它的比值。总分可以超过 1。',
      );
      formula = selected
        ? `${selected.word} × ${num(selected.ratio)}`
        : t('An empty product starts at 1.', '没有词时，乘积从 1 开始。');
      note = selected
        ? t(
            `${v.rows.length === 1 ? 'One word gives one factor.' : 'Multiply all ' + v.rows.length + ' factors.'} After word ${pos + 1} the running score is ${num(selected.product)}. A final score above 1 flags junk. This score is a ratio, so it can exceed 1.`,
            `把全部 ${v.rows.length} 个倍数相乘。算到第 ${pos + 1} 个词，积为 ${num(selected.product)}。总分大于 1 就判垃圾。这里是比值，可以大于 1。`,
          )
        : t(
            'The code has no evidence for either class. Check how it breaks a tie.',
            '两边都没有证据。去代码里找找平分时怎么选。',
          );
      footer = (
        <span>
          {t(
            'Six junk and six normal messages. Count each word once per training message. Every occurrence in your new message multiplies the score.',
            '两类各六条。训练时每条短信里同一个词只记一次，给新短信打分时每出现一次就乘一次。',
          )}
        </span>
      );
      break;
    }
    case 'time-series': {
      const ds = input as ProjectData<typeof id>;
      title = t('Set a forecast rule', '选择预测规则');
      options(t('Repeat a past value', '参考哪一天'), 'a', [
        t('Yesterday', '昨天'),
        t('Last week', '上周同一天'),
        t('Add the rise', '再加涨幅'),
      ]);
      const f = forecast(ds, a),
        pos = step(6),
        row = f.week[pos]!;
      slider(t('Day in week five', '第五周的日期'), 'step', 0, 6, 1, f.days[pos]);
      heading = t('Week 4 → Week 5', '第四周 → 第五周');
      graphic = (
        <>
          {legend(
            [t('Known', '已知'), t('Prediction', '预测'), t('Actual', '实测')],
            [palette[0]!, palette[2]!, palette[3]!],
          )}
          <Line
            title={heading + ' ' + f.days[pos]}
            past={ds.sales}
            pred={f.week.map((r) => r.predicted)}
            truth={ds.week5}
            step={pos}
            days={f.days}
          />
        </>
      );
      controls.push(
        <div key="details">
          {stats([
            [t('Day-ahead miss', '滚动日误差'), round(f.mae, 1)],
            [t('Week 5 miss', '第五周误差'), round(f.future, 1)],
          ])}
        </div>,
      );
      math = trace.weekMath(f, ds.sales, a, pos);
      read = t('One day’s forecast and miss', '当天的预测与绝对误差');
      second = t('Week five’s mean absolute error', '第五周的平均绝对误差');
      how =
        a === 2
          ? t(
              'Compute 21 changes exactly seven days apart, then average them to get d. Round each forecast to one decimal before comparing with sales. None of these forecasts use week five as input.',
              '用前四周数据，算出 21 个间隔七天的销量差，平均得到 d。每天的预测先保留一位小数，再与实际销量比较。第五周的数据没有参与预测。',
            )
          : t(
              'The seven forecasts all use data available by day 28. Each miss gets the same weight.',
              '这七个预测只用截至第 28 天的信息。七天的绝对误差权重相同。',
            );
      formula = t(
        `${f.days[pos]} · off by ${round(row.miss, 1)} cones`,
        `${f.days[pos]} · 相差 ${round(row.miss, 1)} 个`,
      );
      note =
        a === 0
          ? t(
              'For a whole week at once, “yesterday” stays on day 28. Using the actual Monday for Tuesday would peek into this test week.',
              '一次预测一整周，“昨天”只能停在第 28 天。若用周一的实际值预测周二，就偷看了测试周。',
            )
          : a === 1
            ? t(
                'Every prediction copies the same weekday last week. The shop’s busiest days repeat, but the overall level changes.',
                '每次照搬上周同一天。最忙的日子反复出现，整体销量水平却会变。',
              )
            : t(
                `We add the weekly increase estimated from days 1–28 (about ${round(f.rise, 1)} cones), then round each guess to one decimal place.`,
                `用前 28 天估计每周涨幅（约 ${round(f.rise, 1)} 个），加到上周同一天的销量上，再保留一位小数。`,
              );
      footer = t(
        'The first error tests one day at a time on days 15–28. The second uses a single forecast made before week five. Both average the absolute misses in cones.',
        '第一个误差在第 15 至 28 天逐日预测。第二个在第五周开始前一次预测七天。两者都把每天差的个数取绝对值后求平均。',
      );
      break;
    }
    case 'recommendation': {
      const ds = input as ProjectData<typeof id>,
        f = recommend(ds, a, b, !!c);
      title = t('Change Mia’s taste', '改变米娅的口味');
      options(t('Film to predict', '预测哪部电影'), 'a', f.titles);
      options(t('History', '已有记录'), 'c', [
        t('Four ratings', '四个评分'),
        t('New viewer', '新观众'),
      ]);
      if (!c) slider(f.first, 'b', 1, 5, 1, b + ' ★');
      if (!c) trackAs('b', 1, 5, 1, 1150);
      heading = t('Which two viewers are closest?', '哪两位观众最像？');
      graphic = (
        <div className="pt-friends">
          {f.rows.map((r, i) => (
            <div key={r.name} data-chosen={i < 2 && !c}>
              <b>{r.name}</b>
              <span>
                {r.diffs.length
                  ? r.diffs.join(' + ') + ' → ' + round(r.gap!)
                  : t('No overlap', '没有交集')}
              </span>
              <strong>
                {r.stars} <Star size={17} fill="currentColor" />
              </strong>
            </div>
          ))}
        </div>
      );
      math = trace.filmMath(f);
      read = t('Shared films and mean distance', '共同看过的电影与平均分差');
      second = t('Average of the two closest ratings', '最相近两人的评分均值');
      how = t(
        'Compare only films both people rated. Order viewers by their average absolute difference. In a tie the lower rating of the target film comes first.',
        '只比较两人都评过的电影，按平均绝对分差从小到大排列。并列时，给目标影片评分较低的人排在前面。',
      );
      formula =
        f.estimate === null
          ? t('No matches  →  None', '没有匹配项 → None')
          : `${f.film} · ${f.estimate} ★`;
      note = c
        ? t(
            'Mia has no shared ratings. The program cannot measure a gap. What would you ask her to rate first?',
            '米娅没有共同评分，没法衡量差异。你会让她先给哪部电影打分？',
          )
        : t(
            'The center shows absolute differences on shared films and their average. We borrow the other film’s ratings from the two lowest averages. Ties prefer the lower rating.',
            '中间是共同看过的电影上每项差值的绝对值及其均值。挑均值最小的两位，借用他们对目标电影的评分。并列时先取评分较低者。',
          );
      break;
    }
    case 'image-classification': {
      const ds = input as ProjectData<typeof id>,
        v = classify(ds, a, b, pixels);
      title = t('Draw a digit', '画个数字');
      options(t('Starting template', '初始模板'), 'a', indices(5).map(String));
      slider(t('Flipped squares', '翻转格数'), 'b', 0, 35);
      trackAs('b', 0, 35, 1, 390);
      controls.push(
        <button
          type="button"
          key="clear"
          className="pt-clear"
          disabled={!pixels.length && !b}
          onClick={() => patch({ pixels: [], b: 0 })}
        >
          {t('Restore clean digit', '还原干净的数字')}
        </button>,
      );
      heading = t('Flip any square in the left grid', '点击左图里的任意格子');
      graphic = (
        <div className="pt-compare">
          <div>
            <span>{t('Your drawing', '你的图')}</span>
            <div className="pt-pixel">
              {v.pixels.map((on, i) => (
                <button
                  type="button"
                  key={i}
                  aria-pressed={on}
                  aria-label={t(
                    `Row ${Math.floor(i / 5) + 1}, column ${(i % 5) + 1}`,
                    `第 ${Math.floor(i / 5) + 1} 行，第 ${(i % 5) + 1} 列`,
                  )}
                  data-diff={on !== v.winner[i]}
                  onClick={() =>
                    patch({
                      pixels: pixels.includes(i) ? pixels.filter((x) => x !== i) : [...pixels, i],
                    })
                  }
                />
              ))}
            </div>
          </div>
          <div>
            <span>
              {t('Closest', '最相似')} · {v.best}
            </span>
            <div className="pt-pixel">
              {v.winner.map((on, i) => (
                <span key={i} data-on={on} data-diff={on !== v.pixels[i]} />
              ))}
            </div>
          </div>
          <Scale rows={v.distance.map((n, i) => [String(i), n])} limit={35} />
        </div>
      );
      math = trace.digitMath(v);
      read = t('Mismatch count, row by row', '逐行数出不同的像素');
      second = t('Ties and fraction of pixels that differ', '并列数与不同像素的比例');
      how = t(
        'A bracket adds 1 when the pixels differ and 0 when they agree. T contains every digit tied for the smallest count. The program selects the lowest digit in T.',
        '像素不同时，方括号记 1，相同记 0。T 包含所有分差最小的数字。程序取 T 里最小的数字。',
      );
      formula = t(
        `${v.distance[v.best]} ${v.distance[v.best] === 1 ? 'difference' : 'differences'} → ${v.best}`,
        `最少相差 ${v.distance[v.best]} 格   →   ${v.best}`,
      );
      note = v.tied
        ? t(
            'Two or more templates tie. The first one in the loop wins. The orange outlines show mismatches.',
            '多个模板并列，循环先遇到的胜出。橙色边框显示不同的格子。',
          )
        : t(
            'Orange outlines mark differences. The numbers count them for each template. The first six flips replay the Python smudge. Further flips extend that same picture.',
            '橙色边框标出差异。数字表示每个模板差了多少格。前六次翻转重现 Python 示例，后续翻转在同一张图上累加。',
          );
      break;
    }
    case 'small-language-model': {
      const ds = input as ProjectData<typeof id>,
        names = generateNames(ds, a),
        v = names[b]!;
      const pos = step(v.trace.length - 1),
        row = v.trace[pos]!;
      title = t('Spell a new name', '逐字拼出地名');
      options(
        t('Look back', '往前看'),
        'a',
        [t('1 letter', '1 个字'), t('2 letters', '2 个字')],
        1,
        true,
      );
      controls.push(
        <div key="words" className="pt-options pt-names">
          <strong>{t('Ten draws', '十次抽样')}</strong>
          <div>
            {names.map((r, i) => (
              <button key={i} aria-pressed={i === b} onClick={() => patch({ b: i, step: 0 })}>
                {r.text}
              </button>
            ))}
          </div>
        </div>,
      );
      heading = t('Read a row of counts', '查一行计数');
      graphic = (
        <>
          <div className="pt-spell">
            {[...(v.text + (v.trace.at(-1)?.pick === '$' ? '$' : ''))].map((ch, i) => (
              <button
                key={i}
                aria-pressed={i === pos}
                data-past={i < pos}
                onClick={() => patch({ step: i })}
              >
                {i <= pos ? ch : '·'}
                <span className="sr-only">
                  {t('Position ', '第 ')}
                  {i + 1}
                </span>
              </button>
            ))}
          </div>
          <div className="pt-chars">
            {row.options.map(([ch, n]) => (
              <div key={ch} data-picked={ch === row.pick}>
                <strong>{ch}</strong>
                <span>
                  {n}/{row.sum}
                </span>
              </div>
            ))}
          </div>
          <div className="pt-ticket" aria-hidden="true">
            {row.options.map(([ch, n]) => (
              <i key={ch} data-picked={ch === row.pick} style={{ flex: n }}>
                {ch}
              </i>
            ))}
            <b style={{ left: `${100 * row.u}%` }} />
          </div>
        </>
      );
      math = trace.characterMath(row);
      read = t('Chance of this next character', '这个字符出现的概率');
      second = t('Which interval caught the draw?', '随机数落在哪一段？');
      how = t(
        'Read the strip from left to right in the order the characters first appeared after this context. Each count buys that much width. The pointer is the random draw u. Multiply it by the total N. Include the left endpoint and exclude the right one.',
        '色带从左到右按各字符在同一上文之后首次出现的顺序排列。出现次数决定宽度。指针对应随机数 u，把它乘以总数 N。每段包含左端点，不包含右端点。',
      );
      formula = `${row.key} → ${row.pick} · ${percent(row.count / row.sum)}`;
      note =
        row.pick === '$'
          ? v.copy
            ? t(
                'The end marker finishes a word in the training list. A plausible name may be an exact copy.',
                '遇到结束符。这个名字原表里就有。听起来像真的，也可能是原样照抄。',
              )
            : t(
                'The end marker closes this name. The full spelling did not occur in the training list.',
                '结束符让生成停下。完整的名字没有在训练表里出现过。',
              )
          : t(
              `After “${row.key}” there are ${row.sum} examples. The program uses their counts as tickets. The random draw ${round(row.u, 3)} selects “${row.pick}”. A caret marks the start.`,
              `“${row.key}”后面一共出现过 ${row.sum} 个字或结束符。按次数分配抽签机会，这次随机数是 ${round(row.u, 3)}，选中“${row.pick}”。^ 表示开头。`,
            );
      footer = t(
        'Each model starts the Python generator at seed 1. Its ten names share a stream, so later draws depend on how many letters earlier names used.',
        '两种模型各自从 Python 种子 1 开始。十个地名共用一串随机数，所以之前的地名用了多少个字会影响后面的抽取。',
      );
      break;
    }
    case 'retrieval': {
      const ds = input as ProjectData<typeof id>,
        v = retrieve(ds, text, !!a, b);
      title = t('Ask the notes', '向笔记提问');
      icon = <Search size={21} />;
      entry(t('Use spaces between words', '词与词之间留空格'), [
        ds.queries[1]![0]!,
        ds.queries.at(-1)![0]!,
      ]);
      options(t('Scoring rule', '打分方式'), 'a', [
        t('Count matches', '数重合词'),
        t('Rare words', '给稀有词加权'),
      ]);
      slider(t('Minimum score', '最低分数'), 'b', 0, 4, 0.25);
      const pos = step(v.rows.length - 1),
        selected = v.rows[pos]!;
      heading = t('Check the evidence', '核对笔记原文');
      graphic = (
        <>
          <div className="pt-docs">
            {v.rows.map((row, i) => (
              <button
                type="button"
                key={row.title}
                aria-pressed={pos === i}
                onClick={() => patch({ step: i })}
              >
                <span>{row.title}</span>
                <strong>{round(row.score)}</strong>
              </button>
            ))}
          </div>
          <p className="pt-excerpt">
            {selected.words.map((word, k) =>
              v.words.some((w) => w.word === word) ? (
                <mark key={k}>{word} </mark>
              ) : (
                <span key={k}>{word} </span>
              ),
            )}
          </p>
          <p className="pt-top">
            {t('Top reply', '排名第一的回复')} ·{' '}
            {v.accepted ? v.first.title : t('I do not know', '不知道')}
          </p>
        </>
      );
      math = trace.noteMath(v, pos, !!a, b);
      read = t('Score of the selected note', '选中笔记的分数');
      second = t('Compare the highest score to the cutoff', '最高分与门槛的比较');
      how = t(
        'H lists the query positions that match the selected note. Repeated words count again. The reply always depends on the top note, even when you inspect a lower one.',
        'H 记录命中这条笔记的查询词位置。重复的词会再次计分。即使正在看排名靠后的笔记，程序仍根据第一名决定是否答复。',
      );
      formula = selected.hits.length
        ? t(
            `${selected.hits.length} ${selected.hits.length === 1 ? 'match' : 'matches'} · ${round(selected.score)} ${selected.score === 1 ? 'point' : 'points'}`,
            `命中 ${selected.hits.length} 次 · ${round(selected.score)} 分`,
          )
        : t('No match  →  0', '没有匹配词 → 0');
      note = selected.hits.length
        ? t(
            `“${selected.hits[0]!.word}” appears in ${selected.hits[0]!.docs} of 8 notes. ${a ? 'Rare matches count more.' : 'Each matching query word adds one point.'}`,
            `“${selected.hits[0]!.word}”出现在 8 条笔记中的 ${selected.hits[0]!.docs} 条。${a ? '越稀有的词命中时得分越高。' : '每个命中的查询词加一分。'}`,
          )
        : t(
            'No query words occur in this note. A cutoff of 0 can still admit an unrelated note.',
            '这条笔记没有命中查询词。门槛设为零时，不相关的笔记也可能被选中。',
          );
      footer = t(
        'The program matches exact words, including punctuation and case. It sorts tied titles in descending order, as Python does with the project’s tuples.',
        '程序逐字匹配，区分大小写和标点。并列时按标题降序排列，与 Python 示例的元组排序一致。',
      );
      break;
    }
    case 'reinforcement-learning': {
      const v = robot!;
      const pos = step(v.route.length - 1),
        cell = v.route[pos]!,
        scores = v.table[cell]!;
      title = t('Train the robot', '训练机器人');
      slider(t('Training walks', '训练局数'), 'a', 0, 300);
      slider(t('Hole reward', '进坑的奖励'), 'b', -10, 0);
      controls.push(
        <div key="q" className="pt-q">
          <strong>{t('Action scores here', '这里的动作分数')}</strong>
          {stats(scores.map((n, i) => [motion[i]!, round(n)]))}
        </div>,
      );
      heading = t('Follow the best action', '跟随最高分的动作');
      graphic = (
        <div className="pt-maze">
          {[...v.board].map((tile, i) => {
            const visited = v.route.slice(0, pos + 1).includes(i),
              index = v.route.indexOf(i);
            const content =
              cell === i ? (
                <img src="/illustrations/guide.webp" alt="" width="44" height="44" />
              ) : tile === '#' ? (
                ''
              ) : tile === 'E' ? (
                t('Exit', '出口')
              ) : tile === 'H' ? (
                t('Hole', '坑')
              ) : (
                motion[v.policy[i]!]!
              );
            return (
              <div key={i} data-kind={tile} data-visited={visited} data-now={cell === i}>
                {index >= 0 ? (
                  <button
                    type="button"
                    onClick={() => patch({ step: index })}
                    aria-label={t(
                      `Path step ${index}, row ${1 + Math.floor(i / 5)}, column ${(i % 5) + 1}`,
                      `第 ${index} 步，第 ${1 + Math.floor(i / 5)} 行，第 ${(i % 5) + 1} 列`,
                    )}
                  >
                    {content}
                  </button>
                ) : (
                  content
                )}
              </div>
            );
          })}
        </div>
      );
      math = trace.robotMath(v, cell);
      const change = v.last[cell]![v.policy[cell]!];
      read =
        v.board[cell] === 'E'
          ? t('No future reward at the exit', '出口处没有后续奖励')
          : t('Best action · ↑ 0, ↓ 1, ← 2, → 3', '最佳动作 · ↑ 0、↓ 1、← 2、→ 3');
      second = t('Last update of this action', '该动作最近一次更新');
      how = change
        ? t(
            `Walk ${change.ep}, move ${change.move}. Cell ${cell} led to cell ${change.next}. Number cells from zero, left to right. Use the best score the next cell had at that moment. Its value may have changed since.`,
            `第 ${change.ep} 局，第 ${change.move} 步。从格子 ${cell} 走到 ${change.next}。格子从 0 起按行编号。这里用的是下一格在那一刻的最高分，之后可能又更新过。`,
          )
        : '';
      formula =
        pos === v.route.length - 1
          ? v.loop
            ? t('A loop. No exit.', '进入循环，未到终点。')
            : t('Exit reached', '到达出口')
          : t(
              `Cell ${cell} · ${motion[v.policy[cell]!]!} · ${round(scores[v.policy[cell]!]!, 3)} points`,
              `格子 ${cell} · ${motion[v.policy[cell]!]!} · ${round(scores[v.policy[cell]!]!, 3)} 分`,
            );
      note = t(
        `Each training walk explores 20% of the time and stops after at most 200 moves. Here we always follow the largest score, breaking ties in ↑ ↓ ← → order. The hole costs a move and the robot can leave it.`,
        `每局训练时有 20% 的机会随机行动，最多走 200 步。这里总选最高分，并列时按 ↑ ↓ ← → 排序。进坑会得到相应奖励，随后能走出来。`,
      );
      footer = t(
        `Last training walk · ${v.counts.at(-1) ?? '—'} moves. Greedy replay · ${v.loop ? 'cycle after ' : ''}${v.route.length - 1} moves. Each update moves 20% toward reward plus 0.9 times the best next score.`,
        `最后一局训练 · ${v.counts.at(-1) ?? '—'} 步。只走最高分动作 · ${v.route.length - 1} 步${v.loop ? '后重复' : '到终点'}。每次向“奖励加下一步最高分的 0.9 倍”靠近 20%。`,
      );
      break;
    }
    case 'tabular': {
      const ds = input as ProjectData<typeof id>;
      const f = model!,
        p = f.chance(b, c);
      title = t('Train a classifier', '训练一个分类器');
      slider(t('Training passes', '训练轮数'), 'a', 0, 200);
      slider(t('Softness', '软硬度'), 'b', 0, 10);
      slider(t('Smell', '香味'), 'c', 0, 10);
      trackAs('a', 0, 200, 5, 180);
      controls.push(
        <div key="scores">
          {stats([
            [t('Train', '训练'), f.train + ' / 20'],
            [t('Test', '测试'), f.test + ' / 8'],
          ])}
        </div>,
      );
      heading = t('Where does your mango land?', '你的芒果落在哪一边？');
      graphic = (
        <>
          {legend(
            [t('Ripe', '熟'), t('Unripe', '未熟'), t('Yours', '你的')],
            [palette[2]!, palette[0]!, palette[4]!],
          )}
          <Boundary model={f} x={b} y={c} data={ds} zh={zh} />
        </>
      );
      math = trace.mangoMath(f, b, c);
      read = t('Your mango · softness x, smell y', '你的芒果 · 软硬度 x、香味 y');
      second = t('Last update to the softness weight', '软硬度权重的最后一次更新');
      how = f.last
        ? t(
            `The final training fruit has readings (${f.last.x}, ${f.last.y}) and label ${f.last.target}. Its prediction came before the update. Moving your own fruit changes the prediction above and leaves the trained weights alone.`,
            `最后一颗训练芒果的读数是 (${f.last.x}, ${f.last.y})，标签为 ${f.last.target}。先用更新前的权重预测，再调权重。移动你自己的芒果只改变上方预测，训练好的权重不会变。`,
          )
        : '';
      formula = t(`Chance of ripe · ${percent(p)}`, `成熟概率 · ${percent(p)}`);
      note = t(
        `The full-precision score predicts ${p >= 0.5 ? 'ripe' : 'unripe'}. σ turns a score into a number between 0 and 1. At 0.5 we predict ripe. The white line marks that cutoff when it crosses the plot.`,
        `用未舍入分数预测为${p >= 0.5 ? '熟' : '未熟'}。σ 把分数变成 0 到 1 之间的数。达到 0.5 就判熟。白线标出画面内的分界位置。`,
      );
      footer = t(
        'One pass visits all 20 training rows in the given order. The colored dots are training labels. Use the eight test rows for a final comparison, since tuning on them would bias the result.',
        '每轮依次走完 20 个训练样本。图中点的颜色表示训练标签。八条测试数据用来做最后比较，拿它们调参数会影响结果的可信度。',
      );
      break;
    }
    case 'causal': {
      const rows = school(input as ProjectData<'causal'>, a, !!b, c);
      title = t('Set the hidden rule', '设置真实规则');
      options(t('Simulated pupils', '模拟学生数'), 'a', ['40', '2,000']);
      options(t('Assignment', '分配方式'), 'b', [
        t('By team', '按队员身份'),
        t('Coin toss', '抛硬币'),
      ]);
      slider(t('True effect in seconds', '真实效果（秒）'), 'c', 0, 2, 0.25);
      trackAs('c', 0, 2, 0.25, 1150);
      heading = t('Time gap in the simulation', '模拟中的时间差');
      const names = [
        t('All pupils', '全体'),
        t('On the team', '队员'),
        t('Off the team', '非队员'),
      ];
      graphic = (
        <>
          <div className="pt-gaps">
            {rows.map((r, i) => (
              <div key={i}>
                <div>
                  <strong>{names[i]}</strong>
                  <span>
                    {r.a.n} + {r.b.n}
                  </span>
                  <b>{r.gap === null ? '—' : round(r.gap)} s</b>
                </div>
                <div className="pt-gap">
                  <i style={{ left: (1 + c) * 20 + '%' }} />
                  <b
                    style={{
                      left: (1 + Math.min(0, r.gap ?? 0)) * 20 + '%',
                      width: Math.abs(r.gap ?? 0) * 20 + '%',
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
          {legend(
            [t('Observed gap', '观察到的差距'), t('True effect', '真实效果')],
            [palette[0]!, palette[2]!],
          )}
        </>
      );
      const row = rows[0]!;
      math = trace.schoolMath(row, c);
      read = t('Difference in average times, in seconds', '两组平均用时差（秒）');
      second = t('How far off is the observed gap?', '观察到的差距偏了多少？');
      how = t(
        'We set the effect τ in this simulation. Subtract it from the observed difference to see the error E. A positive value means the raw comparison overstates the benefit. A single experiment can miss even under random assignment.',
        '模拟中可以设定真实效果 τ。用观察到的差距减去它得到误差 E。正值表示直接比较夸大了效果。随机分组的一次实验也可能有偏差。',
      );
      formula = t(`Observed gap · ${round(row.gap!)} s`, `观察到的差距 · ${round(row.gap!)} 秒`);
      note = t(
        'Subtract the average time of recipients from that of nonrecipients. The two counts appear in this order. The team is faster to begin with and, without the coin, more likely to receive the vitamin.',
        '用未领取组平均用时减去领取组平均用时。人数也按这个顺序显示。队员本来就跑得更快，不抛硬币时也更容易领到维生素。',
      );
      footer = t(
        'This school is fictional. Every toggle uses the same 40 or 2,000 random draws. Here the known effect is an input to a program.',
        '学校纯属虚构。切换设置时保留相同的 40 或 2000 组随机数。这里的真实效果是我们给程序设定的输入。',
      );
      break;
    }
    case 'generative': {
      const ds = input as ProjectData<typeof id>,
        r = faces(ds, a),
        pos = step(6);
      title = t('Draw two faces', '用两种办法画脸');
      slider(t('Python seed', 'Python 种子'), 'a', 0, 11, 1, String(a + 1));
      slider(t('Draw through row', '画到第几行'), 'step', 0, 6, 1, String(pos + 1));
      slider(t('Inspect column', '查看第几列'), 'b', 1, 7);
      math = trace.faceMath(ds, r, a, pos, b - 1);
      read = t(`Row ${pos + 1}, column ${b} · one pixel`, `第 ${pos + 1} 行第 ${b} 列 · 单个像素`);
      second = t('The same pixel in a whole row', '整行抽取时的同一像素');
      how = t(
        'Count how many eligible examples have ink here. The chance of ink is that count divided by the size of the eligible set C. The saved draw selects example j and takes its entire row. The two pictures use different draws.',
        '数一数候选图中有多少张在这里涂了色。除以候选集合 C 的大小，就是涂色概率。保存的抽签结果选中样本 j，取它的整行。两张图使用不同的随机数。',
      );
      const crop = (lines: string[]) => lines.map((s, i) => (i <= pos ? s : '.......'));
      heading = t('Same eight examples, two rules', '八张原图，两种规则');
      graphic = (
        <div className="pt-faces">
          {[r.independent, r.conditional].map((face, i) => (
            <div key={i}>
              <span>{i ? t('Whole row', '整行抽取') : t('One pixel', '逐格抽取')}</span>
              <PixelArt pixels={crop(face)} accent={pos} column={b - 1} />
              <strong>
                {pos === 6
                  ? (i ? r.right : r.left)
                    ? t('Exact copy', '照抄')
                    : t('New pattern', '新图案')
                  : t(`Row ${pos + 1} of 7`, `第 ${pos + 1} 行，共 7 行`)}
              </strong>
            </div>
          ))}
        </div>
      );
      formula = t(
        `Compatible rows · ${r.eligible[pos]!.length} / 8`,
        `能接上的行 · ${r.eligible[pos]!.length} / 8`,
      );
      note = t(
        `On the left, a pixel lights up when its draw u is below p. On the right, examples ${r.eligible[pos]!.map((i) => i + 1).join(', ')} match the previous row. The first row admits all eight.`,
        `左图中，随机数 u 小于 p 时像素亮起。右图中，第 ${r.eligible[pos]!.map((i) => i + 1).join('、')} 张图能接上前一行。首行可选全部八张图。`,
      );
      break;
    }
    case 'reproduction': {
      const ds = input as ProjectData<typeof id>;
      const pos = step(10),
        v = matchStats(ds, pos);
      const bar = v.distribution[a]!;
      math = trace.matchMath(v, a);
      read = t(
        `Chance A gets ${a} of the ${v.a + v.b} hits`,
        `共命中 ${v.a + v.b} 次，A 分到 ${a} 次的概率`,
      );
      second = t('Add the orange bars in both tails', '两端的橙色柱相加');
      how = t(
        'H is the total hit count. Choose k hits for A and fill its remaining places with misses. The denominator counts every way to give A 20 throws. Orange bars have a gap at least as large as the observed gap D, in either direction.',
        'H 是总命中数。给 A 挑 k 次命中，剩下的名额用未命中补齐。分母是给 A 挑出 20 次投篮的全部方式。只要两人差距不小于实际差距 D，无论谁领先，都算进橙色区域。',
      );
      title = t('Replay a match', '回放一场比赛');
      slider(
        t('Recorded game', '比赛记录'),
        'step',
        0,
        10,
        1,
        pos ? t(`Rematch ${pos}`, `复赛 ${pos}`) : t('Opener', '首场'),
      );
      const key = t('Hits in 20 throws', '各投 20 次的命中数');
      controls.push(
        <div key={key}>
          {stats([
            ['A · 60%', v.a + ' / 20'],
            ['B · 65%', v.b + ' / 20'],
          ])}
        </div>,
      );
      heading = t('What if we swapped the labels?', '把结果重新分配会怎样？');
      const peak = Math.max(...v.distribution.map((d) => d.p));
      controls.push(
        <label key="bar" className="pt-bar-control">
          <span>
            {t('Inspect A’s hit count', '查看 A 的命中数')}
            <b>{a}</b>
          </span>
          <input
            aria-label={t('Inspect A’s hit count', '查看 A 的命中数')}
            type="range"
            min={0}
            max={20}
            value={a}
            step={1}
            onChange={(e) => patch({ a: e.currentTarget.valueAsNumber })}
          />
          <small>
            {bar.p === 0
              ? t('That count is impossible here.', '这场比赛不可能出现这个数。')
              : bar.extreme
                ? t('Included in the orange total', '计入橙色区域')
                : t('Outside the orange total', '不计入橙色区域')}
          </small>
        </label>,
      );
      graphic = (
        <>
          <div
            className="pt-tail"
            role="group"
            aria-label={t('Possible hit counts for A', 'A 可能的命中数')}
          >
            {v.distribution.map((d, i) => (
              <div
                key={i}
                data-current={i === a}
                onClick={() => patch({ a: i })}
                title={String(i) + ' · ' + percent(d.p, 3)}
              >
                <span className="sr-only">{i + ' · ' + percent(d.p, 3)}</span>
                <i data-hit={d.extreme} style={{ height: (d.p / peak) * 100 + '%' }} />
                <b>{i % 5 === 0 ? i : ''}</b>
              </div>
            ))}
          </div>
          {legend(
            [
              t('A’s hits after shuffling', '重分后 A 的命中数'),
              t('At least this far apart', '差距至少这么大'),
            ],
            [palette[0]!, palette[2]!],
          )}
        </>
      );
      formula = t(
        `Gap of ${Math.abs(v.a - v.b)} or more · ${percent(v.tail, 2)} of splits`,
        `相差至少 ${Math.abs(v.a - v.b)} 球 · ${percent(v.tail, 2)} 的分法`,
      );
      note = t(
        `Keep all ${v.a + v.b} hits. Assign 20 of 40 throws to A uniformly. Bar height gives the probability of each A score. The orange mass is exact, counting both directions. The Python exercise samples new games and 1,000 shuffles.`,
        `保留全部 ${v.a + v.b} 次命中。从 40 次投篮里等概率挑 20 次给 A。柱高代表 A 各种命中数的概率。橙色区域是算出来的双向概率。Python 练习另抽新比赛并打乱 1000 次。`,
      );
      footer = (
        <a href="#replication">
          {t('Explore the Double Q-learning replication', '查看 Double Q-learning 论文复现')}{' '}
          <ArrowRight size={18} />
        </a>
      );
      break;
    }
    case 'model-service': {
      const ds = input as ProjectData<typeof id>;
      title = t('Send a request', '发送一个请求');
      icon = <FileJson size={22} />;
      const result = service(text, !!a, zh);
      math = trace.serviceMath(result);
      read = t('Unrounded probability from the model', '模型给出的未舍入概率');
      second = t('Which probability decides the label?', '判标签用的是哪个概率？');
      how =
        result.ok && result.rawP < 0.5 && result.p >= 0.5
          ? t(
              'The raw model says unripe. The service rounds to 0.50 first, then calls this fruit ripe. Switching the type check leaves this example unchanged.',
              '模型原始概率低于一半。服务先舍入到 0.50，再判为成熟。切换类型检查不会改变这个例子。',
            )
          : t(
              'Try softness 5 and smell 4.99. Compare the probability from the model with the two-decimal value used by the service.',
              '试试软硬度 5、香味 4.99。比较模型原始概率与服务实际使用的两位小数。',
            );
      entry(t('JSON text', 'JSON 文本'), [
        '{"soft": true, "smell": 7}',
        String(ds.cases[3]![0]),
        String(ds.cases[4]![0]),
        '{"soft":5,"smell":4.99}',
      ]);
      options(t('Type check', '类型检查'), 'a', [
        t('First version', '初版'),
        t('Reject Booleans', '拒绝布尔值'),
      ]);
      heading = t('Which check catches this?', '哪一关会发现问题？');
      const stages = ['JSON', t('Keys', '字段'), t('Numbers', '数值'), t('Model', '模型')];
      graphic = (
        <div className="pt-pipe">
          {stages.map((name, i) => (
            <div
              key={name}
              data-status={
                i > result.step ? 'waiting' : i === result.step && !result.ok ? 'failed' : 'pass'
              }
            >
              <strong>
                {i > result.step ? (
                  i + 1
                ) : !result.ok && result.step === i ? (
                  <X size={22} />
                ) : (
                  <Check size={22} />
                )}
              </strong>
              <span>{name}</span>
            </div>
          ))}
        </div>
      );
      formula = result.ok ? `${result.p.toFixed(2)} · ${result.label}` : result.why;
      note = t(
        'Each reading must be between 0 and 10. Python considers True an integer, so the first version accepts it as 1. Switch to the stricter rule. The model rounds its probability to two decimals before applying 0.5.',
        '两个读数都要在 0 到 10 之间。Python 把 True 当作整数，初版会按 1 处理。试试严格检查。模型先把概率保留两位小数，再用 0.5 分类。',
      );
      footer = t(
        'A local simulation for standard JSON. No request is sent. Python’s decoder also accepts some nonstandard values. Try those only in your own test cases.',
        '这是标准 JSON 的本地模拟，不会发出网络请求。Python 解码器还会接受部分非标准值，可以在自己的测试用例中单独比较。',
      );
      break;
    }
  }
  const position = current();
  const move = (dir: number) => {
    const value = Math.min(end, Math.max(low, Number((position + dir * inc).toFixed(8))));
    patch({ [track]: value });
  };
  const clock = useRef<() => void>(() => {});
  useEffect(() => {
    clock.current = () => {
      const value = Math.min(end, Number((position + inc).toFixed(8)));
      set((s) => ({ ...s, [track]: value }));
      if (value >= end) play(false);
    };
  });
  useEffect(() => {
    if (!playing) return;
    const stop = () => play(false);
    const timer = window.setInterval(() => clock.current(), pace);
    const watcher = new IntersectionObserver((rows) => {
      if (rows.some((r) => !r.isIntersecting)) stop();
    });
    if (root.current) watcher.observe(root.current);
    window.addEventListener('blur', stop);
    document.addEventListener('visibilitychange', stop);
    return () => {
      clearInterval(timer);
      watcher.disconnect();
      window.removeEventListener('blur', stop);
      document.removeEventListener('visibilitychange', stop);
    };
  }, [playing, pace]);
  return (
    <section className="pt-demo" ref={root} data-ready={ready} data-lab={id} aria-label={title}>
      <div className="pt-panel">
        <h2>
          {icon}
          {title}
        </h2>
        {controls}
        <p className="pt-aim">{aim}</p>
      </div>
      <section className="pt-output">
        <div className="pt-screen">
          <h3>{heading}</h3>
          <div className="pt-art">{graphic}</div>
          <div className="pt-description" aria-live={playing ? 'off' : 'polite'} aria-atomic="true">
            <div className="pt-formula">{formula}</div>
            <p>{note}</p>
          </div>
        </div>
        <div className="pt-tools">
          {end > low && (
            <>
              <button
                className="pt-play"
                type="button"
                aria-pressed={playing}
                onClick={() => {
                  if (position >= end) set((s) => ({ ...s, [track]: low }));
                  play(!playing);
                }}
              >
                {playing ? <Pause size={17} /> : <Play size={17} fill="currentColor" />}
                {playing
                  ? t('Pause', '暂停')
                  : position >= end
                    ? t('Replay', '重播')
                    : t('Play', '播放')}
              </button>
              <button
                type="button"
                aria-label={t('Previous frame', '上一帧')}
                disabled={position <= low}
                onClick={() => move(-1)}
              >
                <ArrowLeft size={18} />
              </button>
              <span>
                {track === 'step' ? position + 1 : position} / {track === 'step' ? end + 1 : end}
              </span>
              <button
                type="button"
                aria-label={t('Next frame', '下一帧')}
                disabled={position >= end}
                onClick={() => move(1)}
              >
                <ArrowRight size={18} />
              </button>
            </>
          )}
          <button
            className="pt-reset"
            type="button"
            onClick={() => {
              play(false);
              edited(false);
              set(defaults);
            }}
          >
            <RotateCcw size={17} />
            {t('Reset', '重置')}
          </button>
        </div>

        {footer && <div className="pt-foot">{footer}</div>}
      </section>
      {math && (
        <div className="pt-calc">
          <div>
            <MathLine zh={zh} label={read} compact {...math.rule} />
          </div>
          {math.extra && (
            <div>
              <MathLine zh={zh} label={second} compact {...math.extra} />
              {how && <p>{how}</p>}
            </div>
          )}
        </div>
      )}
    </section>
  );
}

export default withReadyControls(Experiment);

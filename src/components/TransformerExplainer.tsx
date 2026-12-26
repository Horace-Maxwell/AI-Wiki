import { useDeferredValue, useEffect, useMemo, useRef, useState } from 'react';
import { MiniTransformer, nextTokens, type MiniManifest } from '../lib/mini-transformer';
import type { Locale } from '../lib/types';
import '../styles/transformer-explainer.css';

const MAX = 48;
const LEFT = 118;
const TOP = 62;
const BAND = 178;
const HEAD_COLORS = ['var(--blue)', 'var(--orange-text)', 'var(--green)', 'var(--purple)'];
const EXAMPLES = [
  'the gradient of the loss with respect to',
  'a neural network learns from',
  'the probability of an event is',
  'attention lets each token',
];
const show = (t: string) => t.replace(/^ /, '·');
const num = (n: number, d = 2) => n.toFixed(d).replace('-', '−');
const pct = (p: number) =>
  p === 0
    ? '0%'
    : p > 0.9995 && p < 1
      ? '>99.9%'
      : p >= 0.0005
        ? `${(p * 100).toFixed(1)}%`
        : '<0.1%';

const copy = {
  en: {
    loading: 'Loading the model (about 1 MB)…',
    failed: 'The model could not be loaded. Reload the page to try again.',
    input: 'Your text (English, lower case)',
    examples: 'Examples',
    cut: `Only the last ${MAX} tokens are shown and used.`,
    empty: 'Type at least one word.',
    add: 'Add a sampled token',
    temperature: 'Temperature',
    topk: 'Top-k',
    layer: 'Layer',
    head: 'Head',
    reading: 'Reading token',
    off: 'Switch this head off',
    reset: 'Switch all heads on',
    embed: 'token + position',
    attn: 'attention',
    mlp: 'MLP units on',
    guess: 'best guess here',
    next: 'Next token',
    changed: 'Grey marks show the prediction with every head on.',
    inspect: 'What this head computes',
    mix: (t: string) => `How “${t}” splits its attention`,
    cols: ['Token read', 'q · k', '÷ √dₖ', 'softmax'],
    masked: 'Later tokens are masked: their weight is 0.',
    strip: (t: string, s: string) => `q of “${t}” times k of “${s}”, number by number`,
    sum: 'sum',
    stage: 'Attention and predictions for the current text, layer by layer',
    hint: 'Choose a token in any layer to see its numbers. The chosen layer shows one head in colour; the other layers show the average of their heads in grey.',
    norms: (a: string, m: string) =>
      `In this layer, attention adds a vector of length ${a} to this token and the MLP adds one of length ${m}.`,
  },
  zh: {
    loading: '正在加载模型（约 1 MB）…',
    failed: '模型加载失败，请刷新页面重试。',
    input: '输入文本（英文，小写）',
    examples: '示例',
    cut: `只显示并使用最后 ${MAX} 个 token。`,
    empty: '请至少输入一个单词。',
    add: '采样并追加一个 token',
    temperature: '温度',
    topk: 'Top-k',
    layer: '层',
    head: '头',
    reading: '当前 token',
    off: '关闭这个头',
    reset: '打开所有头',
    embed: 'token + 位置',
    attn: '注意力',
    mlp: 'MLP 激活单元',
    guess: '此处的最佳猜测',
    next: '下一个 token',
    changed: '灰色标记是所有头都打开时的预测。',
    inspect: '这个头在算什么',
    mix: (t: string) => `“${t}”如何分配注意力`,
    cols: ['被读取的 token', 'q · k', '÷ √dₖ', 'softmax'],
    masked: '后面的 token 被掩码，权重为 0。',
    strip: (t: string, s: string) => `“${t}”的 q 与“${s}”的 k 逐项相乘`,
    sum: '总和',
    stage: '当前文本在每一层的注意力和预测',
    hint: '点选任意一层的 token，查看它的数值。选中的层用彩色显示一个头，其他层用灰色显示各头的平均值。',
    norms: (a: string, m: string) =>
      `在这一层，注意力给这个 token 加上一个长度为 ${a} 的向量，MLP 再加上一个长度为 ${m} 的向量。`,
  },
};

function Strip({ values, label }: { values: ArrayLike<number>; label: string }) {
  const list = Array.from(values);
  const max = Math.max(...list.map(Math.abs), 1e-9);
  return (
    <div className="tx-strip">
      <span>{label}</span>
      <div aria-hidden="true">
        {list.map((v, i) => (
          <i
            key={i}
            title={num(v, 3)}
            style={{
              background: v < 0 ? 'var(--rust)' : 'var(--blue)',
              opacity: 0.06 + (0.94 * Math.abs(v)) / max,
            }}
          />
        ))}
      </div>
    </div>
  );
}

export default function TransformerExplainer({ locale }: { locale: Locale }) {
  const t = copy[locale];
  const [model, setModel] = useState<MiniTransformer>();
  const [failed, setFailed] = useState(false);
  const [text, setText] = useState(EXAMPLES[0]!);
  const [temperature, setTemperature] = useState(0.8);
  const [topK, setTopK] = useState(10);
  const [layer, setLayer] = useState(0);
  const [head, setHead] = useState(0);
  const [picked, setPicked] = useState<number>();
  const [source, setSource] = useState<number>();
  const [off, setOff] = useState<ReadonlySet<string>>(new Set());
  const [room, setRoom] = useState(800);
  const scroller = useRef<HTMLDivElement>(null);
  const deferred = useDeferredValue(text);
  const [sequence, setSequence] = useState<number[]>();

  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const supplied = params.get('ids');
    const k = Number(params.get('k')),
      temperature = Number(params.get('temperature'));
    if (Number.isInteger(k) && k >= 1 && k <= 50) setTopK(k);
    if (
      params.get('temperature')?.trim() &&
      temperature >= 0 &&
      temperature <= 2 &&
      Number.isInteger(temperature * 10)
    )
      setTemperature(temperature);
    const startLayer = Number(params.get('layer'));
    const load = async (name: string) => {
      const response = await fetch(`/models/mini/${name}`);
      if (!response.ok) throw new Error(String(response.status));
      return response;
    };
    Promise.all([
      load('model.json').then((r) => r.json() as Promise<MiniManifest>),
      load('weights.bin').then((r) => r.arrayBuffer()),
    ])
      .then(([manifest, weights]) => {
        if (Number.isInteger(startLayer) && startLayer > 0 && startLayer <= manifest.config.layers)
          setLayer(startLayer - 1);
        const loaded = new MiniTransformer(manifest, weights);
        if (supplied && /^\d{1,4}(\.\d{1,4}){0,47}$/.test(supplied)) {
          const exact = supplied.split('.').map(Number);
          if (exact.every((id) => id < manifest.config.vocab)) {
            setSequence(exact);
            setText(exact.map((id) => loaded.token(id)).join(''));
          }
        }
        setModel(loaded);
      })
      .catch(() => setFailed(true));
  }, []);

  const all = useMemo(() => sequence ?? model?.encode(deferred) ?? [], [sequence, model, deferred]);
  const ids = useMemo(() => all.slice(-MAX), [all]);
  const base = useMemo(() => (model && ids.length ? model.run(ids) : undefined), [model, ids]);
  const trace = useMemo(
    () => (model && ids.length && off.size ? model.run(ids, off) : base),
    [model, ids, off, base],
  );

  const ready = Boolean(trace);
  useEffect(() => {
    const box = scroller.current;
    if (!box) return;
    const observer = new ResizeObserver(() => setRoom(box.clientWidth));
    observer.observe(box);
    return () => observer.disconnect();
  }, [ready]);

  // On a narrow screen, start at the end of the sentence, where the prediction is made.
  useEffect(() => {
    if (scroller.current) scroller.current.scrollLeft = scroller.current.scrollWidth;
  }, [ids, room]);

  if (failed) return <p className="tx-state">{t.failed}</p>;
  if (!model) return <p className="tx-state">{t.loading}</p>;

  const { heads, layers, d } = model.manifest.config;
  const size = d / heads;
  const at = Math.min(picked ?? ids.length - 1, ids.length - 1);
  const from = Math.min(source ?? at, at);
  // Fit the sentence when there is room; below 60px a column, scroll instead.
  const COL = Math.min(110, Math.max(60, (room - LEFT - 12) / Math.max(ids.length, 1)));
  const x = (i: number) => LEFT + i * COL + COL / 2;
  const rowTop = (l: number) => TOP + l * BAND;
  const width = LEFT + Math.max(ids.length, 1) * COL + 12;
  const height = TOP + layers * BAND + 8;
  const key = `${layer}.${head}`;
  const toggle = () =>
    setOff((now) => {
      const next = new Set(now);
      if (!next.delete(key)) next.add(key);
      return next;
    });
  const word = (i: number) => show(model.token(ids[i]!));
  const candidates = trace ? nextTokens(trace.logits, temperature, topK) : [];
  const full = base ? nextTokens(base.logits, temperature, topK) : [];
  const before = new Map(full.map((c) => [c.id, c.p]));
  const sample = () => {
    let r = Math.random();
    const hit = candidates.find((c) => (r -= c.p) < 0) ?? candidates[0];
    if (hit) {
      setSequence([...all, hit.id]);
      setText(all.map((id) => model.token(id)).join('') + model.token(hit.id));
      setPicked(undefined);
      setSource(undefined);
    }
  };
  const traced = trace?.layers[layer]?.heads[head];

  return (
    <div className="tx">
      <div className="tx-controls">
        <label className="tx-text">
          {t.input}
          <input
            type="text"
            value={text}
            spellCheck={false}
            autoComplete="off"
            onChange={(e) => {
              setSequence(undefined);
              setText(e.target.value);
              setPicked(undefined);
              setSource(undefined);
            }}
          />
        </label>
        <div className="tx-examples" role="group" aria-label={t.examples}>
          {EXAMPLES.map((e) => (
            <button
              key={e}
              type="button"
              aria-pressed={text === e}
              onClick={() => {
                setSequence(undefined);
                setText(e);
                setPicked(undefined);
                setSource(undefined);
              }}
            >
              {e}
            </button>
          ))}
        </div>
        {all.length > MAX && <p className="tx-note">{t.cut}</p>}
      </div>

      {!trace ? (
        <p className="tx-state">{t.empty}</p>
      ) : (
        <>
          <div className="tx-main">
            <div className="tx-scroll" ref={scroller}>
              <svg
                viewBox={`0 0 ${width} ${height}`}
                width={width}
                height={height}
                role="img"
                aria-label={t.stage}
              >
                {ids.map((_, i) => (
                  <line
                    key={i}
                    x1={x(i)}
                    x2={x(i)}
                    y1={TOP - 18}
                    y2={height - 34}
                    className="tx-stream"
                  />
                ))}
                <text x="8" y={TOP - 34} className="tx-label">
                  {t.embed}
                </text>
                {ids.map((_, i) => (
                  <text
                    key={i}
                    x={x(i)}
                    y={TOP - 32}
                    textAnchor="middle"
                    className={`tx-token${i === at ? ' is-on' : ''}`}
                    onClick={() => setPicked(i)}
                  >
                    {word(i)}
                  </text>
                ))}
                {trace.layers.map((tr, l) => {
                  const y0 = rowTop(l);
                  const y1 = y0 + 88;
                  return (
                    <g key={l}>
                      <text x="8" y={y0 + 4} className="tx-layer">
                        {locale === 'zh' ? `第 ${l + 1} 层` : `Layer ${l + 1}`}
                      </text>
                      <text x="8" y={y0 + 50} className="tx-label">
                        {t.attn}
                      </text>
                      <text x="8" y={y1 + 30} className="tx-label">
                        {t.mlp}
                      </text>
                      <text x="8" y={y1 + 56} className="tx-label">
                        {t.guess}
                      </text>
                      {ids.map((_, r) =>
                        ids.slice(0, r + 1).map((_, s) => {
                          const main = l === layer;
                          // Other layers show the average over their working heads, for one token.
                          const on = tr.heads.filter((_, h) => !off.has(`${l}.${h}`));
                          const w = main
                            ? tr.heads[head]!.weights[r]![s]!
                            : on.reduce((sum, h) => sum + h.weights[r]![s]!, 0) / (on.length || 1);
                          if (w < 0.04 || (!main && r !== at)) return null;
                          return (
                            <path
                              key={`${r}.${s}`}
                              d={`M${x(s)} ${y0} C${x(s)} ${y0 + 46} ${x(r)} ${y0 + 42} ${x(r)} ${y1}`}
                              fill="none"
                              stroke={
                                main ? HEAD_COLORS[head % HEAD_COLORS.length] : 'var(--faint)'
                              }
                              strokeWidth={0.6 + w * 7}
                              strokeDasharray={main && off.has(key) ? '3 5' : undefined}
                              opacity={main ? (r === at ? 0.95 : 0.16) : 0.6}
                            />
                          );
                        }),
                      )}
                      {ids.map((_, i) => (
                        <g
                          key={i}
                          className="tx-cell"
                          onClick={() => {
                            setLayer(l);
                            setPicked(i);
                            setSource(undefined);
                          }}
                        >
                          <rect x={x(i) - COL / 2} y={y0} width={COL} height={BAND - 12} />
                          <circle
                            cx={x(i)}
                            cy={y1}
                            r={i === at && l === layer ? 7 : 4.5}
                            className={i === at && l === layer ? 'is-on' : ''}
                          />
                          <rect
                            x={x(i) - 24}
                            y={y1 + 23}
                            width="48"
                            height="7"
                            rx="3.5"
                            className="tx-meter"
                          />
                          <rect
                            x={x(i) - 24}
                            y={y1 + 23}
                            width={(48 * tr.active[i]!) / (4 * d)}
                            height="7"
                            rx="3.5"
                            className="tx-meter-on"
                          />
                          <text x={x(i)} y={y1 + 56} textAnchor="middle" className="tx-guess">
                            {show(model.token(tr.guess[i]!.id))}
                          </text>
                        </g>
                      ))}
                    </g>
                  );
                })}
              </svg>
            </div>

            <section className="tx-next" aria-label={t.next}>
              <h2>{t.next}</h2>
              <ol>
                {candidates.slice(0, 10).map((c) => (
                  <li key={c.id}>
                    <b>{show(model.token(c.id))}</b>
                    <span className="tx-bar">
                      <i style={{ width: `${c.p * 100}%` }} />
                      {off.size > 0 && <em style={{ left: `${(before.get(c.id) ?? 0) * 100}%` }} />}
                    </span>
                    <span>{pct(c.p)}</span>
                  </li>
                ))}
              </ol>
              {off.size > 0 && <p className="tx-note">{t.changed}</p>}
              <label>
                {t.temperature} <output>{temperature.toFixed(1)}</output>
                <input
                  type="range"
                  min="0"
                  max="2"
                  step="0.1"
                  value={temperature}
                  onChange={(e) => setTemperature(Number(e.target.value))}
                />
              </label>
              <label>
                {t.topk} <output>{topK}</output>
                <input
                  type="range"
                  min="1"
                  max="50"
                  step="1"
                  value={topK}
                  onChange={(e) => setTopK(Number(e.target.value))}
                />
              </label>
              <button type="button" className="tx-add" onClick={sample}>
                {t.add}
              </button>
            </section>
          </div>

          <section className="tx-inspect">
            <div className="tx-pick">
              <h2>{t.inspect}</h2>
              <p className="tx-note">{t.hint}</p>
              <label>
                {t.layer}
                <select value={layer} onChange={(e) => setLayer(Number(e.target.value))}>
                  {Array.from({ length: layers }, (_, l) => (
                    <option key={l} value={l}>
                      {l + 1}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                {t.reading}
                <select
                  value={at}
                  onChange={(e) => {
                    setPicked(Number(e.target.value));
                    setSource(undefined);
                  }}
                >
                  {ids.map((_, i) => (
                    <option key={i} value={i}>
                      {i + 1}. {word(i)}
                    </option>
                  ))}
                </select>
              </label>
              <div className="tx-heads" role="group" aria-label={t.head}>
                {Array.from({ length: heads }, (_, h) => (
                  <button
                    key={h}
                    type="button"
                    aria-pressed={h === head}
                    className={off.has(`${layer}.${h}`) ? 'is-off' : ''}
                    style={{ '--c': HEAD_COLORS[h % HEAD_COLORS.length] } as React.CSSProperties}
                    onClick={() => setHead(h)}
                  >
                    {t.head} {h + 1}
                  </button>
                ))}
              </div>
              <label className="tx-check">
                <input type="checkbox" checked={off.has(key)} onChange={toggle} /> {t.off}
              </label>
              {off.size > 0 && (
                <button type="button" className="tx-reset" onClick={() => setOff(new Set())}>
                  {t.reset}
                </button>
              )}
              <p className="tx-note">
                {t.norms(
                  num(trace.layers[layer]!.attentionNorm[at]!, 1),
                  num(trace.layers[layer]!.mlpNorm[at]!, 1),
                )}
              </p>
            </div>
            {traced && (
              <div className="tx-math">
                <h3>{t.mix(word(at))}</h3>
                <table>
                  <thead>
                    <tr>
                      {t.cols.map((c) => (
                        <th key={c}>{c}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {ids.slice(0, at + 1).map((_, s) => (
                      <tr key={s} className={s === from ? 'is-on' : ''}>
                        <td>
                          <button type="button" onClick={() => setSource(s)}>
                            {word(s)}
                          </button>
                        </td>
                        <td>{num(traced.scores[at]![s]!)}</td>
                        <td>{num(traced.scores[at]![s]! / Math.sqrt(size))}</td>
                        <td>
                          <span className="tx-bar">
                            <i
                              style={{
                                width: `${traced.weights[at]![s]! * 100}%`,
                                background: HEAD_COLORS[head % HEAD_COLORS.length],
                              }}
                            />
                          </span>
                          {num(traced.weights[at]![s]!, 3)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {at < ids.length - 1 && <p className="tx-note">{t.masked}</p>}
                <h3>{t.strip(word(at), word(from))}</h3>
                <Strip values={traced.q[at]!} label="q" />
                <Strip values={traced.k[from]!} label="k" />
                <Strip
                  values={traced.q[at]!.map((v, i) => v * traced.k[from]![i]!)}
                  label="q × k"
                />
                <p className="tx-sum">
                  {t.sum} = <b>{num(traced.scores[at]![from]!)}</b>
                </p>
              </div>
            )}
          </section>
        </>
      )}
    </div>
  );
}

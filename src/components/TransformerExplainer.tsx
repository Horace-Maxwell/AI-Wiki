import { withReadyControls } from './withReadyControls';
import { useDeferredValue, useEffect, useMemo, useState } from 'react';
import { MiniTransformer, nextTokens, type MiniManifest } from '../lib/mini-transformer';
import type { Locale } from '../lib/types';
import HeadCalculation from './HeadCalculation';
import { MathLine, numberTex as n, probTex } from './studio/MathLine';
import Formula from './lesson/Formula';
import TransformerFlow from './TransformerFlow';
import TransformerValues from './TransformerValues';
import {
  normalizeState,
  normalizedPrompt,
  keepSelection,
  restoreSelection,
} from '../lib/head-analysis';
import { Dices, Undo2 } from 'lucide-react';
import '../styles/transformer-explainer.css';
import '../styles/transformer-flow.css';

const MAX = 48;
const HEAD_COLORS = ['var(--blue)', 'var(--orange-text)', 'var(--green)', 'var(--purple)'];
const EXAMPLES = [
  'a model can predict the next',
  'the gradient of the loss with respect to',
  'a neural network learns from',
  'the probability of an event is',
  'attention lets each token',
  'a language model predicts',
];
const names = [
  '#1268ff',
  '#8853ff',
  '#e69800',
  '#049baf',
  '#4183ee',
  '#a35dde',
  '#17a786',
  '#d68245',
  '#dc6488',
  '#6172e9',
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
    source: 'Token read',
    masked: 'Later tokens are masked: their weight is 0.',
    strip: (t: string, s: string) => `q of “${t}” times k of “${s}”, number by number`,
    sum: 'Add the products, then scale',
    stage: 'Attention and predictions for the current text, layer by layer',
    hint: 'Select a source row to see its products. The highlighted layer shows your chosen head. The other two show averages over enabled heads. Turn a head off to compare the next-token probabilities.',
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
    source: '读取来源',
    masked: '后面的 token 被掩码，权重为 0。',
    strip: (t: string, s: string) => `“${t}”的 q 与“${s}”的 k 逐项相乘`,
    sum: '各项相加，再缩放',
    stage: '当前文本在每一层的注意力和预测',
    hint: '选择来源行，查看每个坐标的乘积。高亮层显示选中的头，另外两层显示所有启用头的平均权重。关掉一个头，比较下一词元的概率。',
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

function HeadFormula({ locale, size }: { locale: Locale; size: number }) {
  const zh = locale === 'zh';
  return (
    <div className="tx-formula" id="attention-math" tabIndex={-1}>
      <h2>{copy[locale].inspect}</h2>
      <div className="tx-equation">
        <MathLine
          zh={zh}
          label={zh ? '只看当前位置 i 及以前的词元' : 'Only tokens up to position i'}
          rule={String.raw`o_i=\operatorname{softmax}\!\left(\dfrac{q_iK^\top}{\sqrt{${size}}}\right)V`}
        />
      </div>
      <div className="tx-qkv">
        <span>
          <b>
            <Formula tex="q_i" />
          </b>{' '}
          {zh ? '当前词元提出的查询' : 'Query from this position'}
        </span>
        <span>
          <b>
            <Formula tex="K" />
          </b>{' '}
          {zh ? '当前位置和前面位置的键' : 'Keys up to this position'}
        </span>
        <span>
          <b>
            <Formula tex="V" />
          </b>{' '}
          {zh ? '按权重混合的值' : 'Values to mix'}
        </span>
      </div>
    </div>
  );
}
function TransformerExplainer({
  locale,
  headWidth,
}: {
  locale: Locale;
  headWidth: number;
}) {
  const t = copy[locale];
  const zh = locale === 'zh';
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
  const [mlp, phase] = useState(false);
  const [added, count] = useState(0);
  const [initial, original] = useState<string>();
  const [dim, pick] = useState(0);
  const [delta, edit] = useState(0);
  const [visible, showAll] = useState(false);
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
    const controller = new AbortController();
    const load = async (name: string) => {
      const response = await fetch(`/models/mini/${name}`, { signal: controller.signal });
      if (!response.ok) throw new Error(String(response.status));
      return response;
    };
    Promise.all([
      load('model.json').then((r) => r.json() as Promise<MiniManifest>),
      load('weights.bin').then((r) => r.arrayBuffer()),
    ])
      .then(([manifest, weights]) => {
        const s = normalizeState(params, manifest.config.layers, manifest.config.heads);
        setLayer(s.start);
        setHead(s.selected);
        setOff(s.off);
        phase(s.mlp);
        setPicked(s.position);
        const loaded = new MiniTransformer(manifest, weights);
        if (supplied && /^\d{1,4}(\.\d{1,4}){0,47}$/.test(supplied)) {
          const exact = supplied.split('.').map(Number);
          if (exact.every((id) => id < manifest.config.vocab)) {
            setSequence(exact);
            setText(exact.map((id) => loaded.token(id)).join(''));
          }
        }
        if (params.has('resume')) {
          try {
            const data = restoreSelection(
              sessionStorage,
              manifest.config.vocab,
              manifest.config.d / manifest.config.heads,
            );
            if (data) {
              setText(data.text);
              setSequence(data.sequence);
              setSource(data.source);
              pick(data.dim);
              edit(data.delta ?? 0);
              count(data.added);
              original(data.initial);
              showAll(data.visible);
            }
          } catch {
            /* With blocked storage keep the public settings. */
          }
          params.delete('resume');
          const url = new URL(location.href);
          url.search = params.toString();
          history.replaceState(history.state, '', url.href);
        }
        setModel(loaded);
      })
      .catch(() => {
        if (!controller.signal.aborted) setFailed(true);
      });
    return () => controller.abort();
  }, []);

  const all = useMemo(() => sequence ?? model?.encode(deferred) ?? [], [sequence, model, deferred]);
  const ids = useMemo(() => all.slice(-MAX), [all]);
  const base = useMemo(() => (model && ids.length ? model.run(ids) : undefined), [model, ids]);
  const trace = useMemo(
    () => (model && ids.length && off.size ? model.run(ids, off) : base),
    [model, ids, off, base],
  );

  // Keep the language switch tied to this exact sequence and intervention.
  // Do not expose typed text in browser history while the reader edits it.
  useEffect(() => {
    if (!model) return;
    const carry = (event: MouseEvent, switcher: HTMLAnchorElement) => {
      if (event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      const addr = new URL(switcher.href);
      addr.searchParams.delete('ids');
      try {
        keepSelection(sessionStorage, {
          text,
          sequence,
          initial,
          added,
          source,
          dim,
          visible,
          delta,
        });
        addr.searchParams.set('resume', '1');
      } catch {
        addr.searchParams.delete('resume');
      }
      addr.searchParams.set('head', String(head + 1));
      addr.searchParams.set('layer', String(layer + 1));
      addr.searchParams.set('k', String(topK));
      addr.searchParams.set('temperature', String(temperature));
      addr.searchParams.set(
        'position',
        String(Math.min(picked ?? ids.length - 1, ids.length - 1) + 1),
      );
      addr.searchParams.set('phase', mlp ? 'mlp' : 'attention');
      if (off.size) addr.searchParams.set('off', [...off].join(','));
      else addr.searchParams.delete('off');
      switcher.href = addr.href;
    };
    // The shell writes locale and URL state first. Follow it during bubbling.
    const onClick = (e: MouseEvent) => {
      const link =
        e.target instanceof Element
          ? e.target.closest<HTMLAnchorElement>('a[data-language-switch],a[data-guide-language]')
          : null;
      if (link && !e.defaultPrevented) carry(e, link);
    };
    document.addEventListener('click', onClick);
    return () => document.removeEventListener('click', onClick);
  }, [
    ids,
    head,
    layer,
    temperature,
    topK,
    off,
    model,
    picked,
    mlp,
    text,
    sequence,
    initial,
    added,
    source,
    dim,
    delta,
    visible,
  ]);

  useEffect(() => {
    if (!model || !['#attention-math', '#query-experiment'].includes(location.hash)) return;
    const frame = requestAnimationFrame(() =>
      document.getElementById(location.hash.slice(1))?.scrollIntoView({ block: 'start' }),
    );
    return () => cancelAnimationFrame(frame);
  }, [model]);
  if (failed || !model)
    return (
      <div className="tx tx-transformer">
        <p className="tx-state" role="status">
          {failed ? t.failed : t.loading}
        </p>
        <HeadFormula locale={locale} size={headWidth} />
      </div>
    );

  const { heads, layers, d } = model.manifest.config;
  const size = d / heads;
  const at = Math.min(picked ?? ids.length - 1, ids.length - 1);
  const from = Math.min(source ?? at, at);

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
    if (deferred !== text) return;
    let r = Math.random();
    const hit = candidates.find((c) => (r -= c.p) < 0) ?? candidates[0];
    if (hit) {
      if (!added) original(text);
      count((n) => n + 1);
      setSequence([...all, hit.id]);
      setText(all.map((id) => model.token(id)).join('') + model.token(hit.id));
      setPicked(undefined);
      setSource(undefined);
    }
  };
  const traced = trace?.layers[layer]?.heads[head];
  const undo = () => {
    const prior = all.slice(0, -1);
    setSequence(prior);
    setText(
      added === 1 && initial !== undefined ? initial : prior.map((i) => model.token(i)).join(''),
    );
    count((n) => Math.max(0, n - 1));
    setPicked(undefined);
    setSource(undefined);
  };
  const decoded = all.map((i) => model.token(i)).join('');
  const mismatch = normalizedPrompt(deferred) !== decoded.trimEnd();
  const changeText = (e: string) => {
    count(0);
    original(undefined);
    setSequence(undefined);
    setText(e);
    setPicked(undefined);
    setSource(undefined);
    phase(false);
  };
  const focus = (l: number, mode: boolean, pos: number) => {
    setLayer(l);
    phase(mode);
    setPicked(pos);
    if (pos !== at) setSource(undefined);
  };

  return (
    <div className="tx tx-transformer">
      <div className="tx-surface">
        <div className="tx-controls">
          <label className="tx-text">
            <span>{zh ? '输入文本' : 'Your text'}</span>
            <input
              aria-label={t.input}
              type="text"
              value={text}
              spellCheck={false}
              autoComplete="off"
              onChange={(e) => changeText(e.target.value)}
            />
          </label>
          <div className="tx-examples" role="group" aria-label={t.examples}>
            <span>{t.examples}</span>
            {EXAMPLES.slice(0, 3).map((e, i) => (
              <button
                key={e}
                type="button"
                aria-pressed={text === e}
                onClick={() => changeText(e)}
                title={e}
              >
                {
                  [
                    zh ? '预测' : 'Prediction',
                    zh ? '梯度' : 'Gradient',
                    zh ? '神经网络' : 'Network',
                  ][i]
                }
              </button>
            ))}
            <select
              aria-label={zh ? '更多示例' : 'More examples'}
              value={EXAMPLES.slice(3).includes(text) ? text : ''}
              onChange={(e) => changeText(e.target.value)}
            >
              <option disabled value="">
                {zh ? '更多' : 'More'}
              </option>
              {EXAMPLES.slice(3).map((e) => (
                <option key={e} value={e}>
                  {e}
                </option>
              ))}
            </select>
          </div>
          {all.length > MAX && <p className="tx-note">{t.cut}</p>}
          {mismatch && (
            <p className="tx-note" role="status">
              {zh
                ? '这个模型的词表以英文为主，未收录的字符会跳过。实际输入为'
                : 'This English model skips unsupported characters. Its actual input is'}{' '}
              <strong>{decoded || '∅'}</strong>
            </p>
          )}
        </div>

        {!trace ? (
          <p className="tx-state">{t.empty}</p>
        ) : (
          <div className="tx-main">
            <TransformerFlow
              trace={trace}
              word={(id) => model.token(id)}
              {...{ at, layer, head, off, mlp, zh, focus }}
              chooseHead={setHead}
            />
            <section className="tx-next" aria-label={t.next}>
              <div className="next-heading">
                <h2>{t.next}</h2>
                <span>
                  {zh ? '接在' : 'After'} <b>{word(ids.length - 1)}</b>
                </span>
              </div>
              <ol>
                {candidates.slice(0, visible ? 50 : 10).map((c, i) => (
                  <li key={c.id}>
                    <span className="tx-rank">{i + 1}</span>
                    <b title={show(model.token(c.id))}>{show(model.token(c.id))}</b>
                    <span className="tx-bar">
                      <i
                        style={{ width: `${c.p * 100}%`, backgroundColor: names[i % names.length] }}
                      />
                      {off.size > 0 && (
                        <em
                          title={pct(before.get(c.id) ?? 0)}
                          style={{ left: `${(before.get(c.id) ?? 0) * 100}%` }}
                        />
                      )}
                    </span>
                    <span>{pct(c.p)}</span>
                  </li>
                ))}
              </ol>
              {candidates.length > 10 && (
                <button
                  type="button"
                  className="tx-show"
                  aria-expanded={visible}
                  onClick={() => showAll(!visible)}
                >
                  {visible
                    ? zh
                      ? '只列前 10 个'
                      : 'Show top 10'
                    : zh
                      ? '查看全部 ' + topK + ' 个候选'
                      : 'Show all ' + topK + ' choices'}
                </button>
              )}
              {off.size > 0 && <p className="tx-note">{t.changed}</p>}
              <div className="tx-sample">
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
              </div>
              <div className="tx-draw">
                <button
                  type="button"
                  className="tx-add"
                  onClick={sample}
                  disabled={text !== deferred}
                >
                  <Dices />
                  {t.add}
                </button>
                {added > 0 && (
                  <button
                    type="button"
                    className="tx-undo"
                    disabled={text !== deferred}
                    aria-label={zh ? '撤销上一次采样' : 'Undo last sample'}
                    title={zh ? '撤销上一次采样' : 'Undo last sample'}
                    onClick={undo}
                  >
                    <Undo2 />
                  </button>
                )}
              </div>
            </section>
          </div>
        )}
      </div>
      <HeadFormula size={size} locale={locale} />
      {trace && traced && (
        <>
          <section className="tx-inspect">
            <div className="tx-pick">
              <h2>{zh ? '检查一个头' : 'Inspect one head'}</h2>
              <p className="tx-note">{t.hint}</p>
              <p className="tx-note">
                {zh ? '查询位置' : 'Query position'} <Formula tex={`i=${at + 1}`} /> ·{' '}
                {zh ? '来源位置' : 'source position'} <Formula tex={`j=${from + 1}`} /> ·{' '}
                {zh ? '每个头的维度' : 'head width'} <Formula tex={`d_k=${size}`} />
              </p>
              <a className="probe-jump" href="#query-experiment">
                {zh ? '试一试，改变查询里的一个数 ↓' : 'Try changing one number in the query ↓'}
              </a>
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
              <p className="tx-note">
                {zh
                  ? '图中只画权重不小于 0.004 的弧线。“叠加其他路径”还画其他位置上权重不小于 0.04 的连线。表格列出这个词元能看到的每个位置。'
                  : 'The plot draws arcs from 0.004 upward. Choose “Overlay paths” to add links of at least 0.04 for other positions. The table includes every visible source for this token.'}
              </p>
            </div>
            <div className="tx-math">
              <h3>{t.mix(word(at))}</h3>
              <div
                className="tx-table-wrap"
                tabIndex={0}
                role="region"
                aria-label={t.mix(word(at))}
              >
                <table>
                  <thead>
                    <tr>
                      <th>{t.source}</th>
                      <th>
                        <Formula tex={String.raw`q_i k_j^\top`} />
                      </th>
                      <th>
                        <Formula tex={String.raw`\div\sqrt{d_k}`} />
                      </th>
                      <th>softmax</th>
                    </tr>
                  </thead>
                  <tbody>
                    {ids.slice(0, at + 1).map((_, s) => (
                      <tr key={s} className={s === from ? 'is-on' : ''}>
                        <td>
                          <button
                            type="button"
                            aria-pressed={s === from}
                            onClick={() => setSource(s)}
                          >
                            {s + 1}. {word(s)}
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
              </div>
              {at < ids.length - 1 && <p className="tx-note">{t.masked}</p>}
              <h3>{t.strip(word(at), word(from))}</h3>
              <Strip values={traced.q[at]!} label="q" />
              <Strip values={traced.k[from]!} label="k" />
              <Strip values={traced.q[at]!.map((v, i) => v * traced.k[from]![i]!)} label="q × k" />
              <MathLine
                zh={zh}
                label={t.sum}
                compact
                rule={String.raw`s_j=\dfrac{q_i k_j^\top}{\sqrt{d_k}}`}
                value={String.raw`s_{${from + 1}}\approx \dfrac{${n(traced.scores[at]![from]!, 4)}}{\sqrt{${size}}}\approx ${n(traced.scores[at]![from]! / Math.sqrt(size), 4)}`}
              />
              <MathLine
                zh={zh}
                compact
                label={
                  zh
                    ? `在 ${at + 1} 个可见位置之间分配权重`
                    : `Split attention across ${at + 1} visible ${at ? 'tokens' : 'token'}`
                }
                rule={String.raw`a_{ij}=\dfrac{e^{s_j}}{\sum_{\ell=1}^{i}e^{s_\ell}}`}
                value={String.raw`a_{${at + 1},${from + 1}}\approx ${probTex(traced.weights[at]![from]!, 5)}`}
              />
            </div>
          </section>
          <TransformerValues
            zh={zh}
            head={traced}
            dim={dim}
            pick={pick}
            actual={trace.layers[layer]!.joined[at]![head * size + dim]!}
            token={at}
            source={from}
            muted={off.has(key)}
            word={word}
            select={setSource}
          />
          <HeadCalculation
            zh={zh}
            head={traced}
            at={at}
            from={from}
            dim={dim}
            delta={delta}
            muted={off.has(key)}
            word={word}
            select={setSource}
            edit={edit}
            pick={pick}
          />
        </>
      )}
    </div>
  );
}

export default withReadyControls(TransformerExplainer);

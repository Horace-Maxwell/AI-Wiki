import { useState, useRef, useEffect } from 'react';
import { Play, RotateCcw } from 'lucide-react';
import { type MiniTransformer, nextTokens } from '../../lib/mini-transformer';
import { formatBytes, formatNumber } from '../../lib/kv-lab';
import { useMini } from '../lesson/useMini';
import { pct } from './StudioSteps';

function stream(model: MiniTransformer, ids: number[]) {
  const append = model.decoder();
  const values = ids.map(append);
  return { append, ids, last: values.at(-1)! };
}
function compare(
  model: MiniTransformer,
  ids: number[],
  last: ReturnType<ReturnType<MiniTransformer['decoder']>>,
) {
  const full = model.run(ids).logits;
  const gap = full.reduce((n, x, i) => Math.max(n, Math.abs(x - last.logits[i]!)), 0);
  return { gap, choices: nextTokens(last.logits, 0.8, 5), bytes: last.bytes, full };
}
const initial = 'the model predicts';
function Reuse({ model, zh }: { model: MiniTransformer; zh: boolean }) {
  const [state, save] = useState(() => {
    const data = stream(model, model.encode(initial));
    return { ...data, ...compare(model, data.ids, data.last) };
  });
  const [draft, write] = useState(initial);
  const [error, show] = useState(false);
  const [which, select] = useState<number | null>(null);
  const { ids, append, choices, gap, bytes, full, last } = state;
  const { layers, vocab, d } = model.manifest.config;
  const piece = (id: number) => model.token(id).replace(/^ /, '·') || '␣';
  const count = ids.length;
  const panel = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (panel.current) panel.current.scrollLeft = panel.current.scrollWidth;
  }, [ids]);
  const token = which ?? choices[0]!.id;
  function replace(input: string) {
    const clean = input.toLowerCase().replace(/\s+/g, ' ').trim(),
      next = model.encode(clean);
    if (!next.length || next.length > 12 || next.map((id) => model.token(id)).join('') !== clean) {
      show(true);
      return;
    }
    const data = stream(model, next);
    select(null);
    show(false);
    write(clean);
    save({ ...data, ...compare(model, data.ids, data.last) });
  }
  function add(id: number) {
    if (count >= 16) return;
    const next = [...ids, id];
    const step = append(id);
    save({ append, ids: next, last: step, ...compare(model, next, step) });
    select(null);
  }
  return (
    <>
      <form
        className="studio-tools"
        onSubmit={(e) => {
          e.preventDefault();
          replace(draft);
        }}
      >
        <label className="studio-row">
          {zh ? '英文开头' : 'English prompt'}{' '}
          <input
            value={draft}
            maxLength={100}
            onChange={(e) => {
              write(e.target.value);
              show(false);
            }}
          />
        </label>
        <button className="studio-button">{zh ? '重新读入' : 'Read prompt'}</button>
        <button
          type="button"
          className="studio-button main"
          onClick={() => add(choices[0]!.id)}
          disabled={count >= 16}
        >
          <Play size={16} fill="currentColor" />
          {zh ? '续写一个词元' : 'Append top token'}
        </button>
        <button type="button" className="studio-button quiet" onClick={() => replace(initial)}>
          <RotateCcw size={17} />
          {zh ? '重置' : 'Reset'}
        </button>
      </form>
      {error && (
        <p role="alert">
          {zh ? '请用 1 至 12 个英文词元。' : 'Use 1–12 tokens in the small English vocabulary.'}
        </p>
      )}
      <div className="studio-split">
        <div className="studio-stack">
          <h2>{zh ? '最后一步新算了什么？' : 'What did the last step compute?'}</h2>
          <p className="kv-sentence">{ids.map((id) => model.token(id)).join('')}</p>
          <div
            ref={panel}
            className="kv-stream"
            style={{ gridTemplateColumns: `max-content repeat(${count}, minmax(46px,1fr))` }}
          >
            <span />
            {ids.map((id, i) => (
              <b key={i}>{piece(id)}</b>
            ))}
            {['K', 'V'].map((kind) => (
              <div key={kind}>
                <b>{kind}</b>
                {ids.map((_, i) => (
                  <span key={i} data-old={i < count - 1}>
                    {kind}
                    {i + 1}
                  </span>
                ))}
              </div>
            ))}
          </div>
          <div className="kv-key">
            <span>
              {zh ? '复用' : 'Reused'} · {count - 1}
            </span>
            <span>{zh ? '新投影' : 'New projection'} · 1</span>
          </div>
          <p>
            {zh
              ? `最新的查询 Q${count} 对比全部 ${count} 个键，再按比例混合这些值。缓存省掉旧位置的投影，读取旧内容这一步仍然要做。词前的 · 表示空格。`
              : `Query Q${count} compares against all ${count} keys and mixes their values. Caching saves the old projections. We still read the prefix. A leading · represents a space.`}
          </p>
          <div className="gpt-vocab">
            {choices.map(({ id, p }) => (
              <button key={id} type="button" disabled={count >= 16} onClick={() => add(id)}>
                {piece(id)} {pct(p)}
              </button>
            ))}
          </div>
          <small>
            {count === 16
              ? zh
                ? '演示到此为止。重置或换个开头。'
                : 'This demo stops at 16 tokens. Reset or read another prompt.'
              : zh
                ? '点选一个候选继续。只保留前五名，温度为 0.8。'
                : 'Choose any continuation. Probabilities use the top five at temperature 0.8.'}
          </small>
        </div>
        <aside className="studio-stack">
          <h2>{zh ? '和完整重算对照' : 'Compare with a full pass'}</h2>
          <dl className="studio-values">
            <div>
              <dt>{zh ? '重算的位置数（逐层合计）' : 'Position–layer pairs, full'}</dt>
              <dd>{count * layers}</dd>
            </div>
            <div>
              <dt>{zh ? '使用缓存后新算的数量' : 'New pairs with caching'}</dt>
              <dd>{layers}</dd>
            </div>
            <div>
              <dt>{zh ? '缓存中的键和值' : 'Stored K and V'}</dt>
              <dd>{formatBytes(bytes)}</dd>
            </div>
            <div>
              <dt>{zh ? '打分最大绝对差' : 'Largest score gap'}</dt>
              <dd data-gap>{gap === 0 ? '0' : gap.toExponential(3)}</dd>
            </div>
          </dl>
          <div
            className="kv-work"
            aria-label={zh ? '各层新算的位置数' : 'Positions projected across layers'}
          >
            <div>
              <b>{zh ? '完整重算' : 'Full pass'}</b>
              <span>
                <i />
              </span>
              <strong>{count * layers}</strong>
            </div>
            <div>
              <b>{zh ? '最后一步' : 'Cached step'}</b>
              <span>
                <i style={{ width: `${100 / count}%` }} />
              </span>
              <strong>{layers}</strong>
            </div>
            <small>
              {zh
                ? '条长只表示新算的 K、V 位置数，包含所有层。实际耗时还受读写和其他计算的影响。'
                : 'Bars count newly projected KV positions across all layers. Time also depends on memory traffic and other operations.'}
            </small>
          </div>
          <label className="studio-slider">
            {zh ? '词元编号' : 'Token ID'}{' '}
            <input
              type="range"
              min="0"
              max={vocab - 1}
              value={token}
              onChange={(e) => select(+e.target.value)}
            />
            <output>{token}</output>
          </label>
          <p>
            <b>{piece(token)}</b> · {full[token]!.toFixed(6)} / {last.logits[token]!.toFixed(6)}
          </p>
          <small>
            {zh
              ? `这里用本站预训练模型的 ${layers} 层、每层 ${d} 维，按 32 位浮点数缓存。每步也独立重算一遍，比较 ${formatNumber(vocab)} 个原始分数。`
              : `This uses the site’s pretrained model with ${layers} layers, width ${d} and 32-bit cache entries. A separate full pass checks all ${formatNumber(vocab)} raw scores after each token.`}
          </small>
        </aside>
      </div>
      <p className="studio-takeaway">
        {zh
          ? '为什么旧键值不变？因果遮罩让每个位置只能看自己和前面。权重、位置和旧输入不变时，追加一个词不会改变旧位置。改写开头则需要重建相应缓存。'
          : 'Why are the old entries safe to reuse? A causal mask lets a position see only itself and earlier words. Appending a token leaves that information unchanged when weights and positions stay fixed. Editing the prompt rebuilds the cache.'}
      </p>
    </>
  );
}
export function ReusePanel({ zh }: { zh: boolean }) {
  const { model, failed } = useMini();
  return model ? (
    <Reuse model={model} zh={zh} />
  ) : (
    <p className="studio-note" role="status">
      {failed
        ? zh
          ? '小模型加载失败。请刷新重试。'
          : 'The model could not load. Reload to try again.'
        : zh
          ? '正在读取小模型的权重……'
          : 'Loading the small model’s weights…'}
    </p>
  );
}

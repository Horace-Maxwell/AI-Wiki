import { ChevronLeft, ChevronRight } from 'lucide-react';
import type { HeadTrace } from '../../lib/mini-transformer';
import { pct } from './StudioSteps';
import '../../styles/cache-timeline.css';

export function CacheTimeline({
  head,
  tokens,
  zh,
  axis,
  layer,
  index,
  cursor,
  move,
}: {
  cursor: number | null;
  move: (n: number | null) => void;
  head: HeadTrace;
  tokens: string[];
  zh: boolean;
  axis: number;
  layer: number;
  index: number;
}) {
  const last = tokens.length - 1,
    now = cursor === null ? last : Math.min(last, cursor);
  const read = head.weights[now]!;
  const raw = head.q[now]![axis]!;
  const t = (en: string, cn: string) => (zh ? cn : en);
  const n = now + 1;
  const f = (x: number) =>
    x === 0 ? '0' : Math.abs(x) < 0.0005 ? x.toExponential(1) : String(Number(x.toFixed(3)));
  return (
    <section className="kt" aria-labelledby="kt-title">
      <div className="kt-top">
        <h2 id="kt-title">{t('Why keep K and V but let Q go?', '为什么存 K 和 V，却不留 Q？')}</h2>
        <a href={`/${zh ? 'zh' : 'en'}/papers/attention-all-you-need/#qkv`}>
          {t('Review Q, K and V', '复习 Q、K、V')} →
        </a>
      </div>
      <p>
        {t(
          'Replay this prompt one token at a time. Each new query reads all available keys. Its weights mix the matching values. The next token gets its own query.',
          '把这句话逐个词元重放。新查询会读取已有的键，再用得到的权重混合对应的值。下一个词元会产生自己的查询。',
        )}
      </p>
      <div className="kt-track">
        <div className="kt-controls">
          <button
            type="button"
            disabled={!now}
            aria-label={t('Previous prefix', '上一个前缀')}
            onClick={() => move(now - 1)}
          >
            <ChevronLeft size={18} />
          </button>
          <label>
            <span>
              {t('Prefix', '前缀')} {n} / {tokens.length}
            </span>
            <input
              type="range"
              aria-label={t('Prefix length', '前缀长度')}
              min={1}
              max={tokens.length}
              value={n}
              disabled={!last}
              onChange={(e) =>
                move(
                  e.currentTarget.valueAsNumber === tokens.length
                    ? null
                    : e.currentTarget.valueAsNumber - 1,
                )
              }
            />
          </label>
          <button
            type="button"
            disabled={now === last}
            aria-label={t('Next prefix', '下一个前缀')}
            onClick={() => move(now + 1 === last ? null : now + 1)}
          >
            <ChevronRight size={18} />
          </button>
        </div>
        <div
          className="kt-grid"
          role="group"
          aria-label={t('Choose a prefix ending at a token', '点词元选择前缀的最后一个位置')}
        >
          <div className="kt-columns" aria-hidden="true">
            <b>{t('Token', '词元')}</b>
            <b>Q</b>
            <b>K</b>
            <b>V</b>
            <b>{t('Weight', '权重')}</b>
          </div>
          {tokens.map((token, i) => {
            const fresh = i === now,
              past = i < now;
            const position = i + 1;
            const kind = fresh
              ? t('New', '新算')
              : past
                ? t('Cached', '复用')
                : t('Later', '尚未读');
            return (
              <button
                key={i}
                type="button"
                aria-pressed={fresh}
                data-phase={fresh ? 'now' : past ? 'past' : 'future'}
                aria-label={`${position} · ${token} · ${kind} · ${pct(read[i]!)}`}
                className="kt-line"
                onClick={() => move(i === last ? null : i)}
              >
                <span>
                  <small>{position}</small> {token}
                </span>
                <span>{fresh ? `Q${position}` : '—'}</span>
                <span>{i > now ? '·' : `K${position}`}</span>
                <span>{i > now ? '·' : `V${position}`}</span>
                <span>
                  <i>
                    <b style={{ width: `${100 * read[i]!}%` }} />
                  </i>
                  {i > now ? '—' : pct(read[i]!)}
                </span>
              </button>
            );
          })}
        </div>
        <div className="kt-caption" aria-live="polite">
          <b>{t(`Q${n} reads ${n} ${n === 1 ? 'key' : 'keys'}`, `Q${n} 读取 ${n} 个键`)}</b>
          <span>{t(`${now} old K/V pairs · 1 new pair`, `复用 ${now} 对键值，新增 1 对`)}</span>
        </div>
      </div>
      <p className="kt-note">
        {t(
          `Layer ${layer + 1}, head ${index + 1}, coordinate ${axis + 1}. Q${n} has ${f(raw)} here. K${n} stores ${f(head.k[now]![axis]!)} and V${n} stores ${f(head.v[now]![axis]!)}. Weights use all ${head.q[now]!.length} coordinates. This replay reads the full causal trace and leaves the live cache below untouched.`,
          `第 ${layer + 1} 层，第 ${index + 1} 个头，第 ${axis + 1} 个分量。Q${n} 这一项为 ${f(raw)}，保留下来的 K${n} 和 V${n} 分别为 ${f(head.k[now]![axis]!)} 和 ${f(head.v[now]![axis]!)}。算权重时会用到全部 ${head.q[now]!.length} 个分量。重放读取完整因果计算记录，下方实际缓存不受影响。`,
        )}
      </p>
    </section>
  );
}

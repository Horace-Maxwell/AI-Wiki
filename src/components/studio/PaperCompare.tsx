import { withReadyControls } from '../withReadyControls';
import { useState, useEffect } from 'react';
import { RotateCcw, ArrowLeftRight, Link2, Check } from 'lucide-react';
import type { Review } from '../../data/research/review';
import type { Locale } from '../../lib/types';
import {
  contrast,
  rangeOf,
  readComparison,
  comparisonLink,
  type ViewState,
} from '../../lib/research-comparison';

function PaperCompare({
  plot,
  locale,
}: {
  plot: Review['comparison'];
  locale: Locale;
}) {
  const zh = locale === 'zh';
  const [{ pair, zoom }, setView] = useState<ViewState>({ pair: plot.pair, zoom: false });
  const [share, setShare] = useState<{ url: string; copied: boolean }>();
  useEffect(() => {
    const read = () => {
      setShare(undefined);
      setView(readComparison(plot, location.search));
    };
    read();
    window.addEventListener('popstate', read);
    return () => window.removeEventListener('popstate', read);
  }, [plot]);
  const choose = (view: ViewState | null) => {
    setShare(undefined);
    setView(view ?? { pair: plot.pair, zoom: false });
    try {
      history.replaceState(history.state, '', comparisonLink(location.href, view));
    } catch {
      /* File previews can disable URL updates. */
    }
  };
  const change = (pair: ViewState['pair']) => choose({ pair, zoom });
  const [a, b] = pair;
  const shareUrl = async () => {
    const url = comparisonLink(location.href, { pair, zoom }).href;
    try {
      await navigator.clipboard.writeText(url);
      setShare({ url, copied: true });
    } catch {
      setShare({ url, copied: false });
    }
  };
  const range = rangeOf(plot);

  const min = zoom ? range.low : range.min;
  const max = zoom ? range.high : range.max;
  const at = (v: number) => (100 * (v - min)) / (max - min || 1);
  const delta = contrast(plot, a, b);
  const changeUnit = plot.unit === '%' ? (zh ? ' 个百分点' : ' pp') : plot.unit;
  const format = (n: number) => n.toFixed(plot.precision).replace(/^-/, '−');
  const select = (i: 0 | 1) => (
    <select
      value={pair[i]}
      aria-label={i === 0 ? (zh ? '基准项' : 'Reference row') : zh ? '对比项' : 'Comparison row'}
      onChange={(e) => {
        const n = +e.currentTarget.value;
        change(i === 0 ? [n, b] : [a, n]);
      }}
    >
      {plot.rows.map(([label], j) => (
        <option key={j} value={j}>
          {label[locale]}
        </option>
      ))}
    </select>
  );
  const explain =
    delta === 0
      ? zh
        ? '两行显示的数值相同。'
        : 'The printed values tie.'
      : plot.direction === 'neutral'
        ? zh
          ? '数值的升降取决于所选对照。'
          : 'The sign depends on the chosen reference.'
        : (plot.direction === 'higher') === delta > 0
          ? zh
            ? '按这项指标，对比项更好。'
            : 'The comparison scores better on this measure.'
          : zh
            ? '按这项指标，基准项更好。'
            : 'The reference scores better on this measure.';
  return (
    <figure className="proof-plot" data-zoom={zoom} data-kind={plot.kind}>
      <figcaption>
        <h3>{plot.title[locale]}</h3>
        <button
          type="button"
          className="proof-reset"
          aria-label={zh ? '重置图表' : 'Reset comparison'}
          title={zh ? '重置图表' : 'Reset comparison'}
          onClick={() => {
            choose(null);
          }}
        >
          <RotateCcw size={18} aria-hidden />
        </button>
      </figcaption>
      <div className="proof-meta">
        <span>
          {plot.kind === 'reported'
            ? zh
              ? '原论文数据'
              : 'Reported results'
            : zh
              ? '教学算例 · 非论文测量'
              : 'Worked example · illustrative values'}
        </span>
        {range.dots && (
          <button
            className="proof-scale"
            type="button"
            aria-pressed={zoom}
            onClick={() => choose({ pair, zoom: !zoom })}
          >
            {zoom
              ? zh
                ? '从零画条形图'
                : 'Bars from zero'
              : zh
                ? '放大看差距'
                : 'Magnify differences'}
          </button>
        )}
      </div>
      <div
        className="proof-bars"
        role="group"
        aria-label={zh ? '点选一行更换对比项' : 'Choose a row to change the comparison'}
      >
        {plot.rows.map(([label, v], j) => {
          const from = zoom ? at(v) : at(Math.min(v, 0));
          const width = zoom ? 0 : Math.abs(at(v) - at(0));
          return (
            <button
              key={j}
              type="button"
              onClick={() => change([a, j])}
              aria-pressed={b === j}
              data-ref={a === j}
            >
              <span>
                {label[locale]}
                {a === j && <span className="sr-only">{zh ? '（基准）' : ' (reference)'}</span>}
              </span>
              <span className="proof-line" aria-hidden="true" data-negative={v < 0}>
                {min < 0 && max > 0 && <b style={{ left: `${at(0)}%` }} />}
                <i style={{ left: `${from}%`, width: `${width}%` }} />
              </span>
              <strong>
                {format(v)}
                {plot.unit}
              </strong>
            </button>
          );
        })}
        <div aria-hidden="true" className="proof-axis">
          <span>{format(min)}</span>
          {min < 0 && max > 0 && <b style={{ left: `${at(0)}%` }}>0</b>}
          <span>{format(max)}</span>
        </div>
        <div className="proof-metric">
          {plot.metric[locale]}
          {plot.direction !== 'neutral' && (
            <span>
              {plot.direction === 'higher'
                ? zh
                  ? '↑ 越高越好'
                  : '↑ higher is better'
                : zh
                  ? '↓ 越低越好'
                  : '↓ lower is better'}
            </span>
          )}
        </div>
      </div>
      <div className="proof-compare">
        <div className="comparison-controls">
          {select(0)}
          <button
            type="button"
            aria-label={zh ? '交换两行' : 'Swap rows'}
            title={zh ? '交换两行' : 'Swap rows'}
            onClick={() => change([b, a])}
          >
            <ArrowLeftRight size={19} />
          </button>
          {select(1)}
        </div>
        <div className="comparison-delta" aria-live="polite">
          <span className="sr-only">
            {zh ? '从 ' : 'From '}
            {plot.rows[a]![0][locale]}
            {zh ? ' 到 ' : ' to '}
            {plot.rows[b]![0][locale]}
          </span>
          {zh ? '变化' : 'Change'}{' '}
          <b data-gap-value={delta}>
            {delta > 0 ? '+' : ''}
            {format(delta)}
            {changeUnit}
          </b>
        </div>
      </div>
      <div className="proof-reason">
        <span>
          {format(plot.rows[b]![1])} − ({format(plot.rows[a]![1])}) = {format(delta)}. {explain}
        </span>
        {plot.unit === '%' && (
          <small>{zh ? '差值用百分点表示。' : 'pp = percentage points.'}</small>
        )}
      </div>
      <div className="proof-foot">
        <p className="proof-at">{plot.at[locale]}</p>
        <button
          type="button"
          className="proof-copy"
          onClick={shareUrl}
          aria-label={zh ? '复制对比链接' : 'Copy comparison link'}
        >
          {share?.copied ? <Check size={17} aria-hidden /> : <Link2 size={17} aria-hidden />}
          <span aria-live="polite">
            {share?.copied ? (zh ? '已复制' : 'Copied') : zh ? '复制链接' : 'Copy link'}
          </span>
        </button>
      </div>
      {share && !share.copied && (
        <label className="proof-manual">
          {zh ? '请手动复制对比链接' : 'Select and copy the comparison link'}
          <input value={share.url} readOnly onFocus={(e) => e.target.select()} />
        </label>
      )}
    </figure>
  );
}

export default withReadyControls(PaperCompare);

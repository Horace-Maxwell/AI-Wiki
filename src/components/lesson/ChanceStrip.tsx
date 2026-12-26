import { intervals, probabilityLabel, selectInterval } from '../../lib/sampling-strip';
import type { Locale } from '../../lib/types';
import type { CSSProperties } from 'react';
import './chance.css';

/** A single draw can be reused to compare two distributions. The printed
 * cursor rounds down so a real draw below one is never labeled "1.000". */
export default function ChanceStrip({
  weights,
  names,
  draw,
  locale,
  change,
  caption,
  hidden = false,
}: {
  hidden?: boolean;
  weights: readonly number[];
  names: string[];
  draw: number;
  locale: Locale;
  change?: (p: number) => void;
  caption: string;
}) {
  const zh = locale === 'zh';
  const spans = intervals(weights),
    i = selectInterval(spans, draw);
  const snapped = Number(draw.toFixed(3));
  const x = (snapped === draw ? draw : Math.floor(draw * 1000) / 1000).toFixed(3);
  const readout = snapped === draw ? x : '≈' + x;
  const description = zh
    ? `${caption}。数值 ${readout}，落在${names[i]}。`
    : `${caption}. Value ${readout} selects ${names[i]}.`;
  return (
    <div className="sample-strip" data-adjustable={!!change}>
      <div className="sample-label">
        <span>{caption}</span>
        {!hidden && (
          <strong data-swatch={i % 6}>
            {!change && (zh ? '上一次 · ' : 'Last · ')}
            {names[i]}
          </strong>
        )}
      </div>
      <div className="sample-band" style={{ '--draw-x': 100 * draw + '%' } as CSSProperties}>
        <div className="sample-track">
          {spans.map(({ probability: p, i: index }) => (
            <div
              key={index}
              aria-hidden="true"
              className="sample-span"
              data-active={!hidden && i === index}
              data-swatch={index % 6}
              style={{ width: 100 * p + '%' }}
            >
              {p > 0.195 && <b>{p > 0.999 && p < 1 ? '>99.9' : Number((100 * p).toFixed(1))}%</b>}
            </div>
          ))}
        </div>
        {!hidden && (
          <div className="sample-pin" aria-hidden>
            <i />
            <span>{readout}</span>
          </div>
        )}
        {change ? (
          <input
            type="range"
            min={0}
            max={0.999}
            step={0.001}
            value={Number(x)}
            aria-label={zh ? '选择抽样位置' : 'Choose the draw position'}
            aria-valuetext={description}
            onChange={(e) => change(Number(e.target.value))}
          />
        ) : (
          !hidden && <span className="sr-only">{description}</span>
        )}
      </div>
      <div className="strip-key">
        {spans.map(({ probability: p, i: index }) => (
          <span key={index} data-swatch={index % 6}>
            <i />
            {names[index]} <b>{probabilityLabel(p)}</b>
          </span>
        ))}
      </div>
    </div>
  );
}

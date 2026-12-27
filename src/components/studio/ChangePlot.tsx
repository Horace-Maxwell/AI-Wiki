import { useMemo, type PointerEvent } from 'react';
import { ChevronDown, ArrowRight } from 'lucide-react';
import type { PaperDemo } from '../../data/paper-experiments';
import type { Locale } from '../../lib/types';
import { makePlot } from '../../lib/change-plot';
import { pct } from './StudioSteps';
import '../../styles/change-plot.css';

function fmt(n: number) {
  if (Math.abs(n) < 1e-13) return '0';
  if (Number.isInteger(n)) return n.toLocaleString('en-US');
  if (Math.abs(n) < 0.001) return n.toExponential(1);
  return String(Number(n.toFixed(4)));
}
export function ChangePlot({
  locale,
  e,
  value,
  focus,
  mode,
  select,
}: {
  locale: Locale;
  e: PaperDemo;
  value: number;
  focus: number;
  mode: number;
  select: (n: number) => void;
}) {
  const zh = locale === 'zh',
    t = (en: string, cn: string) => (zh ? cn : en);
  const { metric, points, valueAt, lo, hi } = useMemo(
    () => makePlot(e, mode, focus),
    [e, mode, focus],
  );
  const [a, b] = metric.compare.map(valueAt);
  const now = valueAt(value);
  const x0 = points[0]!.x,
    x1 = points[points.length - 1]!.x;
  const X = (x: number) => (100 * (x - x0)) / (x1 - x0);
  const Y = (y: number) => (100 * (hi - y)) / (hi - lo);
  const unit = (y: number) => (metric.unit === 'probability' ? pct(y) : fmt(y));
  const output = metric.axis[Number(zh)]!;
  const prompt = metric.prompt[Number(zh)]!;
  const path = points
    .map((p, i) => {
      const x = Number(X(p.x).toFixed(4)),
        y = Number(Y(p.y).toFixed(4));
      return i === 0 ? `M0 ${y}` : metric.marks === 'steps' ? `H${x} V${y}` : `L${x} ${y}`;
    })
    .join(' ');
  const xText = `${e.knob[locale]} = ${fmt(now.x)}`;
  const answer = `${output} = ${unit(now.y)}`;
  function choose(ev: PointerEvent<HTMLDivElement>) {
    const box = ev.currentTarget.getBoundingClientRect();
    const x = x0 + ((x1 - x0) * (ev.clientX - box.left)) / box.width;
    select(points.reduce((p, z) => (Math.abs(z.x - x) < Math.abs(p.x - x) ? z : p)).n);
  }
  const same = Math.abs(a!.y - b!.y) < 1e-12;
  return (
    <div className="change-chart" data-plot={e.kind}>
      <div className="cc-viz">
        <div className="cc-y">
          <span>{output}</span>
          <strong aria-live="polite" aria-atomic="true">
            {unit(now.y)}
          </strong>
        </div>
        <div className="cc-frame">
          <div className="cc-ticks" aria-hidden="true">
            <span>{unit(hi)}</span>
            <span>{unit(lo)}</span>
          </div>
          <div
            className="cc-lane"
            role="img"
            aria-label={`${xText}. ${answer}. ${t('Use the slider above or the two example buttons to move the point.', '用上方滑块或两个例子移动图上的点。')}`}
            onPointerDown={(ev) => {
              if (ev.button === 0 && ev.isPrimary) {
                ev.currentTarget.setPointerCapture(ev.pointerId);
                choose(ev);
              }
            }}
            onPointerMove={(ev) => {
              if (ev.currentTarget.hasPointerCapture(ev.pointerId)) choose(ev);
            }}
          >
            <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
              <path
                className="cc-grid"
                vectorEffect="non-scaling-stroke"
                d="M0 0H100 M0 25H100 M0 50H100 M0 75H100 M0 100H100"
              />
              <line
                x1="0"
                x2="100"
                y1={Y(0)}
                y2={Y(0)}
                vectorEffect="non-scaling-stroke"
                className="cc-origin"
              />
              {metric.marks !== 'dots' && (
                <>
                  <path fill="currentColor" fillOpacity=".075" d={path + ` L100 ${Y(0)} H0Z`} />
                  <path className="cc-line" vectorEffect="non-scaling-stroke" d={path} />
                </>
              )}
              <line
                className="cc-guide"
                vectorEffect="non-scaling-stroke"
                y1="0"
                y2="100"
                x1={X(now.x)}
                x2={X(now.x)}
              />
            </svg>
            {points.length <= 32 &&
              points.map((p) => (
                <i
                  aria-hidden="true"
                  className="cc-dot"
                  key={p.n}
                  style={{ left: X(p.x) + '%', top: Y(p.y) + '%' }}
                />
              ))}
            <i
              aria-hidden="true"
              className="cc-current"
              style={{ left: X(now.x) + '%', top: Y(now.y) + '%' }}
            />
          </div>
          <div className="cc-ends" aria-hidden="true">
            <b>{fmt(x0)}</b>
            <span>
              {e.knob[locale]} <ArrowRight size={15} />
            </span>
            <b>{fmt(x1)}</b>
          </div>
        </div>
      </div>
      <div className="cc-test">
        <h3>{prompt}</h3>
        <div
          className="cc-choices"
          role="group"
          aria-label={t('Compare two inputs', '比较两个输入')}
        >
          {[a!, b!].map((p, i) => (
            <button
              key={p.n}
              type="button"
              aria-pressed={p.n === now.n}
              onClick={() => select(p.n)}
              aria-label={`${e.knob[locale]} ${fmt(p.x)}. ${output} ${unit(p.y)}`}
            >
              <span>{i ? 'B' : 'A'}</span> {fmt(p.x)} <ArrowRight size={17} />
              <b>{unit(p.y)}</b>
            </button>
          ))}
        </div>
        <div className="cc-diff">
          {t('B minus A', 'B 减 A')}{' '}
          <b>
            {same
              ? '0'
              : (b!.y > a!.y ? '+' : '') +
                fmt((b!.y - a!.y) * (metric.unit === 'probability' ? 100 : 1))}
            {metric.unit === 'probability' ? t(' percentage points', ' 个百分点') : ''}
          </b>
        </div>
        <details>
          <summary>
            {t('Why does this happen?', '为什么会这样？')}
            <ChevronDown size={18} />
          </summary>
          <p>{metric.why[Number(zh)]}</p>
          {same && (
            <p>
              {t(
                'Both examples agree to the displayed precision.',
                '两个例子的结果在显示精度内相同。',
              )}
            </p>
          )}
          <small>
            {t(
              'Each point uses the settings below. Lines guide the eye between available inputs.',
              '各点沿用下方设置。连线只帮助阅读，实际可选值以滑块为准。',
            )}
          </small>
        </details>
      </div>
    </div>
  );
}

import { useState, lazy, Suspense } from 'react';
import { ArrowRight, CodeXml, RotateCcw } from 'lucide-react';
import type { Locale } from '../../lib/types';
import { days } from '../../lib/one-knob';
import { standFit, standPython } from '../../lib/stand-fit';

const PythonCell = lazy(() => import('../PythonCell'));

export default function StandFit({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [w, slope] = useState(2.6),
    [b, intercept] = useState(3);
  const [run, setRun] = useState<string>();
  const { predicted, mse, r2 } = standFit(w, b);
  const code = standPython(w, b);
  const x = (t: number) => 54 + t * 17,
    y = (v: number) => 285 - 2.1 * v;
  const model = `y = ${w.toFixed(1)}x ${b < 0 ? '−' : '+'} ${Math.abs(b)}`;
  return (
    <>
      <div className="stand">
        <div className="stand-sketch">
          <svg
            viewBox="0 0 604 326"
            role="img"
            aria-label={
              zh
                ? '5 天的销量和预测线，横轴为气温，橙线表示预测误差。'
                : 'Five days of sales by temperature. Orange lines show prediction errors.'
            }
          >
            <defs>
              <radialGradient id="stand-dot" cx=".34" cy=".14" r=".88">
                <stop stopColor="#c0ffff" />
                <stop offset=".44" stopColor="#00beed" />
                <stop offset="1" stopColor="#1354ea" />
              </radialGradient>
            </defs>
            {Array.from({ length: 13 }, (_, i) => (
              <path
                key={i}
                d={`M54 ${y(i * 10)}h510 M${x(i * 2.5)} 33V285`}
                fill="none"
                stroke="var(--line)"
                strokeWidth={i % 2 ? 1 : 1.5}
              />
            ))}
            <path
              d="M54 23V285H581m-8-6 8 6-8 6M48 31l6-8 6 8"
              stroke="var(--ink)"
              strokeWidth="2"
              fill="none"
            />
            <g fontFamily="var(--display)" fill="var(--muted)" fontSize="16" fontWeight="650">
              {[0, 1, 2, 3, 4, 5, 6].map((i) => (
                <g key={i}>
                  <text x={x(i * 5)} y={308} textAnchor="middle">
                    {i * 5}
                  </text>
                  <text x="43" y={y(i * 20) + 5} textAnchor="end">
                    {i * 20}
                  </text>
                </g>
              ))}
              <text x="65" y="20">
                {zh ? '杯数' : 'Cups'}
              </text>
              <text x="579" y="274" textAnchor="end">
                °C
              </text>
            </g>
            {days.map((d) => (
              <path
                key={d.temp}
                d={`M${x(d.temp)} ${y(d.cups)}V${y(predicted(d.temp))}`}
                stroke="#ff9326"
                strokeLinecap="round"
                strokeWidth="3"
              />
            ))}
            <path
              d={`M${x(0)} ${y(b)}L${x(30)} ${y(predicted(30))}`}
              stroke="var(--blue)"
              strokeLinecap="round"
              strokeWidth="4"
            />
            {days.map((d) => (
              <circle
                key={d.temp}
                cx={x(d.temp)}
                cy={y(d.cups)}
                r="9"
                stroke="white"
                strokeWidth="1.4"
                fill="url(#stand-dot)"
              >
                <title>{`${d.temp} °C · ${d.cups}`}</title>
              </circle>
            ))}
          </svg>
          <div className="stand-results">
            <dl aria-live="polite">
              <div>
                <dt>{zh ? '预测线' : 'Your line'}</dt>
                <dd>{model}</dd>
              </div>
              <div>
                <dt>{zh ? '均方误差' : 'Mean squared error'}</dt>
                <dd>{mse.toFixed(2)}</dd>
              </div>
              <div>
                <dt>R²</dt>
                <dd>{r2.toFixed(3)}</dd>
              </div>
            </dl>
            <div className="stand-actions">
              <button
                type="button"
                onClick={() => setRun(run === code ? undefined : code)}
                aria-expanded={!!run}
              >
                {run && run !== code ? <RotateCcw size={18} /> : <CodeXml size={19} />}
                {run && run !== code
                  ? zh
                    ? '同步数值'
                    : 'Update code'
                  : run
                    ? zh
                      ? '收起代码'
                      : 'Hide code'
                    : zh
                      ? '试试代码'
                      : 'Try Python'}
              </button>
              <a className="button primary" href={`/${locale}/learn/fit-a-line/`}>
                {zh ? '看详解' : 'Next'}
                <ArrowRight size={18} />
              </a>
            </div>
          </div>
        </div>
        <div className="stand-sliders">
          <span>{zh ? '让蓝线靠近 5 个点。' : 'Bring the line closer to all 5 dots.'}</span>
          <label>
            {zh ? '斜率' : 'Slope'} <b>{w.toFixed(1)}</b>
            <input
              type="range"
              min="0"
              max="3.6"
              step=".1"
              value={w}
              onChange={(e) => slope(+e.target.value)}
            />
          </label>
          <label>
            {zh ? '截距' : 'Intercept'} <b>{b}</b>
            <input
              type="range"
              min="0"
              max="12"
              step="1"
              value={b}
              onChange={(e) => intercept(+e.target.value)}
            />
          </label>
          <button
            type="button"
            aria-label={zh ? '重置直线' : 'Reset line'}
            onClick={() => {
              slope(2.6);
              intercept(3);
            }}
          >
            <RotateCcw size={17} />
          </button>
        </div>
        <details className="stand-help">
          <summary>
            {zh
              ? `28 °C 时，预测卖出 ${predicted(28).toFixed(1)} 杯。怎样判断这条线好不好？`
              : `At 28 °C the line predicts ${predicted(28).toFixed(1)} cups. How good is this fit?`}
          </summary>
          <p>
            {zh
              ? '橙线越短，表示那一天猜得越准。把 5 个误差各自平方再取平均，就得到均方误差，越小越好。R² 用每天都猜平均销量作参照。它等于 1 表示完全拟合，小于 0 表示还不如猜平均数。两项都是在这 5 天上算的。要知道明天准不准，还得看没参与调参的新数据。'
              : 'A shorter orange line means a smaller miss that day. Square each of the 5 misses and take the mean. A lower mean squared error is better. R² compares the line with always guessing average sales. A perfect fit gives 1. A negative score is worse than the average guess. These are scores on the same 5 days you adjusted the line on. Save fresh days to test your prediction.'}
          </p>
        </details>
      </div>
      {run && (
        <div className="stand-python">
          <Suspense fallback={<p>{zh ? '打开编辑器…' : 'Opening editor…'}</p>}>
            <PythonCell key={run} locale={locale} code={run} />
          </Suspense>
        </div>
      )}
    </>
  );
}

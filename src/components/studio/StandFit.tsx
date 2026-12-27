import { useEffect, useId, useRef, useState, lazy, Suspense } from 'react';
import Formula from '../lesson/Formula';
import { MathLine, numberTex as fmt } from './MathLine';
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
  const { predicted, average, sse, sst, mse, r2 } = standFit(w, b);
  const [inspect, setInspect] = useState(false);
  const panel = useRef<HTMLDetailsElement>(null);
  useEffect(() => setInspect(!!panel.current?.open), []);
  const [day, choose] = useState(2);
  const group = useId();
  const { temp, cups } = days[day]!;
  const guess = predicted(temp);
  const miss = Number((cups - guess).toFixed(2));
  const code = standPython(w, b);
  const x = (t: number) => 54 + t * 17,
    y = (v: number) => 285 - 2.1 * v;
  const model = String.raw`\hat y=${w.toFixed(1)}x+${b}`;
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
            {inspect && (
              <g pointerEvents="none">
                <circle
                  cx={x(temp)}
                  cy={y(cups)}
                  r={15}
                  stroke="var(--blue-strong)"
                  strokeWidth={2.8}
                  fill="none"
                />
                <path
                  d={`M${x(temp)} ${y(cups)}V${y(guess)}`}
                  stroke="var(--orange-text)"
                  strokeWidth="5"
                  strokeLinecap="round"
                />
                <circle
                  cx={x(temp)}
                  cy={y(guess)}
                  r={6}
                  stroke="var(--paper)"
                  strokeWidth="2.2"
                  fill="var(--orange-text)"
                />
              </g>
            )}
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
                <dd>
                  <Formula tex={model} />
                </dd>
              </div>
              <div>
                <dt>{zh ? '均方误差' : 'Mean squared error'}</dt>
                <dd>{mse.toFixed(2)}</dd>
              </div>
              <div>
                <dt>
                  <Formula tex="R^2" />
                </dt>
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
        <details
          ref={panel}
          className="stand-help"
          onToggle={(e) => setInspect(e.currentTarget.open)}
        >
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
          {inspect && (
            <>
              <fieldset className="stand-days">
                <legend>
                  {zh ? '选一天，核对橙线的长度' : 'Pick a day and check the orange line'}
                </legend>
                {days.map(({ temp }, i) => (
                  <label key={temp}>
                    <input
                      type="radio"
                      name={group}
                      value={i}
                      checked={day === i}
                      onChange={() => choose(i)}
                    />
                    {temp}°C
                  </label>
                ))}
              </fieldset>
              <p aria-live="polite">
                {zh
                  ? `当天卖了 ${cups} 杯，直线预测 ${guess.toFixed(1)} 杯。${miss === 0 ? '刚好猜中。' : `${miss > 0 ? '少估' : '多估'}了 ${fmt(Math.abs(miss), 1)} 杯。`}`
                  : `The stand sold ${cups} cups. Your line predicted ${guess.toFixed(1)}. ${miss === 0 ? 'An exact hit.' : `You ${miss > 0 ? 'underestimated' : 'overestimated'} by ${fmt(Math.abs(miss), 1)} ${Math.abs(miss) === 1 ? 'cup' : 'cups'}.`}`}
              </p>
              <MathLine
                zh={zh}
                compact
                label={zh ? '当天的平方误差' : 'Squared miss for this day'}
                rule={String.raw`e_{${day + 1}}^2=(y_{${day + 1}}-\hat y_{${day + 1}})^2`}
                value={String.raw`(${cups}-${fmt(guess, 1)})^2=${fmt(miss ** 2, 2)}`}
              />
              <MathLine
                zh={zh}
                compact
                label={zh ? '五天的平均值' : 'Average over all five days'}
                rule={String.raw`\mathrm{MSE}=\dfrac15\sum_{i=1}^{5}e_i^2`}
                value={String.raw`\dfrac{${fmt(sse, 2)}}5=${fmt(mse, 3)}`}
              />
              <p>
                {zh
                  ? `如果每天都猜均值 ${fmt(average)} 杯，五天的平方误差加起来是 ${fmt(sst)}。用直线的总误差除以这个数，就知道还剩多少。用 1 减去这个比例，就得到 R²。`
                  : `Guess ${fmt(average)} cups every day, the five-day mean, and the squared misses add up to ${fmt(sst)}. What fraction of that error remains with your line? Subtract that fraction from 1 to get R².`}
              </p>
              <MathLine
                zh={zh}
                compact
                label={zh ? '与每天都猜均值相比' : 'Compared with always guessing the mean'}
                rule={String.raw`R^2=1-\dfrac{\sum_i e_i^2}{\sum_i(y_i-\bar y)^2}`}
                value={String.raw`1-\dfrac{${fmt(sse, 2)}}{${fmt(sst)}}\approx ${fmt(r2, 4)}`}
              />
            </>
          )}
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

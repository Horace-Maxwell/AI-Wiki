import { withReadyControls } from '../withReadyControls';
import Formula, { texNumber as num } from './Formula';
import { useState } from 'react';
import { Eye, EyeOff, RotateCcw } from 'lucide-react';
import { bendy, bendyFit } from '../../lib/lesson-nets';
import { show } from '../../lib/lesson-math';
import { sampleLine } from '../../lib/plot-geometry';
import type { Locale } from '../../lib/types';
import { Slider, percent } from './kit';
import { GraphPaper } from './GraphPaper';
import { useMotionValue } from './useMotionValue';
import './curve-fit.css';

const fits = [1, 2, 3, 4, 5, 6].map(bendyFit);
/** Each integer selects a fresh fit. Only the visual transition is interpolated. */
function BendyFit({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [bend, set] = useState(1);
  const [reveal, test] = useState(false);
  const [first, remember] = useState<number>();
  const fit = fits[bend - 1]!;
  const motion = useMotionValue(bend, 365);
  const prior = fits[Math.floor(motion) - 1]!,
    after = fits[Math.ceil(motion) - 1]!;
  const mix = motion - Math.floor(motion);
  const predict = (t: number) => prior.f(t) * (1 - mix) + after.f(t) * mix;
  const label = zh
    ? `最高次幂为 ${bend}，见过的日子平均差 ${show(fit.train)} 杯。`
    : `Degree ${bend}, average miss on known days ${show(fit.train)} cups.`;
  const known = zh ? '见过的日子' : 'Known days',
    unseen = zh ? '新日子' : 'New days';
  const compare = zh ? '揭晓前你选了' : 'Before looking you chose';
  return (
    <div className="knob math-view bendy-view">
      <div className="math-split">
        <div className="math-plane">
          <GraphPaper
            x={[6, 34]}
            y={[0, 120]}
            ticks={[
              [10, 15, 20, 25, 30],
              [0, 20, 40, 60, 80, 100, 120],
            ]}
            horizontal={zh ? '气温（°C）' : 'Temperature (°C)'}
            vertical={zh ? '卖出杯数' : 'Cups sold'}
            label={label + (reveal ? ' ' + unseen + ' ' + show(fit.test) : '')}
          >
            {({ X, Y }) => (
              <>
                <path className="paper-curve" d={sampleLine(8, 32, predict, X, Y, 192)} />
                {bendy.train.map(([t, c]) => (
                  <g key={t}>
                    <path className="fit-miss" d={`M${X(t)} ${Y(c)}V${Y(predict(t))}`} />
                    <circle cx={X(t)} cy={Y(c)} className="descent-now" r={6} />
                  </g>
                ))}
                {reveal &&
                  bendy.test.map(([t, c]) => (
                    <g key={t} className="fit-new">
                      <path className="fit-miss" d={`M${X(t)} ${Y(c)}V${Y(predict(t))}`} />
                      <rect
                        x={X(t) - 5.3}
                        y={Y(c) - 5.3}
                        width={10.6}
                        height={10.6}
                        transform={`rotate(45 ${X(t)} ${Y(c)})`}
                      />
                    </g>
                  ))}
              </>
            )}
          </GraphPaper>
          <div className="bend-values" aria-live="polite">
            <div>
              {known} <b>{show(fit.train)}</b>
            </div>
            <div>
              {unseen} <b>{reveal ? show(fit.test) : '?'}</b>
            </div>
          </div>
        </div>
        <div className="math-inspect">
          <div className="fit-caption">{zh ? '平均差距（杯）' : 'Average miss in cups'}</div>
          <div className="fit-years">
            {fits.map((row, i) => (
              <button
                key={i}
                type="button"
                aria-pressed={i + 1 === bend}
                onClick={() => set(i + 1)}
                aria-label={`${zh ? '最高次幂' : 'Degree'} ${i + 1}. ${known} ${show(row.train)}. ${unseen} ${reveal ? show(row.test) : '?'}`}
              >
                <span>{i + 1}</span>
                <span className="bar-duo">
                  <span>
                    <i style={{ width: percent(row.train / 10) }} />
                    <b>{show(row.train)}</b>
                  </span>
                  <span>
                    <i style={{ width: reveal ? percent(row.test / 10) : '0' }} />
                    <b>{reveal ? show(row.test) : '?'}</b>
                  </span>
                </span>
              </button>
            ))}
          </div>
        </div>
      </div>
      <div className="lesson-math-read">
        <Formula
          tex={
            bend === 1
              ? 'f(x)=a_0+a_1x'
              : bend === 2
                ? 'f(x)=a_0+a_1x+a_2x^2'
                : String.raw`f(x)=\sum_{i=0}^{${bend}}a_ix^i`
          }
        />
        {reveal && (
          <Formula tex={String.raw`\hat y(10)\approx ${num(fit.f(10), 2)},\quad y(10)=29`} />
        )}
      </div>
      <div className="bend-settings">
        <Slider
          name={zh ? '允许线弯几次' : 'How much the line may bend'}
          value={bend}
          min={1}
          max={6}
          step={1}
          onChange={set}
        />
        <div className="fit-actions">
          <button
            type="button"
            className="is-main"
            onClick={() => {
              if (first === undefined) remember(bend);
              test(!reveal);
            }}
          >
            {reveal ? <EyeOff /> : <Eye />}
            {reveal
              ? zh
                ? '藏起新日子'
                : 'Hide the new days'
              : zh
                ? '用新日子检验'
                : 'Test it on new days'}
          </button>
          <button
            type="button"
            onClick={() => {
              remember(undefined);
              test(false);
              set(1);
            }}
          >
            <RotateCcw />
            {zh ? '重新开始' : 'Start over'}
          </button>
        </div>
      </div>
      <div className="knob-note" role="status">
        {reveal
          ? zh
            ? `${compare} ${first} 次曲线。比较 1 和 6。哪条线在没见过的新日子上更准？橙色菱形与曲线之间的虚线就是那天的差距。`
            : `${compare} degree ${first}. Compare 1 and 6. Which line does better on new days? A dashed line connects each orange diamond to its prediction.`
          : zh
            ? '你会选哪条线给明天备货？先在图里选一个次数，再揭晓新日子的结果。'
            : 'Which line would you use to stock the stand? Pick a degree first, then reveal the new days.'}
      </div>
      <details className="fit-detail">
        <summary>
          {zh
            ? '曲线怎么得到？新日子可以用几次？'
            : 'How do we fit each curve? Can we keep checking new days?'}
        </summary>
        <p>
          {zh
            ? '这里的档位是多项式的最高次数。1 表示直线，2 允许有平方项。每条线都只用七个蓝点做最小二乘拟合。上图用杯数的平均绝对差比较它们，短条表示误差小。'
            : 'The setting is the highest power in the polynomial. A degree of 1 gives a line. Degree 2 allows a squared term. We fit each curve by least squares on just the seven blue points. The bars compare mean absolute errors in cups. Shorter is better.'}
        </p>
        <p>
          {zh
            ? '如果你一边看那六天的结果一边改次数，它们就参与了选择，成了验证集。要估计最终选中的曲线表现如何，还得再留一组没碰过的数据。'
            : 'Once you use those six days to choose a degree, they take part in model selection. They now serve as validation data. Keep a fresh test set to estimate how the chosen model performs.'}
        </p>
        <table>
          <thead>
            <tr>
              <th>°C</th>
              <th>{zh ? '数据' : 'Set'}</th>
              <th>{zh ? '实售' : 'Sold'}</th>
              <th>{zh ? '预测' : 'Guess'}</th>
              <th>{zh ? '差距' : 'Miss'}</th>
            </tr>
          </thead>
          <tbody>
            {[...bendy.train, ...(reveal ? bendy.test : [])].map(([t, c], i) => (
              <tr key={t}>
                <td>{t}</td>
                <td>{i < 7 ? known : unseen}</td>
                <td>{c}</td>
                <td>{show(fit.f(t))}</td>
                <td>{show(Math.abs(fit.f(t) - c))}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </div>
  );
}

export default withReadyControls(BendyFit);

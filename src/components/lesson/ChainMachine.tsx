import { withReadyControls } from '../withReadyControls';
import { useState } from 'react';
import { RotateCcw, StepForward } from 'lucide-react';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice, Slider } from './kit';
import Playback from './Playback';
import './learning-traces.css';
import './chain-machine.css';
import Formula, { texNumber as n } from './Formula';
import { useLocaleCarry } from '../studio/useLocaleCarry';

const increments = [1, 0.1, 0.01, 0.001];
function ChainMachine({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [cups, cup] = useState(3);
  const [price, pay] = useState(6);
  const [degrees, heat] = useState(1);
  const [x, change] = useState(2);
  const [h, delta] = useState(0.001);
  const [example, set] = useState(0);
  const [at, seek] = useState(0);
  const [rev, bump] = useState(0);
  const stop = () => bump((i) => i + 1);
  useLocaleCarry(
    'derivative-chain',
    () => ({ cups, price, degrees, x, h, example, at }),
    (v) => {
      if (!v || typeof v !== 'object') return;
      const values = v as Record<string, number>;
      const valid = (key: string, lo: number, hi: number, scale = 1) => {
        const j = values[key];
        return typeof j === 'number' && Number.isInteger(j * scale) && j >= lo && j <= hi;
      };
      if (valid('cups', 0, 5)) cup(values.cups!);
      if (valid('price', 0, 10)) pay(values.price!);
      if (valid('degrees', 0, 5)) heat(values.degrees!);
      if (valid('x', -3, 3, 2)) change(values.x!);
      if (increments.includes(values.h!)) delta(values.h!);
      if (valid('at', 0, 2)) seek(values.at!);
      if (valid('example', 0, 1)) set(values.example!);
      stop();
    },
  );
  const curve = example === 1;
  const inner = curve ? 3 * x : degrees * cups;
  const y = curve ? inner ** 2 : inner * price;
  const outerRate = curve ? 2 * inner : price;
  const innerRate = curve ? 3 : cups;
  const totalRate = innerRate * outerRate;
  const ahead = (3 * (x + h)) ** 2;
  const rate = (ahead - y) / h;
  const boxes = curve
    ? [
        [zh ? '输入' : 'Input', show(x), 'x'],
        [zh ? '中间值' : 'Inside', show(inner), 'u = 3x'],
        [zh ? '结果' : 'Output', show(y), 'y = u²'],
      ]
    : [
        [zh ? '气温多了' : 'Warmer by', show(degrees), '°C'],
        [zh ? '多卖' : 'Extra cups', show(inner), zh ? '杯' : 'cups'],
        [zh ? '多收' : 'Extra money', show(y), zh ? '元' : 'dollars'],
      ];
  const steps = curve
    ? zh
      ? [
          `先把输入乘 3，再把结果平方。这里是 (3 × ${show(x)})² = ${show(y)}。`,
          `先看右边这一段。平方在 u 处的斜率是 2u = ${show(outerRate)}，换个 x 再看。`,
          `再往左看。x 每动 1，u 就动 3。把两段的变化率相乘，得到 y 对 x 的斜率 ${show(totalRate)}。`,
        ]
      : [
          `Multiply the input by 3, then square the result. At this point (3 × ${show(x)})² = ${show(y)}.`,
          `Start at the right. The slope of the square at u is 2u = ${show(outerRate)}. Try moving x.`,
          `Work back one more link. A unit move in x changes u by 3. Multiply the two local rates to get a slope of ${show(totalRate)} for y with respect to x.`,
        ]
    : zh
      ? [
          `从左读到右。多 ${degrees} 度，按每度 ${cups} 杯算，多卖 ${inner} 杯。每杯 ${price} 元，共多收 ${y} 元。`,
          `现在从右往左。多卖一杯，收入就多 ${price} 元。这是最后一段的变化率。`,
          `每升 1 °C，多 ${cups} 杯。每杯 ${price} 元。所以每升 1 °C，多收 ${totalRate} 元。只改变温差，看看这条规律会不会变。`,
        ]
      : [
          `Read left to right. ${degrees} extra °C at ${cups} cups per degree gives ${inner} extra cups. At $${price} per cup that adds $${y}.`,
          `Work back from revenue. Each extra cup brings in $${price}. That’s the rate on the last link.`,
          `Multiply ${cups} cups per degree by $${price} per cup. The rate is $${totalRate} per degree. Change only the temperature. Does that rate change?`,
        ];
  const reset = () => {
    stop();
    seek(0);
    cup(3);
    pay(6);
    heat(1);
    change(2);
    delta(0.001);
  };
  return (
    <div className="knob chain-demo" data-forward={at === 0}>
      <div className="chain-top">
        <Choice
          name={zh ? '例子' : 'Example'}
          value={example}
          onChange={(v) => {
            stop();
            seek(0);
            set(v);
          }}
          options={[
            [0, zh ? '冷饮摊' : 'Drink stand'],
            [1, <Formula tex="y=(3x)^2" />, 'y = (3x)²'],
          ]}
        />
        <button type="button" onClick={reset}>
          <RotateCcw />
          {zh ? '重置' : 'Reset'}
        </button>
      </div>
      <ol className="knob-chain">
        {boxes.map(([title, value, unit], i) => (
          <li key={i} data-active={at === 0 || i === 2 - at}>
            {i > 0 && (
              <span className="knob-link" data-live={at === 0 || at === 3 - i}>
                {curve ? (
                  <Formula tex={i === 2 ? 'u^2' : String.raw`\times 3`} />
                ) : (
                  `× ${i === 1 ? innerRate : outerRate}`
                )}
              </span>
            )}
            <span className="knob-box">
              {title}
              <b key={value}>{value}</b>
              {curve ? <Formula tex={['x', 'u=3x', 'y=u^2'][i]!} /> : unit}
            </span>
          </li>
        ))}
      </ol>
      <div className="chain-rates" aria-label={zh ? '反向求变化率' : 'Rates, from right to left'}>
        <div data-active={at === 2}>
          <span>
            {curve ? (
              <Formula tex={String.raw`\dfrac{dy}{dx}`} />
            ) : zh ? (
              '每度多收'
            ) : (
              'Dollars per degree'
            )}
          </span>
          <b>
            <Formula tex={String.raw`${n(outerRate)}\times ${n(innerRate)}=${n(totalRate)}`} />
          </b>
        </div>
        <i aria-hidden>←</i>
        <div data-active={at === 1}>
          <span>
            {curve ? (
              <Formula tex={String.raw`\dfrac{dy}{du}`} />
            ) : zh ? (
              '每多卖一杯'
            ) : (
              'Dollars per cup'
            )}
          </span>
          <b>
            {curve ? (
              <Formula tex={String.raw`2\times ${n(inner, 3, true)}=${n(outerRate)}`} />
            ) : (
              price
            )}
          </b>
        </div>
        <i aria-hidden>←</i>
        <div data-active={at > 0}>
          <span>
            {curve ? (
              <Formula tex={String.raw`\dfrac{dy}{dy}`} />
            ) : zh ? (
              '收入对自身的变化率'
            ) : (
              'Revenue itself'
            )}
          </span>
          <b>1</b>
        </div>
      </div>
      <div role="status" className="chain-read">
        {curve && (
          <Formula
            display
            tex={
              [
                String.raw`y(${n(x)})=(3\cdot ${n(x, 2, true)})^2=${n(y)}`,
                String.raw`\left.\frac{dy}{du}\right|_{u=${n(inner)}}=2\cdot ${n(inner, 2, true)}=${n(outerRate)}`,
                String.raw`\frac{dy}{dx}=\frac{dy}{du}\frac{du}{dx}=${n(outerRate)}\cdot 3=${n(totalRate)}`,
              ][at]!
            }
          />
        )}
        {steps[at]}
      </div>
      <Playback
        at={at}
        last={2}
        locale={locale}
        seek={seek}
        delay={5800}
        revision={rev}
        names={
          zh
            ? ['正向计算', '检查最后一段', '两段变化率相乘']
            : ['Forward calculation', 'Last rate', 'Multiply both rates']
        }
        nextLabel={zh ? '往回推一步' : 'Work back one link'}
      />
      {curve ? (
        <div className="chain-probe">
          <Slider
            name={zh ? '在这里算斜率，x =' : 'Find the slope at x ='}
            value={x}
            min={-3}
            max={3}
            step={0.5}
            onChange={(v) => {
              stop();
              change(v);
            }}
          />
          <div className="chain-tick">
            <span>{zh ? '往右挪一步 h' : 'Move right by h'}</span>
            <Choice
              name={zh ? '步长' : 'Step size'}
              options={increments.map((v) => [v, show(v, 3)])}
              value={h}
              onChange={(v) => {
                stop();
                delta(v);
              }}
            />
          </div>
          <div className="probe-results">
            <span>
              {zh ? '两点间的斜率' : 'Between two points'}{' '}
              <b>
                ({show(ahead, 6)} − {show(y)}) ÷ {show(h, 3)} = {show(rate, 3)}
              </b>
            </span>
            <span>
              {zh ? '在这一点的斜率' : 'At this point'} <b>{show(totalRate)}</b>
            </span>
            <span>
              {zh ? '差距' : 'Gap'} <b>{show(rate - totalRate, 3)}</b>
            </span>
          </div>
          <div className="chain-hint">
            <Formula display tex={String.raw`\frac{y(x+h)-y(x)}h=18x+9h`} />
            <span>
              {zh ? '把步长缩到十分之一，多出的 ' : 'Divide the step by ten. The extra '}
              <Formula tex="9h" />
              {zh
                ? ' 也缩到十分之一。用下面的推导检查原因。'
                : ' shrinks tenfold too. The expansion below shows why.'}
            </span>
          </div>
          <div className="chain-compare">
            <span>{zh ? '换个点比较' : 'Compare points'}</span>
            <Choice
              name={zh ? '取值' : 'Evaluate at'}
              options={[-1, 2, 3].map((v) => [v, <Formula tex={`x=${n(v)}`} />, `x = ${v}`])}
              value={x}
              onChange={(v) => {
                stop();
                change(v);
                seek(2);
              }}
            />
            <p>
              {x === 2
                ? zh
                  ? '高度和斜率恰巧都是 36。换到 3 试试。'
                  : 'Height and slope happen to equal 36 here. Try 3.'
                : zh
                  ? `高度 ${show(y)}，斜率 ${show(totalRate)}。${x < 0 ? '从这里向右走一点，高度会下降。' : x === 0 ? '这里是最低点。' : '从这里向右走一点，高度会上升。'}`
                  : `Height ${show(y)}, slope ${show(totalRate)}. ${x < 0 ? 'The curve falls as you move a little to the right.' : x === 0 ? 'This is the lowest point.' : 'The curve rises as you move a little to the right.'}`}
            </p>
          </div>
        </div>
      ) : (
        <>
          <div className="chain-sliders">
            <Slider
              name={zh ? '气温多了几度' : 'Degrees warmer'}
              value={degrees}
              min={0}
              max={5}
              step={1}
              onChange={(v) => {
                stop();
                heat(v);
              }}
            />
            <Slider
              name={zh ? '每热 1 度多卖几杯' : 'Extra cups per degree'}
              value={cups}
              min={0}
              max={5}
              step={1}
              onChange={(v) => {
                stop();
                cup(v);
              }}
            />
            <Slider
              name={zh ? '每杯几元' : 'Dollars per cup'}
              value={price}
              min={0}
              max={10}
              step={1}
              onChange={(v) => {
                stop();
                pay(v);
              }}
            />
          </div>
          <div className="chain-tick">
            <span>
              {zh ? '总增收' : 'Extra revenue'}{' '}
              <b>
                {show(y)} {zh ? '元' : 'dollars'}
              </b>{' '}
              · {zh ? '每度' : 'Per degree'}{' '}
              <b>
                {show(totalRate)} {zh ? '元' : 'dollars'}
              </b>
            </span>
            <button
              type="button"
              onClick={() => {
                stop();
                seek(0);
                set(1);
              }}
            >
              {zh ? '把第二段改成平方' : 'Try squaring the middle value'}
              <StepForward />
            </button>
          </div>
        </>
      )}
    </div>
  );
}

export default withReadyControls(ChainMachine);

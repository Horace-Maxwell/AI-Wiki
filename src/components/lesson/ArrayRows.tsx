import { useState } from 'react';
import { show } from '../../lib/lesson-math';
import type { Locale } from '../../lib/types';
import { Choice, Slider } from './kit';
import '../../styles/lessons.css';

const TEMPS = [10, 15, 20, 25, 30];
const SOLD = [32, 43, 62, 74, 91];
const minus = (v: number) => String(v).replace('-', '−');

/** A whole row computed at once, place by place; and what a plain list does instead. */
export default function ArrayRows({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [knob, setKnob] = useState(3);
  const [plain, setPlain] = useState(0);
  const [at, setAt] = useState(0);
  const guess = TEMPS.map((t) => t * knob);
  const gap = guess.map((g, i) => g - SOLD[i]!);
  const miss = gap.map(Math.abs);
  const rows = [
    ['temps', TEMPS],
    [`temps * ${knob}`, guess],
    ['sold', SOLD],
    [`temps * ${knob} - sold`, gap],
    [`np.abs(temps * ${knob} - sold)`, miss],
  ] as const;
  return (
    <div className="knob">
      <Choice
        name={zh ? '数组还是列表' : 'Array or list'}
        options={[
          [0, zh ? 'NumPy 数组' : 'NumPy array'],
          [1, zh ? '普通列表' : 'Plain list'],
        ]}
        value={plain}
        onChange={setPlain}
      />
      {plain ? (
        <>
          <p>
            <code>[10, 15, 20, 25, 30] * {knob}</code>
          </p>
          <div className="knob-cells knob-run">
            {Array.from({ length: knob }, (_, r) =>
              TEMPS.map((t, i) => (
                <span key={`${r}-${i}`} className={r % 2 ? 'is-inside' : ''}>
                  {t}
                </span>
              )),
            )}
          </div>
          <p className="knob-score" aria-live="polite">
            {zh
              ? `列表乘 ${knob}，是把整串重复 ${knob} 遍，一共 ${knob * 5} 个数。每个数都没有变。`
              : `A list times ${knob} repeats the whole list ${knob} ${knob === 1 ? 'time' : 'times'}: ${knob * 5} items. No number is multiplied.`}
          </p>
        </>
      ) : (
        <>
          <div className="knob-scroll">
            <table className="knob-array">
              <tbody>
                {rows.map(([name, values]) => (
                  <tr key={name}>
                    <th scope="row">
                      <code>{name}</code>
                    </th>
                    {values.map((v, i) => (
                      <td key={i} className={i === at ? 'is-on' : ''}>
                        <button
                          type="button"
                          aria-label={`${name} [${i}] = ${v}`}
                          aria-pressed={i === at}
                          onClick={() => setAt(i)}
                        >
                          {minus(v)}
                        </button>
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="knob-score" aria-live="polite">
            {zh ? `位置 ${at}：` : `Position ${at}: `}
            {TEMPS[at]} × {knob} = {guess[at]}
            {zh ? '，' : ', '}
            {guess[at]} − {SOLD[at]} = {minus(gap[at]!)}
            {gap[at]! < 0
              ? zh
                ? `，去掉负号是 ${miss[at]}`
                : `, without the minus sign ${miss[at]}`
              : zh
                ? `，没有负号，还是 ${miss[at]}`
                : `, no minus sign, so it stays ${miss[at]}`}
            <br />
            <code>.mean()</code> = ({miss.join(' + ')}) ÷ 5 ={' '}
            <b>{show(miss.reduce((a, b) => a + b, 0) / 5, 2)}</b>
          </p>
        </>
      )}
      <Slider
        name={zh ? '旋钮' : 'Knob'}
        value={knob}
        min={1}
        max={5}
        step={1}
        onChange={setKnob}
      />
    </div>
  );
}

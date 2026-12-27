import { withReadyControls } from '../withReadyControls';
import { useState, useRef, useEffect } from 'react';
import Formula from './Formula';
import ArrayPairs from './ArrayPairs';
import { integer, useBoardState } from './useBoardState';
import type { Locale } from '../../lib/types';
import { Choice, Slider } from './kit';
import '../../styles/lessons.css';

import { temperatures as TEMPS, sales as SOLD } from '../../lib/lesson-drinks';
import Playback from './Playback';
import './drink-days.css';
const minus = (v: number) => String(v).replace('-', '−');

/** A whole row computed at once, place by place; and what a plain list does instead. */
function ArrayRows({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [knob, setKnob] = useState(3);
  const [plain, setPlain] = useState(0);
  const [col, setCol] = useState(1);
  const [at, setAt] = useState(0);
  const [revision, revise] = useState(0);
  useEffect(() => {
    const q = new URLSearchParams(location.search);
    if (q.get('view') === 'broadcast') setPlain(2);
  }, []);
  useBoardState('arrays', { at, plain, knob, col }, (s) => {
    if (integer(s.at, 4) && integer(s.col, 4) && integer(s.plain, 2) && integer(s.knob, 5, 1)) {
      setAt(s.at);
      setPlain(s.plain);
      setKnob(s.knob);
      setCol(s.col);
    }
  });
  const scrollRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const port = scrollRef.current;
    const button = port?.querySelector<HTMLButtonElement>('[aria-pressed="true"]');
    if (!port || !button) return;
    const cell = button.getBoundingClientRect(),
      rect = port.getBoundingClientRect();
    if (cell.left < rect.left + 3 || cell.right > rect.right - 3) {
      port.scrollLeft += cell.left - rect.left - port.clientWidth * 0.5 + cell.width * 0.5;
    }
  }, [at, plain]);
  const guess = TEMPS.map((t) => t * knob);
  const gap = guess.map((g, i) => g - SOLD[i]!);
  const miss = gap.map(Math.abs);
  const total = miss.reduce((sum, v) => sum + v, 0);
  const rows = [
    ['temps', TEMPS],
    [`temps * ${knob}`, guess],
    ['sold', SOLD],
    [`temps * ${knob} - sold`, gap],
    [`np.abs(temps * ${knob} - sold)`, miss],
  ] as const;
  return (
    <div className="knob day-array">
      <Choice
        name={zh ? '改变形状' : 'Change the shape'}
        options={[
          [0, zh ? 'NumPy 数组' : 'NumPy array'],
          [1, zh ? '普通列表' : 'Plain list'],
          [2, zh ? '广播 · 5 × 5' : 'Broadcast · 5 × 5'],
        ]}
        value={plain}
        onChange={setPlain}
      />
      {plain === 2 ? (
        <ArrayPairs
          knob={knob}
          locale={locale}
          guess={guess}
          row={at}
          col={col}
          select={(i, j) => {
            setAt(i);
            setCol(j);
          }}
        />
      ) : plain === 1 ? (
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
          <div className="array-thread" aria-hidden>
            {rows.map(([name, values], i) => (
              <span key={i}>
                <small>
                  {
                    [
                      zh ? '气温' : 'Temp',
                      zh ? '预测' : 'Guess',
                      zh ? '卖出' : 'Sold',
                      zh ? '相减' : 'Gap',
                      zh ? '绝对值' : 'Miss',
                    ][i]
                  }
                </small>
                <b key={at + '-' + name}>{minus(values[at]!)}</b>
              </span>
            ))}
          </div>
          <div className="knob-scroll" ref={scrollRef} tabIndex={0}>
            <table className="knob-array">
              <thead>
                <tr>
                  <th>{zh ? '位置' : 'Position'}</th>
                  {TEMPS.map((_, i) => (
                    <th key={i} scope="col" aria-current={i === at ? 'step' : undefined}>
                      [{i}]
                    </th>
                  ))}
                </tr>
              </thead>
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
                          onClick={() => {
                            revise((r) => r + 1);
                            setAt(i);
                          }}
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
          <div className="array-take" aria-live="polite">
            <small>{zh ? `位置 ${at}` : `Position ${at}`}</small>
            <Formula tex={String.raw`${TEMPS[at]}\times ${knob}=${guess[at]}`} />
            <Formula tex={String.raw`${guess[at]}-${SOLD[at]}=${gap[at]}`} />
            <Formula tex={String.raw`\lvert ${gap[at]}\rvert=${miss[at]}`} />
          </div>
          <div className="array-take array-mean">
            <code>.mean()</code>
            <Formula
              tex={String.raw`\dfrac{${miss.join('+')}}{5}=\dfrac{${total}}{5}=${total / 5}`}
            />
          </div>
          <Playback
            revision={revision}
            at={at}
            last={4}
            delay={2250}
            locale={locale}
            seek={setAt}
            nextLabel={zh ? '下一列' : 'Next column'}
            names={TEMPS.map((_, i) => (zh ? '位置 ' + i : 'Position ' + i))}
          />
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

export default withReadyControls(ArrayRows);

import { withReadyControls } from '../withReadyControls';
import { useState, type CSSProperties } from 'react';
import Formula from './Formula';
import { temperatures, sales, drinkLoop, drinkCode } from '../../lib/lesson-drinks';
import { integer, useBoardState } from './useBoardState';
import type { Locale } from '../../lib/types';
import { Choice, Slider } from './kit';
import { MeterCup, PyTrace } from './DrinkDays';
import Playback from './Playback';
import '../../styles/lessons.css';

/** A day can be inspected directly or reached by executing the loop. */
function TotalStack({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [knob, setKnob] = useState(3);
  const [inside, setInside] = useState(false);
  const [turn, setTurn] = useState(0);
  const [edit, setEdit] = useState(0);
  useBoardState('loop', { turn, inside, knob }, (s) => {
    if (integer(s.turn, sales.length) && typeof s.inside === 'boolean' && integer(s.knob, 5, 1)) {
      setTurn(s.turn);
      setInside(s.inside);
      setKnob(s.knob);
    }
  });
  const { rows, current, total, previous, all, kept, largest } = drinkLoop(knob, inside, turn);
  const left = inside ? 0 : previous;
  const line = drinkCode(knob, inside);
  const target = current ? (100 * (left + current.miss / 2)) / all : 0;
  const start = (turn - 0.5) * 20;
  const elbow = Math.sign(target - start) * Math.min(18, Math.abs(target - start) * 5);
  const day = (i: number) => (zh ? `第 ${i + 1} 天` : `Day ${i + 1}`);
  const missed = (i: number) => `|${knob} × ${temperatures[i]} − ${sales[i]}|`;
  const stepNames = [zh ? '开始之前' : 'Before the loop', ...rows.map((r) => day(r.i))];
  const measure = zh
    ? `累计差 ${total} 杯，五天合计差 ${all} 杯`
    : `Running total ${total} cups. All five misses add up to ${all}.`;
  return (
    <div className="knob day-loop">
      <Choice
        name={zh ? 'total = 0 写在哪里' : 'Where total = 0 goes'}
        options={[
          [0, zh ? 'total = 0 在循环上面' : 'total = 0 above the loop'],
          [1, zh ? 'total = 0 在循环里面' : 'total = 0 inside the loop'],
        ]}
        value={inside ? 1 : 0}
        onChange={(v) => {
          if (Boolean(v) !== inside) {
            setInside(v === 1);
            setTurn(0);
          }
        }}
      />
      <div className="loop-display">
        <div
          className="drink-shelf"
          role="group"
          aria-label={zh ? '每天猜错几杯？' : 'By how many cups did each prediction miss?'}
        >
          {rows.map(({ i, miss }) => (
            <button
              key={i}
              type="button"
              aria-pressed={i === turn - 1}
              data-glass={i}
              data-discarded={inside && i < turn - 1}
              aria-label={day(i) + ' · ' + missed(i) + (i < turn ? ' = ' + miss : '')}
              onClick={() => {
                setEdit((e) => e + 1);
                setTurn(i + 1);
              }}
            >
              <MeterCup value={i < turn ? miss : undefined} title={day(i)} limit={largest} />
              <small>{missed(i)}</small>
            </button>
          ))}
        </div>
        <div className="loop-link" aria-hidden>
          {current && (
            <svg
              viewBox="0 0 1000 40"
              preserveAspectRatio="none"
              key={turn + ':' + inside + ':' + knob}
            >
              <path
                d={`M${start * 10} 0V6Q${start * 10} 18 ${start * 10 + elbow} 18H${target * 10 - elbow}Q${target * 10} 18 ${target * 10} 26V39`}
                vectorEffect="non-scaling-stroke"
              />
            </svg>
          )}
        </div>
        <div className="loop-total" role="img" aria-label={measure}>
          {kept.map(({ i, miss }) => (
            <span
              key={i}
              data-glass={i}
              data-active={i === turn - 1}
              style={{ '--share': (100 * miss) / all + '%' } as CSSProperties}
            >
              {miss / all > 0.068 ? miss : ''}
            </span>
          ))}
          {turn === 0 && <small>{zh ? 'total 从零开始' : 'Start with an empty total'}</small>}
        </div>
        <p className="loop-reckon" aria-live="polite">
          {current ? (
            <>
              <span>
                {day(turn - 1)} ·{' '}
                <Formula
                  tex={String.raw`\lvert ${knob}\times ${temperatures[current.i]}-${sales[current.i]}\rvert=${current.miss}`}
                />
              </span>
              <b>
                {inside && turn > 1 ? <s>{previous}</s> : null}{' '}
                <Formula tex={String.raw`${left}+${current.miss}=${total}`} />{' '}
                {zh ? '杯' : total === 1 ? 'cup' : 'cups'}
              </b>
            </>
          ) : (
            <span>
              {zh
                ? '每个杯子记录一天的预测差，液面越高，差得越多。选一天，或按“再转一圈”。'
                : 'Each cup measures one day’s error. The bigger the miss, the higher it fills. Pick a day or press “One more turn”.'}
            </span>
          )}
        </p>
      </div>
      <PyTrace locale={locale} lines={line} active={turn ? 3 : 0} changed={inside ? 1 : 0} />
      <div className="loop-caption">
        {turn === 0
          ? inside
            ? zh
              ? '看第 2 行。每换一天，前一天的累计值就被清零。'
              : 'Look at line 2. Each new day erases the previous total.'
            : zh
              ? '第 1 行只运行一次。从第 2 行开始，下面缩进的两行每天各运行一次。'
              : 'Line 1 runs once. Each day, line 2 sends Python through the two indented lines.'
          : turn === rows.length
            ? inside
              ? zh
                ? `清零了五次，前四天的差都没了，只剩最后一天的 ${total} 杯。`
                : `After five resets, the first four misses are gone. Now only the last day is left, ${total} ${total === 1 ? 'cup' : 'cups'}.`
              : zh
                ? `五天的平均差为 ${total} ÷ 5 = ${total / 5} 杯。`
                : `Average miss over all five days = ${total} ÷ 5 = ${total / 5} cups.`
            : inside && turn > 1
              ? zh
                ? `第 2 行把 ${previous} 清为 0，再加上当天的差。`
                : `Line 2 cleared ${previous} to zero before adding today’s miss.`
              : zh
                ? `i = ${turn - 1}。第 3 行算出当天差了 ${current!.miss} 杯，第 4 行把它加到累计值上。`
                : `i = ${turn - 1}. Line 3 finds a miss of ${current!.miss} ${current!.miss === 1 ? 'cup' : 'cups'}. Line 4 adds it to the total.`}
      </div>
      <Playback
        revision={edit}
        reset
        key={String(inside)}
        at={turn}
        last={rows.length}
        locale={locale}
        names={stepNames}
        counter={`${turn} / ${rows.length}`}
        nextLabel={zh ? '再转一圈' : 'One more turn'}
        seek={setTurn}
        delay={2300}
      />
      <Slider
        name={zh ? '旋钮 knob' : 'knob'}
        value={knob}
        min={1}
        max={5}
        step={1}
        onChange={setKnob}
      />
    </div>
  );
}

export default withReadyControls(TotalStack);

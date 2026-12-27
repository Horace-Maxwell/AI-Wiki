import { withReadyControls } from './withReadyControls';
import { useState, useEffect } from 'react';
import { Play, Pause, StepForward, RotateCcw, Undo2 } from 'lucide-react';
import { turn, averageMiss, guess, days, snapDial, type DialStep } from '../lib/one-knob';
import { turnOptions } from '../lib/drink-fit';
import { show } from '../lib/lesson-math';
import type { Locale } from '../lib/types';
import SalesChart, { DayErrors } from './lesson/SalesChart';
import '../styles/lessons.css';
import Formula, { texNumber } from './lesson/Formula';
import { useLocaleCarry } from './studio/useLocaleCarry';

function OneKnob({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [interval, tune] = useState<DialStep>(0.1);
  const fine = interval === 0.01;
  const places = fine ? 2 : 1;
  const [path, setPath] = useState([2]);
  const [day, select] = useState(2);
  const [auto, play] = useState(false);
  // The initial server render shows the chart. Accept playback only once
  // React has attached the controls, even on a slow first visit.
  const [ready, setReady] = useState(false);
  useEffect(() => setReady(true), []);
  const k = path.at(-1)!;
  const next = turn(k, interval);
  const selected = days[day]!;
  const diff = guess(k, selected.temp) - selected.cups;
  useLocaleCarry(
    'drink-line',
    () => ({ path, day, interval }),
    (v) => {
      if (!v || typeof v !== 'object') return;
      const p = v as { interval: DialStep; path: number[]; day: number };
      if (
        (p.interval !== 0.1 && p.interval !== 0.01) ||
        !Number.isInteger(p.day) ||
        p.day < 0 ||
        p.day >= days.length ||
        !Array.isArray(p.path) ||
        p.path.length < 1 ||
        p.path.length > 401 ||
        !p.path.every(
          (x, i) =>
            Number.isFinite(x) &&
            x >= 0 &&
            x <= 4 &&
            snapDial(x, p.interval) === x &&
            (!i || turn(p.path[i - 1]!, p.interval) === x),
        )
      )
        return;
      play(false);
      tune(p.interval);
      setPath(p.path);
      select(p.day);
    },
  );
  const done = next === k;
  useEffect(() => {
    if (!auto || done) return;
    const timer = setTimeout(
      () => {
        setPath((prev) => [...prev, next]);
        if (next === turn(next, interval)) play(false);
      },
      fine && Math.abs(next - 3) > 0.1 ? 95 : 380,
    );
    return () => clearTimeout(timer);
  }, [auto, k, next, done, interval, fine]);
  useEffect(() => {
    if (!auto) return;
    const pause = () => {
      if (document.hidden) play(false);
    };
    document.addEventListener('visibilitychange', pause);
    return () => document.removeEventListener('visibilitychange', pause);
  }, [auto]);
  const change = (values: number[]) => {
    play(false);
    setPath(values);
  };
  const miss = averageMiss(k).toFixed(places);
  return (
    <div className="knob math-view sales-view learn-first">
      <div className="dial-controls">
        <label>
          <span>
            {zh ? '每度几杯' : 'Cups per degree'} <b>{k.toFixed(places)}</b>
          </span>
          <input
            type="range"
            min={0}
            max={4}
            step={interval}
            value={k}
            aria-label={zh ? '旋钮，每度几杯' : 'Knob, cups per degree'}
            onChange={(e) => change([Number(e.target.value)])}
          />
        </label>
        <div className="dial-grid" role="group" aria-label={zh ? '每次调多少' : 'Step size'}>
          <span>{zh ? '步长' : 'Step size'}</span>
          {([0.1, 0.01] as const).map((s) => (
            <button
              key={s}
              type="button"
              aria-pressed={s === interval}
              onClick={() => {
                if (s !== interval) {
                  tune(s);
                  change([snapDial(k, s)]);
                }
              }}
            >
              {s}
            </button>
          ))}
        </div>
        <p className="dial-goal" aria-hidden="true">
          <span>{zh ? '平均差' : 'Average miss'}</span>
          <b>
            {miss} {zh ? '杯' : 'cups'}
          </b>
        </p>
      </div>
      <SalesChart locale={locale} w={k} day={day} select={select} />
      <div className="sales-controls">
        <div className="dial-work">
          <span>{zh ? '第 ' + (day + 1) + ' 天' : 'Day ' + (day + 1)}</span>
          <Formula
            tex={String.raw`\lvert ${texNumber(guess(k, selected.temp))}-${selected.cups}\rvert=${texNumber(Math.abs(diff))}`}
          />
          <span>
            {Math.abs(diff) < 1e-8
              ? zh
                ? '刚刚好'
                : 'Exact'
              : diff < 0
                ? zh
                  ? '少备'
                  : 'Short'
                : zh
                  ? '多备'
                  : 'Extra'}
          </span>
        </div>

        <div className="sales-actions">
          <button
            className="is-main"
            type="button"
            disabled={!ready || done}
            onClick={() => {
              if (auto) return play(false);
              setPath((prev) => [...prev, next]);
              play(next !== turn(next, interval));
            }}
          >
            {auto ? <Pause /> : <Play />}
            {auto ? (zh ? '暂停' : 'Pause') : zh ? '让电脑自己拧' : 'Let the computer turn it'}
          </button>
          <button type="button" disabled={!ready || done} onClick={() => change([...path, next])}>
            <StepForward />
            {zh ? '走一步' : 'Step'}
          </button>
          <button
            type="button"
            disabled={path.length <= 1}
            onClick={() => change(path.slice(0, -1))}
          >
            <Undo2 />
            {zh ? '退一步' : 'Back'}
          </button>
          <button
            type="button"
            onClick={() => {
              tune(0.1);
              change([2]);
              select(2);
            }}
          >
            <RotateCcw />
            {zh ? '重新开始' : 'Start over'}
          </button>
        </div>
      </div>
      <div className="sale-result">
        <div className="knob-score">
          {zh ? '平均差' : 'Average miss'} <b>{miss}</b>
          {zh ? ' 杯' : ' cups'}
        </div>
        <span>
          {zh ? '明天 28 °C，预计卖' : 'Tomorrow at 28 °C'} <b>{show(guess(k, 28))}</b>
          {zh ? ' 杯' : ' cups'}
        </span>
      </div>
      <div className="turn-trace">
        {turnOptions(k, interval).map((row, i) => (
          <div key={i} data-next={row.knob === next}>
            <span>
              {[zh ? '左边' : 'Left', zh ? '现在' : 'Now', zh ? '右边' : 'Right'][i]} ·{' '}
              {row.knob < 0 || row.knob > 4 ? '—' : row.knob.toFixed(places)}
            </span>
            <strong>
              {row.knob < 0 || row.knob > 4
                ? zh
                  ? '到边了'
                  : 'Limit'
                : row.miss.toFixed(places) + (zh ? ' 杯' : ' cups')}
            </strong>
          </div>
        ))}
      </div>
      <p className="knob-note" role="status" aria-live={auto ? 'off' : 'polite'}>
        {done
          ? fine
            ? zh
              ? '步长 0.01 时，左右都没法再降低平均差。和 3.00 比较，五天里有哪几天更准？'
              : 'With steps of 0.01, neither neighbor helps. Compared with 3.00, which days got closer?'
            : zh
              ? '现在向两边各调 0.1 都不会更准。把步长改成 0.01，再试一次。'
              : 'Neither neighbor wins at 0.1. Switch to 0.01 and try again.'
          : zh
            ? '高亮的一格平均差最小。点“走一步”就把旋钮调到那里。'
            : 'The highlight marks the smallest average miss. Step moves the dial there.'}
      </p>
      <div className="dial-paper">
        <span>{zh ? '每天差几杯' : 'Five daily misses'}</span>
        <div className="dial-sum">
          {days.map((d, i) => (
            <span key={d.temp} data-day={i === day}>
              {i !== 0 && ' + '}
              <b>{texNumber(Math.abs(guess(k, d.temp) - d.cups))}</b>
            </span>
          ))}
          <span>
            {' '}
            = <strong>{texNumber(averageMiss(k) * 5)}</strong>
          </span>
        </div>
        <Formula
          tex={String.raw`\displaystyle \frac{${texNumber(averageMiss(k) * 5)}}{5}=${texNumber(averageMiss(k))}`}
        />
      </div>

      <DayErrors w={k} day={day} select={select} locale={locale} />
    </div>
  );
}

export default withReadyControls(OneKnob);

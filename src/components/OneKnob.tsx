import { useState, useEffect } from 'react';
import { Play, Pause, StepForward, RotateCcw, Undo2 } from 'lucide-react';
import { turn, averageMiss, guess } from '../lib/one-knob';
import { turnOptions } from '../lib/drink-fit';
import { show } from '../lib/lesson-math';
import type { Locale } from '../lib/types';
import SalesChart, { DayErrors } from './lesson/SalesChart';
import '../styles/lessons.css';

export default function OneKnob({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [path, setPath] = useState([2]);
  const [day, select] = useState(2);
  const [auto, play] = useState(false);
  const k = path.at(-1)!;
  const next = turn(k);
  const done = next === k;
  useEffect(() => {
    if (!auto || done) return;
    const timer = setTimeout(() => {
      setPath((prev) => [...prev, next]);
      if (next === turn(next)) play(false);
    }, 320);
    return () => clearTimeout(timer);
  }, [auto, k, next, done]);
  const change = (values: number[]) => {
    play(false);
    setPath(values);
  };
  const miss = averageMiss(k).toFixed(1);
  return (
    <div className="knob math-view sales-view">
      <SalesChart locale={locale} w={k} day={day} select={select} />
      <div className="sales-controls">
        <label>
          <span>
            {zh ? '旋钮' : 'Knob'} <b>{k.toFixed(1)}</b>
          </span>
          <input
            type="range"
            min={0}
            max={4}
            step={0.1}
            value={k}
            onChange={(e) => change([Number(e.target.value)])}
          />
        </label>
        <div className="sales-actions">
          <button className="is-main" type="button" disabled={done} onClick={() => play(!auto)}>
            {auto ? <Pause /> : <Play />}
            {auto ? (zh ? '暂停' : 'Pause') : zh ? '让电脑自己拧' : 'Let the computer turn it'}
          </button>
          <button type="button" disabled={done} onClick={() => change([...path, next])}>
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
        {turnOptions(k).map((row, i) => (
          <div key={i} data-next={row.knob === next}>
            <span>
              {[zh ? '左边' : 'Left', zh ? '现在' : 'Now', zh ? '右边' : 'Right'][i]} ·{' '}
              {show(row.knob, 1)}
            </span>
            <strong>
              {row.miss.toFixed(1)}
              {zh ? ' 杯' : ' cups'}
            </strong>
          </div>
        ))}
      </div>
      <div className="knob-note" role="status">
        {done
          ? zh
            ? '往左或往右拧 0.1 都不会更准，电脑停在这里。'
            : 'Neither direction makes the miss smaller, so the computer stops here.'
          : zh
            ? '每拧一步，电脑就比较这三个平均差。下一步选高亮的一格。'
            : 'Each step compares three average misses. The highlighted one wins the next turn.'}
      </div>
      <DayErrors w={k} day={day} select={select} locale={locale} />
    </div>
  );
}

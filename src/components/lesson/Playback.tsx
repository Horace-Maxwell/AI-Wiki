import { useEffect, useState } from 'react';
import { ArrowLeft, ArrowRight, Pause, Play, RotateCcw } from 'lucide-react';
import type { Locale } from '../../lib/types';

/** Playback follows the same state as a manual step. Changing inputs while
 * paused reuses the selected time and unmounting cancels the next update. */
export default function Playback({
  locale,
  at,
  last,
  seek,
  nextLabel,
  previousLabel,
  delay = 3100,
  names,
  sliderLabel,
  counter,
  revision,
  reset = false,
}: {
  locale: Locale;
  at: number;
  last: number;
  seek: (n: number) => void;
  nextLabel?: string;
  previousLabel?: string;
  delay?: number;
  names?: string[];
  sliderLabel?: string;
  counter?: string;
  revision?: number | string;
  reset?: boolean;
}) {
  const zh = locale === 'zh';
  const [auto, play] = useState(false);
  useEffect(() => play(false), [revision]);
  const jump = (n: number) => {
    play(false);
    seek(n);
  };
  useEffect(() => {
    if (!auto) return;
    if (at >= last) {
      play(false);
      return;
    }
    const pause = () => {
      if (document.hidden) play(false);
    };
    document.addEventListener('visibilitychange', pause);
    const id = window.setTimeout(() => {
      seek(at + 1);
      if (at + 1 === last) play(false);
    }, delay);
    return () => {
      window.clearTimeout(id);
      document.removeEventListener('visibilitychange', pause);
    };
  }, [at, last, auto, delay, seek]);
  const action = auto ? (zh ? '暂停' : 'Pause') : zh ? '播放步骤' : 'Play steps';
  return (
    <div className="pycell-bar motion-strip">
      <button
        className="is-main"
        type="button"
        disabled={!last}
        title={action}
        aria-label={action}
        onClick={() => {
          if (at === last) seek(0);
          play(!auto);
        }}
      >
        {auto ? <Pause size={16} fill="currentColor" /> : <Play size={16} fill="currentColor" />}
      </button>
      <button
        type="button"
        disabled={!at}
        onClick={() => jump(at - 1)}
        aria-label={previousLabel ?? (zh ? '上一步' : 'Back')}
      >
        <ArrowLeft size={18} />
      </button>
      {reset && at !== last && (
        <button
          type="button"
          disabled={!at}
          aria-label={zh ? '重新开始' : 'Start over'}
          title={zh ? '重新开始' : 'Start over'}
          onClick={() => jump(0)}
        >
          <RotateCcw size={17} />
        </button>
      )}
      {last <= 10 && last > 0 ? (
        <div
          className="motion-timeline"
          role="group"
          aria-label={zh ? '选择步骤' : 'Choose a step'}
        >
          {Array.from({ length: last + 1 }, (_, i) => (
            <button
              type="button"
              key={i}
              title={names?.[i]}
              aria-label={names?.[i] ?? (zh ? `第 ${i + 1} 步` : `Step ${i + 1}`)}
              aria-pressed={i === at}
              data-past={i < at}
              onClick={() => jump(i)}
            >
              <i />
            </button>
          ))}
        </div>
      ) : (
        <input
          type="range"
          min="0"
          disabled={!last}
          max={last}
          value={at}
          onChange={(e) => jump(+e.target.value)}
          aria-label={sliderLabel ?? (zh ? '选择步骤' : 'Choose a step')}
        />
      )}
      <span>{counter ?? `${at + 1} / ${last + 1}`}</span>
      <button
        type="button"
        className="is-main"
        disabled={!last}
        onClick={() => jump(at === last ? 0 : at + 1)}
      >
        {at === last ? (
          <>
            <RotateCcw size={16} />
            {zh ? '从头再看' : 'Start over'}
          </>
        ) : (
          <>
            {nextLabel ?? (zh ? '下一步' : 'Next step')}
            <ArrowRight size={16} />
          </>
        )}
      </button>
    </div>
  );
}

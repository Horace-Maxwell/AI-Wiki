import { useEffect, useRef, type CSSProperties } from 'react';
import { Check, ChevronLeft, ChevronRight, Pause, Play, RotateCcw } from 'lucide-react';
import '../../styles/experiment-steps.css';

export interface TourStep {
  names: string[];
  at: number;
  go: (step: number) => void;
  zh: boolean;
}
type PlayProps = TourStep & {
  playing: boolean;
  play: (p: boolean) => void;
  duration?: number;
  scrub?: string;
  zeroBased?: boolean;
};
export function Milestones({ names, at, go, zh }: TourStep) {
  const line = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const node = line.current?.children[at] as HTMLElement;
    const wrap = line.current;
    if (node && wrap)
      wrap.scrollLeft = Math.max(0, node.offsetLeft - (wrap.clientWidth - node.offsetWidth) / 2);
  }, [at]);
  return (
    <div
      className="lab-phases"
      role="group"
      aria-label={zh ? '步骤' : 'Steps'}
      ref={line}
      style={{ '--n': names.length } as CSSProperties}
      onKeyDown={(e) => {
        const n = ['ArrowRight', 'ArrowLeft', 'Home', 'End'].indexOf(e.key);
        if (n === -1) return;
        const next = Math.max(
          0,
          Math.min(names.length - 1, [at + 1, at - 1, 0, names.length - 1][n]!),
        );
        e.preventDefault();
        go(next);
        (line.current?.children[next] as HTMLButtonElement)?.focus({ preventScroll: true });
      }}
    >
      {names.map((name, i) => (
        <button
          type="button"
          key={i}
          aria-label={`${i + 1}. ${name}`}
          aria-pressed={i === at}
          data-done={i < at}
          tabIndex={i === at ? 0 : -1}
          onClick={() => go(i)}
        >
          <span>{i + 1}</span>
          <b>{name}</b>
          {i < at && <Check size={17} />}
        </button>
      ))}
    </div>
  );
}
export function Playback({
  names,
  at,
  go,
  playing,
  play,
  zh,
  scrub,
  zeroBased = false,
  duration = 4500,
}: PlayProps) {
  const origin = zeroBased ? 0 : 1;
  const reset = zeroBased
    ? zh
      ? '回到起点'
      : 'Return to the start'
    : zh
      ? '返回第一步'
      : 'Return to step 1';
  const actions = useRef({ go, play });
  useEffect(() => {
    actions.current = { go, play };
  });
  const last = at === names.length - 1;
  useEffect(() => {
    if (!playing) return;
    const stop = () => {
      if (document.hidden) actions.current.play(false);
    };
    const timer = setTimeout(() => {
      if (last || document.hidden) {
        actions.current.play(false);
        return;
      }
      actions.current.go(at + 1);
      if (at + 2 === names.length) actions.current.play(false);
    }, duration);
    document.addEventListener('visibilitychange', stop);
    return () => {
      document.removeEventListener('visibilitychange', stop);
      clearTimeout(timer);
    };
  }, [at, playing, names.length, duration, last]);
  const toggle = playing
    ? zh
      ? '暂停讲解'
      : 'Pause walkthrough'
    : zh
      ? '播放讲解'
      : 'Play walkthrough';
  const jump = (i: number) => {
    play(false);
    go(i);
  };
  const next = zh ? '下一步' : 'Next',
    back = zh ? '上一步' : 'Back';
  return (
    <div className="lab-transport" role="group" aria-label={zh ? '播放控制' : 'Playback'}>
      <button
        className="lab-play"
        type="button"
        aria-label={toggle}
        title={toggle}
        onClick={() => {
          if (!playing && last) go(0);
          play(!playing);
        }}
      >
        {playing ? <Pause fill="currentColor" /> : <Play fill="currentColor" />}
      </button>
      <button
        type="button"
        aria-label={back}
        disabled={at === 0}
        title={back}
        onClick={() => jump(at - 1)}
      >
        <ChevronLeft />
      </button>
      <button
        type="button"
        aria-label={next}
        disabled={last}
        title={next}
        onClick={() => jump(at + 1)}
      >
        <ChevronRight />
      </button>
      {scrub ? (
        <input
          type="range"
          className="lab-scrub"
          aria-label={scrub}
          min={origin}
          value={at + origin}
          max={names.length - 1 + origin}
          step={1}
          onChange={(e) => jump(e.currentTarget.valueAsNumber - origin)}
        />
      ) : (
        <div className="lab-rail" style={{ '--at': at, '--n': names.length } as CSSProperties}>
          {names.map((s, i) => (
            <button
              type="button"
              key={i}
              aria-label={(zh ? '跳到' : 'Go to ') + (i + 1) + ' · ' + s}
              title={s}
              aria-pressed={i === at}
              data-done={i < at}
              onClick={() => jump(i)}
            >
              <span />
            </button>
          ))}
        </div>
      )}
      <strong>
        {at + origin} / {names.length - 1 + origin}
      </strong>
      <button type="button" title={reset} aria-label={reset} onClick={() => jump(0)}>
        <RotateCcw />
      </button>
    </div>
  );
}

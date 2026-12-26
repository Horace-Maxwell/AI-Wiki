import { useEffect, useRef, useState } from 'react';

/** Interpolate the independent quantity. Redraw dependent values using
 * their real functions at every frame, including a mid-flight reversal. */
export function useMotionValue(target: number, duration = 410, logarithmic = false) {
  const [display, set] = useState(target);
  const value = useRef(target);
  useEffect(() => {
    if (value.current === target) return;
    const from = value.current;
    const prefers = window.matchMedia('(prefers-reduced-motion: reduce)');
    let frame = 0;
    const update = (n: number) => {
      value.current = n;
      set(n);
    };
    const finish = () => {
      cancelAnimationFrame(frame);
      update(target);
    };
    if (prefers.matches || duration <= 0 || document.hidden) {
      finish();
      return;
    }
    const begin = performance.now();
    function anim(t: number) {
      const r = Math.max(0, (t - begin) / duration);
      if (r >= 1) {
        finish();
        return;
      }
      const u = r * r * (3 - 2 * r);
      update(
        logarithmic && from > 0 && target > 0
          ? from * Math.pow(target / from, u)
          : from + (target - from) * u,
      );
      frame = requestAnimationFrame(anim);
    }
    frame = requestAnimationFrame(anim);
    prefers.addEventListener('change', finish);
    document.addEventListener('visibilitychange', finish);
    return () => {
      cancelAnimationFrame(frame);
      prefers.removeEventListener('change', finish);
      document.removeEventListener('visibilitychange', finish);
    };
  }, [target, duration, logarithmic]);
  return display;
}

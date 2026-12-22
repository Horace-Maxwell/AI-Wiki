import { useState, type PointerEvent, type ReactNode } from 'react';
import type { Locale } from '../lib/types';

/**
 * A picture that can be pressed anywhere, by pointer or by keyboard.
 * Positions are fractions of the width and height, measured from the top left.
 */
export default function Plane({
  locale,
  width,
  height,
  steps,
  className,
  label,
  onPress,
  drag = false,
  children,
}: {
  locale: Locale;
  width: number;
  height: number;
  /** Arrow-key steps across and down. */
  steps: readonly [number, number];
  className: string;
  label: string;
  onPress: (x: number, y: number) => void;
  /** Keep pressing while the pointer moves with the button held down. */
  drag?: boolean;
  children: ReactNode;
}) {
  const [at, setAt] = useState([Math.floor(steps[0] / 2), Math.floor(steps[1] / 2)] as const);
  const [keys, setKeys] = useState(false);
  const [held, setHeld] = useState(false);
  const x = (at[0] + 0.5) / steps[0];
  const y = (at[1] + 0.5) / steps[1];
  const point = (e: PointerEvent<SVGSVGElement> | React.MouseEvent<SVGSVGElement>) => {
    const b = e.currentTarget.getBoundingClientRect();
    const inside = (v: number) => Math.min(0.9999, Math.max(0, v));
    onPress(inside((e.clientX - b.left) / b.width), inside((e.clientY - b.top) / b.height));
  };
  const size = Math.max(width, height);
  return (
    <svg
      viewBox={`0 0 ${width} ${height}`}
      className={`${className} ex-press ${drag ? 'is-drag' : ''}`}
      role="application"
      tabIndex={0}
      aria-label={`${label}${locale === 'zh' ? '。方向键移动，回车键点击。' : '. Arrow keys move, Enter presses.'}`}
      onClick={(e) => {
        if (!drag) point(e);
      }}
      onPointerDown={(e) => {
        setKeys(false);
        if (!drag) return;
        setHeld(true);
        point(e);
      }}
      onPointerMove={(e) => {
        if (held) point(e);
      }}
      onPointerUp={() => setHeld(false)}
      onPointerLeave={() => setHeld(false)}
      onPointerCancel={() => setHeld(false)}
      onBlur={() => setKeys(false)}
      onKeyDown={(e) => {
        const way = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[
          e.key
        ];
        if (!way && e.key !== 'Enter' && e.key !== ' ') return;
        e.preventDefault();
        setKeys(true);
        if (!way) return onPress(x, y);
        setAt([
          Math.min(steps[0] - 1, Math.max(0, at[0] + way[0]!)),
          Math.min(steps[1] - 1, Math.max(0, at[1] + way[1]!)),
        ]);
      }}
    >
      {children}
      {keys && (
        <circle
          className="ex-key"
          cx={x * width}
          cy={y * height}
          r={size * 0.026}
          fill="none"
          stroke="var(--yellow)"
          strokeWidth={size * 0.009}
        />
      )}
    </svg>
  );
}

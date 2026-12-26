import { useEffect, useRef, useState, type ComponentType, type ReactNode } from 'react';
import { ChevronLeft, ChevronRight, type LucideProps } from 'lucide-react';
import type { Locale } from '../../lib/types';

export type Step = { id: string; icon: ComponentType<LucideProps>; en: string; zh: string };
export function useStep(steps: Step[], initial = 0) {
  const [index, setIndex] = useState(initial);
  const rail = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const sync = () => {
      const id = new URL(location.href).searchParams.get('step');
      const i = steps.findIndex((s) => s.id === id);
      setIndex(i < 0 ? initial : i);
    };
    sync();
    window.addEventListener('popstate', sync);
    return () => window.removeEventListener('popstate', sync);
  }, [steps, initial]);
  function go(i: number, scroll = false) {
    if (i < 0 || i >= steps.length) return;
    const url = new URL(location.href);
    url.searchParams.set('step', steps[i]!.id);
    url.hash = '';
    if (url.href !== location.href) history.pushState(null, '', url);
    setIndex(i);
    if (scroll) {
      rail.current?.querySelectorAll('button')[i]?.focus({ preventScroll: true });
      rail.current?.scrollIntoView({ block: 'start' });
    }
  }
  return { index, go, steps, rail };
}
export type Sequence = ReturnType<typeof useStep>;

export function Steps({ sequence, locale }: { sequence: Sequence; locale: Locale }) {
  const { steps, rail, go, index } = sequence;
  return (
    <div
      className="studio-steps"
      ref={rail}
      role="group"
      aria-label={locale === 'zh' ? '选择步骤' : 'Choose a step'}
    >
      {steps.map(({ id, icon: Icon, ...step }, i) => (
        <button
          type="button"
          key={id}
          data-step={id}
          aria-pressed={index === i}
          onClick={() => go(i)}
        >
          <Icon aria-hidden="true" strokeWidth={1.7} />
          <span>
            {i + 1} <b>{step[locale]}</b>
          </span>
        </button>
      ))}
    </div>
  );
}

export function StepLinks({
  sequence,
  locale,
  end,
}: {
  sequence: Sequence;
  locale: Locale;
  end?: ReactNode;
}) {
  const { steps, index, go } = sequence;
  const prev = steps[index - 1],
    next = steps[index + 1];
  return (
    <div className="studio-next">
      {prev ? (
        <button onClick={() => go(index - 1, true)}>
          <ChevronLeft size={19} />
          {index} {prev[locale]}
        </button>
      ) : (
        <span />
      )}
      {next ? (
        <button onClick={() => go(index + 1, true)}>
          {locale === 'zh' ? '下一步' : 'Next'} · {index + 2} {next[locale]}
          <ChevronRight size={19} />
        </button>
      ) : (
        end
      )}
    </div>
  );
}

export function Switches({
  items,
  index,
  change,
  label,
}: {
  items: string[];
  index: number;
  change: (n: number) => void;
  label: string;
}) {
  return (
    <div className="studio-switch" role="group" aria-label={label}>
      {items.map((item, i) => (
        <button type="button" aria-pressed={index === i} onClick={() => change(i)} key={item}>
          {item}
        </button>
      ))}
    </div>
  );
}

export function VisualBar({ fraction, warm = false }: { fraction: number; warm?: boolean }) {
  return (
    <span className="studio-bar" data-warm={warm} aria-hidden="true">
      <span
        style={{ width: Number((Math.max(0, Math.min(fraction, 1)) * 100).toFixed(3)) + '%' }}
      />
    </span>
  );
}
export const pct = (p: number) =>
  p > 0 && p < 0.001 ? '<0.1%' : p < 1 && p > 0.999 ? '>99.9%' : (100 * p).toFixed(1) + '%';
export const fine = (n: number) =>
  Math.abs(n) > 0 && Math.abs(n) < 0.0001 ? n.toExponential(3) : String(Number(n.toFixed(6)));

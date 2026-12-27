import { useMemo } from 'react';
import type { ReadingGuide } from '../../lib/reading-guide';
import { catExample } from '../../lib/demo-calculations';
import { demoNote } from '../../lib/demo-notes';
import { galleryMath } from '../../lib/gallery-math';
import DemoCharts from '../studio/DemoCharts';
import { MathLine } from '../studio/MathLine';
import '../../styles/demo-charts.css';

/** Same calculation as the gallery, with its own state. Changing this
 * example cannot change an in-progress run in the full studio. */
export default function SmallExperiment({
  data,
  step,
  go,
}: {
  data: ReadingGuide;
  step: number;
  go: (n: number) => void;
}) {
  const { id, end, quantity } = data.demo!;
  const cats = useMemo(catExample, []);
  const zh = data.locale === 'zh';
  const offset = ['train-gpt', 'memory', 'optimizers', 'generate'].includes(id) ? 0 : 1;
  return (
    <>
      <p className="rg-hint">
        {zh
          ? '这是独立的小例子。这里的操作不会改动正文实验。'
          : 'This smaller example runs separately. Your work on the main experiment stays in place.'}
      </p>
      <div className="demo-stage">
        <div className="demo-frames">
          <DemoCharts id={id} at={step} cats={cats} zh={zh} />
        </div>
        <label className="rg-scrub">
          {quantity} {step + offset} / {end + offset}
          <input
            type="range"
            min={0}
            max={end}
            step={1}
            value={step}
            aria-label={quantity}
            aria-valuetext={String(step + offset)}
            onChange={(e) => go(e.currentTarget.valueAsNumber)}
          />
        </label>
      </div>
      <p aria-live="polite" className="rg-note">
        {demoNote(id, step, zh, cats)}
      </p>
      {galleryMath(id, step, cats).map((line, i) => (
        <MathLine
          compact
          key={i}
          zh={zh}
          label={line[data.locale]}
          rule={line.rule}
          value={line.value}
        />
      ))}
    </>
  );
}

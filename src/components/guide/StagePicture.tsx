import { useLayoutEffect, useRef, useState } from 'react';
import { StudyDiagram } from '../studio/StudyDiagram';
import type { Example } from '../../lib/study-frames';

export default function StagePicture({
  trace,
  phase,
  zh,
}: {
  trace: { id: Example; n: number };
  phase: number;
  zh: boolean;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const [compact, toggle] = useState(false);
  useLayoutEffect(() => {
    const wrap = ref.current!;
    const measure = () => toggle(wrap.clientWidth < 535);
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(wrap);
    return () => observer.disconnect();
  }, []);
  return (
    <div ref={ref} className="rg-graph rg-study-img">
      <StudyDiagram {...trace} zh={zh} compact={compact} phase={phase} />
    </div>
  );
}

import { useEffect, useState } from 'react';
import { ArrowRight, ChevronLeft, ChevronRight } from 'lucide-react';
import {
  areas,
  miniQuestions,
  questionById,
  type ExperimentId,
  type MiniQuestion,
} from '../../data/experiments';
import type { Locale } from '../../lib/types';
import LiveExample from './LiveExample';

const defaults = miniQuestions.filter((q) => q.area === 1);
function Picture({ id }: { id: ExperimentId }) {
  const blue = 'var(--blue)',
    orange = 'var(--orange)',
    ink = 'var(--ink)',
    paper = 'var(--paper)';
  const path = (d: string, c = ink, w = 2.5) => (
    <path
      d={d}
      stroke={c}
      strokeWidth={w}
      fill="none"
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  );
  const circ = (x: number, y: number, c = paper, r = 8) => (
    <circle cx={x} cy={y} r={r} stroke={ink} fill={c} strokeWidth="2.2" />
  );
  const blocks = (i: number, j: number, k = 0) =>
    Array.from({ length: i * j }, (_, n) => (
      <rect
        key={n}
        x={60 - i * 9 + (n % i) * 18}
        y={37 - j * 9 + Math.floor(n / i) * 18}
        width={14}
        height={14}
        rx={2}
        fill={n === k ? orange : blue}
        opacity={n === k ? 1 : 0.3 + (0.65 * (n % 3)) / 2}
      />
    ));
  const icon = () => {
    switch (id) {
      case 'network':
        return (
          <>
            {path('M13 11L57 23 13 37 57 52 13 63M13 11L57 52M13 63L57 23 104 36 57 52', blue, 2)}
            {circ(13, 11)}
            {circ(13, 37)}
            {circ(13, 63)}
            {circ(57, 23, 'var(--blue-mid)', 9)}
            {circ(57, 52, 'var(--blue-mid)', 9)}
            {circ(104, 36, 'var(--blue-mid)', 10)}
          </>
        );
      case 'overshoot':
      case 'slope':
      case 'momentum':
      case 'control':
        return (
          <>
            {path('M8 7V65H114', ink, 1.7)}
            {path('M16 9 Q62 115 107 9', blue, 3.6)}
            {path('M24 24L83 52 54 61', orange, 2)}
            {circ(24, 24, orange, 4)}
            {circ(83, 52, orange, 4)}
            {circ(54, 61, orange, 4)}
          </>
        );
      case 'tree':
      case 'route':
      case 'base':
      case 'tool':
        return (
          <>
            {path('M60 11L28 36V61M60 11L92 36V61')}
            {circ(60, 11, 'var(--blue-mid)', 9)}
            {circ(28, 36, paper, 7)}
            {circ(92, 36, paper, 7)}
            {circ(28, 61, 'var(--blue-mid)', 9)}
            {circ(92, 61, orange, 9)}
          </>
        );
      case 'fit':
      case 'distance':
      case 'forecast':
      case 'budget':
        return (
          <>
            {path('M10 7V65H114', ink, 1.7)}
            {path('M17 57C33 16 48 62 64 32S95 33 109 11', blue, 3)}
            {[0, 1, 2, 3, 4].map((i) => (
              <circle
                key={i}
                cx={24 + i * 18}
                cy={[31, 41, 22, 12, 34][i]}
                r="4"
                fill={paper}
                stroke={blue}
                strokeWidth="2.2"
              />
            ))}
            {path('M60 47l7 7m0-7-7 7M93 6l7 7m0-7-7 7M88 42l7 7m0-7-7 7', orange, 2.7)}
          </>
        );
      case 'sample-wave':
      case 'memory':
      case 'attention':
      case 'smooth':
        return (
          <>
            {path('M5 36H115', ink, 1.5)}
            {path('M5 36Q19 -15 33 36T61 36T89 36T115 36', blue, 3)}
            {circ(19, 11, orange, 4)}
            {circ(47, 61, orange, 4)}
            {circ(75, 11, orange, 4)}
          </>
        );
      case 'boxes':
        return (
          <>
            <rect
              x={15}
              y={12}
              width={56}
              height={38}
              stroke={blue}
              fill="var(--blue-soft)"
              strokeWidth={3}
            />
            <rect
              x={43}
              y={20}
              width={56}
              height={38}
              stroke={orange}
              fill="none"
              strokeWidth={3}
            />
          </>
        );
      case 'loop':
        return (
          <>
            {path('M34 14L9 37 34 60M86 14L111 37 86 60', blue, 4)}
            {path('M71 10L49 64', orange, 4)}
          </>
        );
      case 'edge':
      case 'matrix':
      case 'noise':
      case 'gene':
      case 'cache':
        return <>{blocks(5, 3, id === 'edge' ? 6 : 2)}</>;
      default:
        return (
          <>
            {[4, 2, 5, 3, 1].map((v, i) => (
              <rect
                key={i}
                x={12 + 21 * i}
                y={63 - v * 11}
                height={v * 11}
                width={14}
                rx={2}
                fill={i === 2 ? orange : blue}
              />
            ))}
            {path('M6 66H116', ink, 1.6)}
          </>
        );
    }
  };
  return (
    <svg aria-hidden="true" viewBox="0 0 120 74">
      {icon()}
    </svg>
  );
}

export default function QuestionExplorer({ locale }: { locale: Locale }) {
  const zh = locale === 'zh';
  const [area, filter] = useState(1);
  const [active, pick] = useState(defaults[0]!);
  const [offset, move] = useState(0);
  function select(q: MiniQuestion, group: number = area, remember = true) {
    filter(group);
    pick(q);
    if (remember) {
      const url = new URL(location.href);
      url.searchParams.set('try', q.id);
      url.hash = 'explore';
      history.replaceState(null, '', url);
    }
  }
  useEffect(() => {
    const sync = () => {
      const id = new URLSearchParams(location.search).get('try') as ExperimentId;
      const item = questionById.get(id);
      if (item) select(item, item.area, false);
    };
    sync();
    window.addEventListener('popstate', sync);
    return () => window.removeEventListener('popstate', sync);
  }, []);
  const list =
    area < 0
      ? miniQuestions.slice(offset, offset + 4)
      : miniQuestions.filter((q) => q.area === area);
  const id = active.id;
  return (
    <div className="question-explorer">
      <div className="question-filter" role="group" aria-label={zh ? '问题领域' : 'Subject'}>
        {[{ zh: '全部', en: 'All' }, ...areas].map((item, i) => (
          <button
            type="button"
            key={i}
            aria-pressed={area === i - 1}
            onClick={() => {
              move(0);
              select(
                miniQuestions.find((q) => i === 0 || q.area === i - 1)!,
                i - 1,
              );
            }}
          >
            {item[locale]}
          </button>
        ))}
      </div>
      <div className="question-body">
        <div className="question-menu">
          <div
            className="question-picks"
            role="group"
            aria-label={zh ? '选个问题' : 'Choose a question'}
          >
            {list.map((q) => (
              <button type="button" key={q.id} aria-pressed={q.id === id} onClick={() => select(q)}>
                <Picture id={q.id} />
                <span>{q.title[locale]}</span>
                <ArrowRight size={24} aria-hidden="true" />
              </button>
            ))}
          </div>
          {area < 0 && (
            <div className="question-pager">
              <button
                aria-label={zh ? '上一组' : 'Previous four'}
                disabled={!offset}
                onClick={() => {
                  move(offset - 4);
                  select(miniQuestions[offset - 4]!);
                }}
              >
                <ChevronLeft size={19} />
              </button>
              {offset + 1}–{offset + list.length} / {miniQuestions.length}
              <button
                aria-label={zh ? '下一组' : 'Next four'}
                disabled={offset + 4 >= miniQuestions.length}
                onClick={() => {
                  move(offset + 4);
                  select(miniQuestions[offset + 4]!);
                }}
              >
                <ChevronRight size={19} />
              </button>
            </div>
          )}
        </div>
        <LiveExample key={id} locale={locale} active={active} />
      </div>
    </div>
  );
}

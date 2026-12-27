import { withReadyControls } from '../withReadyControls';
import { useEffect, useRef, useState, type CSSProperties, type KeyboardEvent } from 'react';
import {
  ArrowRight,
  BookOpen,
  CodeXml,
  Expand,
  Network,
  Pause,
  Play,
  RotateCcw,
  X,
} from 'lucide-react';
import type { MiniQuestion } from '../../data/experiments';
import { formatNumber } from '../../lib/kv-lab';
import { MathLine } from './MathLine';
import { studyEquations, exampleQuantity } from '../../lib/study-equations';
import { isExample, isGridValue, studyFrames } from '../../lib/study-frames';
import type { Locale } from '../../lib/types';
import ExampleCode, { type Snapshot } from './ExampleCode';
import { StudyDiagram } from './StudyDiagram';
import '../../styles/questions.css';
import '../../styles/study-lab.css';

interface Props {
  active: MiniQuestion;
  locale: Locale;
  study: { title: string; action: string; verb: string; paper: string };
}
const numeric = /(−?\d+(?:,\d{3})*(?:\.\d+)?%?)/g;
function marked(text: string) {
  return text.split(numeric).map((word, i) => (i % 2 ? <strong key={i}>{word}</strong> : word));
}
function Trace({
  active,
  locale,
  expanded,
  state,
  adjust,
  reset,
  seek,
  toggle,
  enlarge,
}: Pick<Props, 'active' | 'locale'> & {
  expanded: boolean;
  state: { n: number; phase: number; playing: boolean };
  adjust: (v: number) => void;
  reset: () => void;
  seek: (phase: number) => void;
  toggle: () => void;
  enlarge: () => void;
}) {
  const { id, min, max, step, control } = active;
  const { n, phase, playing } = state;
  const zh = locale === 'zh';
  const instrument = useRef<HTMLElement>(null);
  const [narrow, setNarrow] = useState(false);
  const [edit, editValue] = useState<string | null>(null);
  useEffect(() => {
    const el = instrument.current;
    if (!el) return;
    const measure = () => setNarrow(el.clientWidth < 664);
    measure();
    const obs = new ResizeObserver(measure);
    obs.observe(el);
    return () => obs.disconnect();
  }, []);
  if (!isExample(id)) throw Error('Unknown study example');
  const { title, labels, steps, result } = studyFrames(id, n, locale);
  const name = expanded ? 'expanded-knob' : 'example-knob';
  const shown = id === 'cache' ? formatNumber(2 ** n) : String(n);
  const play = playing
    ? zh
      ? '暂停'
      : 'Pause'
    : phase === 3
      ? zh
        ? '重播步骤'
        : 'Replay steps'
      : zh
        ? '播放步骤'
        : 'Play steps';
  const key = (e: KeyboardEvent<HTMLDivElement>) => {
    if (['ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(e.key)) {
      e.preventDefault();
      const i =
        e.key === 'Home'
          ? 0
          : e.key === 'End'
            ? 3
            : Math.min(3, Math.max(0, phase + (e.key === 'ArrowRight' ? 1 : -1)));
      seek(i);
      e.currentTarget.querySelectorAll('button')[i]?.focus({ preventScroll: true });
    }
  };
  const commit = () => {
    if (edit !== null && edit.trim() && isGridValue(Number(edit), min, max, step))
      adjust(Number(edit));
    editValue(null);
  };
  const label = control[locale];
  const frame = steps[phase]!;
  const help = zh ? '输入范围' : 'Range';
  return (
    <>
      <figure
        className="trace-board"
        data-id={id}
        data-phase={phase}
        data-state={playing ? 'playing' : 'paused'}
        ref={instrument}
      >
        <figcaption>
          <span>{title}</span>
          <button
            aria-label={
              expanded ? (zh ? '关闭图解' : 'Close diagram') : zh ? '放大图解' : 'Enlarge diagram'
            }
            type="button"
            onClick={enlarge}
            title={expanded ? (zh ? '关闭' : 'Close') : zh ? '放大' : 'Enlarge'}
          >
            {expanded ? <X size={20} /> : <Expand size={19} />}
          </button>
          <button
            type="button"
            aria-label={zh ? '重置这个例子' : 'Reset this example'}
            onClick={() => {
              editValue(null);
              reset();
            }}
          >
            <RotateCcw size={18} />
            <span>{zh ? '重置' : 'Reset'}</span>
          </button>
        </figcaption>
        <div className="trace-scene">
          <StudyDiagram id={id} phase={phase} n={n} zh={zh} compact={narrow} />
        </div>
        <div className="trace-controls">
          <button
            className="trace-play"
            type="button"
            aria-label={play}
            title={play}
            onClick={toggle}
          >
            {playing ? (
              <Pause size={23} fill="currentColor" />
            ) : phase === 3 ? (
              <RotateCcw size={22} />
            ) : (
              <Play size={22} fill="currentColor" />
            )}
          </button>
          <div
            className="trace-steps"
            role="group"
            aria-label={zh ? '演示步骤' : 'Walkthrough steps'}
            onKeyDown={key}
            style={{ '--done': (phase / 3) * 100 + '%' } as CSSProperties}
          >
            {labels.map((label, i) => (
              <button
                key={i}
                aria-current={phase === i ? 'step' : undefined}
                className={i < phase ? 'past' : ''}
                type="button"
                onClick={() => seek(i)}
              >
                <i />
                {label}
              </button>
            ))}
          </div>
        </div>
      </figure>
      <div className="trace-adjust">
        <label htmlFor={name}>
          {label}
          {id === 'network' && <em> w</em>}
        </label>
        <input
          id={name}
          type="range"
          value={n}
          min={min}
          max={max}
          step={step}
          onChange={(e) => {
            editValue(null);
            adjust(e.currentTarget.valueAsNumber);
          }}
          aria-valuetext={shown}
          style={{ '--at': ((n - min) * 100) / (max - min) + '%' } as CSSProperties}
        />
        {id === 'cache' ? (
          <output htmlFor={name}>{shown}</output>
        ) : (
          <input
            className="trace-entry"
            type="number"
            step={step}
            min={min}
            max={max}
            value={edit ?? n}
            onBlur={commit}
            onKeyDown={(e) => {
              if (e.key === 'Enter') e.currentTarget.blur();
              if (e.key === 'Escape' && edit !== null) {
                e.preventDefault();
                editValue(null);
              }
            }}
            onChange={(e) => {
              const v = e.currentTarget.value;
              editValue(v);
              if (v !== '' && isGridValue(+v, min, max, step)) adjust(+v);
            }}
            aria-label={label + (zh ? '数值' : ' value')}
            title={`${help} ${min} … ${max} · ${step}`}
          />
        )}
      </div>
      {edit !== null && (!edit.trim() || !isGridValue(+edit, min, max, step)) && (
        <small className="trace-error" role="status">
          {zh
            ? `请输入 ${min} 到 ${max} 之间的值，步长 ${step}。`
            : `Use a value from ${min} to ${max} in steps of ${step}.`}
        </small>
      )}
      <div className="trace-note" aria-live="polite" aria-atomic="true">
        <p className="trace-result">{marked(result)}</p>
        <p className="trace-explain">
          <b>{labels[phase]}</b>
          {frame}
        </p>
      </div>
      <MathLine
        zh={zh}
        label={
          phase === 3 && (id === 'attention' || id === 'sample')
            ? exampleQuantity(id, zh)
            : labels[phase]!
        }
        compact
        {...studyEquations(id, n)[phase]!}
      />
    </>
  );
}

function StudyLab({ active, locale, study }: Props) {
  const zh = locale === 'zh';
  const { initial, id, min, max, step } = active;
  const [n, setN] = useState(initial),
    [phase, setPhase] = useState(0),
    [playing, play] = useState(false);
  const [example, open] = useState<Snapshot>();
  const [full, setFull] = useState(false);
  const [showCode, setShowCode] = useState(false);
  const dialog = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const read = () => {
      const query = new URLSearchParams(location.search);
      const num = query.get('value'),
        v = Number(num);
      const i = Number(query.get('frame')) - 1;
      setN(num?.trim() && isGridValue(v, min, max, step) ? v : initial);
      setPhase(Number.isInteger(i) && i >= 0 && i < 4 ? i : 0);
      play(false);
    };
    read();
    window.addEventListener('popstate', read);
    return () => window.removeEventListener('popstate', read);
  }, [initial, min, max, step]);
  function update(next: number, value: number) {
    setPhase(next);
    setN(value);
    const url = new URL(location.href);
    if (next === 0) url.searchParams.delete('frame');
    else url.searchParams.set('frame', String(next + 1));
    if (value === initial) url.searchParams.delete('value');
    else url.searchParams.set('value', String(value));
    try {
      history.replaceState(history.state, '', url);
    } catch {
      /* A standalone file can still use the lesson. */
    }
  }
  useEffect(() => {
    if (!playing || phase === 3) return;
    const id = window.setTimeout(() => {
      update(phase + 1, n);
      if (phase === 2) play(false);
    }, 4350);
    const stop = () => {
      if (document.hidden) play(false);
    };
    document.addEventListener('visibilitychange', stop);
    return () => {
      window.clearTimeout(id);
      document.removeEventListener('visibilitychange', stop);
    };
  }, [phase, playing, n, initial]);
  if (!isExample(id)) throw Error('Missing lesson trace');
  const sequence = studyFrames(id, n, locale);
  const trace = (expanded: boolean) => (
    <Trace
      active={active}
      locale={locale}
      expanded={expanded}
      state={{ n, phase, playing }}
      adjust={(v) => {
        play(false);
        update(phase, v);
      }}
      reset={() => {
        play(false);
        update(0, initial);
      }}
      seek={(i) => {
        play(false);
        update(i, n);
      }}
      toggle={() => {
        if (phase === 3) update(0, n);
        play(!playing);
      }}
      enlarge={() => {
        play(false);
        if (expanded) dialog.current?.close();
        else {
          setFull(true);
          dialog.current?.showModal();
        }
      }}
    />
  );
  return (
    <div className="study-lab">
      <h2>{study.title}</h2>
      {trace(false)}
      <div className="trace-actions">
        <button
          type="button"
          onClick={() => {
            play(false);
            if (!example) open({ n, copy: 1 });
            setShowCode(!showCode);
          }}
          aria-expanded={showCode}
        >
          <CodeXml size={23} />
          {zh ? '用 Python 试试' : 'Try it in code'} <ArrowRight size={19} />
        </button>
        <a href={`/${locale}/${study.action}`}>
          <Network size={21} />
          {study.verb} <ArrowRight size={19} />
        </a>
        <a href={`/${locale}/papers/${study.paper}/`}>
          <BookOpen size={21} />
          {zh ? '读论文' : 'Read the paper'}
          <ArrowRight size={19} />
        </a>
      </div>
      {example && (
        <div hidden={!showCode}>
          <ExampleCode
            active={active}
            locale={locale}
            example={example}
            replace={() => open({ n, copy: example.copy + 1 })}
          />
        </div>
      )}
      <p className="trace-try">
        <strong>{zh ? '再试一次' : 'Try this'}</strong> {sequence.verify}
      </p>
      <details className="trace-transcript">
        <summary>{zh ? '查看全部四步计算' : 'See all four calculations'}</summary>
        <ol>
          {sequence.steps.map((line, i) => (
            <li key={i}>
              <strong>{sequence.labels[i]}</strong>
              <p>{line}</p>
            </li>
          ))}
        </ol>
      </details>
      <dialog
        aria-label={study.title}
        className="trace-full"
        ref={dialog}
        onClose={() => {
          play(false);
          setFull(false);
        }}
      >
        {full && trace(true)}
      </dialog>
    </div>
  );
}

export default withReadyControls(StudyLab);

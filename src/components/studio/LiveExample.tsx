import { useRef, useState } from 'react';
import { ArrowRight, CodeXml, Expand, RotateCcw, X } from 'lucide-react';
import { type MiniQuestion } from '../../data/experiments';
import type { Locale } from '../../lib/types';
import { formatNumber } from '../../lib/kv-lab';
import { MathLine } from './MathLine';
import { exampleEquation, exampleQuantity } from '../../lib/study-equations';
import { MiniCaption, QuestionPlot } from './QuestionPlots';
import ExampleCode, { type Snapshot } from './ExampleCode';
import '../../styles/questions.css';

const kinds: Record<string, [string, string]> = {
  learn: ['lesson', '课程'],
  wiki: ['article', '文章'],
  labs: ['lab', '实验'],
  explainers: ['explainer', '图解'],
  projects: ['project', '项目'],
  papers: ['paper guide', '论文导读'],
};
export default function LiveExample({ locale, active }: { locale: Locale; active: MiniQuestion }) {
  const zh = locale === 'zh';
  const [value, adjust] = useState(active.initial);
  const [full, setFull] = useState(false);
  const [example, open] = useState<Snapshot>();
  const dialog = useRef<HTMLDialogElement>(null);
  const { min, max, step, initial, id, control, topic, destination } = active;
  const title = active.title[locale];
  const [kind] = destination.split('/');
  const label = kinds[kind!]!;
  const shown = id === 'cache' ? formatNumber(2 ** value) : String(value);
  const codeButton = (
    <button
      type="button"
      onClick={() => open(example ? undefined : { n: value, copy: 1 })}
      aria-expanded={!!example}
    >
      <CodeXml size={21} />
      {zh ? '用 Python 试试' : 'Try Python'}
    </button>
  );
  const controls = (expanded: boolean) => {
    const name = expanded ? 'expanded-knob' : 'example-knob';
    return (
      <>
        <div className="question-knob">
          <label htmlFor={name}>{control[locale]}</label>
          <input
            id={name}
            type="range"
            min={min}
            max={max}
            step={step}
            value={value}
            onChange={(event) => adjust(+event.target.value)}
            aria-valuetext={shown}
          />
          <output htmlFor={name}>{shown}</output>
          <button
            type="button"
            aria-label={zh ? '重置这个例子' : 'Reset this example'}
            title={zh ? '重置' : 'Reset'}
            onClick={() => adjust(initial)}
          >
            <RotateCcw size={17} />
          </button>
          {!expanded && (
            <button
              type="button"
              aria-label={zh ? '放大图解' : 'Enlarge diagram'}
              title={zh ? '放大图解' : 'Enlarge diagram'}
              onClick={() => {
                setFull(true);
                dialog.current?.showModal();
              }}
            >
              <Expand size={18} />
            </button>
          )}
        </div>
        <p className="question-answer" aria-live="polite">
          <MiniCaption id={id} n={value} zh={zh} />
        </p>
        <MathLine zh={zh} compact label={exampleQuantity(id, zh)} {...exampleEquation(id, value)} />
      </>
    );
  };
  const picture = <QuestionPlot id={id} n={value} zh={zh} />;
  return (
    <>
      <div className="question-demo">
        <h3>{title}</h3>
        <div className="question-art">{picture}</div>
        {controls(false)}
        <div className="question-options">
          <a href={`/${locale}/${destination}${destination.includes('?') ? '' : '/'}`}>
            {zh ? `打开${label[1]}` : `Open ${label[0]}`} <ArrowRight size={18} />
          </a>
          {codeButton}
          {destination !== 'wiki/' + topic && (
            <a className="question-article" href={`/${locale}/wiki/${topic}/`}>
              {zh ? '查百科' : 'Read the theory'}
            </a>
          )}
        </div>
        <dialog
          className="question-full"
          ref={dialog}
          aria-label={title}
          onClose={() => setFull(false)}
        >
          <div>
            <header>
              <b>{title}</b>
              <button
                type="button"
                onClick={() => dialog.current?.close()}
                aria-label={zh ? '关闭图解' : 'Close diagram'}
              >
                <X size={23} />
              </button>
            </header>
            <div className="expanded-picture" role="region" aria-label={title} tabIndex={0}>
              {full && picture}
            </div>
            {full && controls(true)}
          </div>
        </dialog>
      </div>
      {example && (
        <ExampleCode
          active={active}
          locale={locale}
          example={example}
          replace={() => open({ n: value, copy: example.copy + 1 })}
        />
      )}
    </>
  );
}

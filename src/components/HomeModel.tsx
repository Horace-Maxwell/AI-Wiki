import { useEffect, useRef, useState } from 'react';
import { Pause, Play, RotateCcw, PencilLine, Check, X } from 'lucide-react';
import { homePrediction, type HomePrediction } from '../lib/home-prediction';
import type { Locale } from '../lib/types';
import { useMini } from './lesson/useMini';

const copy = {
  en: {
    label: 'Next-token playground',
    ask: 'Pick the next token',
    write: 'Let it write',
    stop: 'Stop',
    again: 'Start over',
    loading: 'Loading the model…',
    failed: 'The model could not load. Reload the page to try again.',
    full: 'This preview stops at 40 pieces.',
    joins: 'continues the last word',
    note: 'The five choices share 100% after filtering. This small model learned from English articles here and can make things up.',
    text: 'Text so far',
    edit: 'Change the prompt',
    use: 'Use text',
    close: 'Cancel',
    input: 'Type a short English phrase',
    invalid: 'Use English letters, numbers or punctuation, up to 32 tokens.',
    inspect: 'Inspect layer',
    layer: 'Layer',
    hint: 'Color shows attention in the first head. Open a layer to inspect its numbers.',
    end: 'The diagram shows the last seven pieces.',
    prompt: 'Prompt',
  },
  zh: {
    label: '动手猜下一个词元',
    ask: '选一个词元接着写',
    write: '让它自己写',
    stop: '停下',
    again: '重新开始',
    loading: '正在加载模型……',
    failed: '模型加载失败，请刷新页面再试。',
    full: '演示最多写到 40 个词元。',
    joins: '接在上一个词后面',
    note: '图中五个候选按筛选后的比例合计为 100%。这个小模型只读过本站的英文文章，可能编造内容。',
    text: '目前的文字',
    edit: '改写开头',
    use: '用这句话',
    close: '取消',
    input: '输入一小段英文',
    invalid: '请输入英文、数字或英文标点，最多 32 个词元。',
    inspect: '查看第几层的计算',
    layer: '第',
    hint: '颜色深浅表示第一个注意力头的权重。点开一层就能查看具体数字。',
    end: '图中展示最后七个词元。',
    prompt: '开头',
  },
};

const LIMIT = 40;

function LayerStack({ matrix, cx }: { matrix: number[][]; cx: number }) {
  const cell = 108 / matrix.length;
  return (
    <g strokeLinejoin="round">
      {[30, 15, 0].map((dy) => (
        <g key={dy} transform={`matrix(1 0 -.79 .69 ${cx - 11} ${61 + dy})`}>
          <rect width="108" height="108" rx="1.5" fill="var(--paper)" />
          {matrix.map((row, i) =>
            row.map((value, j) => (
              <rect
                key={i + '-' + j}
                x={j * cell}
                y={i * cell}
                width={cell}
                height={cell}
                fill="var(--blue)"
                opacity={value ? (0.09 + Math.sqrt(value) * 0.91) * (dy ? 0.42 : 1) : 0}
                stroke="none"
              />
            )),
          )}
          {matrix.slice(1).map((_, i) => {
            const v = (i + 1) * cell;
            return (
              <path
                key={i}
                d={`M0 ${v}h108M${v} 0v108`}
                stroke="var(--blue)"
                opacity=".6"
                strokeWidth="1"
              />
            );
          })}
          <rect
            width="108"
            height="108"
            rx="1.5"
            fill="none"
            stroke="var(--blue-strong)"
            strokeWidth="1.8"
          />
        </g>
      ))}
    </g>
  );
}

function PredictionDiagram({ sample, locale }: { sample: HomePrediction; locale: Locale }) {
  const t = copy[locale];
  const last = sample.pieces.slice(-7);
  const labels = sample.layers.map((_, i) =>
    locale === 'zh' ? `第 ${i + 1} 层` : `Layer ${i + 1}`,
  );
  return (
    <div className="model-stage">
      <div className="model-tokens" aria-hidden="true">
        {last.map((part, i) => (
          <span lang="en" key={i} title={part}>
            {part.trim() || '␣'}
          </span>
        ))}
      </div>
      <svg className="model-circuit" viewBox="0 0 760 210" aria-hidden="true">
        <g fill="none" stroke="var(--blue)" strokeWidth="1.35">
          {last.map((_, i) => {
            const x = 6 + ((i + 0.5) * 600) / last.length;
            return (
              <path key={i} d={`M${x} 0 C${x} ${20 + i * 2} ${123 + i * 3} 18 ${123 + i * 3} 61`} />
            );
          })}
          {[191, 395].map((x) => (
            <path key={x} strokeWidth="2.6" d={`M${x} 115h27m-7-7 7 7-7 7`} />
          ))}
        </g>
        {sample.layers.map((matrix, i) => (
          <LayerStack key={i} matrix={matrix} cx={103 + i * 204} />
        ))}
        {sample.guesses.map(({ text, p }, i) => {
          const y = 27 + 35 * i;
          return (
            <g key={i} className="stage-guess">
              <path
                d={`M${588 - i * 7} ${83 + i * 12} C625 ${83 + i * 12} 605 ${y} 643 ${y}`}
                stroke="var(--blue)"
                fill="none"
                strokeDasharray="3 4"
                opacity={i ? 0.48 : 1}
                strokeWidth={1.2 + 2 * p}
              />
              <rect
                x="644"
                y={y - 14}
                width="111"
                height="28"
                rx="6"
                fill="var(--paper)"
                stroke={i ? 'var(--line-strong)' : 'var(--blue)'}
                strokeWidth="1.35"
              />
              <text
                x="699"
                y={y + 6}
                fontSize={text.length > 10 ? 13 : 17}
                textAnchor="middle"
                fill="var(--ink)"
                fontWeight={i ? 500 : 700}
              >
                {text.trim().slice(0, 12) || '␣'}
              </text>
            </g>
          );
        })}
      </svg>
      <div className="stage-links">
        {labels.map((label, i) => (
          <a
            key={label}
            aria-label={`${t.inspect} · ${label}`}
            title={t.hint}
            href={`/${locale}/explainers/transformer/?ids=${sample.ids.join('.')}&layer=${i + 1}&k=5`}
          >
            <span>{label}</span>
          </a>
        ))}
      </div>
    </div>
  );
}

export default function HomeModel({ locale, first }: { locale: Locale; first: HomePrediction }) {
  const t = copy[locale];
  const [sample, setSample] = useState(first);
  const [writing, setWriting] = useState(false);
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState('');
  const [invalid, setInvalid] = useState(false);
  const [queued, setQueued] = useState<number>();
  const input = useRef<HTMLInputElement>(null);
  const { model, failed } = useMini();
  const full = sample.pieces.length >= LIMIT;
  const sentence = sample.pieces.join('');
  const add = (piece: number) => {
    if (!model || full) return;
    const next = homePrediction(model, [...sample.ids, piece]);
    if (next) setSample(next);
  };

  useEffect(() => {
    if (editing) input.current?.select();
  }, [editing]);
  useEffect(() => {
    if (queued !== undefined && model) {
      add(queued);
      setQueued(undefined);
    }
  }, [queued, model]);
  useEffect(() => {
    if (!writing || !model) return;
    if (full) {
      setWriting(false);
      return;
    }
    const timer = window.setTimeout(() => {
      let left = Math.random();
      add((sample.guesses.find((g) => (left -= g.p) < 0) ?? sample.guesses[0]!).id);
    }, 610);
    return () => window.clearTimeout(timer);
  }, [writing, sample, model, full]);
  const reset = () => {
    setQueued(undefined);
    setSample(first);
    setWriting(false);
    setEditing(false);
    setInvalid(false);
  };
  return (
    <div className="home-model">
      <div className="model-actions">
        <h2>{t.label}</h2>
        <button type="button" onClick={reset}>
          <RotateCcw size={16} />
          {t.again}
        </button>
      </div>
      <div className="model-plot">
        {editing ? (
          <form
            className="model-edit"
            onSubmit={(event) => {
              event.preventDefault();
              const clean = draft.toLowerCase().replace(/\s+/g, ' ');
              if (!model) return;
              const ids = model.encode(clean);
              if (
                !clean.trim() ||
                !ids.length ||
                ids.length > 32 ||
                ids.map((id) => model.token(id)).join('') !== clean
              ) {
                setInvalid(true);
                return;
              }
              setSample(homePrediction(model, ids)!);
              setEditing(false);
            }}
          >
            <label htmlFor="model-prompt">{t.input}</label>
            <input
              id="model-prompt"
              ref={input}
              autoComplete="off"
              spellCheck={false}
              value={draft}
              maxLength={140}
              onChange={(event) => {
                setInvalid(false);
                setDraft(event.target.value);
              }}
              onKeyDown={(event) => {
                if (event.key === 'Escape') setEditing(false);
              }}
            />
            <button className="button primary" disabled={!model}>
              <Check size={16} />
              {t.use}
            </button>
            <button className="button" type="button" onClick={() => setEditing(false)}>
              <X size={16} />
              {t.close}
            </button>
            {invalid && <p role="alert">{t.invalid}</p>}
          </form>
        ) : (
          <button
            className="model-edit-trigger"
            title={t.edit}
            type="button"
            aria-label={t.edit}
            onClick={() => {
              setWriting(false);
              setDraft(sentence);
              setInvalid(false);
              setEditing(true);
            }}
          >
            <PencilLine size={17} />
          </button>
        )}
        {!editing && <PredictionDiagram sample={sample} locale={locale} />}
        <p
          hidden={editing}
          className={`home-model-text ${sample === first ? 'home-initial' : ''}`}
          aria-label={t.text}
          aria-live={writing ? 'off' : 'polite'}
          lang="en"
        >
          {sentence}
        </p>
      </div>
      <div className="model-actions">
        <h3>{full ? t.full : t.ask}</h3>
        <button
          type="button"
          disabled={full || failed || editing}
          onClick={() => setWriting(!writing)}
        >
          {writing ? (
            <Pause size={15} fill="currentColor" />
          ) : (
            <Play size={15} fill="currentColor" />
          )}
          {writing ? t.stop : t.write}
        </button>
      </div>
      <ol>
        {sample.guesses.map(({ id, text, p }, i) => (
          <li key={i}>
            <button
              type="button"
              disabled={full || failed || editing}
              onClick={() => {
                setWriting(false);
                if (model) add(id);
                else setQueued(id);
              }}
              title={text.startsWith(' ') ? text : `${text} · ${t.joins}`}
            >
              <span lang="en">
                {text.startsWith(' ')
                  ? text.trim() || '␣'
                  : /[a-z0-9]/.test(text)
                    ? `…${text}`
                    : text}
              </span>
              <span>{(p * 100).toFixed(1)}%</span>
              <span className="home-model-bar">
                <b style={{ width: `${Number((p * 100).toFixed(3))}%` }} />
              </span>
            </button>
          </li>
        ))}
      </ol>
      {failed ? (
        <p role="alert">{t.failed}</p>
      ) : (
        (writing || queued !== undefined) && !model && <p role="status">{t.loading}</p>
      )}
      <details className="model-notes">
        <summary>{locale === 'zh' ? '这张图怎么看？' : 'How to read this'}</summary>
        <p>
          {t.hint} {t.note} {t.end}
        </p>
      </details>
    </div>
  );
}

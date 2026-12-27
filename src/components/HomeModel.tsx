import { withReadyControls } from './withReadyControls';
import { useEffect, useRef, useState } from 'react';
import { Pause, Play, RotateCcw, PencilLine, Check, X } from 'lucide-react';
import { homePrediction, type HomePrediction } from '../lib/home-prediction';
import type { Locale } from '../lib/types';
import ModelLayers from './ModelLayers';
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
    hint: 'Each stack is one layer. From the top down, its four sheets show four attention heads. A brighter, taller tile means a larger attention weight. Open a layer to see the numbers.',
    end: 'The squares cover the last seven tokens at most. A word can span several tokens. Earlier tokens still count.',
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
    hint: '每叠代表一层，从上到下是四个注意力头。方块越亮、越高，注意力权重越大。点一层查看具体数字。',
    end: '每个网格最多画出最后七个词元。一个单词可能要拆成几个词元，更早的词元仍然参与计算。',
    prompt: '开头',
  },
};

const LIMIT = 40;

function HomeModel({ locale, first }: { locale: Locale; first: HomePrediction }) {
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
    <div className="home-model" data-writing={writing}>
      <div className="model-actions">
        <h2>{t.label}</h2>
        <button type="button" onClick={reset} aria-label={t.again}>
          <RotateCcw size={18} />
          {locale === 'en' ? 'Reset' : '重置'}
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
        {!editing && (
          <ModelLayers sample={sample} locale={locale} hint={t.hint} inspect={t.inspect} />
        )}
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
        <div className="native-tokens">
          {sample.ids.map((id, i) => (
            <code key={i} lang="en">
              {sample.pieces[i]!.replaceAll(' ', '␣')} <small>{id}</small>
            </code>
          ))}
        </div>
      </details>
    </div>
  );
}

export default withReadyControls(HomeModel);

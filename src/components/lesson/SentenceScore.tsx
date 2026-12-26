import { useMemo, useState, useRef } from 'react';
import { useLocaleCarry } from '../studio/useLocaleCarry';
import { ArrowRight, ArrowUpRight, Check, Info } from 'lucide-react';
import type { Locale } from '../../lib/types';
import { examples, inspectSentence, type Sentence } from '../../lib/score-tokens';
import type { MiniTransformer } from '../../lib/mini-transformer';
import { useMini } from './useMini';
import Formula, { texProbability, texNumber } from './Formula';
import { Choice } from './kit';
import './sentence-score.css';

const piece = (text: string) => text.replaceAll(' ', '␣');
const percent = (p: number) =>
  p === 0
    ? '0%'
    : p < 0.0001
      ? '<0.01%'
      : p < 1 && p > 0.9999
        ? '>99.99%'
        : (100 * p).toFixed(2) + '%';

function Scored({
  model,
  result,
  locale,
  position,
  select,
}: {
  position: number;
  select: (i: number) => void;
  model: MiniTransformer;
  result: Sentence;
  locale: Locale;
}) {
  const zh = locale === 'zh';
  const { rows, summary, tokens, ids } = result;
  const index = Math.min(position, rows.length - 1);
  const tape = useRef<HTMLDivElement>(null);
  const row = rows[index]!;
  const hit = row.target === row.best;
  const visible = ids.slice(0, index + 1);
  const { worst, best, mean, correct, geometric, perplexity } = summary;
  const peak = Math.max(1, rows[worst]!.loss);
  const pick = (i: number) => {
    select(i);
    const parent = tape.current;
    const el = parent?.children[i] as HTMLElement | undefined;
    if (parent && el) {
      const y = el.getBoundingClientRect().top - parent.getBoundingClientRect().top;
      if (y < 0 || y + el.offsetHeight > parent.clientHeight) parent.scrollTop += y - 6;
    }
  };
  return (
    <>
      <div className="score-guide">
        <strong>{zh ? '每个词块的损失' : 'Loss by token'}</strong>
        <span>
          {zh
            ? '柱子越高，模型给真实词块的概率越低。'
            : 'Taller bars mean lower probability on the observed token.'}
        </span>
      </div>
      <div
        className="surprise-tape"
        ref={tape}
        role="group"
        aria-label={zh ? '选中一个预测位置' : 'Inspect a prediction'}
      >
        {rows.map((r, i) => (
          <button
            key={i}
            type="button"
            data-hit={r.target === r.best}
            aria-pressed={i === index}
            aria-label={
              zh
                ? `第 ${i + 1} 项，${piece(tokens[i + 1]!)}，损失 ${r.loss.toFixed(3)}，${r.best === r.target ? '猜中' : '未猜中'}`
                : `Target ${i + 1}, ${piece(tokens[i + 1]!)}, loss ${r.loss.toFixed(3)}, ${r.best === r.target ? 'hit' : 'miss'}`
            }
            onClick={() => pick(i)}
          >
            <span>{r.loss.toFixed(2)}</span>
            <span className="surprise-slot" aria-hidden>
              <i style={{ height: (100 * r.loss) / peak + '%' }} />
            </span>
            <strong>
              {r.best === r.target && <Check size={13} aria-hidden />}
              {piece(tokens[i + 1]!)}
            </strong>
          </button>
        ))}
      </div>
      <div className="score-flips">
        <span>
          {zh ? '✓ 表示首选猜中。␣ 表示空格。' : '✓ marks a first-choice hit. ␣ marks a space.'}
        </span>
        <button type="button" onClick={() => pick(worst)}>
          {zh ? '最大损失' : 'Largest loss'}
        </button>
        <button type="button" onClick={() => pick(best)}>
          {zh ? '最小损失' : 'Smallest loss'}
        </button>
      </div>
      <div className="prediction-detail" aria-live="polite">
        <div className="score-context" dir="ltr">
          <span>{zh ? '已读' : 'Input'}</span>
          <b>{tokens.slice(0, index + 1).join('')}</b>
          <ArrowRight size={19} aria-hidden />
          <mark>{piece(tokens[index + 1]!)}</mark>
        </div>
        <div className="score-ranks">
          <div>
            <span>{zh ? '原文下一块' : 'Observed next'}</span>
            <strong>{piece(model.token(row.target))}</strong>
            <b>{percent(row.probability)}</b>
          </div>
          <div>
            <span>{zh ? '模型首选' : 'Top prediction'}</span>
            <strong>{piece(model.token(row.best))}</strong>
            <b>{percent(row.bestProbability)}</b>
          </div>
        </div>
        <div className="score-match" data-hit={hit}>
          {hit
            ? zh
              ? '猜中了。概率小于 1，所以损失仍然大于零。'
              : 'A hit. Its probability is below one, so its loss is still positive.'
            : zh
              ? `原文词块排第 ${row.rank}，共 ${model.manifest.config.vocab} 个候选。下一步仍喂入原文。`
              : `The observed piece ranks ${row.rank} of ${model.manifest.config.vocab}. The next step still reads the original text.`}
        </div>
        <div className="lesson-math-read">
          <Formula
            tex={String.raw`\ell_{${index + 1}}\approx-\ln(${texProbability(row.probability, 5)})\approx${texNumber(row.loss, 4)}`}
          />
          <Formula
            tex={String.raw`\dfrac{\partial\ell_{${index + 1}}}{\partial z_y}=p_y-1\approx${texNumber(row.gradient, 5)}`}
          />
        </div>
        <div className="score-context-link">
          <span>
            {zh
              ? '这里显示的是单个位置的导数。取平均后还要除以目标个数。'
              : 'This derivative is for one position. For the mean loss, divide by the number of targets.'}
          </span>
          <a
            href={`/${locale}/explainers/transformer/?ids=${visible.join('.')}&layer=3&k=50&temperature=1`}
          >
            {zh ? '追踪这段输入' : 'Trace this prefix'}
            <ArrowUpRight size={16} aria-hidden />
          </a>
        </div>
      </div>
      <div className="sentence-summary">
        <div>
          <span>{zh ? '首选命中' : 'Top-1 hits'}</span>
          <b>
            {correct} / {rows.length}
          </b>
        </div>
        <div>
          <span>{zh ? '平均损失' : 'Mean loss'}</span>
          <b>{mean.toFixed(3)}</b>
        </div>
        <div>
          <span>{zh ? '几何平均概率' : 'Geometric mean'}</span>
          <b>{percent(geometric)}</b>
        </div>
        <div>
          <span>{zh ? '困惑度' : 'Perplexity'}</span>
          <b>{perplexity.toFixed(2)}</b>
        </div>
      </div>
      <p className="score-foot">
        {zh
          ? '第一块只作输入。这里用完整词表计算概率，链接中的生成器另对前 50 项归一化。这句话只是一个例子，不能代表整个留出集。'
          : 'The first piece supplies context. Scores use the full vocabulary. The linked generator normalizes again over its top 50. One example cannot stand in for a validation set.'}
      </p>
    </>
  );
}

export default function SentenceScore({ locale, active }: { locale: Locale; active: boolean }) {
  const zh = locale === 'zh';
  const { model, failed } = useMini();
  const [typed, edit] = useState(examples[0]!);
  const [text, apply] = useState(examples[0]!);
  const [position, select] = useState(1);
  useLocaleCarry(
    active ? 'sentence-loss' : '',
    () => ({ typed, text, position }),
    (v) => {
      if (!v || typeof v !== 'object') return;
      const saved = v as Record<string, unknown>;
      if (
        typeof saved.typed === 'string' &&
        saved.typed.length <= 250 &&
        typeof saved.text === 'string' &&
        saved.text.length <= 250
      ) {
        edit(saved.typed);
        apply(saved.text);
        if (
          typeof saved.position === 'number' &&
          Number.isInteger(saved.position) &&
          saved.position >= 0 &&
          saved.position < 48
        )
          select(saved.position);
      }
    },
  );
  const result = useMemo(() => (model ? inspectSentence(model, text) : null), [model, text]);
  const load = (s: string) => {
    edit(s);
    apply(s);
    select(1);
  };
  return (
    <div className="sentence-score">
      <p>
        {zh
          ? '模型给原文中的下一个词块分了多少概率？点柱子，看看猜中和给高分有什么区别。'
          : 'How much probability did the model put on the next piece of text? Select a bar to compare a correct guess with a confident one.'}
      </p>
      <Choice
        name={zh ? '示例句子' : 'Example sentences'}
        value={text}
        options={examples.map((ex, i) => [
          ex,
          (zh
            ? ['神经网络', '损失梯度', '下一个词块']
            : ['Neural network', 'Loss gradient', 'Next token'])[i]!,
        ])}
        onChange={load}
      />
      <form
        className="score-form"
        onSubmit={(e) => {
          e.preventDefault();
          load(typed);
        }}
      >
        <label>
          <span>{zh ? '英文短句，最多 49 个词块' : 'English text, up to 49 pieces'}</span>
          <textarea
            rows={2}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.nativeEvent.isComposing && !e.shiftKey) {
                e.preventDefault();
                if (model) load(typed);
              }
            }}
            dir="ltr"
            maxLength={250}
            spellCheck={false}
            autoComplete="off"
            value={typed}
            onChange={(e) => edit(e.target.value)}
          />
        </label>
        <button className="is-main" type="submit" disabled={!model}>
          {zh ? '计算损失' : 'Score text'}
        </button>
      </form>
      {typed !== text && (
        <div className="score-pending" role="status">
          {zh
            ? '下方是上次计算的结果。按回车重新计算。'
            : 'Previous result below. Press Enter to score the edit.'}
        </div>
      )}
      {failed ? (
        <div role="alert">
          {zh
            ? '未能加载模型。重新加载页面，或切换到训练记录。'
            : 'Model unavailable. Reload the page or choose Training record.'}
        </div>
      ) : !result || !model ? (
        <div role="status">{zh ? '正在加载本地模型…' : 'Loading the local model…'}</div>
      ) : result.issue !== null ? (
        <div className="score-pending" role="alert">
          <Info size={19} aria-hidden />
          {result.issue === 'short'
            ? zh
              ? '至少要有两个词块，才能用第一个预测第二个。'
              : 'Use at least two pieces so the first can predict the next.'
            : result.issue === 'long'
              ? zh
                ? `这段文字有 ${result.size} 个词块。请缩短到 49 块以内，前 48 块作为输入。`
                : `This text has ${result.size} pieces. Use at most 49, with 48 as input.`
              : zh
                ? '这份英文词表无法保留所有字符。请换一句英文，避免漏算。'
                : 'The English tokenizer would drop characters here. Try a different sentence so every piece is counted.'}
        </div>
      ) : (
        <Scored
          key={text}
          locale={locale}
          model={model}
          result={result}
          position={position}
          select={select}
        />
      )}
    </div>
  );
}

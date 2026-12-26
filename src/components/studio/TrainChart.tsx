import { useState } from 'react';
import { ChartLine, Pause, Play, RotateCcw } from 'lucide-react';
import {
  LIMIT_STEPS,
  forward,
  promptTokens,
  distribution,
  row,
  choose,
  type Measurement,
} from '../../lib/tiny-gpt';
import { lineText, promptFor, rates, type Experiment } from './train-state';
import { VisualBar, pct } from './StudioSteps';
export type TrainProps = { exp: Experiment; zh: boolean };

export function Controls({ exp, zh }: { exp: Experiment; zh: boolean }) {
  const { remaining, rate, setRate, train, pause, reset, run } = exp;
  const steps = run.model.steps,
    count = Math.min(40, LIMIT_STEPS - steps);
  return (
    <div className="studio-tools">
      <button
        className="studio-button main"
        onClick={() => (remaining ? pause() : train(count))}
        disabled={!count}
        data-train
      >
        {remaining ? (
          <Pause size={17} fill="currentColor" />
        ) : (
          <Play size={17} fill="currentColor" />
        )}
        {remaining
          ? zh
            ? '暂停'
            : 'Pause'
          : count
            ? zh
              ? `训练 ${count} 步`
              : `Train ${count} steps`
            : zh
              ? '已到上限'
              : 'Limit reached'}
      </button>
      <button
        className="studio-button"
        onClick={() => train(1)}
        disabled={!!remaining || !count}
        data-single
      >
        {zh ? '走一步' : 'One step'}
      </button>
      <label className="studio-rate">
        {zh ? '学习率' : 'Learning rate'}
        <select value={rate} onChange={(e) => setRate(+e.target.value)}>
          {rates.map((r) => (
            <option value={r} key={r}>
              {r}
            </option>
          ))}
        </select>
      </label>
      <button className="studio-button quiet" onClick={reset}>
        <RotateCcw size={18} />
        {zh ? '重置权重' : 'Reset'}
      </button>
    </div>
  );
}

function LossPlot({
  history,
  zh,
  picked,
  pick,
}: {
  history: Measurement[];
  zh: boolean;
  picked: number;
  pick: (n: number) => void;
}) {
  const xmax = 40 * Math.max(1, Math.ceil((history.length - 1) / 40));
  const max = Math.max(...history.map((h) => Math.max(h.train, h.test)));
  const gap = Math.max(0.5, Math.ceil((max / 5) * 2) / 2);
  const x = (step: number) => 50 + (step * 735) / xmax;
  const y = (loss: number) => 211 - (loss * 37) / gap;
  const current = history[picked]!;
  const summary = zh
    ? `第 ${picked} 步，训练损失 ${current.train.toFixed(4)}，验证损失 ${current.test.toFixed(4)}`
    : `Step ${picked}, training loss ${current.train.toFixed(4)}, held-out loss ${current.test.toFixed(4)}`;
  return (
    <div className="gpt-curves">
      <div className="gpt-legend">
        <b>{zh ? '平均损失' : 'Mean loss'}</b>
        <span>
          {zh ? '训练' : 'Training'} <strong data-train-loss>{current.train.toFixed(3)}</strong>
        </span>
        <span>
          {zh ? '验证' : 'Held out'} <strong data-test-loss>{current.test.toFixed(3)}</strong>
        </span>
      </div>
      <svg
        role="img"
        aria-label={summary}
        viewBox="0 0 810 254"
        onPointerDown={(e) => {
          const box = e.currentTarget.getBoundingClientRect();
          pick(
            Math.max(
              0,
              Math.min(
                history.length - 1,
                Math.round(((((e.clientX - box.left) / box.width) * 810 - 50) * xmax) / 735),
              ),
            ),
          );
        }}
      >
        {Array.from({ length: 6 }, (_, i) => (
          <g key={i}>
            <line
              x1={50}
              x2={785}
              y1={y(i * gap)}
              y2={y(i * gap)}
              stroke="var(--line-strong)"
              opacity=".62"
            />
            <text textAnchor="end" x={39} y={y(i * gap) + 6}>
              {(i * gap).toFixed(1)}
            </text>
          </g>
        ))}
        <path stroke="var(--ink)" strokeWidth={1.6} d="M50 15V211H785" fill="none" />
        {Array.from({ length: 9 }, (_, i) => (
          <g key={i} className={i % 2 ? 'gpt-minor' : ''}>
            <path stroke="var(--ink)" d={`M${x((xmax * i) / 8)} 211v7`} />
            <text textAnchor="middle" x={x((xmax * i) / 8)} y={241}>
              {(xmax * i) / 8}
            </text>
          </g>
        ))}
        <path d={`M${x(picked)} 10V211`} fill="none" stroke="var(--muted)" strokeDasharray="5 6" />
        {(['test', 'train'] as const).map((kind) => (
          <g key={kind}>
            <path
              d={history.map((p, i) => (i ? 'L' : 'M') + x(p.step) + ' ' + y(p[kind])).join(' ')}
              stroke={kind === 'test' ? 'var(--orange)' : 'var(--blue)'}
              strokeLinejoin="round"
              strokeWidth={3.6}
              fill="none"
            />
            <circle
              cx={x(picked)}
              cy={y(current[kind])}
              r={kind === 'test' ? 7.7 : 5.5}
              fill={kind === 'test' ? 'var(--orange)' : 'var(--blue)'}
              stroke="var(--paper)"
              strokeWidth="1.5"
            />
          </g>
        ))}
        {history.length === 1 && (
          <text x="415" y="125" textAnchor="middle" className="gpt-empty">
            {zh ? '点「训练 40 步」画出两条曲线' : 'Train 40 steps to draw both curves'}
          </text>
        )}
      </svg>
      <label className="studio-slider">
        {zh ? '训练步数' : 'Training step'}{' '}
        <input
          type="range"
          min={0}
          max={history.length - 1}
          value={picked}
          onChange={(e) => pick(+e.target.value)}
          disabled={history.length === 1}
        />
        <output>
          {picked} / {history.length - 1}
        </output>
      </label>
    </div>
  );
}

export function WordBars({
  vocab,
  p,
  limit = 5,
  onPick,
  target,
}: {
  vocab: string[];
  p: Float64Array;
  limit?: number;
  onPick?: (i: number) => void;
  target?: number;
}) {
  const order = vocab.map((_, i) => i).sort((a, b) => p[b]! - p[a]!);
  const indices = order.slice(0, limit);
  if (target !== undefined && !indices.includes(target)) indices[indices.length - 1] = target;
  return (
    <ol className="gpt-words">
      {indices.map((i) => {
        const body = (
          <>
            <b>{vocab[i]}</b>
            <VisualBar fraction={p[i]!} warm={i === target} />
            <span>{pct(p[i]!)}</span>
          </>
        );
        return (
          <li key={i}>
            {onPick ? (
              <button type="button" onClick={() => onPick(i)}>
                {body}
              </button>
            ) : (
              <div>{body}</div>
            )}
          </li>
        );
      })}
    </ol>
  );
}
export function Query({ exp, zh }: { exp: Experiment; zh: boolean }) {
  const {
    query,
    setQuery,
    run: { data },
  } = exp;
  const options = [...new Set([...data.train, ...data.test].map((r) => promptFor(data, r)))];
  return (
    <label className="gpt-query">
      {zh ? '开头' : 'Prompt'}
      <select value={query} onChange={(e) => setQuery(e.target.value)}>
        {!options.includes(query) && <option value={query}>{query || '↵'}</option>}
        {options.map((t) => (
          <option key={t} value={t}>
            {t}
          </option>
        ))}
      </select>
    </label>
  );
}

export function TrainPanel({ exp, zh }: { exp: Experiment; zh: boolean }) {
  const { run, history, query, remaining } = exp;
  const { data, model } = run;
  const [selection, select] = useState<{ at: number; step: number } | null>(null);
  const last = history.length - 1;
  const picked = selection?.at === last && !remaining ? selection.step : last;
  const current = history[picked]!;
  const best = history.reduce((a, b) => (b.test < a.test ? b : a));
  const ids = promptTokens(data, query) ?? [0];
  const p = forward(model, ids).probabilities.at(-1)!;
  const word = data.vocab[p.indexOf(Math.max(...p))];
  return (
    <>
      <Controls exp={exp} zh={zh} />
      <div className="studio-split gpt-training">
        <div>
          <LossPlot
            history={history}
            zh={zh}
            picked={picked}
            pick={(step) => {
              exp.pause();
              select({ at: last, step });
            }}
          />
          {picked !== last && (
            <div className="studio-row">
              <span>
                {zh
                  ? `曲线标在第 ${picked} 步，预测仍用第 ${last} 步。`
                  : `Chart cursor at ${picked}. Predictions still use step ${last}.`}
              </span>
              <button
                className="studio-button"
                onClick={() => {
                  exp.rewind(picked);
                  select(null);
                }}
              >
                {zh ? '回到这一步并舍弃后面的更新' : 'Rewind and discard later updates'}
              </button>
              <button className="studio-button quiet" onClick={() => select(null)}>
                {zh ? '看最新一步' : 'Latest step'}
              </button>
            </div>
          )}
        </div>
        <aside>
          <h2>
            {zh ? '下一个词' : 'Next word'} <small>{zh ? `第 ${last} 步` : `Step ${last}`}</small>
          </h2>
          <Query exp={exp} zh={zh} />
          <WordBars p={p} vocab={data.vocab} limit={4} />
          <small>
            {zh ? '按概率取前四名。↵ 代表句子结束。' : 'Four most likely tokens. ↵ ends the line.'}
          </small>
        </aside>
      </div>
      <div className="studio-takeaway" aria-live={remaining ? 'off' : 'polite'}>
        {!last ? (
          zh ? (
            '点「训练 40 步」。每一步，模型读一遍训练句子，给每个词分配概率，再按错误调整权重。蓝线记录训练时的平均损失。橙线用另外几句打分。两条线越低越好。'
          ) : (
            'Press “Train 40 steps”. On each step the model reads the training sentences, bets on each next word and adjusts its weights. Blue tracks its average penalty on those sentences. Orange measures the penalty on unseen ones. Lower is better for both.'
          )
        ) : (
          <>
            {zh
              ? `第 ${last} 步，模型最看好「${word}」（${pct(Math.max(...p))}）。`
              : `At step ${last}, the model favors “${word}” (${pct(Math.max(...p))}). `}
            {best.step < last && history[last]!.test - best.test > 0.005
              ? zh
                ? `验证损失在第 ${best.step} 步最低（${best.test.toFixed(3)}），现在是 ${history[last]!.test.toFixed(3)}。拖动滑块对照这两步，再到「损失」里找出它猜错的词。`
                : `The lowest held-out loss was ${best.test.toFixed(3)} at step ${best.step}. Now it’s ${history[last]!.test.toFixed(3)}. Scrub the chart, then open Loss to find the expensive guesses.`
              : zh
                ? `训练损失从 ${history[0]!.train.toFixed(3)} 变成 ${history[last]!.train.toFixed(3)}。换一个开头，看看它会不会跟着改口。`
                : `Training loss went from ${history[0]!.train.toFixed(3)} to ${history[last]!.train.toFixed(3)}. Switch prompts and see whether the top word changes.`}
          </>
        )}
        {picked !== last && (
          <p>
            {zh ? '选中位置的验证损失' : 'Held-out loss under the cursor'} ·{' '}
            {current.test.toFixed(4)}
          </p>
        )}
      </div>
      <details className="studio-detail">
        <summary>
          <ChartLine size={18} />
          {zh ? '学习率和两条曲线怎么看？' : 'What do the learning rate and the curves tell me?'}
        </summary>
        <p>
          {zh
            ? '学习率控制一次更新的幅度。先用 0.003 训练 40 步，重置权重，再试 0.1。重置保留当前句子和学习率，权重回到同一组起点。'
            : 'The learning rate scales each update. Try 40 steps at 0.003, reset, then try 0.1. Reset restores the same starting weights while keeping your data and rate.'}
        </p>
        <p>
          {zh
            ? '蓝线继续往下，橙线却往上，说明模型可能记住了训练句子里的偶然搭配。用橙线挑选步数，相当于把这些句子用作验证集。要报告最终效果，还得另留一份没用过的测试集。'
            : 'When blue keeps falling while orange rises, the model may have memorized pairings peculiar to the training set. Once we use those orange points to choose a step, the held-out lines are validation data. A final score would need a fresh test set.'}
        </p>
      </details>
    </>
  );
}

export function GeneratePanel({ exp, zh }: TrainProps) {
  const {
    run: { model, data },
    query,
    setQuery,
  } = exp;
  const [temp, setTemp] = useState(0.8);
  const [draft, setDraft] = useState(query);
  const [added, append] = useState<number[]>([]);
  const ids = promptTokens(data, draft);
  const tokens = ids ? [...ids, ...added] : [];
  const done = added.at(-1) === 0 || tokens.length > 9;
  const trace = ids && !done ? forward(model, tokens) : null;
  const p = trace ? distribution(row(trace.logits, tokens.length - 1), temp) : null;
  const pick = (i: number) => append([...added, i]);
  function write() {
    if (!ids) return;
    const more = added.slice();
    while (ids.length + more.length <= 9 && more.at(-1) !== 0) {
      const values = [...ids, ...more],
        result = forward(model, values);
      more.push(choose(distribution(row(result.logits, values.length - 1), temp), Math.random()));
    }
    append(more);
  }
  return (
    <>
      <div className="studio-tools">
        <button
          className="studio-button main"
          disabled={!p}
          onClick={() => pick(choose(p!, Math.random()))}
        >
          <Play size={16} fill="currentColor" />
          {zh ? '写一个词' : 'Sample one word'}
        </button>
        <button className="studio-button" disabled={!p} onClick={write}>
          {zh ? '写到句尾' : 'Finish the line'}
        </button>
        <button className="studio-button quiet" onClick={() => append([])}>
          <RotateCcw size={16} />
          {zh ? '清空续写' : 'Clear ending'}
        </button>
      </div>
      <div className="studio-split">
        <div className="studio-stack">
          <label className="studio-field">
            {zh
              ? '用词表里的词开头，用空格分隔'
              : 'Start with words from the vocabulary, separated by spaces'}
            <input
              maxLength={150}
              placeholder="↵"
              value={draft}
              onChange={(e) => {
                const text = e.target.value;
                setDraft(text);
                append([]);
                if (promptTokens(data, text)) setQuery(text.trim());
              }}
            />
          </label>
          <div className="gpt-sentence" aria-live="polite">
            <span>{draft || '↵'}</span> <strong>{lineText(data, added)}</strong>
          </div>
          {!ids && (
            <p role="alert">
              {zh ? '只能输入下方的词，最多 8 个。' : 'Use up to eight of the words below.'}
            </p>
          )}
          <label className="studio-slider">
            {zh ? '温度' : 'Temperature'}{' '}
            <input
              type="range"
              min="0"
              max="2"
              step=".1"
              value={temp}
              onChange={(e) => setTemp(+e.target.value)}
            />
            <output>{temp.toFixed(1)}</output>
          </label>
          <div className="gpt-vocab">
            {data.vocab.slice(1).map((word) => (
              <button
                key={word}
                onClick={() => {
                  const text = ((ids && ids.length < 9 ? draft : '') + ' ' + word).trim();
                  setDraft(text);
                  setQuery(text);
                  append([]);
                }}
              >
                {word}
              </button>
            ))}
          </div>
        </div>
        <aside>
          <h2>{zh ? '点一个词来续写' : 'Choose a continuation'}</h2>
          {p ? (
            <WordBars p={p} vocab={data.vocab} limit={data.vocab.length} onPick={pick} />
          ) : (
            <p>
              {!ids
                ? zh
                  ? '先改一下开头。'
                  : 'Edit your prompt first.'
                : added.at(-1) === 0
                  ? zh
                    ? '模型写出了句尾标记。'
                    : 'The end marker closed this sentence.'
                  : zh
                    ? '已到上下文上限。'
                    : 'You reached this model’s context limit.'}
            </p>
          )}
        </aside>
      </div>
      <p className="studio-takeaway">
        {!model.steps
          ? zh
            ? '当前权重还是随机的。先试一次，再去「训练」跑 40 步，对比同一句的结尾。'
            : 'The weights are still random. Try an ending now, train for 40 steps, then try the same opening again.'
          : zh
            ? '每写一个词，它就成了下一次预测的输入。温度为 0 时总选第一名，调高温度会给冷门词更多机会。改变温度不会修改模型权重。'
            : 'Each sampled word becomes part of the next input. At zero temperature we take the best guess. Higher temperatures give unlikely words more chances. The weights stay fixed.'}
      </p>
    </>
  );
}

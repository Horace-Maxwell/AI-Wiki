import { MathLine, probTex, numberTex as num } from './MathLine';
import TokenDraw from './TokenDraw';
import { useEffect, useState } from 'react';
import {
  ChartLine,
  Pause,
  Play,
  RotateCcw,
  SkipBack,
  SkipForward,
  ChevronLeft,
  ChevronRight,
  StepForward,
  Trophy,
  ScanSearch,
} from 'lucide-react';
import {
  LIMIT_STEPS,
  countTargets,
  corpora,
  forward,
  promptTokens,
  distribution,
  row,
  choose,
  type Measurement,
} from '../../lib/tiny-gpt';
import {
  hardestGuess,
  previewAt,
  lineText,
  promptFor,
  rates,
  type Experiment,
} from './train-state';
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
        <StepForward size={18} aria-hidden="true" />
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
  example,
  pick,
}: {
  history: Measurement[];
  zh: boolean;
  picked: number;
  example?: Measurement[];
  pick: (n: number) => void;
}) {
  const [guide, showGuide] = useState(true);
  const showing = history.length === 1 && guide && !!example;
  const samples = showing ? example : history;
  const xmax = 40 * Math.max(1, Math.ceil((samples.length - 1) / 40));
  const max = Math.max(...samples.map((h) => Math.max(h.train, h.test)));
  const gap = Math.max(0.5, Math.ceil((max / 5) * 2) / 2);
  const x = (step: number) => 53 + (step * 732) / xmax;
  const y = (loss: number) => 216 - (loss * 38) / gap;
  const current = history[picked]!;
  const summary =
    (zh
      ? `第 ${picked} 步，训练损失 ${current.train.toFixed(4)}，验证损失 ${current.test.toFixed(4)}`
      : `Step ${picked}, training loss ${current.train.toFixed(4)}, held-out loss ${current.test.toFixed(4)}`) +
    (showing
      ? zh
        ? '。背景曲线是另一次 40 步示例。'
        : '. The background curves show a separate 40-step example.'
      : '');
  const line = (kind: 'test' | 'train') =>
    samples.map((p, i) => (i ? 'L' : 'M') + x(p.step) + ' ' + y(p[kind])).join(' ');
  return (
    <div className="gpt-plot" data-guide={showing}>
      <div className="gpt-legend">
        <b>{zh ? '平均损失' : 'Mean loss'}</b>
        <span>
          {zh ? '训练' : 'Training'} <strong data-train-loss>{current.train.toFixed(3)}</strong>
        </span>
        <span>
          {zh ? '验证' : 'Held out'} <strong data-test-loss>{current.test.toFixed(3)}</strong>
        </span>
      </div>
      <div className="gpt-graph">
        <svg
          role="img"
          aria-label={summary}
          viewBox="0 0 810 260"
          onPointerDown={(e) => {
            if (history.length === 1) return;
            const matrix = e.currentTarget.getScreenCTM();
            if (!matrix) return;
            const pt = new DOMPoint(e.clientX, e.clientY).matrixTransform(matrix.inverse());
            pick(Math.max(0, Math.min(history.length - 1, Math.round(((pt.x - 53) * xmax) / 732))));
          }}
        >
          <defs>
            <linearGradient id="training-fill" x1="0" x2="0" y1="0" y2="1">
              <stop offset="0%" stopColor="#1cfcff" stopOpacity=".42" />
              <stop offset="100%" stopColor="#28bce9" stopOpacity=".035" />
            </linearGradient>
          </defs>
          {Array.from({ length: 6 }, (_, i) => (
            <g key={i}>
              <line
                x1="53"
                x2="785"
                y1={y(i * gap)}
                y2={y(i * gap)}
                stroke="#88b3ff"
                opacity=".34"
              />
              <text x="42" y={y(i * gap) + 6} textAnchor="end">
                {(i * gap).toFixed(1)}
              </text>
            </g>
          ))}
          {Array.from({ length: 9 }, (_, i) => (
            <g key={i} className={i % 2 ? 'gpt-minor' : ''}>
              <path stroke="#96c3ff" opacity=".22" d={`M${x((xmax * i) / 8)} 26V216`} />
              <path stroke="#d0deff" d={`M${x((xmax * i) / 8)} 216v7`} />
              <text textAnchor="middle" x={x((xmax * i) / 8)} y="247">
                {(xmax * i) / 8}
              </text>
            </g>
          ))}
          <path stroke="#d0deff" strokeWidth="1.6" d="M53 14V216H785" fill="none" />
          <g opacity={showing ? 0.76 : 1}>
            {samples.length > 1 && (
              <path
                fill="url(#training-fill)"
                d={`${line('train')} L${x(samples.length - 1)} 216 H53 Z`}
              />
            )}
            {(['test', 'train'] as const).map((kind) => (
              <path
                key={kind}
                d={line(kind)}
                stroke={kind === 'test' ? '#ffb142' : '#49f9ff'}
                className={`gpt-line gpt-${kind}`}
                strokeLinejoin="round"
                strokeLinecap="round"
                strokeWidth={kind === 'test' ? 3.5 : 4}
                strokeDasharray={kind === 'test' ? '8 7' : undefined}
                fill="none"
              />
            ))}
          </g>
          {history.length > 1 && (
            <path
              d={`M${x(picked)} 14V216`}
              fill="none"
              stroke="#f0f7ff"
              strokeDasharray="4 5"
              strokeWidth="1.8"
            />
          )}
          {(['test', 'train'] as const).map((kind) => (
            <circle
              key={kind}
              cx={x(picked)}
              cy={y(current[kind])}
              r={kind === 'test' ? 8.1 : 5.8}
              fill={kind === 'test' ? '#ffb142' : '#16dce6'}
              stroke="#fff"
              strokeWidth={1.8}
            />
          ))}
        </svg>
        {history.length === 1 && (
          <div className="gpt-empty">
            {showing ? (
              <button className="guide-switch" type="button" onClick={() => showGuide(false)}>
                <span>{zh ? '示例曲线 · 40 步' : 'Example run · 40 steps'}</span>
                <small>
                  {zh ? '当前训练还在第 0 步。隐藏示例' : 'Your run is at step 0. Hide example'}
                </small>
              </button>
            ) : (
              <>
                {example ? (
                  <button type="button" className="guide-switch" onClick={() => showGuide(true)}>
                    {zh ? '显示示例曲线' : 'Show an example run'}
                  </button>
                ) : (
                  <span>
                    {zh
                      ? '训练一步，观察两个点怎么移动。'
                      : 'Take one step and watch both dots move.'}
                  </span>
                )}
              </>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

function RunPlayer({
  zh,
  pick,
  picked,
  last,
  training,
}: {
  zh: boolean;
  pick: (step: number) => void;
  picked: number;
  last: number;
  training: boolean;
}) {
  const [replay, play] = useState(false);
  const playing = replay && !training && picked < last;
  useEffect(() => {
    if (!playing) {
      play(false);
      return;
    }
    const id = window.setTimeout(() => pick(picked + 1), Math.max(60, Math.min(260, 7000 / last)));
    return () => window.clearTimeout(id);
  }, [playing, picked, last, pick]);
  function seek(step: number) {
    play(false);
    pick(step);
  }
  const label = zh ? '检查训练步数' : 'Inspect training step';
  return (
    <div className="gpt-player">
      <button
        disabled={!last || training}
        aria-label={
          playing ? (zh ? '暂停回看' : 'Pause replay') : zh ? '回看训练过程' : 'Replay training'
        }
        onClick={() => {
          if (picked === last) pick(0);
          play(!playing);
        }}
      >
        {playing ? <Pause size={18} fill="currentColor" /> : <Play size={18} fill="currentColor" />}
      </button>
      <button
        disabled={!picked || training}
        aria-label={zh ? '第 0 步' : 'First step'}
        onClick={() => seek(0)}
      >
        <SkipBack size={18} />
      </button>
      <button
        disabled={picked === last || training}
        aria-label={zh ? '查看最后一步' : 'Jump to last step'}
        onClick={() => seek(last)}
      >
        <SkipForward size={18} />
      </button>
      <label className="gpt-scan">
        <output>{zh ? `第 ${picked} / ${last} 步` : `Step ${picked} of ${last}`}</output>
        <input
          type="range"
          min={0}
          max={last}
          value={picked}
          aria-label={label}
          disabled={!last}
          onChange={(e) => seek(+e.target.value)}
          style={{ '--read': `${last ? (100 * picked) / last : 0}%` } as React.CSSProperties}
        />
      </label>
      <button
        disabled={!picked || training}
        aria-label={zh ? '查看前一步' : 'Previous recorded step'}
        onClick={() => seek(picked - 1)}
      >
        <ChevronLeft size={20} />
      </button>
      <button
        disabled={picked === last || training}
        aria-label={zh ? '查看后一步' : 'Next recorded step'}
        onClick={() => seek(picked + 1)}
      >
        <ChevronRight size={20} />
      </button>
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

export function TrainPanel({
  exp,
  zh,
  example,
  inspect,
}: TrainProps & { example: Measurement[]; inspect: (index: number, pos: number) => void }) {
  const { run, history, query, remaining } = exp;
  const { data } = run;
  // Keep cursors tied to this run. A new batch or a reset never inherits an old cursor.
  const [selection, select] = useState<{ run: typeof run; at: number; step: number } | null>(null);
  const last = history.length - 1;
  const picked =
    selection?.run === run && selection.at === last && !remaining ? selection.step : last;
  const current = history[picked]!;
  const best = history.reduce((a, b) => (b.test < a.test ? b : a));
  const model = previewAt(run, picked);
  const ids = promptTokens(data, query) ?? [0];
  const p = forward(model, ids).probabilities.at(-1)!;
  const word = data.vocab[p.indexOf(Math.max(...p))];
  const isDemo =
    run.lines.train === corpora[0]!.train &&
    run.lines.test === corpora[0]!.test &&
    exp.rate === 0.03;
  const worst = hardestGuess(model, data);
  const words = data.test[worst.index]!;
  const prefix = lineText(data, words.slice(1, 1 + worst.pos)) || '↵';
  function jump(step: number) {
    exp.pause();
    select({ run, step, at: last });
  }
  return (
    <>
      <Controls exp={exp} zh={zh} />
      <div className="gpt-curves">
        <div className="studio-split gpt-training">
          <LossPlot
            history={history}
            zh={zh}
            picked={picked}
            example={isDemo ? example : undefined}
            pick={jump}
          />
          <aside>
            <h2>
              {zh ? '下一个词' : 'Next word'}{' '}
              <small data-inspected-step={picked}>
                {zh ? `第 ${picked} 步` : `Step ${picked}`}
              </small>
            </h2>
            <Query exp={exp} zh={zh} />
            <WordBars p={p} vocab={data.vocab} limit={4} />
            <small>
              {zh
                ? '这里只列出概率最高的四项。↵ 表示句子结束。'
                : 'Four most likely tokens. ↵ ends the line.'}
            </small>
          </aside>
        </div>
        <RunPlayer zh={zh} pick={jump} picked={picked} last={last} training={!!remaining} />
      </div>
      {last > 0 && !remaining && (
        <div className="gpt-checkpoints">
          <button
            className="studio-button"
            type="button"
            data-best={best.step}
            disabled={picked === best.step}
            onClick={() => jump(best.step)}
          >
            <Trophy size={18} />
            {zh ? `验证损失最低 · 第 ${best.step} 步` : `Best held-out loss · step ${best.step}`}
          </button>
          {picked !== last && (
            <>
              <button className="studio-button" onClick={() => select(null)}>
                {zh ? `回到最新的第 ${last} 步` : `Latest step · ${last}`}
              </button>
              <button
                className="studio-action"
                onClick={() => {
                  exp.rewind(picked);
                  select(null);
                }}
              >
                {zh ? '回到这一步并舍弃后面的更新' : 'Rewind and discard later updates'}
              </button>
            </>
          )}
        </div>
      )}
      <div className="studio-takeaway" aria-live={remaining ? 'off' : 'polite'}>
        {!last ? (
          zh ? (
            '点「训练 40 步」。青色实线记录模型在训练句子上猜错的代价。橙色虚线用没参加训练的句子给它打分。两条线越低越好。留意哪条线先掉头。'
          ) : (
            'Press “Train 40 steps”. The solid cyan line tracks the cost of wrong guesses on the training sentences. The dashed orange line scores sentences the model never trains on. Lower is better. Which line turns first?'
          )
        ) : (
          <>
            {zh
              ? `第 ${picked} 步，给定「${query || '↵'}」，模型最看好「${word}」（${pct(Math.max(...p))}）。`
              : `At step ${picked}, after “${query || '↵'}”, the model favors “${word}” (${pct(Math.max(...p))}). `}
            {picked !== last
              ? zh
                ? `这里只回看当时的预测。训练仍停在第 ${last} 步，继续训练和导出 Python 都以这一步为准。`
                : `You’re inspecting a past prediction. Training and Python export still use step ${last}.`
              : best.step < last && current.test - best.test > 0.005
                ? zh
                  ? `验证损失从第 ${best.step} 步的最低值 ${best.test.toFixed(3)} 回升到 ${current.test.toFixed(3)}。对照两步的预测，模型会不会对错的词也更有把握？`
                  : `Held-out loss rose from ${best.test.toFixed(3)} at step ${best.step} to ${current.test.toFixed(3)}. Compare both steps. Did confidence rise even for a wrong word?`
                : zh
                  ? `训练损失从 ${history[0]!.train.toFixed(3)} 变成 ${current.train.toFixed(3)}。换个开头，看看它会不会改口。`
                  : `Training loss went from ${history[0]!.train.toFixed(3)} to ${current.train.toFixed(3)}. Change the prompt and see which word wins.`}
          </>
        )}
      </div>
      {last > 0 && !remaining && (
        <details className="studio-detail gpt-hardest">
          <summary>
            <ScanSearch size={19} />
            {zh ? '哪次预测在验证集上丢分最多？' : 'Which held-out guess cost the most?'}
          </summary>
          <p>
            {zh
              ? `第 ${picked} 步，第 ${worst.index + 1} 句验证文本。「${prefix}」的下一个词是「${data.vocab[worst.target]}」。模型给它的概率是 ${pct(worst.prob)}。图上橙色虚线表示所有验证词元的平均损失 ${current.test.toFixed(3)}。`
              : `At step ${picked}, in held-out line ${worst.index + 1}, “${prefix}” should lead to “${data.vocab[worst.target]}”. That token got ${pct(worst.prob)}. The dashed orange line averages the loss over all validation targets, giving ${current.test.toFixed(3)}.`}
          </p>
          <MathLine
            zh={zh}
            label={zh ? '最意外的一个词' : 'One surprising token'}
            rule={String.raw`\ell=-\ln p_y`}
            value={
              worst.prob > 0
                ? String.raw`-\ln(${probTex(worst.prob, 6)})\approx ${worst.loss.toFixed(3)}`
                : String.raw`\ell\approx ${worst.loss.toFixed(3)}`
            }
          />
          {picked === last ? (
            <button className="studio-action" onClick={() => inspect(worst.index, worst.pos)}>
              {zh ? '查看这个词的损失怎么算' : 'Trace this token in Loss'} →
            </button>
          ) : (
            <small>
              {zh
                ? '切回最新一步可跟进当前模型的完整计算。'
                : 'Return to the latest step to trace the live model in Loss.'}
            </small>
          )}
        </details>
      )}

      <details className="studio-detail">
        <summary>
          <ChartLine size={18} />
          {zh ? '学习率和两条曲线怎么看？' : 'What do the learning rate and the curves tell me?'}
        </summary>
        <MathLine
          zh={zh}
          label={
            zh
              ? `第 ${picked} 步的验证损失与困惑度`
              : `Held-out loss and perplexity at step ${picked}`
          }
          rule={String.raw`L_{\mathrm{val}}=\frac{1}{${countTargets(data.test)}}\sum_{t=1}^{${countTargets(data.test)}}\ell_t`}
          value={String.raw`\mathrm{PPL}=e^{L_{\mathrm{val}}}\approx ${num(Math.exp(current.test), 4)}`}
        />
        <p>
          {zh
            ? '困惑度是模型给正确词元的概率的几何平均数的倒数。若每一步都在十个词元中等概率选一个，困惑度就是 10。比较时要保持验证数据和分词方式一致。'
            : 'Perplexity is the reciprocal of the geometric mean probability given to the correct tokens. A uniform choice among ten tokens at every step gives 10. Compare runs on the same held-out text with the same tokenizer.'}
        </p>
        <p>
          {zh
            ? '学习率控制一次更新的幅度。先用 0.003 训练 40 步，重置权重，再试 0.1。重置保留当前句子和学习率，权重回到同一组起点。'
            : 'The learning rate scales each update. Try 40 steps at 0.003, reset, then try 0.1. Reset restores the same starting weights while keeping your data and rate.'}
        </p>
        <p>
          {zh
            ? '青色实线继续往下，橙线却往上，说明模型可能记住了训练句子里的偶然搭配。用橙线挑选步数，相当于把这些句子用作验证集。要报告最终效果，还得另留一份没用过的测试集。'
            : 'When cyan keeps falling while orange rises, the model may have memorized pairings peculiar to the training set. Once we use those orange points to choose a step, the held-out lines are validation data. A final score would need a fresh test set.'}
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
  const scores = trace ? row(trace.logits, tokens.length - 1) : null;
  const p = scores ? distribution(scores, temp) : null;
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
          {p && scores && (
            <TokenDraw
              scores={scores}
              temperature={temp}
              p={p}
              vocab={data.vocab}
              zh={zh}
              onPick={pick}
            />
          )}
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

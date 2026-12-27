import { MathLine, probTex, numberTex as num } from './MathLine';
import { useEffect, useRef } from 'react';
import { ArrowRight, Calculator, ChevronLeft, ChevronRight } from 'lucide-react';
import { outputCredit } from '../../lib/training-examples';
import { lineText, type Experiment } from './train-state';
import { fine, pct } from './StudioSteps';

/** Trace one cell of the output matrix to every next-token example. */
export function WeightLedger({
  exp,
  zh,
  index,
  gradient,
  cursor,
  pick,
  expand,
  toggle,
}: {
  exp: Experiment;
  zh: boolean;
  index: number;
  gradient: number;
  cursor: number;
  pick: (value: number) => void;
  expand: boolean;
  toggle: (value: boolean) => void;
}) {
  const { data, model } = exp.run;
  const { rows, mean, n, candidate, component } = outputCredit(model, data, index);
  const focus = rows[cursor]!;
  const bars = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const host = bars.current;
    const bar = host?.children[cursor] as HTMLElement | undefined;
    if (!host || !bar || host.scrollWidth <= host.clientWidth) return;
    const left = bar.offsetLeft - host.scrollLeft;
    if (left < 0 || left + bar.clientWidth > host.clientWidth)
      host.scrollLeft = bar.offsetLeft - host.clientWidth / 2;
  }, [cursor, expand]);
  const prefix = lineText(data, data.train[focus.line]!.slice(0, focus.pos + 1));
  const peak = Math.max(...rows.map((r) => Math.abs(r.value)), 1e-14);
  const name = data.vocab[candidate]!;
  const biggest = rows.findIndex((r) => Math.abs(r.value) === peak);
  return (
    <details
      className="studio-detail credit-detail"
      open={expand}
      onToggle={(e) => {
        if (expand !== e.currentTarget.open) toggle(e.currentTarget.open);
      }}
    >
      <summary>
        <Calculator size={18} />
        {zh
          ? `这 ${n} 次预测，怎样一起改变一个输出权重？`
          : `How do ${n} guesses change a single output weight?`}
      </summary>
      <p>
        {zh
          ? `第 ${component + 1} 个输入分量 h 乘以这个权重，给「${name}」的分数加上一项。每个位置都用同一个权重。下面一根柱子对应一次预测，向上表示正贡献，向下表示负贡献。`
          : `This weight multiplies component ${component + 1} of the final hidden state h and adds the result to the score for “${name}”. Every position uses that same weight. Each bar is one guess. Positive contributions rise above zero, negative ones fall below it.`}
      </p>
      <div className="credit-layout">
        <div className="credit-sequence">
          <div className="credit-keys">
            <b>{zh ? '逐词贡献' : 'Contribution per token'}</b>
            <span>
              {cursor + 1} / {n}
            </span>
          </div>
          <div
            ref={bars}
            className="credit-bars"
            role="group"
            aria-label={zh ? '选一个预测位置' : 'Choose a prediction'}
          >
            {rows.map((r, i) => (
              <button
                key={i}
                tabIndex={i === cursor ? 0 : -1}
                onKeyDown={(e) => {
                  const dir = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
                  if (!dir) return;
                  e.preventDefault();
                  const next = Math.max(0, Math.min(n - 1, i + dir));
                  pick(next);
                  (e.currentTarget.parentElement!.children[next] as HTMLButtonElement).focus();
                }}
                title={`${i + 1} · ${data.vocab[r.target]} · ${fine(r.value)}`}
                aria-label={`${i + 1} · ${data.vocab[r.target]} · ${fine(r.value)}`}
                data-negative={r.value < 0}
                aria-pressed={i === cursor}
                onClick={() => pick(i)}
              >
                <span style={{ height: `${(Math.abs(r.value) / peak) * 48}%` }} />
              </button>
            ))}
            <span aria-hidden="true">0</span>
          </div>
          <div className="credit-seek">
            <button
              disabled={!cursor}
              onClick={() => pick(cursor - 1)}
              aria-label={zh ? '前一个预测' : 'Previous guess'}
            >
              <ChevronLeft size={21} />
            </button>
            <input
              type="range"
              aria-label={zh ? '预测序号' : 'Guess number'}
              min={1}
              max={n}
              value={cursor + 1}
              onChange={(e) => pick(Number(e.target.value) - 1)}
            />
            <button
              disabled={cursor === n - 1}
              onClick={() => pick(cursor + 1)}
              aria-label={zh ? '后一个预测' : 'Next guess'}
            >
              <ChevronRight size={21} />
            </button>
          </div>
          <button className="studio-action" disabled={biggest < 0} onClick={() => pick(biggest)}>
            {zh ? '找出绝对贡献最大的一项' : 'Find the largest absolute contribution'}
          </button>
        </div>
        <div className="credit-math" aria-live="polite">
          <small>
            {zh
              ? `训练句 ${focus.line + 1} · 第 ${focus.pos + 1} 次预测`
              : `Training line ${focus.line + 1} · guess ${focus.pos + 1}`}
          </small>
          <strong>
            {prefix} <ArrowRight size={18} aria-hidden /> {data.vocab[focus.target]}
          </strong>
          <p>
            {zh
              ? `“${name}” 的概率 p 是 ${pct(focus.p)}。${focus.y ? '它是答案，所以 y = 1。' : '这次答案是另一个词，所以 y = 0。'}`
              : `The model gives “${name}” probability p = ${pct(focus.p)}. ${focus.y ? 'It is the target, so y = 1.' : 'A different token is the target, so y = 0.'}`}
          </p>
          <MathLine
            zh={zh}
            compact
            label={zh ? '一个词对这个权重的贡献' : 'One token’s contribution to this weight'}
            rule={String.raw`g_{${cursor + 1}}=\dfrac{h(p-y)}{${n}}`}
            value={String.raw`\begin{aligned} &\dfrac{${num(focus.h, 5, true)}(${probTex(focus.p, 5)}-${focus.y})}{${n}}\\[3pt]&\approx ${num(focus.value, 6)}\end{aligned}`}
          />
          <small>
            {zh
              ? '这里的 h 是这个位置的隐藏向量中被选中的那个数。'
              : 'Here h is the selected entry of the hidden vector at this position.'}
          </small>
        </div>
      </div>
      <div className="credit-sum">
        <span>
          {zh ? '逐项相加' : 'Sum of contributions'} <b data-credit>{fine(mean)}</b>
        </span>
        <span>
          {zh ? '反向传播' : 'Backward pass'} <b>{fine(gradient)}</b>
        </span>
        <span>
          {zh ? '绝对差' : 'Absolute gap'} <b>{Math.abs(mean - gradient).toExponential(1)}</b>
        </span>
      </div>
      <p>
        {zh
          ? '为什么会减去 y？对这一个目标，损失由所有词的分数和正确词的分数决定。用 a 表示正确词的编号，用 j 表示选中的候选词。'
          : 'Why subtract y? The loss for one guess depends on every score and on which answer was observed. Call the observed token a and the selected candidate j.'}
      </p>
      <MathLine
        zh={zh}
        label={zh ? '对候选词的分数求导' : 'Differentiate by the candidate score'}
        rule={String.raw`\ell=\ln\sum_k e^{z_k}-z_a`}
        value={String.raw`\dfrac{\partial\ell}{\partial z_j}=p_j-[j=a]`}
      />
      <p>
        {zh
          ? '第一项的导数就是候选词概率。只有候选词正好是答案时，第二项才贡献 −1。方括号里的条件成立时取 1，否则取 0，这就是上面的 y。再乘隐藏向量里的那个数，除以全批目标数。每次预测都会用到同一个权重，所以要把下面这些项加起来。'
          : 'The log term gives the candidate probability. The second term contributes −1 only for the answer. The brackets give 1 if the condition holds and 0 otherwise. That is y above. Multiply by the hidden entry and divide by the batch target count. Every position uses the same weight, so its contributions add up.'}
      </p>
      <MathLine
        zh={zh}
        label={zh ? '所有项相加 · 完整精度计算' : 'Sum across positions · computed before rounding'}
        rule={String.raw`\dfrac{\partial L}{\partial W_{${component},${candidate}}}=\sum_{r=1}^{${n}}g_r`}
        value={String.raw`\approx ${num(mean, 7)}`}
      />
    </details>
  );
}

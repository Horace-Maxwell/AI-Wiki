import { AttentionCredit } from './AttentionCredit';
import { ProjectionGlass } from './ProjectionGlass';
import { WeightLedger } from './WeightLedger';
import { MathLine, numberTex as num, probTex } from './MathLine';
import { ChevronRight, Inspect, ArrowRight } from 'lucide-react';
import { SIZE, HEADS, row, probe, parameters, type Parameter } from '../../lib/tiny-gpt';
import { Controls, WordBars } from './TrainChart';
import { Sentence, type Inspection } from './TrainData';
import { Switches, VisualBar, fine, pct } from './StudioSteps';

export function AttentionPanel(props: Inspection) {
  const { zh, exp, sentence, trace, pos, setPos } = props;
  const { head, key, dim, mix } = props.lens;
  const change = (head: number) => props.patch({ head });
  const select = (key: number) => props.patch({ key });
  const selectDim = (dim: number) => props.patch({ dim });
  const setMix = (mix: number) => props.patch({ mix });
  const { data } = exp.run;
  const labels = sentence.slice(0, -1).map((i) => data.vocab[i]!);
  const entries = trace.heads[head]!,
    weights = entries[pos]!;
  const col = Math.min(pos, key);
  const base = head * SIZE;
  const q = row(trace.q, pos).slice(base, base + SIZE),
    k = row(trace.k, col).slice(base, base + SIZE);
  const f = (n: number) => Number(n.toFixed(3));
  const dot = q.reduce((s, v, i) => s + v * k[i]!, 0);
  const values = Array.from(weights.prob, (_, i) => row(trace.v, i)[base + dim]!);
  const terms = values.map((v, i) => weights.prob[i]! * v);
  const input = row(trace.x, pos);
  const rms = Math.sqrt(input.reduce((sum, v) => sum + v * v, 0) / input.length + 1e-5);
  const largest = Math.max(...weights.scores);
  const denom = weights.scores.reduce((sum, score) => sum + Math.exp(score - largest), 0);
  const stages = [trace.x, trace.mix, trace.residual, trace.ff, trace.states, trace.logits];
  const names = zh
    ? ['输入', '注意力输出', '第一次相加', '前馈输出', '再相加并缩放', '打分']
    : ['Input', 'Attention', 'Add', 'Feed-forward', 'Add & scale', 'Scores'];
  return (
    <>
      <div className="studio-tools">
        <Sentence {...props} />
        <Switches
          items={Array.from({ length: HEADS }, (_, i) => (zh ? `头 ${i + 1}` : `Head ${i + 1}`))}
          index={head}
          change={change}
          label={zh ? '注意力头' : 'Attention head'}
        />
      </div>
      <ProjectionGlass inspection={props} words={labels} />
      <div className="studio-split gpt-attend">
        <div className="studio-stack">
          <h2>{zh ? '每个位置能读到哪里？' : 'How far can each word see?'}</h2>
          <div
            className="gpt-heatmap"
            style={{
              gridTemplateColumns: `minmax(42px,auto) repeat(${labels.length},minmax(40px,1fr))`,
            }}
          >
            <b aria-hidden="true">↘</b>
            {labels.map((s, i) => (
              <b key={i}>{s}</b>
            ))}
            {entries.map(({ prob }, i) => (
              <div className="gpt-heatrow" key={i}>
                <b className={i === pos ? 'highlight' : ''}>{labels[i]}</b>
                {labels.map((s, j) =>
                  j > i ? (
                    <span
                      key={j}
                      className="gpt-masked"
                      aria-label={zh ? '后文被遮住' : 'Future hidden'}
                    >
                      ×
                    </span>
                  ) : (
                    <button
                      key={j}
                      onClick={() => {
                        setPos(i, j);
                      }}
                      aria-pressed={i === pos && j === col}
                      aria-label={`${labels[i]} (${i}) → ${s} (${j}) · ${pct(prob[j]!)}`}
                      style={{
                        background: `color-mix(in srgb, var(--blue) ${10 + 90 * prob[j]!}%, var(--paper))`,
                        color: prob[j]! > 0.47 ? 'var(--on-fill)' : 'var(--ink)',
                      }}
                    >
                      {Math.round(100 * prob[j]!)}%
                    </button>
                  ),
                )}
              </div>
            ))}
          </div>
          <small>
            {zh
              ? '每一行是一位读者，每一列是它可以参考的词。× 表示遮住的后文。选一个蓝格子看计算。'
              : 'Each row reads from the columns. × hides future words. Pick a blue cell to trace its calculation. Percentages are rounded.'}
          </small>
          <div className="weighted-row">
            <h3>
              {zh
                ? `“${labels[pos]}” 从每个位置读多少？`
                : `What does “${labels[pos]}” read from each position?`}
            </h3>
            <div className="weight-pieces" aria-hidden="true">
              {Array.from(weights.prob, (p, j) => (
                <i key={j} style={{ width: `${p * 100}%` }} data-key={j === col} />
              ))}
            </div>
            <div className="weight-words">
              {Array.from(weights.prob, (p, j) => (
                <button type="button" key={j} aria-pressed={j === col} onClick={() => select(j)}>
                  {labels[j]} <b>{pct(p)}</b>
                </button>
              ))}
            </div>
            <MathLine
              zh={zh}
              compact
              label={zh ? '② 只在能看见的格子里分配权重' : '② Divide among visible positions'}
              rule={String.raw`\alpha_j=\dfrac{e^{s_j-m}}{\sum_{k\le i}e^{s_k-m}}`}
              value={String.raw`\dfrac{e^{${num(weights.scores[col]!, 4)}-${num(largest, 4, true)}}}{${num(denom, 4)}}\approx ${probTex(weights.prob[col]!, 5)}`}
            />
            <small>
              {zh
                ? 'm 是本行可见的最高分。每个分数先减去 m。分母把所有可见位置的指数相加，隐藏位置不参与。'
                : 'Subtract m, the largest visible score, from each score first. The denominator adds the exponentials for visible positions only.'}
            </small>
          </div>
        </div>
        <aside className="studio-stack">
          <h2>
            {labels[pos]} → {labels[col]} <strong>{pct(weights.prob[col]!)}</strong>
          </h2>
          <p>
            {zh
              ? '先给当前词列一张查询单 Q，再把它和对方的索引 K 逐项相乘。'
              : 'The reading word sends a query Q. Match it against the other word’s key K by multiplying the pairs.'}
          </p>
          <div className="gpt-dot">
            <b>Q</b>
            {Array.from(q, (n, i) => (
              <span key={i}>{f(n)}</span>
            ))}
            <b>K</b>
            {Array.from(k, (n, i) => (
              <span key={i}>{f(n)}</span>
            ))}
            <b>×</b>
            {Array.from(q, (n, i) => (
              <span key={i}>{f(n * k[i]!)}</span>
            ))}
          </div>
          <MathLine
            zh={zh}
            compact
            label={zh ? '① 对应位置相乘，求和，再缩放' : '① Multiply each pair, add and scale'}
            rule={String.raw`s_j=\dfrac{q_i\cdot k_j}{\sqrt{${SIZE}}}`}
            value={String.raw`\dfrac{${num(dot, 5)}}{\sqrt{${SIZE}}}\approx ${num(weights.scores[col]!, 5)}`}
          />
          <p>
            {zh
              ? '在色块下方看第 ② 步。softmax 把本行可见的得分换成权重。选择 V 的一列，看这个词贡献多少。'
              : 'Step ② under the grid turns the visible scores into weights with softmax. Pick a column of V to see what this word contributes.'}
          </p>
          <label className="studio-slider">
            {zh ? 'V 的分量' : 'V column'}{' '}
            <input
              type="range"
              min={0}
              max={SIZE - 1}
              value={dim}
              onChange={(e) => selectDim(+e.target.value)}
            />
            <output>{dim + 1}</output>
          </label>
          <MathLine
            zh={zh}
            compact
            label={zh ? '③ 当前格子的贡献' : '③ Contribution from this cell'}
            rule={String.raw`c_j=\alpha_j v_{j,${dim}}`}
            value={String.raw`\left(${probTex(weights.prob[col]!, 4)}\right)\cdot ${num(values[col]!, 4, true)}\approx ${num(terms[col]!, 5)}`}
          />
          <div className="gpt-summands">
            {terms.map((v, i) => (
              <button type="button" key={i} aria-pressed={i === col} onClick={() => select(i)}>
                <span>{labels[i]}</span>
                <b>{fine(v)}</b>
              </button>
            ))}
          </div>
          <MathLine
            zh={zh}
            compact
            label={
              zh
                ? '④ 加上其余位置，得到这个头的一项输出'
                : '④ Add the other positions for one output'
            }
            rule={String.raw`o_{${dim}}=\sum_{j\le i}c_j`}
            value={String.raw`o_{${dim}}\approx ${num(row(trace.out, pos)[base + dim]!, 6)}`}
          />
          <small>
            {zh
              ? 'i 是读词位置，j 是所选列。向量下标从 0 开始。数值显示时取近似，求和用完整精度。'
              : 'i is the reading position and j the selected column. Vector indices start at zero. Only the display is rounded.'}
          </small>
        </aside>
      </div>
      <details className="studio-detail">
        <summary>
          <Inspect size={19} />
          {zh
            ? '再往前走，怎么从一行向量变成每个词的分数？'
            : 'Follow this row all the way to word scores'}
        </summary>
        <div className="gpt-block">
          {names.map((name, i) => (
            <div key={name}>
              {i > 0 && <ChevronRight size={17} />}
              <button aria-pressed={mix === i} onClick={() => setMix(i)}>
                {name}
              </button>
            </div>
          ))}
        </div>
        <div className="gpt-vocab">
          {Array.from(row(stages[mix]!, pos), (n, i) => (
            <code key={i}>
              {mix === 5 ? data.vocab[i] + ' ' : ''}
              {fine(n)}
            </code>
          ))}
        </div>
        <p>
          {zh
            ? '两颗头各读出 4 个数，拼成 8 个数再做线性变换。把它们加回输入，保留原路。前馈层把这一行扩成 16 个数，用 tanh 弯曲，再投回 8 个数，加回原路。最后乘上输出矩阵，每个词得到一个分数。'
            : 'Two heads each read four numbers. We join the eight, mix them and add the result back to the input. The feed-forward network expands the row to 16, bends it with tanh, projects back to eight and adds it back again. The output matrix gives one score per token.'}
        </p>
        <p>
          {zh
            ? '注意力层、前馈层和最后的打分层各自先缩放输入。对每行八个数，先求平方的平均数，加一个很小的常数，再开平方。下面只取输入行第一个数验算。'
            : 'Attention, the feed-forward layer and the final projection each rescale their input first. Square the eight entries, take their mean, add a small constant and take the square root. Try this with the first entry of the input row.'}
        </p>
        <MathLine
          zh={zh}
          label={
            zh ? '按均方根缩放 · 不含可训练增益' : 'Root mean square scaling · no learned gain'
          }
          rule={String.raw`r=\sqrt{\dfrac18\sum_{k=0}^{7} x_k^2+10^{-5}}`}
          value={String.raw`\dfrac{${num(input[0]!, 5)}}{${num(rms, 5)}}\approx ${num(row(trace.norm, pos)[0]!, 5)}`}
        />
        <p>
          {zh
            ? '把缩放后的行分别乘以三张权重矩阵，就得到 Q、K、V。固定这个词，换一个头，比较它分给较早位置的权重。'
            : 'Multiply that scaled row by three separate weight matrices to get Q, K and V. Keep the reading position fixed, switch heads, and compare the weight given to earlier positions.'}
        </p>
      </details>
      <p className="studio-takeaway">
        {zh
          ? '假如能看到右边，模型可以直接抄下一个词。这里先遮住右边，再分配权重。方格只告诉你这个头混合信息的比例，不能单独证明某个词决定了答案。'
          : 'If the next word were visible, the model could copy the answer. We hide future positions before assigning weights. A cell tells you how this head mixes values. The final prediction also depends on other paths.'}
      </p>
    </>
  );
}

export function LossPanel(props: Inspection) {
  const { exp, zh, sentence, trace, pos, setPos } = props;
  const { data } = exp.run;
  const target = sentence[pos + 1]!,
    prob = trace.probabilities[pos]!,
    losses = trace.losses;
  const avg = losses.reduce((a, b) => a + b, 0) / losses.length,
    worst = losses.indexOf(Math.max(...losses));
  const z = row(trace.logits, pos),
    max = Math.max(...z),
    denom = z.reduce((s, n) => s + Math.exp(n - max), 0);
  const labels = sentence.map((i) => data.vocab[i]!);
  return (
    <>
      <div className="studio-tools">
        <Sentence {...props} />
        <button className="studio-button" onClick={() => setPos(worst)}>
          {zh ? '找出最意外的词' : 'Find the biggest surprise'}
        </button>
      </div>
      <div className="studio-split">
        <div className="studio-stack">
          <h2>{zh ? '哪个词让它丢分最多？' : 'Which guess cost the most?'}</h2>
          <div className="gpt-cost">
            {losses.map((val, i) => (
              <button type="button" key={i} aria-pressed={pos === i} onClick={() => setPos(i)}>
                <span>
                  {labels[i]} <ArrowRight size={14} /> <b>{labels[i + 1]}</b>
                </span>
                <VisualBar fraction={val / Math.max(0.01, ...losses)} warm={pos === i} />
                <code>{val.toFixed(3)}</code>
              </button>
            ))}
          </div>
          <MathLine
            zh={zh}
            label={zh ? '这句话的平均损失 · 单位为 nat' : 'Mean loss for this sentence · nats'}
            rule={String.raw`\bar\ell=\dfrac1T\sum_{t=1}^{T}\ell_t`}
            value={String.raw`\dfrac{${num(avg * losses.length, 5)}}{${losses.length}}\approx ${num(avg, 4)}`}
          />
          <small>
            {zh
              ? 'T 是预测次数，包括最后一次预测句尾。'
              : 'T counts the guesses, including the end marker.'}
          </small>
        </div>
        <aside className="studio-stack">
          <h2>
            {zh ? '实际下一个词' : 'Actual next token'} · <strong>{labels[pos + 1]}</strong>
          </h2>
          <WordBars p={prob} vocab={data.vocab} target={target} limit={4} />
          <small>
            {zh
              ? '橙色是正确答案，另列出概率最高的三个其他候选。'
              : 'Orange marks the answer alongside its three strongest alternatives.'}
          </small>
          <MathLine
            zh={zh}
            label={zh ? '一步的损失 · 实际词元 y' : 'One loss · observed token y'}
            rule={String.raw`\ell=-\ln p_y`}
            value={
              prob[target] === 0
                ? String.raw`\ell\approx ${num(losses[pos]!, 4)}`
                : String.raw`-\ln(${probTex(prob[target]!, 6)})\approx ${num(losses[pos]!, 4)}`
            }
          />
          <MathLine
            zh={zh}
            label={zh ? '提高正确词元的得分，损失会怎么变？' : 'What if the correct score rose?'}
            rule={String.raw`\dfrac{\partial\ell}{\partial z_y}=p_y-1`}
            value={String.raw`\approx ${num(prob[target]! - 1, 6)}`}
          />
          {props.held ? (
            <small>
              {zh
                ? '这句只用于验证。能算出局部斜率，但训练不会用它更新参数。换一句训练文本就能跟进更新。'
                : 'This is a validation line. We can calculate its slope, but the model skips it during updates. Pick a training line to follow its gradient.'}
            </small>
          ) : (
            <button
              type="button"
              className="studio-action"
              onClick={() => {
                props.patch({ matrix: undefined, cell: 0, ledger: undefined, expand: true });
                props.go(4, true);
                requestAnimationFrame(() => {
                  const summary = document.querySelector<HTMLElement>('.credit-detail summary');
                  summary?.focus({ preventScroll: true });
                  summary?.scrollIntoView({ block: 'center' });
                });
              }}
            >
              {zh ? '跟踪这个词的梯度' : 'Follow this token’s gradient'} <ArrowRight size={17} />
            </button>
          )}
        </aside>
      </div>
      <p className="studio-takeaway">
        {zh
          ? '真答案越让模型意外，损失就越大。给它 50% 的概率，罚约 0.69。降到 25%，再罚约 0.69。选一条验证句，看它是猜错了物体，还是猜错了方向。'
          : 'A surprising word costs more. Giving the right answer a 50% chance costs about 0.69. Cut that chance in half and it costs another 0.69. Select a held-out sentence. Is the difficult word the object or the direction?'}
      </p>
      <details className="studio-detail">
        <summary>
          {zh ? '从分数到概率，再到损失' : 'From a score to a probability to a loss'}
        </summary>
        <p>
          {zh
            ? '每个分数减去最大值再取指数，避免大数溢出。用目标词的结果除以全部结果的和。'
            : 'Subtract the largest score before exponentiating to avoid overflow. Divide the target’s result by the sum over the whole vocabulary.'}
        </p>
        <MathLine
          zh={zh}
          label={
            zh ? '从分数 z 得到概率 · m 是最高分' : 'From score z to probability · m is the maximum'
          }
          rule={String.raw`p_y=\dfrac{e^{z_y-m}}{\sum_j e^{z_j-m}}`}
          value={String.raw`\dfrac{e^{${num(z[target]!, 4)}-${num(max, 4, true)}}}{${num(denom, 5)}}\approx ${probTex(prob[target]!, 5)}`}
        />
        <MathLine
          zh={zh}
          label={
            zh
              ? '实际计算顺序 · 先取对数避免小概率下溢'
              : 'Order used in code · stay in log space for tiny probabilities'
          }
          rule={String.raw`\ell=(m-z_y)+\ln\sum_j e^{z_j-m}`}
          value={String.raw`${num(max - z[target]!, 5)}+\ln(${num(denom, 5)})\approx ${num(losses[pos]!, 5)}`}
        />
        <p>
          {zh
            ? '用自然对数 ln，把连乘的概率变成相加的损失。这里的交叉熵是所有目标的平均负对数概率，单位为 nat。每个目标占同样的分量，长句会贡献更多目标。'
            : 'The natural logarithm turns a product of probabilities into a sum. Our cross-entropy is the mean negative log probability in nats. Every target counts equally, so a longer sentence contributes more targets.'}
        </p>
      </details>
    </>
  );
}

export function BackwardPanel(props: Inspection) {
  const { exp, zh, matrix: name, cell: i, patch } = props;
  const {
    run: { model, data },
    rate,
  } = exp;
  const w = model.weights[name];
  const set = (cell: number) => patch({ matrix: name, cell });
  const a = probe(model, data.train, name, i, rate);
  const names: Record<Parameter, string> = zh
    ? {
        token: '词嵌入',
        position: '位置嵌入',
        query: '查询 Q',
        key: '键 K',
        value: '值 V',
        mix: '头的混合',
        expand: '前馈扩展',
        reduce: '前馈压缩',
        output: '输出打分',
      }
    : {
        token: 'Token embedding',
        position: 'Position',
        query: 'Query Q',
        key: 'Key K',
        value: 'Value V',
        mix: 'Head mix',
        expand: 'Expand',
        reduce: 'Reduce',
        output: 'Output',
      };
  const norm = Math.max(0.000001, ...w.g.map(Math.abs));
  return (
    <>
      <Controls exp={exp} zh={zh} />
      <div className="gradient-context">
        <small>
          {props.held
            ? zh
              ? '验证句不会参与更新。下面的梯度都来自训练集。'
              : 'This validation line contributes nothing to the update. All the slopes below come from the training set.'
            : zh
              ? `在下面的逐词计算里找第 ${props.offset! + 1} 项。它是这次预测对梯度的贡献。`
              : `Look for term ${props.offset! + 1} in the sum below. It’s this prediction’s contribution to the gradient.`}
        </small>
        <button
          type="button"
          className="studio-action"
          onClick={() => {
            if (props.held) {
              props.setWhich(0);
              return;
            }
            patch({ matrix: undefined, cell: 0, ledger: undefined, expand: true });
            requestAnimationFrame(() =>
              document.querySelector('.credit-detail')?.scrollIntoView({ block: 'start' }),
            );
          }}
        >
          {props.held
            ? zh
              ? '查看训练句'
              : 'Use a training line'
            : zh
              ? '查看这一项'
              : 'Locate this term'}
        </button>
      </div>
      <div className="studio-split">
        <div className="studio-stack">
          <h2>
            {zh ? '挑一个参数' : 'Pick one weight'}{' '}
            <small>
              {parameters(model)} {zh ? '个可调参数' : 'parameters'}
            </small>
          </h2>
          <label className="gpt-query">
            {zh ? '矩阵' : 'Matrix'}
            <select
              value={name}
              onChange={(e) => {
                patch({ matrix: e.target.value as Parameter, cell: 0 });
              }}
            >
              {Object.entries(names).map(([id, label]) => (
                <option key={id} value={id}>
                  {label}
                </option>
              ))}
            </select>
            <span>
              {w.rows} × {w.cols}
            </span>
          </label>
          <div
            className="gpt-gradients"
            role="group"
            aria-label={
              zh
                ? '梯度矩阵，方向键选择行列'
                : 'Gradient matrix. Use arrow keys to choose a row and column.'
            }
            style={{ gridTemplateColumns: `repeat(${w.cols},minmax(18px,1fr))` }}
          >
            {Array.from(w.g, (g, j) => (
              <button
                type="button"
                key={j}
                tabIndex={i === j ? 0 : -1}
                aria-pressed={i === j}
                aria-label={`[${Math.floor(j / w.cols)}, ${j % w.cols}] · ${fine(g)}`}
                onKeyDown={(e) => {
                  const delta =
                    e.key === 'ArrowDown'
                      ? w.cols
                      : e.key === 'ArrowUp'
                        ? -w.cols
                        : e.key === 'ArrowLeft'
                          ? -1
                          : e.key === 'ArrowRight'
                            ? 1
                            : 0;
                  if (!delta) return;
                  e.preventDefault();
                  // Keep keyboard focus in the current row at its left and right edges.
                  if (
                    (e.key === 'ArrowRight' && (j + 1) % w.cols === 0) ||
                    (e.key === 'ArrowLeft' && j % w.cols === 0)
                  )
                    return;
                  const newIndex = j + delta;
                  if (newIndex < 0 || newIndex >= w.x.length) return;
                  set(newIndex);
                  (e.currentTarget.parentElement!.children[newIndex] as HTMLButtonElement).focus();
                }}
                title={`[${Math.floor(j / w.cols)}, ${j % w.cols}] · ${fine(g)}`}
                data-selected={i === j}
                onClick={() => set(j)}
                style={{
                  background: `color-mix(in srgb, var(--${g < 0 ? 'orange' : 'blue'}) ${12 + 88 * Math.sqrt(Math.abs(g) / norm)}%, var(--paper))`,
                }}
              />
            ))}
          </div>
          <label className="studio-slider">
            {zh ? '参数位置' : 'Weight index'}{' '}
            <input
              type="range"
              min={0}
              max={w.x.length - 1}
              value={i}
              onChange={(e) => set(+e.target.value)}
            />
            <output>
              [{Math.floor(i / w.cols)}, {i % w.cols}]
            </output>
          </label>
          <small>
            {zh
              ? '蓝色表示梯度为正，橙色为负。越深表示幅度越大。点格子或拖动滑块。下标从 0 开始。'
              : 'Blue means positive slope, orange negative. Darker means steeper. Pick a cell or use the slider. Indices start at zero.'}
          </small>
        </div>
        <aside className="studio-stack">
          <h2>{zh ? '轻推一下会怎样？' : 'Check with a tiny nudge'}</h2>
          <dl className="studio-values">
            {[
              [zh ? '当前权重' : 'Current weight', fine(a.value)],
              [zh ? '反向传播求得的斜率' : 'Backprop slope', fine(a.gradient)],
              [zh ? '两侧试探求得的斜率' : 'Two-nudge slope', fine(a.slope)],
              [zh ? '两者绝对差' : 'Absolute gap', Math.abs(a.slope - a.gradient).toExponential(2)],
              [zh ? 'Adam 改变量' : 'Adam change', fine(a.update)],
              [zh ? '下一步的权重' : 'Weight after one step', fine(a.next)],
            ].map(([k, v]) => (
              <div key={k}>
                <dt>{k}</dt>
                <dd>{v}</dd>
              </div>
            ))}
          </dl>
          <MathLine
            zh={zh}
            compact
            label={zh ? '下一次更新' : 'Next update'}
            rule={String.raw`w_{t}=w_{t-1}+\Delta w_t`}
            value={String.raw`${num(a.value, 5)}+${num(a.update, 5, true)}\approx ${num(a.next, 5)}`}
          />
          <p>
            {zh
              ? '记下最后一行，点「走一步」。第一行变成了多少？'
              : 'Remember the bottom number. Press “One step”. What do you see on the top line now?'}
          </p>
        </aside>
      </div>
      <p className="studio-takeaway">
        {zh
          ? '反向传播从损失出发，把每条路径上的局部斜率相乘，多条路径在同一参数碰头时相加。试探法要为每个参数算两遍损失。反向传播可以一次倒推同时得到所有斜率。'
          : 'Backprop starts at the loss. Multiply local slopes along each path, then add contributions where paths meet. Checking one parameter by nudging takes two loss evaluations. A backward sweep gives slopes for every parameter together.'}
      </p>
      <AttentionCredit view={props} />
      {name === 'output' && (
        <WeightLedger
          exp={exp}
          zh={zh}
          index={i}
          gradient={a.gradient}
          cursor={props.cursor}
          pick={(ledger) => patch({ ledger })}
          expand={props.lens.expand}
          toggle={(expand) => patch({ expand })}
        />
      )}
      <details className="studio-detail">
        <summary>{zh ? '验算梯度和 Adam 的更新' : 'Verify the gradient and Adam update'}</summary>
        <p>
          {zh
            ? '把这个权重各增减 0.00001，其他参数固定。把两次平均训练损失的差除以两点之间的距离。'
            : 'Add and subtract 0.00001 from this weight, keeping every other weight fixed. Divide the difference in mean training loss by the distance between the two points.'}
        </p>
        <MathLine
          zh={zh}
          label={zh ? '中心差分 · h 为试探步长' : 'Central difference · h is the nudge'}
          rule={String.raw`g_{\mathrm{check}}=\dfrac{L(w+h)-L(w-h)}{2h}`}
          value={String.raw`\dfrac{${num(a.hi - a.lo, 12)}}{${num(2 * a.epsilon, 6)}}\approx ${num(a.slope, 6)}`}
        />
        <small>
          {zh ? '两次损失，先加再减' : 'Two losses, plus then minus'}
          <br />
          <code>{a.hi.toFixed(12)}</code> · <code>{a.lo.toFixed(12)}</code>
        </small>
        <p>
          {zh
            ? '从打分层往回走，单个目标对每个分数的导数等于预测概率减去正确标记（正确为 1，其他为 0）。再乘输入分量，按所有目标取平均，就得到对应输出权重的梯度。'
            : 'For one target the slope at each score is its probability minus the answer indicator (one for the actual word, zero elsewhere). Multiply by the input component and average over all targets for the matching output weight’s gradient.'}
        </p>
        <p>
          {zh
            ? `下一次是第 ${model.steps + 1} 次更新。Adam 给每个参数记两个数。m 追踪梯度的方向，v 追踪梯度平方的大小。它们从零开始，早期的平均值会偏小，所以下面还要校正。`
            : `The next update is step ${model.steps + 1}. Adam remembers two numbers per weight. The first, m, tracks the gradient. The second, v, tracks the squared gradient. Both start at zero, so the early averages need a correction.`}
        </p>
        <div className="moment-pair">
          <MathLine
            zh={zh}
            label={zh ? '带方向的平均值' : 'Signed average'}
            rule={String.raw`m_t=0.9m_{t-1}+0.1g_t`}
            value={String.raw`m_{${model.steps + 1}}\approx ${num(a.m, 6)}`}
          />
          <MathLine
            zh={zh}
            label={zh ? '梯度平方的平均值' : 'Average of squared gradients'}
            rule={String.raw`v_t=0.999v_{t-1}+0.001g_t^2`}
            value={String.raw`v_{${model.steps + 1}}\approx ${num(a.v, 7)}`}
          />
          <MathLine
            zh={zh}
            label={zh ? '校正方向' : 'Correct the first moment'}
            rule={String.raw`\hat m_t=\dfrac{m_t}{1-0.9^t}`}
            value={String.raw`\hat m_{${model.steps + 1}}\approx ${num(a.correctedM, 6)}`}
          />
          <MathLine
            zh={zh}
            label={zh ? '校正尺度' : 'Correct the second moment'}
            rule={String.raw`\hat v_t=\dfrac{v_t}{1-0.999^t}`}
            value={String.raw`\hat v_{${model.steps + 1}}\approx ${num(a.correctedV, 7)}`}
          />
        </div>
        <MathLine
          zh={zh}
          label={
            zh
              ? 'η 是学习率 · 分母加小量避免除零'
              : 'η is the learning rate · the tiny constant guards against division by zero'
          }
          rule={String.raw`\Delta w_t=-\eta\,\dfrac{\hat m_t}{\sqrt{\hat v_t}+10^{-8}}`}
          value={String.raw`-${rate}\cdot\dfrac{${num(a.correctedM, 5, true)}}{\sqrt{${num(a.correctedV, 6)}}+10^{-8}}\approx ${num(a.update, 5)}`}
        />
        <small>
          {zh
            ? '公式显示近似值。计算用完整精度。过去的梯度也有影响，所以更新方向未必与这一次的梯度相反。'
            : 'The display rounds values after the calculation. Earlier gradients can still affect the direction, so the step need not oppose the latest gradient.'}
        </small>
      </details>
    </>
  );
}

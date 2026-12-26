import { WeightLedger } from './WeightLedger';
import { useState } from 'react';
import { ChevronRight, Inspect, ArrowRight } from 'lucide-react';
import { SIZE, HEADS, row, probe, parameters, type Parameter } from '../../lib/tiny-gpt';
import { Controls, WordBars, type TrainProps } from './TrainChart';
import { Sentence, type Inspection } from './TrainData';
import { Switches, VisualBar, fine, pct } from './StudioSteps';

export function AttentionPanel(props: Inspection) {
  const { zh, exp, sentence, trace, pos, setPos } = props;
  const [head, change] = useState(0);
  const [key, select] = useState(1);
  const [dim, selectDim] = useState(0);
  const [mix, setMix] = useState(0);
  const { data } = exp.run;
  const labels = sentence.slice(0, -1).map((i) => data.vocab[i]!);
  const entries = trace.heads[head]!,
    weights = entries[pos]!;
  const col = Math.min(pos, key);
  const base = head * SIZE;
  const q = row(trace.q, pos).slice(base, base + SIZE),
    k = row(trace.k, col).slice(base, base + SIZE);
  const f = (n: number) => Number(n.toFixed(3));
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
                        setPos(i);
                        select(j);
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
            <code>
              exp({f(weights.scores[col]!)} − ({f(largest)})) / {f(denom)} ≈{' '}
              {fine(weights.prob[col]!)}
            </code>
            <small>
              {zh
                ? '每个分数先减去本行最高分。分母把所有可见位置的指数相加，隐藏位置不参与。'
                : 'Subtract the largest score in the row first. The denominator adds the exponentials for visible positions only.'}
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
          <code>
            Q · K / √{SIZE} ≈ {f(weights.scores[col]!)}
          </code>
          <p>
            {zh
              ? '把本行所有可见格子的分数送进 softmax。得到的比例决定每份内容 V 占多少。'
              : 'Softmax turns all visible scores in this row into shares. Each share scales one value vector V.'}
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
          <code>
            {Array.from(
              weights.prob,
              (n, i) => `${f(n)} × (${f(row(trace.v, i)[base + dim]!)})`,
            ).join(' + ')}{' '}
            ≈ {f(row(trace.out, pos)[base + dim]!)}
          </code>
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
            ? '注意力和前馈层读入向量前，以及输出打分前，都用 RMS 缩放。每项除以 √(各项平方的平均数 + 0.00001)。缩放后的输入各乘一个不同的矩阵，形成 Q、K、V。'
            : 'Before attention, before the feed-forward network and before scoring, divide each row by √(mean of squared entries + 0.00001). Separate matrices turn the first scaled row representation into Q, K and V.'}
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
          <p>
            {zh ? '这句平均每个词的损失' : 'Mean loss for this sentence'} <b>{avg.toFixed(4)}</b>
          </p>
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
          <code>
            −ln({fine(prob[target]!)}) ≈ {losses[pos]!.toFixed(4)}
          </code>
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
        <code>
          exp({fine(z[target]!)} − ({fine(max)})) / {fine(denom)} ≈ {fine(prob[target]!)}
        </code>
        <p>
          {zh
            ? '用自然对数 ln，把连乘的概率变成相加的损失。这里的交叉熵是所有目标的平均负对数概率，单位为 nat。每个目标占同样的分量，长句会贡献更多目标。'
            : 'The natural logarithm turns a product of probabilities into a sum. Our cross-entropy is the mean negative log probability in nats. Every target counts equally, so a longer sentence contributes more targets.'}
        </p>
      </details>
    </>
  );
}

export function BackwardPanel({ exp, zh }: TrainProps) {
  const {
    run: { model, data },
    rate,
  } = exp;
  const [name, change] = useState<Parameter>('output');
  const w = model.weights[name];
  const [selected, set] = useState(4);
  const i = Math.min(w.x.length - 1, selected);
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
                change(e.target.value as Parameter);
                set(0);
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
                  const newIndex = Math.max(0, Math.min(w.x.length - 1, j + delta));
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
      {name === 'output' && (
        <WeightLedger
          exp={exp}
          zh={zh}
          index={i}
          gradient={a.gradient}
          initial={Math.min(data.train[0]!.length - 3, 3)}
        />
      )}
      <details className="studio-detail">
        <summary>{zh ? '验算梯度和 Adam 的更新' : 'Verify the gradient and Adam update'}</summary>
        <p>
          {zh
            ? '把这个权重各增减 0.00001，其他参数固定。把两次平均训练损失的差除以两点之间的距离。'
            : 'Add and subtract 0.00001 from this weight, keeping every other weight fixed. Divide the difference in mean training loss by the distance between the two points.'}
        </p>
        <code>
          ({a.hi.toFixed(12)} − {a.lo.toFixed(12)}) / 0.00002 ≈ {fine(a.slope)}
        </code>
        <p>
          {zh
            ? '从打分层往回走，单个目标对每个分数的导数等于预测概率减去正确标记（正确为 1，其他为 0）。再乘输入分量，按所有目标取平均，就得到对应输出权重的梯度。'
            : 'For one target the slope at each score is its probability minus the answer indicator (one for the actual word, zero elsewhere). Multiply by the input component and average over all targets for the matching output weight’s gradient.'}
        </p>
        <p>
          {zh
            ? 'Adam 分别跟踪梯度和梯度平方的移动平均，旧值权重为 0.9 和 0.999。第 t 步除以 1 − 0.9ᵗ 和 1 − 0.999ᵗ 修正起步偏差。历史方向可能和当前梯度相反。'
            : 'Adam tracks moving averages of gradients and squared gradients, keeping 0.9 and 0.999 of each previous value. At step t divide by 1 − 0.9ᵗ and 1 − 0.999ᵗ to correct for starting at zero. Momentum can point against today’s gradient.'}
        </p>
        <code>
          Δw = −{rate} × ({fine(a.correctedM)}) / (√{fine(a.correctedV)} + 10⁻⁸) ≈ {fine(a.update)}
        </code>
      </details>
    </>
  );
}

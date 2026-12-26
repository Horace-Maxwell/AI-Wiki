import { useState, type ReactNode } from 'react';
import { ArrowRight, RotateCcw } from 'lucide-react';
import type { Locale } from '../../lib/types';
import type { ExperimentKind, PaperDemo } from '../../data/paper-experiments';
import * as m from '../../lib/paper-lab';
import { pct, fine, Switches, VisualBar } from './StudioSteps';
import { formatNumber } from '../../lib/kv-lab';
import { range } from '../../lib/question-math';
import { QuestionPlot, MiniCaption } from './QuestionPlots';
import '../../styles/studio.css';
import '../../styles/paper-examples.css';

const num = (a: number) => String(Number(a.toFixed(3)));
const vars = (a: number[]) => a.map(num).join(', ');
const fmt = (a: number) => formatNumber(a);
function Flow({ items }: { items: ReactNode[] }) {
  return (
    <div className="read-flow">
      {items.map((item, i) => (
        <div key={i}>
          {i > 0 && <ArrowRight size={17} />}
          <span>{item}</span>
        </div>
      ))}
    </div>
  );
}
function Bars({
  labels,
  values,
  total = 1,
  fmt = pct,
  warm = -1,
}: {
  labels: string[];
  values: number[];
  total?: number;
  fmt?: (v: number) => string;
  warm?: number;
}) {
  return (
    <div className="read-bars">
      {labels.map((label, i) => (
        <div key={i}>
          <b>{label}</b>
          <VisualBar fraction={values[i]! / total} warm={i === warm} />
          <span>{fmt(values[i]!)}</span>
        </div>
      ))}
    </div>
  );
}
function Formula({ children }: { children: ReactNode }) {
  return <div className="read-formula">{children}</div>;
}
function Cells({ values, tone }: { values: ReactNode[]; tone: (i: number) => number }) {
  return (
    <div className="read-cells">
      {values.map((v, i) => (
        <span key={i} data-tone={tone(i)}>
          {v}
        </span>
      ))}
    </div>
  );
}
function Experiment({ kind, n, zh }: { kind: ExperimentKind; n: number; zh: boolean }) {
  const [mode, change] = useState(0);
  const t = (en: string, cn: string) => (zh ? cn : en);
  switch (kind) {
    case 'attention': {
      const { logits, weights, values, output } = m.attentionRow(1, mode === 1, n);
      return (
        <>
          <Switches
            label={t('Attention mask', '注意力遮罩')}
            items={
              zh
                ? ['写译文 · 遮住后文', '读原文 · 看整句']
                : ['Write · masked', 'Read · full sentence']
            }
            index={mode}
            change={change}
          />
          <p>
            {t(
              'Read from position 2. Only the score of word 4 changes.',
              '站在第 2 个位置，只改变第 4 个词的分数。',
            )}
          </p>
          <div className="read-attention">
            {logits.map((s, i) => (
              <div key={i} data-hidden={!mode && i > 1}>
                <b>
                  {zh ? '词' : 'Word'} {i + 1}
                </b>
                <span>{!mode && i > 1 ? '−∞' : num(s)}</span>
                <VisualBar fraction={weights[i]!} warm={i === 3} />
                <strong>{pct(weights[i]!)}</strong>
              </div>
            ))}
          </div>
          <Formula>
            V = [{vars(values)}] <br />
            {weights.map((w, i) => num(w) + ' × ' + values[i]).join(' + ')} ≈ <b>{num(output)}</b>
          </Formula>
          <p>
            {mode
              ? t(
                  'The encoder can look across the source. A larger score for word 4 gives its value of 8 more influence.',
                  '编码器可以看整句原文。第 4 个词分数越高，它的值 8 就越有分量。',
                )
              : t(
                  'The decoder hides future positions before normalizing. However large the last score gets, the output stays fixed. Shifting the inputs keeps the next target out of sight.',
                  '解码器先遮住未来位置，再分配权重。末尾分数调得再大，结果也不变。训练时还要错开输入和目标，避免提前看到答案。',
                )}
          </p>
          <small>
            {t(
              'One invented row with scalar values. The paper also has cross-attention, where the writer reads the encoded source.',
              '这里用一行自拟分数和标量值。论文还用交叉注意力，让写译文的一侧读取编码后的原文。',
            )}
          </small>
        </>
      );
    }
    case 'gradient': {
      const u = 2 * n;
      return (
        <>
          <Flow items={[`w = ${n}`, `u = 2w = ${num(u)}`, `L = u² + 3u = ${num(u * u + 3 * u)}`]} />
          <div className="read-fork">
            <span>u² → 2u = {num(2 * u)}</span>
            <b>+</b>
            <span>3u → 3</span>
          </div>
          <Formula>
            dL/dw = ({num(2 * u)} + 3) × 2 = <b>{num(4 * u + 6)}</b>
          </Formula>
          <p>
            {t(
              'Both branches use u. Add their slopes at u before multiplying by 2 on the way back to w. Try w = 0. One branch goes quiet but the other still contributes.',
              '两条路都用到了 u。在 u 处把两条路径的斜率相加，再往回乘 2。试试 w = 0。一条路的斜率为零，另一条仍有贡献。',
            )}
          </p>
        </>
      );
    }
    case 'adam': {
      const { m: first, v, next } = m.adamFirst(n);
      return (
        <>
          <Flow items={['g = ' + n, 'm = ' + fine(first), 'm̂ = ' + n]} />
          <Flow items={['g² = ' + fine(n * n), 'v = ' + fine(v), 'v̂ = ' + fine(n * n)]} />
          <Formula>
            w₁ = 1 − 0.03 × {n} / (|{n}| + 10⁻⁸) ≈ <b>{fine(next)}</b>
          </Formula>
          <p>
            {t(
              'Both averages start at zero. With decay rates 0.9 and 0.999, the first averages retain only 10% and 0.1% of their inputs. Divide those fractions back out. Later steps also reflect earlier gradients.',
              '两个平均值从零开始。衰减率为 0.9 和 0.999 时，第一步只留下输入的 10% 和 0.1%。除以各自的比例就能校正。后续更新还会受过去梯度的影响。',
            )}
          </p>
        </>
      );
    }
    case 'residual':
      return (
        <>
          <div className="read-fork">
            <span>x = 2</span>
            <b>+</b>
            <span>F(x) = {n}</span>
          </div>
          <Formula>
            y = x + F(x) = <b>{num(2 + n)}</b>
          </Formula>
          <p>
            {t(
              'Set the learned change to zero. The shortcut still carries the original 2. This scalar example assumes matching shapes and shows the addition before any following activation.',
              '把学到的变化量调成零，捷径仍然能传递原来的 2。这里用形状相同的标量，展示相加后、下一次激活前的值。',
            )}
          </p>
        </>
      );
    case 'patch': {
      const side = 2 ** n,
        { count, scores } = m.patches(side);
      return (
        <>
          <div className="read-patches">
            <svg viewBox="0 0 224 224" aria-hidden="true">
              <rect width="224" height="224" fill="var(--blue-soft)" />
              <circle cx="125" cy="107" r="76" fill="var(--blue-mid)" />
              <path d="M0 188L79 56L125 139L157 95L224 185V224H0Z" fill="var(--blue)" />
              {range(224 / side).map((i) => (
                <path
                  d={`M0 ${i * side}h224 M${i * side} 0v224`}
                  stroke="var(--paper)"
                  strokeWidth="1.35"
                  key={i}
                />
              ))}
            </svg>
            <p>
              224 × 224 px
              <br />
              {224 / side} × {224 / side} = <b>{count}</b> {t('patches', '个图块')}
              <br />
              {t('Plus a class token', '再加一个分类词元')}
              <br />({count} + 1)² = <b>{fmt(scores)}</b>
            </p>
          </div>
          <p>
            {t(
              'Halve a patch side and you get four times as many patches. The final square counts pairwise scores in one full attention head, including the class token.',
              '把图块边长减半，图块数变成四倍。最后的平方表示一个全注意力头里要算的两两分数，包括分类词元。',
            )}
          </p>
        </>
      );
    }
    case 'contrast': {
      const { scores, probs } = m.rankLabels(n);
      return (
        <>
          <Bars labels={['A · 0°', 'B · 60°', 'C · 120°']} values={probs} />
          <Formula>cos = [{vars(scores)}] → softmax(5 × cos)</Formula>
          <p>
            {t(
              'Imagine an image and three captions as unit arrows. Their angles set the match scores. The toy scale is 5. The paper learns a scale and trains in both image-to-text and text-to-image directions.',
              '把一张图和三条描述想成单位箭头，用夹角的余弦衡量匹配度。例子把分数乘 5。原论文会学习缩放系数，并同时训练图找文和文找图。',
            )}
          </p>
        </>
      );
    }
    case 'bert': {
      const words = ['cats', 'sit', 'on', 'windowsills'];
      return (
        <>
          <small>{t('Fill in a gap', '填空 · 猫坐在窗台上')}</small>
          <Cells
            values={words.map((w, i) => (i === n - 1 ? '?' : w))}
            tone={(i) => (i === n - 1 ? 2 : 1)}
          />
          <small>{t('Predict the same word from a prefix', '根据前文猜同一个词')}</small>
          <Cells
            values={words.map((w, i) => (i < n - 1 ? w : i === n - 1 ? '?' : '×'))}
            tone={(i) => (i < n - 1 ? 1 : i === n - 1 ? 2 : 0)}
          />
          <p>
            {t(
              `The missing word is “${words[n - 1]}”. In this masking example a reader can use ${4 - n} words on its right. A next-word predictor can use none. The paper also tries leaving a selected token unchanged or replacing it at random.`,
              `缺的是「${words[n - 1]}」。填空时可以参考右边 ${4 - n} 个词，续写时一个也不能看。原论文还会随机换词，或保留部分选中的词。`,
            )}
          </p>
        </>
      );
    }
    case 'rag': {
      const a = n / 100,
        b = 1 - a;
      return (
        <>
          <Bars labels={['A', 'B']} values={[a, b]} warm={1} />
          <Formula>
            {num(a)} × 0.9 + {num(b)} × 0.2 = <b>{num(0.9 * a + 0.2 * b)}</b>
          </Formula>
          <p>
            {t(
              'Suppose the same token gets probability 0.9 given passage A and 0.2 given B. This is one step of a token-level mixture. The retriever can change the answer even with the generator fixed.',
              '同一个词元，看到材料 A 时概率为 0.9，看到 B 时为 0.2。这里演示逐词元混合中的一步。固定生成器，检索权重也会改变预测。',
            )}
          </p>
        </>
      );
    }
    case 'lora': {
      const { full, adapter } = m.lowRank(n);
      return (
        <>
          <Bars
            values={[full, adapter]}
            labels={['W', 'B, A']}
            total={Math.max(full, adapter)}
            fmt={fmt}
            warm={1}
          />
          <Formula>
            ΔW = BA
            <br />
            2,048 × {n} + {n} × 512 = {fmt(adapter)} · <b>{pct(adapter / full)}</b>
          </Formula>
          <p>
            {t(
              'A maps 512 inputs to r numbers. B maps those to 2,048 outputs. The original matrix stays fixed. The bars count trainable entries for this layer. Can you find a rank where the two factors cost more?',
              'A 把 512 维输入投到 r 维，B 再投到 2048 维。原矩阵保持不变。柱子比较这一层需要训练的数目。把秩调到多少，两个因子的参数反而更多？',
            )}
          </p>
        </>
      );
    }
    case 'rope': {
      const { q, k, dot } = m.rope(n, mode);
      return (
        <>
          <Switches
            label={t('Shift both positions', '同时移动两个位置')}
            items={['+0', '+1', '+2', '+3']}
            index={mode}
            change={change}
          />
          <div className="read-patches">
            <svg viewBox="0 0 208 208" aria-hidden="true">
              <circle cx={104} cy={104} r={89} stroke="var(--line-strong)" fill="none" />
              <path d="M104 10V198 M10 104H198" stroke="var(--line-strong)" />
              {[q, k].map(([x, y], i) => (
                <g
                  key={i}
                  transform={`translate(104 104) rotate(${num((-Math.atan2(y, x) * 180) / Math.PI)})`}
                >
                  <path
                    d={`M0 0h${i ? 74 : 89}l-9-8m9 8-9 8`}
                    stroke={i ? 'var(--orange)' : 'var(--blue)'}
                    strokeWidth={4}
                    fill="none"
                  />
                </g>
              ))}
            </svg>
            <p>
              Q = [{vars([...q])}]<br />K = [{vars([...k])}]<br />Q · K ≈ <b>{num(dot)}</b>
            </p>
          </div>
          <p>
            {t(
              'Rotate the two unit vectors by another 30° together. Their coordinates change but the dot product stays fixed. One arrow is drawn shorter to keep both visible. Real heads use several frequencies.',
              '把两个单位向量一起再转 30°。坐标变了，点积却不变。图中一支箭头画短些，方便看清重合位置。真实注意力头使用多组频率。',
            )}
          </p>
        </>
      );
    }
    case 'budget': {
      const { tokens } = m.trainingBudget(n);
      return (
        <>
          <QuestionPlot id="budget" n={n} zh={zh} />
          <Formula>
            6ND ≈ 7.68 × 10²⁰ FLOPs · D/N ≈ <b>{num(tokens / n)}</b>
          </Formula>
          <p>
            {t(
              'The curve holds a small illustrative training budget fixed. The authors estimated good allocations by training many models. The reported 70 billion parameters and 1.4 trillion tokens give a ratio of 20 for Chinchilla. Deployment cost and data quality can change the choice.',
              '曲线固定一笔示例训练预算。作者实际训练多组模型来估计合适的分配。报告中的 Chinchilla 有 700 亿参数，读了 1.4 万亿词元，两者的比值为 20。部署成本和数据质量也会影响选择。',
            )}
          </p>
        </>
      );
    }
    case 'flash': {
      const scores = [1, 2, -2, 4, -1, 3, 5, 0],
        v = [4, -2, 1, 5, 3, 9, 2, 6],
        r = m.blockRead(scores, v, n);
      return (
        <>
          <Cells values={scores} tone={(i) => 1 + (Math.floor(i / n) % 2)} />
          <Formula>
            V = [{vars(v)}]<br />
            {t('Running result', '逐块更新')} · {r.stages.map((s) => num(s.output)).join(' → ')}
          </Formula>
          <div className="read-fork">
            <span>
              {t('Full', '整行')} {fine(r.naive)}
            </span>
            <span>
              {t('Tiled', '分块')} {fine(r.output)}
            </span>
          </div>
          <p>
            {t(
              'Colors alternate at tile boundaries. Each new tile updates the running maximum, exponential sum and weighted sum. If the maximum rises, rescale the earlier totals. This checks one row of the math. Hardware traffic and runtime require a separate benchmark.',
              '颜色交替表示分块边界。每块更新最大值、指数和与加权和。最大值变大时，要把先前的和换到新尺度。这里只核对一行的结果。显存访问量和速度需要另行实测。',
            )}
          </p>
          <details>
            <summary>{t('Inspect each tile', '检查每个分块')}</summary>
            <table>
              <thead>
                <tr>
                  <th>{t('Tile', '块')}</th>
                  <th>max</th>
                  <th>Σ exp</th>
                  <th>Σ exp × V</th>
                </tr>
              </thead>
              <tbody>
                {r.stages.map((s, i) => (
                  <tr key={i}>
                    <td>{i + 1}</td>
                    <td>{s.max}</td>
                    <td>{num(s.total)}</td>
                    <td>{num(s.weighted)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </details>
        </>
      );
    }
    case 'draft': {
      const d = m.draftAcceptance(n);
      return (
        <>
          <Bars labels={['A', 'B', 'C']} values={d.q} />
          <Formula>
            {t('Target', '目标')} p = [0.5, 0.3, 0.2]
            <br />Σ min(p, q) = <b>{pct(d.accept)}</b>
            <br />
            {t('After correction', '修正后')} = [{vars(d.output)}]
          </Formula>
          <p>
            {t(
              'Keep the overlap with the target. On rejection, draw from the remaining positive part of p − q after normalizing it. Changing the draft changes acceptance without changing the final distribution here. This is the one-token case.',
              '先保留与目标分布重叠的部分。拒绝时，把 p − q 的正数部分归一化后重抽。草稿改变接收率，这里最终分布保持不变。例子只看一个词元。',
            )}
          </p>
        </>
      );
    }
    case 'dpo':
      return (
        <>
          <Formula>
            −ln σ(0.2 × {n}) = <b>{num(m.dpoLoss(n))}</b>
          </Formula>
          <Bars values={[1 / (1 + Math.exp(-0.2 * n))]} labels={[t('Pair score', '偏好分值')]} />
          <p>
            {t(
              'Compare the log probability ratio of the chosen reply to the rejected one, then subtract the same ratio in log units for a fixed reference model. At zero change this pair costs ln 2. The score describes the pair under the assumed preference model.',
              '先算偏好回复与落选回复的对数概率之差，再减去固定参考模型的同一差值。差值为零时，这一对的损失是 ln 2。这里的分值取决于所用的偏好模型。',
            )}
          </p>
        </>
      );
    case 'paging': {
      const pages = Math.ceil(n / 8);
      return (
        <>
          {range(pages).map((i) => (
            <Cells
              key={i}
              values={range(8).map((j) => (i * 8 + j < n ? i * 8 + j + 1 : '·'))}
              tone={(j) => (i * 8 + j < n ? 1 : 0)}
            />
          ))}
          <Formula>
            {pages} × 8 − {n} = <b>{pages * 8 - n}</b> {t('empty slots', '个空位')}
          </Formula>
          <p>
            {t(
              'Allocate eight slots per page. Only the last page can be partly filled in this single-request example. Try a multiple of eight, then add one token.',
              '每页分 8 格。这里只有一条请求，只有尾页可能没装满。先调到 8 的倍数，再加一个词元。',
            )}
          </p>
        </>
      );
    }
    case 'group': {
      const adv = m.advantage(n);
      return (
        <>
          <Cells values={adv.map((_, i) => (i < n ? '✓' : '×'))} tone={(i) => (i < n ? 1 : 2)} />
          <Formula>
            {t('Relative scores', '相对得分')} = [{vars(adv)}]
          </Formula>
          <p>
            {n > 0 && n < 8
              ? t(
                  'Subtract the group mean from each binary reward and divide by the population standard deviation. This isolates the advantage in Eq. 3. It omits the rest of the training objective.',
                  '每个 0 或 1 的奖励减去组均值，再除以总体标准差。这里只看式 3 的优势，省去了训练目标中的其他项。',
                )
              : t(
                  'All rewards agree, so the standard deviation is zero. The ratio would be undefined. This demo displays zeros to denote no within-group distinction.',
                  '全部奖励相同，标准差为零。此时比值没有定义。演示用全零表示组内没有区分信号。',
                )}
          </p>
        </>
      );
    }
    case 'pass':
      return (
        <>
          <Cells values={range(10).map((i) => (i < 2 ? '✓' : '×'))} tone={(i) => (i < 2 ? 1 : 0)} />
          <Bars labels={[`pass@${n}`]} values={[m.scorePass(n)]} />
          <Formula>
            1 − C(8, {n}) / C(10, {n}) ≈ {num(m.scorePass(n))}
          </Formula>
          <p>
            {t(
              'Two of ten candidate programs passed. Draw k different candidates uniformly. Subtract the chance that all fail from one. If k exceeds eight, at least one must pass. A high pass@k can still hide a poor first attempt.',
              '10 个候选程序里 2 个通过。等概率抽出 k 个不同程序，用 1 减去全部失败的概率。抽超过 8 个就必然有一个通过。pass@k 很高时，第一次作答也可能很差。',
            )}
          </p>
        </>
      );
    case 'q': {
      const { next, target } = m.valueUpdate(n);
      return (
        <>
          <Flow items={['Q = 2', '1 + 0.9 × 4 = ' + target, 'Q′ = ' + num(next)]} />
          <Formula>
            2 + {n} × ({target} − 2) = <b>{num(next)}</b>
          </Formula>
          <p>
            {t(
              'An action earns 1. The best estimated future action is worth 4 in a nonterminal state. With a 0.9 discount, the target is 4.6. The learning rate sets how far the old estimate moves toward it.',
              '一次动作得到 1，下一状态尚未结束，最佳动作估值为 4。折扣 0.9 时，目标为 4.6。学习率决定旧估计往目标靠多近。',
            )}
          </p>
        </>
      );
    }
    case 'ppo': {
      const adv = mode ? -1 : 1,
        v = m.pairClip(n, adv);
      return (
        <>
          <Switches
            items={['A = +1', 'A = −1']}
            index={mode}
            change={change}
            label={t('Advantage', '优势')}
          />
          <Formula>
            min({num(v.direct)}, {num(v.clipped)}) = <b>{num(v.min)}</b>
          </Formula>
          <p>
            {t(
              'Compare the raw ratio times the advantage with a version using a ratio clipped to [0.8, 1.2]. Maximize the smaller one. Flip the sign. Which side now goes flat? This is a single term of the objective.',
              '用原始概率比乘优势，再用截到 [0.8, 1.2] 的概率比乘优势，取较小的一项去最大化。把优势翻转，哪一边会变平？这里只算目标中的一项。',
            )}
          </p>
        </>
      );
    }
    case 'graph': {
      const { original, updated } = m.graphStep(n);
      return (
        <>
          <Cells values={original} tone={(i) => (i === 1 ? 2 : 1)} />
          <Formula>
            {t('Center after one step', '一步后的中心值')} = 1/√6 + {n}/3 + 0/√6 ≈{' '}
            <b>{num(updated[1]!)}</b>
          </Formula>
          <Cells values={updated.map(num)} tone={(i) => (i === 1 ? 2 : 1)} />
          <p>
            {t(
              'Three nodes form a chain. Add a self-loop at each node and their degrees become 2, 3, 2. Each neighbor contributes its value divided by the square root of the two degrees multiplied together. Here the learned weight and activation are the identity.',
              '三个节点连成一条链，各加一条自环后度数为 2、3、2。每个相邻节点用自己的值除以两端度数乘积的平方根。这里把权重与激活都设为恒等映射。',
            )}
          </p>
        </>
      );
    }
    case 'diffuse':
      return (
        <>
          <QuestionPlot id="noise" n={n} zh={zh} />
          <p>
            <MiniCaption id="noise" n={n} zh={zh} />
          </p>
        </>
      );
  }
}

export default function PaperExperiment({
  example: e,
  locale,
}: {
  example: PaperDemo;
  locale: Locale;
}) {
  const zh = locale === 'zh';
  const [value, choose] = useState(e.initial);
  const [version, reset] = useState(0);
  const shown = e.kind === 'patch' ? 2 ** value : value;
  return (
    <section className="read-demo" id="try" data-pagefind-ignore>
      <div className="read-heading">
        <b>{zh ? '动手验算' : 'Try the idea'}</b>
        <button
          type="button"
          onClick={() => {
            choose(e.initial);
            reset(version + 1);
          }}
        >
          <RotateCcw size={16} />
          {zh ? '重置' : 'Reset'}
        </button>
      </div>
      <h2>{e.title[locale]}</h2>
      <label className="read-knob">
        <span>{e.knob[locale]}</span>
        <input
          type="range"
          min={e.min}
          max={e.max}
          step={e.step}
          aria-valuetext={String(shown)}
          value={value}
          onChange={(event) => choose(+event.target.value)}
        />
        <output>{shown}</output>
      </label>
      <div className="read-computation" aria-live="polite">
        <Experiment key={version} kind={e.kind} n={value} zh={zh} />
      </div>
      <div className="read-footer">
        <a href={`/${locale}/${e.path}`}>
          {zh ? '继续实验' : 'Go deeper'} <ArrowRight size={17} />
        </a>
        <a href={e.source} target="_blank" rel="noopener noreferrer">
          {zh ? '核对方法' : 'Check the method'} · {e.where} ↗
        </a>
      </div>
      <small>
        {zh
          ? '这里的数字来自教学算例。往下读，可以核对原文的结论和适用条件。'
          : 'These numbers come from a teaching example. Below, check what the paper found and under which conditions.'}
      </small>
    </section>
  );
}

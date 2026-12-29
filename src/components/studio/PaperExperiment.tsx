import { flushSync } from 'react-dom';
import { withReadyControls } from '../withReadyControls';
import { useEffect, useState, type ReactNode } from 'react';
import { ChangePlot } from './ChangePlot';
import { MathLine } from './MathLine';
import Formula from '../lesson/Formula';
import { PaperProgram } from './PaperProgram';
import { studioProgram } from '../../lib/studio-program';
import { StudioWalk } from './StudioWalk';
import '../../styles/studio-walk.css';
import '../../styles/paper-trace.css';
import { readStudio, readStudioPart, studioURL } from '../../lib/paper-lab-url';
import {
  paperSolution,
  readTile,
  sampleScores as scores,
  sampleValues as v,
  paperFocusCount,
  paperStart,
  recoverPaper,
} from '../../lib/paper-equations';
import { number as f } from '../../lib/worked';
import { ArrowRight, RotateCcw } from 'lucide-react';
import type { Locale } from '../../lib/types';
import type { ExperimentKind, PaperDemo } from '../../data/paper-experiments';
import * as m from '../../lib/paper-lab';
import { pct, fine, Switches, VisualBar } from './StudioSteps';
import { formatNumber } from '../../lib/kv-lab';
import { range } from '../../lib/question-math';
import { QuestionPlot } from './QuestionPlots';
import '../../styles/studio.css';
import '../../styles/paper-examples.css';

const num = (a: number) => String(Number(a.toFixed(3)));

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
function Experiment({
  kind,
  n,
  zh,
  mode,
  focus,
  change,
  pick,
}: {
  kind: ExperimentKind;
  n: number;
  zh: boolean;
  mode: number;
  focus: number;
  change: (x: number) => void;
  pick: (i: number) => void;
}) {
  const solutions = paperSolution(kind, n, mode, focus);
  const calc = (
    <section
      className="read-solve"
      aria-live="polite"
      aria-label={zh ? '公式与代入' : 'Equations with numbers'}
    >
      {solutions.map((s, k) => (
        <MathLine key={k} zh={zh} compact label={zh ? s.zh : s.en} rule={s.rule} value={s.value} />
      ))}
    </section>
  );
  const inspect = (en: string, cn: string, titles: string[]) => (
    <div className="read-choose">
      <span>{zh ? cn : en}</span>
      <Switches label={zh ? cn : en} items={titles} index={focus} change={pick} />
    </div>
  );
  const t = (en: string, cn: string) => (zh ? cn : en);
  switch (kind) {
    case 'attention': {
      const { logits, weights, values } = m.attentionRow(1, mode === 1, n);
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
              <button
                key={i}
                type="button"
                aria-pressed={focus === i}
                data-hidden={!mode && i > 1}
                onClick={() => pick(i)}
              >
                <b>
                  {zh ? '词' : 'Word'} {i + 1}
                </b>
                <span>{!mode && i > 1 ? '−∞' : num(s)}</span>
                <VisualBar fraction={weights[i]!} warm={i === 3} />
                <strong>{pct(weights[i]!)}</strong>
                <small>
                  {t('Value', '值')} {values[i]}
                </small>
              </button>
            ))}
          </div>
          <small>
            {t(
              'Choose any word. S contains the positions the reader can see. The slider gives the score before masking.',
              '任选一个词。S 是当前位置能看到的词序号集合。滑块给出加遮罩前的分数。',
            )}
          </small>
          {calc}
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
          <Flow
            items={[
              <Formula tex={`w=${f(n)}`} />,
              <Formula tex={`u=2w=${f(u)}`} />,
              <Formula tex={`L=u^2+3u=${f(u * u + 3 * u)}`} />,
            ]}
          />
          <div className="read-fork">
            <span>
              <Formula tex={String.raw`u^2\to 2u=${f(2 * u)}`} />
            </span>
            <b>+</b>
            <span>
              <Formula tex={String.raw`3u\to 3`} />
            </span>
          </div>
          {calc}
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
      const { m: first, v } = m.adamFirst(n);
      return (
        <>
          <Flow
            items={[
              <Formula tex={`g=${f(n)}`} />,
              <Formula tex={`m_1=${f(first)}`} />,
              <Formula tex={String.raw`\hat m_1=${f(n)}`} />,
            ]}
          />
          <Flow
            items={[
              <Formula tex={`g^2=${f(n * n)}`} />,
              <Formula tex={`v_1=${f(v, 8)}`} />,
              <Formula tex={String.raw`\hat v_1=${f(n * n)}`} />,
            ]}
          />
          {calc}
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
            <span>
              <Formula tex="x=2" />
            </span>
            <b>+</b>
            <span>
              <Formula tex={`F(x)=${f(n)}`} />
            </span>
          </div>
          {calc}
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
              {count} {t('patches', '个图块')} + 1 {t('class token', '个分类词元')}
              <br />
              {fmt(scores)} {t('scores', '个分数')}
            </p>
          </div>
          {calc}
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
          {inspect('Trace a caption', '选择描述', ['A', 'B', 'C'])}
          <small>{scores.map((s, i) => 'ABC'[i] + ' · ' + num(s)).join('   /   ')}</small>
          {calc}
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
          <small>
            {t('Fill in a gap · visible context S', '填空 · 可见上下文 S · 猫坐在窗台上')}
          </small>
          <Cells
            values={words.map((w, i) => (i === n - 1 ? '?' : w))}
            tone={(i) => (i === n - 1 ? 2 : 1)}
          />
          <small>{t('Predict from prefix C', '根据前文 C 猜同一个词')}</small>
          <Cells
            values={words.map((w, i) => (i < n - 1 ? w : i === n - 1 ? '?' : '×'))}
            tone={(i) => (i < n - 1 ? 1 : i === n - 1 ? 2 : 0)}
          />
          {calc}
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
          {calc}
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
          {calc}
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
              <Formula tex={String.raw`q^\top k\approx ${num(dot)}`} />
              <br />
              {t('Blue · query', '蓝色 · 查询')}
              <br />
              {t('Orange · key', '橙色 · 键')}
            </p>
          </div>
          {calc}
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
      return (
        <>
          <QuestionPlot id="budget" n={n} zh={zh} />
          {calc}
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
      const { r, index, now } = readTile(n, focus);
      return (
        <>
          <p>
            {t(
              'Choose a tile. Each cell pairs a score with the value beneath it. The colored cells belong to tile T.',
              '选中一个分块。每格上方是分数，下方是值。高亮的格子组成分块 T。',
            )}
          </p>
          <div className="read-tiles">
            {scores.map((s, i) => (
              <button
                type="button"
                key={i}
                onClick={() => pick(Math.floor(i / n))}
                aria-pressed={index === Math.floor(i / n)}
                data-alt={Math.floor(i / n) % 2 === 0}
                aria-description={t(
                  `Score ${s}, value ${v[i]}. Select tile ${Math.floor(i / n) + 1}`,
                  `分数 ${s}，值 ${v[i]}。选择分块 ${Math.floor(i / n) + 1}`,
                )}
              >
                <b>{s}</b> <span>{v[i]}</span>
                <span className="sr-only">{t(` · Position ${i + 1}`, ` · 位置 ${i + 1}`)}</span>
              </button>
            ))}
          </div>
          {inspect(
            'Trace tile',
            '选择分块',
            r.stages.map((_, i) => String(i + 1)),
          )}
          <small>
            {t('Running output', '当前累计输出')} · {t('positions', '位置')} 1–
            {now.start + now.width} / 8 · <b>{fine(now.output)}</b>
          </small>
          {calc}
          <div className="read-fork">
            <span>
              {t('Full row · 8 positions', '整行 · 8 个位置')} {fine(r.naive)}
            </span>
            <span>
              {t('All tiles · 8 positions', '全部分块 · 8 个位置')} {fine(r.output)}
            </span>
          </div>
          <p>
            {t(
              'Z is the sum of the exponentials. H weights each value by the same exponentials and adds them up. A higher maximum rescales both sums by c. Both start at zero. Only the final tile has seen the whole row. To measure GPU speed you would need a separate timing experiment.',
              'Z 累加指数项，H 把这些项乘以对应的值再累加。最大值升高时，两个累计量同时乘以 c。第一块开始前，两者都是零。到最后一块，才算完了整行。GPU 速度需要另行计时。',
            )}
          </p>
          <details>
            <summary>{t('Inspect each tile', '检查每个分块')}</summary>
            <table>
              <thead>
                <tr>
                  <th>{t('Tile', '块')}</th>
                  <th>
                    <Formula tex="m'" />
                  </th>
                  <th>
                    <Formula tex="Z'" />
                  </th>
                  <th>
                    <Formula tex="H'" />
                  </th>
                </tr>
              </thead>
              <tbody>
                {r.stages.map((s, i) => (
                  <tr key={i} data-active={i === index}>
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
          {inspect('Trace a token', '选择词元', ['A', 'B', 'C'])}
          <small>
            {t('Target p', '目标分布 p')} · 0.5 / 0.3 / 0.2
            <br />
            {t('After correction', '修正后')} · {d.output.map(num).join(' / ')}
          </small>
          {calc}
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
          {calc}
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
          {calc}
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
          <Cells values={adv.map(num)} tone={(i) => (i < n ? 1 : 2)} />
          {calc}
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
          {calc}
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
          <Flow
            items={[
              <Formula tex="Q=2" />,
              <Formula tex={`y=${f(target)}`} />,
              <Formula tex={`Q'=${f(next)}`} />,
            ]}
          />
          {calc}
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
          <Bars
            labels={zh ? ['原始项', '截断项'] : ['Raw term', 'Clipped term']}
            values={[v.direct, v.clipped].map(Math.abs)}
            total={1.8}
            fmt={(x) => num(adv * x)}
            warm={1}
          />
          <small>
            {t(
              'Length shows magnitude. The numbers keep their signs.',
              '长度表示绝对值，数值保留正负号。',
            )}
          </small>
          {calc}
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
          <div className="read-graph">
            {original.map((x, j) => (
              <button type="button" key={j} aria-pressed={j === focus} onClick={() => pick(j)}>
                <span>
                  {t('Node ', '节点 ')}
                  {j + 1}
                </span>
                <b>{num(x)}</b>
                <span>↓</span>
                <b>{num(updated[j]!)}</b>
              </button>
            ))}
          </div>
          {calc}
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
          <QuestionPlot id="noise" n={n} zh={zh} point={focus} />
          <div className="read-axes">
            {[true, false].map((vertical) => (
              <label key={String(vertical)}>
                <b>
                  {vertical ? t('Row', '行') : t('Column', '列')} ·{' '}
                  {1 + (vertical ? Math.floor(focus / 9) : focus % 9)}
                </b>
                <input
                  type="range"
                  min={1}
                  max={9}
                  step={1}
                  value={1 + (vertical ? Math.floor(focus / 9) : focus % 9)}
                  onChange={(e) =>
                    pick(
                      vertical
                        ? (e.currentTarget.valueAsNumber - 1) * 9 + (focus % 9)
                        : Math.floor(focus / 9) * 9 + e.currentTarget.valueAsNumber - 1,
                    )
                  }
                />
              </label>
            ))}
          </div>
          {calc}
          <p>
            {t(
              'Keep the noise sample fixed. Here t is a fraction of noise power. The original model gets a discrete step with its own schedule. Blue intensity is clipped for display. The calculation uses the unclipped number. Generating a new image also needs a reverse model.',
              '固定同一份噪声。这里 t 是噪声功率系数。论文按离散时间步查表取得系数。蓝色深浅有显示范围，代入公式时保留原值。要生成新图还需要反向模型。',
            )}
          </p>
        </>
      );
  }
}

function PaperExperiment({ example: e, locale }: { example: PaperDemo; locale: Locale }) {
  const zh = locale === 'zh';
  const [state, set] = useState(() => paperStart(e));
  const [step, showStep] = useState(0);
  const [mounted, ready] = useState(false);
  useEffect(() => {
    const restore = () => {
      set(readStudio(e, location.search));
      showStep(readStudioPart(location.search));
    };
    restore();
    ready(true);
    window.addEventListener('popstate', restore);
    // A deliberate jump moves focus to this control. Commit the new
    // value before the browser or a screen reader inspects it.
    const preset = () => flushSync(restore);
    window.addEventListener('aiwiki:paper-preset', preset);
    return () => {
      window.removeEventListener('popstate', restore);
      window.removeEventListener('aiwiki:paper-preset', preset);
    };
  }, [e]);
  function change(next: typeof state, part = step, inspect = false) {
    const valid = recoverPaper(e, next);
    set(valid);
    showStep(part);
    try {
      const target = studioURL(location.href, e, valid, part);
      if (inspect) target.hash = 'studio-steps';
      history.replaceState(history.state, '', target);
    } catch {
      /* The lab stays usable in a restricted preview. */
    }
  }
  const { value, mode, focus } = state;
  const current = studioProgram(e, state, locale);
  const shown = e.kind === 'patch' ? 2 ** value : value;
  function select(value: number) {
    change({ ...state, value, focus: Math.min(state.focus, paperFocusCount(e.kind, value) - 1) });
  }
  return (
    <section className="read-demo" id="try" tabIndex={-1} data-ready={mounted} data-pagefind-ignore>
      <div className="read-heading">
        <b>{zh ? '动手验算' : 'Try the idea'}</b>
        <button
          type="button"
          onClick={() => {
            change(paperStart(e), 0);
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
          onChange={(event) => select(event.currentTarget.valueAsNumber)}
        />
        <output>{shown}</output>
      </label>
      <ChangePlot locale={locale} e={e} value={value} focus={focus} mode={mode} select={select} />
      <div className="read-computation">
        <Experiment
          kind={e.kind}
          n={value}
          zh={zh}
          mode={mode}
          focus={focus}
          pick={(focus) => change({ ...state, focus })}
          change={(mode) => change({ ...state, mode })}
        />
      </div>
      <StudioWalk
        demo={e}
        lang={locale}
        state={state}
        step={step}
        setting={current.setting}
        select={(s) => change(state, s, true)}
      />
      <PaperProgram paper={e.paper} current={current} locale={locale} />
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

export default withReadyControls(PaperExperiment);

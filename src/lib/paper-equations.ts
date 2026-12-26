import type { ExperimentKind, PaperDemo } from '../data/paper-experiments';
import * as m from './paper-lab';
import { pair, aligned as rows, probability as p, number as f, par, plus, matrix } from './worked';
import { noisy, shape } from './question-math';
const t = String.raw;
const integer = (x: number) => x.toLocaleString('en-US').replaceAll(',', String.raw`\,`);
const small = (x: number) => (Math.abs(x) < 1e-13 ? '0' : f(x, 5));
const vec = (a: readonly number[]) =>
  matrix(
    a.map((x) => [Math.abs(x) < 1e-13 ? 0 : x]),
    4,
  );
export const sampleScores = [1, 2, -2, 4, -1, 3, 5, 0],
  sampleValues = [4, -2, 1, 5, 3, 9, 2, 6];

export function readTile(width: number, tile: number) {
  const r = m.blockRead(sampleScores, sampleValues, width);
  const index = Math.min(Math.max(0, tile), r.stages.length - 1);
  const now = r.stages[index]!,
    before = r.stages[index - 1];
  const scale = before ? Math.exp(before.max - now.max) : 0;
  let add = 0,
    weighted = 0;
  for (let i = now.start; i < now.start + now.width; i++) {
    const mass = Math.exp(sampleScores[i]! - now.max);
    add += mass;
    weighted += mass * sampleValues[i]!;
  }
  return { r, index, now, before, scale, add, weighted };
}

export const paperModeCount = (kind: ExperimentKind) =>
  kind === 'rope' ? 4 : kind === 'attention' || kind === 'ppo' ? 2 : 1;
export const paperFocusCount = (kind: ExperimentKind, n: number) =>
  kind === 'attention'
    ? 4
    : kind === 'flash'
      ? Math.ceil(8 / n)
      : kind === 'diffuse'
        ? 81
        : kind === 'contrast' || kind === 'draft' || kind === 'graph'
          ? 3
          : 1;
export function paperStart(e: PaperDemo) {
  return {
    value: e.initial,
    mode: 0,
    focus:
      e.kind === 'attention'
        ? 3
        : e.kind === 'flash' || e.kind === 'graph'
          ? 1
          : e.kind === 'diffuse'
            ? 40
            : 0,
  };
}
export function recoverPaper(e: PaperDemo, input: unknown) {
  const start = paperStart(e);
  if (!input || typeof input !== 'object') return start;
  const { value, mode, focus } = input as Record<string, number>;
  if (typeof value !== 'number' || !Number.isFinite(value) || value < e.min || value > e.max)
    return start;
  const index = (value - e.min) / e.step;
  if (Math.abs(index - Math.round(index)) > 1e-8) return start;
  const valid = (v: unknown, max: number): v is number =>
    Number.isInteger(v) && Number(v) >= 0 && Number(v) < max;
  return {
    value,
    mode: valid(mode, paperModeCount(e.kind)) ? mode : start.mode,
    focus: valid(focus, paperFocusCount(e.kind, value)) ? focus : 0,
  };
}

export function paperSolution(kind: ExperimentKind, n: number, mode = 0, focus = 0) {
  const z = (en: string, zh: string, rule: string, value: string) => ({
    en,
    zh,
    ...pair(rule, value),
  });
  const i = Math.min(Math.max(0, focus), paperFocusCount(kind, n) - 1);
  switch (kind) {
    case 'attention': {
      const r = m.attentionRow(1, !!mode, n);
      const used = mode ? 4 : 2,
        allowed = i < used;
      const denominator = r.logits.slice(0, used).reduce((a, s) => a + Math.exp(s), 0);
      const weight = r.weights[i]!;
      return [
        z(
          `Weight on word ${i + 1}`,
          `第 ${i + 1} 个词的权重`,
          rows(
            t`Z&=\sum_{j\in S}e^{s_j}`,
            t`a_i&=\begin{cases}e^{s_i}/Z&i\in S\\0&i\notin S\end{cases}`,
          ),
          rows(
            t`S&=\{${r.logits
              .slice(0, used)
              .map((_, i) => i + 1)
              .join(',')}\}`,
            t`Z&\approx ${f(denominator)}`,
            t`s_{${i + 1}}&=${f(r.logits[i]!)}`,
            t`a_{${i + 1}}&${allowed ? t`\approx ${p(weight)}` : '=0'}`,
          ),
        ),
        z(
          'Contribution and full output',
          '这个词的贡献与总输出',
          rows(t`c_i&=a_i v_i`, t`o&=\sum_j c_j`),
          rows(
            t`v_{${i + 1}}&=${r.values[i]}`,
            t`c_{${i + 1}}&\approx ${f(weight * r.values[i]!)}`,
            t`o&\approx ${f(r.output)}`,
          ),
        ),
      ];
    }
    case 'gradient': {
      const u = 2 * n;
      return [
        z(
          'Forward through both branches',
          '两条支路的前向计算',
          rows(t`u&=2w`, t`L&=u^2+3u`),
          rows(t`w&=${f(n)}`, t`u&=${f(u)}`, t`L&=${f(u * u + 3 * u)}`),
        ),
        z(
          'Add at the fork, then multiply',
          '在分叉处先相加，再相乘',
          rows(t`\frac{dL}{du}&=2u+3`, t`\frac{dL}{dw}&=\frac{dL}{du}\frac{du}{dw}`),
          rows(
            t`\frac{dL}{du}&=${f(2 * u)}+3`,
            t`\frac{dL}{dw}&=${par(2 * u + 3)}\cdot 2`,
            t`&=${f(4 * u + 6)}`,
          ),
        ),
      ];
    }
    case 'adam': {
      const a = m.adamFirst(n);
      return [
        z(
          'Correct two moving averages',
          '校正两个移动平均',
          rows(t`\hat m_1&=\frac{m_1}{1-\beta_1}=g`, t`\hat v_1&=\frac{v_1}{1-\beta_2}=g^2`),
          rows(
            t`m_1&=0.1\cdot ${par(n)}`,
            t`&=${f(a.m)}`,
            t`v_1&=0.001\cdot ${f(n * n)}`,
            t`&=${f(a.v, 8)}`,
          ),
        ),
        z(
          'First step from 1',
          '从 1 开始的第一步',
          rows(t`\Delta&=\frac{0.03\,\hat m_1}{\sqrt{\hat v_1}+10^{-8}}`, t`w_1&=1-\Delta`),
          rows(
            t`\Delta&=\frac{0.03\cdot ${par(n)}}{${f(Math.abs(n))}+10^{-8}}`,
            t`w_1&\approx ${f(a.next, 10)}`,
          ),
        ),
      ];
    }
    case 'residual':
      return [
        z(
          'Identity shortcut before activation',
          '激活前的恒等捷径',
          'y=x+F(x)',
          rows(t`y&=2${plus(n)}`, t`&=${f(2 + n)}`),
        ),
      ];
    case 'patch': {
      const side = 2 ** n,
        r = m.patches(side);
      return [
        z(
          'Split the image into squares',
          '把图像切成方块',
          t`N=\left(\frac{224}{P}\right)^2`,
          t`N=\left(\frac{224}{${side}}\right)^2=${r.count}`,
        ),
        z(
          'Pairwise scores per head',
          '每个头的分数个数',
          t`S=(N+1)^2`,
          rows(t`S&=(${r.count}+1)^2`, t`&=${integer(r.scores)}`),
        ),
      ];
    }
    case 'contrast': {
      const { scores, probs } = m.rankLabels(n),
        d = [0, 60, 120][i]!,
        u = 'ABC'[i];
      const parts = scores.map((x) => Math.exp(5 * x));
      return [
        z(
          `Cosine for caption ${u}`,
          `描述 ${u} 的余弦`,
          t`s_i=\cos(\theta-\theta_i)`,
          rows(t`s_{${u}}&=\cos(${n - d}^\circ)`, t`&\approx ${small(scores[i]!)}`),
        ),
        z(
          'Scale, exponentiate and divide',
          '缩放后取指数，再相除',
          t`p_i=\frac{e^{5s_i}}{\sum_j e^{5s_j}}`,
          rows(
            t`p_{${u}}&\approx\frac{${f(parts[i]!)}}{${f(parts.reduce((a, b) => a + b, 0))}}`,
            t`&\approx ${p(probs[i]!)}`,
          ),
        ),
      ];
    }
    case 'bert': {
      const rest = [1, 2, 3, 4].filter((x) => x !== n);
      return [
        z(
          'Context when one word is masked',
          '遮住一个词时的上下文',
          t`S=\{1,2,3,4\}\setminus\{i\}`,
          rows(t`i&=${n}`, t`S&=\{${rest.join(',')}\}`, t`|S|&=3`),
        ),
        z(
          'Context for left-to-right prediction',
          '从左到右预测时的上下文',
          t`C=\{j:1\le j<i\}`,
          rows(
            t`C&=${n === 1 ? t`\emptyset` : t`\{${rest.slice(0, n - 1).join(',')}\}`}`,
            t`|C|&=${n - 1}`,
          ),
        ),
      ];
    }
    case 'rag': {
      const a = n / 100,
        b = 1 - a;
      return [
        z(
          'One token, two possible sources',
          '一个词元，两条候选材料',
          rows(t`P(y)&=\sum_{j\in\{A,B\}}r_jp_j`, t`r_B&=1-r_A`),
          rows(
            t`r_Ap_A&=${f(a)}\cdot 0.9`,
            t`r_Bp_B&=${f(b)}\cdot 0.2`,
            t`P(y)&=${f(0.9 * a + 0.2 * b)}`,
          ),
        ),
      ];
    }
    case 'lora': {
      const { full, adapter } = m.lowRank(n);
      return [
        z(
          'Two factors for one update',
          '用两个因子表示一次更新',
          rows(t`\Delta W&=BA`, t`A&\in\mathbb R^{r\times512}`, t`B&\in\mathbb R^{2048\times r}`),
          rows(t`r&=${n}`, t`N_{A,B}&=2560\cdot ${n}`, t`&=${integer(adapter)}`),
        ),
        z(
          'Trainable parameters vs. full matrix',
          '可训练参数量与原矩阵的比值',
          t`\rho=\frac{r(2048+512)}{2048\cdot512}`,
          rows(
            t`\rho&=\frac{${integer(adapter)}}{${integer(full)}}`,
            t`&\approx ${f((100 * adapter) / full, 3)}\%`,
          ),
        ),
      ];
    }
    case 'rope': {
      const { q, k, dot } = m.rope(n, mode);
      return [
        z(
          'Rotate both arrows',
          '旋转两支箭头',
          rows(t`q&=R_{m\theta}(1,0)^\top`, t`k&=R_{(m+d)\theta}(0,1)^\top`),
          rows(t`q&\approx ${vec(q)}`, t`k&\approx ${vec(k)}`),
        ),
        z(
          'Only the difference remains',
          '点积只剩下相对位移',
          rows(t`q^\top k&=\cos(90^\circ+d\theta)`, t`&=-\sin(d\theta)`),
          rows(t`m&=${mode}`, t`d&=${n}`, t`\theta&=30^\circ`, t`q^\top k&\approx ${small(dot)}`),
        ),
      ];
    }
    case 'budget': {
      const { tokens } = m.trainingBudget(n);
      return [
        z(
          'Fixed training budget',
          '固定的训练计算量',
          rows(t`C&\approx 6ND`, t`&=7.68\cdot10^{20}`),
          rows(
            t`N&=${n}\cdot10^9`,
            t`D&=\frac{128}{${n}}\cdot10^9`,
            t`&\approx ${f(tokens)}\cdot10^9`,
          ),
        ),
        z(
          'Tokens per parameter',
          '每个参数分到的词元数',
          t`\frac DN=\frac{C}{6N^2}`,
          t`\frac DN\approx ${f(tokens / n)}`,
        ),
      ];
    }
    case 'flash': {
      const { index, now, before, scale, add, weighted } = readTile(n, focus);
      return [
        z(
          `Tile ${index + 1} · change the scale`,
          `第 ${index + 1} 块 · 换算尺度`,
          rows(t`m'&=\max(m,\max_{i\in T}s_i)`, t`c&=e^{m-m'}`, t`u_i&=e^{s_i-m'}`),
          rows(
            t`m&=${before ? f(before.max) : t`-\infty`}`,
            t`m'&=${now.max}`,
            t`c&\approx ${f(scale)}`,
          ),
        ),
        z(
          'Update the two sums',
          '更新两个累计量',
          rows(t`Z'&=cZ+\sum_{i\in T}u_i`, t`H'&=cH+\sum_{i\in T}u_iv_i`, t`o'&=H'/Z'`),
          rows(
            t`cZ&\approx ${f((before?.total ?? 0) * scale)}`,
            t`\sum u_i&\approx ${f(add)}`,
            t`Z'&\approx ${f(now.total)}`,
            t`cH&\approx ${f((before?.weighted ?? 0) * scale)}`,
            t`\sum u_i v_i&\approx ${f(weighted)}`,
            t`H'&\approx ${f(now.weighted)}`,
            t`o'&\approx ${f(now.output)}`,
          ),
        ),
      ];
    }
    case 'draft': {
      const d = m.draftAcceptance(n);
      const letter = 'ABC'[i];
      return [
        z(
          'Chance the draft survives',
          '草稿被接受的概率',
          rows(t`b_i&=\min(p_i,q_i)`, t`\alpha&=\sum_i b_i`),
          rows(
            t`p_{${letter}}&=${p(d.p[i]!)}`,
            t`q_{${letter}}&=${p(d.q[i]!)}`,
            t`b_{${letter}}&=${p(d.common[i]!)}`,
            t`\alpha&\approx ${p(d.accept)}`,
          ),
        ),
        z(
          `After rejection · token ${letter}`,
          `拒绝后重抽 · 词元 ${letter}`,
          rows(t`r_i&=\frac{[p_i-q_i]_+}{1-\alpha}`, t`P_i&=b_i+(1-\alpha)r_i`),
          rows(
            t`r_{${letter}}&\approx ${p(d.correction[i]!)}`,
            t`1-\alpha&\approx ${p(1 - d.accept)}`,
            t`P_{${letter}}&\approx ${p(d.output[i]!)}`,
          ),
        ),
      ];
    }
    case 'dpo': {
      const s = 1 / (1 + Math.exp(-0.2 * n));
      return [
        z(
          'Reference-adjusted log odds',
          '减去参考模型的对数几率',
          rows(t`r_\pi&=\ln\frac{\pi(y_+\mid x)}{\pi(y_-\mid x)}`, t`m&=r_\pi-r_{\rm ref}`),
          rows(t`m&=${f(n)}`, t`\beta m&=0.2\cdot${par(n)}`, t`&=${f(0.2 * n)}`),
        ),
        z(
          'Loss for one preference pair',
          '一对偏好的损失',
          rows(t`s&=\sigma(\beta m)`, t`L&=-\ln s`),
          rows(t`s&\approx ${p(s)}`, t`L&\approx ${f(m.dpoLoss(n))}`),
        ),
      ];
    }
    case 'paging': {
      const pages = Math.ceil(n / 8);
      return [
        z(
          'Pages of eight slots',
          '每页八个位置',
          rows(t`P&=\left\lceil N/8\right\rceil`, t`W&=8P-N`),
          rows(
            t`P&=\left\lceil ${n}/8\right\rceil=${pages}`,
            t`W&=8\cdot${pages}-${n}`,
            t`&=${8 * pages - n}`,
          ),
        ),
      ];
    }
    case 'group': {
      const a = m.advantage(n),
        avg = n / 8,
        sd = Math.sqrt(avg * (1 - avg));
      return [
        z(
          'Spread of eight binary rewards',
          '八个二元奖励的离散程度',
          rows(t`\mu&=\frac k8`, t`\sigma&=\sqrt{\mu(1-\mu)}`),
          rows(t`\mu&=${p(avg)}`, t`\sigma&\approx ${f(sd)}`),
        ),
        sd
          ? z(
              'A win and a loss',
              '各取一个成功与失败样本',
              rows(t`A_i&=\frac{r_i-\mu}{\sigma}`, t`\sigma&>0`),
              rows(t`A_+&\approx ${f(a[0]!)}`, t`A_-&\approx ${f(a[7]!)}`),
            )
          : z(
              'No spread · display convention',
              '没有差异 · 演示约定',
              t`\frac{r_i-\mu}{\sigma}=\frac00`,
              t`A_i^{\rm demo}=0`,
            ),
      ];
    }
    case 'pass': {
      return [
        z(
          'At least one passing candidate',
          '至少一份候选通过',
          rows(t`p_0&=\frac{\binom8k}{\binom{10}k}`, t`p_{\ge 1}&=1-p_0`),
          rows(
            t`k&=${n}`,
            t`p_0&\approx ${p(1 - m.scorePass(n))}`,
            t`p_{\ge1}&\approx ${p(m.scorePass(n))}`,
          ),
        ),
      ];
    }
    case 'q': {
      const r = m.valueUpdate(n);
      return [
        z('One-step target', '一步目标', t`y=r+\gamma\max_a Q(s',a)`, t`y=1+0.9\cdot4=${r.target}`),
        z(
          'Move toward the target',
          '向目标移动',
          t`Q'=Q+\alpha(y-Q)`,
          rows(t`Q'&=2+${f(n)}(4.6-2)`, t`&=${f(r.next)}`),
        ),
      ];
    }
    case 'ppo': {
      const a = mode ? -1 : 1,
        r = m.pairClip(n, a);
      return [
        z(
          'Clip the policy ratio',
          '截断策略概率比',
          rows(t`r&=\pi(a\mid s)/\pi_{\rm old}(a\mid s)`, t`c&=\min(1.2,\max(0.8,r))`),
          rows(t`r&=${f(n)}`, t`c&=${f(r.clipped / a)}`),
        ),
        z(
          'Lower of the two terms',
          '取较小的目标项',
          t`L=\min(rA,cA)`,
          rows(t`A&=${a}`, t`rA&=${f(r.direct)}`, t`cA&=${f(r.clipped)}`, t`L&=${f(r.min)}`),
        ),
      ];
    }
    case 'graph': {
      const r = m.graphStep(n);
      const pieces = [
        [t`\frac12`, t`\frac{${f(n)}}{\sqrt6}`],
        [t`\frac1{\sqrt6}`, t`\frac{${f(n)}}3`, t`\frac0{\sqrt6}`],
        [t`\frac{${f(n)}}{\sqrt6}`, t`\frac02`],
      ];
      return [
        z(
          `Node ${i + 1} · include the self-loop`,
          `节点 ${i + 1} · 包括自环`,
          rows(t`S_i&=\mathcal N(i)\cup\{i\}`, t`h'_i&=\sum_{j\in S_i}\frac{h_j}{\sqrt{d_i d_j}}`),
          rows(
            t`d&=(2,3,2)`,
            t`h'_{${i + 1}}&=${pieces[i]!.join('+')}`,
            t`&\approx ${f(r.updated[i]!)}`,
          ),
        ),
      ];
    }
    case 'diffuse': {
      const a = Math.sqrt(1 - n),
        b = Math.sqrt(n);
      return [
        z(
          'Signal and noise coefficients',
          '信号与噪声系数',
          rows(t`a&=\sqrt{1-t}`, t`b&=\sqrt t`),
          rows(t`t&=${f(n)}`, t`a&\approx ${f(a)}`, t`b&\approx ${f(b)}`),
        ),
        z(
          `Row ${Math.floor(i / 9) + 1}, column ${(i % 9) + 1}`,
          `第 ${Math.floor(i / 9) + 1} 行第 ${(i % 9) + 1} 列`,
          t`y_i=ax_i+b\epsilon_i`,
          rows(
            t`x_i&=${shape[i]}`,
            t`\epsilon_i&\approx ${f(noisy(1)[i]!)}`,
            t`a x_i&\approx ${f(a * shape[i]!)}`,
            t`b\epsilon_i&\approx ${f(b * noisy(1)[i]!)}`,
            t`y_i&\approx ${f(noisy(n)[i]!)}`,
          ),
        ),
      ];
    }
  }
}

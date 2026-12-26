import { type LabResult, type Point, softmax } from './lab-engine';
import {
  type Frame,
  nearest,
  splitScore,
  kernel,
  signals,
  sum,
  vectors,
} from './experiment-inspect';
import { aligned as rows, number as n, par, matrix, probability as p } from './worked';

const t = String.raw;
const metric = (x: number) => (Math.abs(x) < 1e-13 ? '0' : n(x));
const calc = (en: string, zh: string, rule: string, value: string) => ({ en, zh, rule, value });
const point = (p: Point) => rows(t`x&\approx ${metric(p.x)}`, t`y&\approx ${metric(p.y)}`);
const formulaClause = (xs: number[]) =>
  xs.map((l) => (l < 0 ? t`\neg ` : '') + (Math.abs(l) === 1 ? 'A' : 'B')).join(t`\lor `) ||
  t`\square`;
const braces = (xs: number[]) => (xs.length ? t`\{${xs.join(',')}\}` : t`\varnothing`);

/** One calculation per visible selection. Keep the runLab trace and its full
 * precision. Only values passed to the typesetter are rounded. */
export function labEquations(id: string, { a, b, pick, stage }: Frame, r: LabResult) {
  const at = (max: number) => Math.max(0, Math.min(pick, max)),
    stat = (i: number) => Number(r.stats[i]!.value);
  switch (id) {
    case 'projection': {
      const u = r.line![1]!,
        q = r.points![1]!;
      return [
        calc(
          'A unit arrow and a signed length',
          '单位向量与有向长度',
          rows(t`u&=(\cos\theta,\sin\theta)`, t`s&=2u_x+b u_y`),
          rows(
            t`\theta&=${a}^\circ`,
            t`u_x&\approx ${metric(u.x / 3)}`,
            t`u_y&\approx ${metric(u.y / 3)}`,
            t`b&=${n(b)}`,
            t`s&\approx ${metric(stat(0))}`,
          ),
        ),
        calc(
          'The foot of the perpendicular',
          '从原向量端点作垂线',
          rows(t`q&=su`, t`d&=\|v-q\|_2`),
          rows(
            t`q_x&\approx ${metric(q.x)}`,
            t`q_y&\approx ${metric(q.y)}`,
            t`d&\approx ${metric(stat(1))}`,
          ),
        ),
      ];
    }
    case 'bayes': {
      const [tp, fp] = r.matrix!.map((row) => row[0]!);
      return [
        calc(
          'Two ways to trigger an alarm',
          '两种报警来源',
          rows(t`u&=0.9p`, t`v&=(1-p)f`),
          rows(t`p&=${p(a)}`, t`f&=${p(b)}`, t`u&=${p(tp!, 8)}`, t`v&=${p(fp!, 8)}`),
        ),
        calc(
          'Among all alarms',
          '在全部报警中',
          t`P(H\mid+)=\frac u{u+v}`,
          rows(t`u+v&=${p(stat(1), 8)}`, t`\frac{u}{u+v}&\approx ${p(stat(0))}`),
        ),
      ];
    }
    case 'gradient-descent': {
      const k = at(20),
        old = r.points![Math.max(0, k - 1)]!.x;
      const x = k === 20 ? stat(0) : r.points![k]!.x;
      return [
        calc(
          k ? 'Step ' + k : 'Initial position',
          k ? '第 ' + k + ' 步' : '初始位置',
          k ? rows(t`g&=2x_{t-1}`, t`x_t&=x_{t-1}-\eta g`) : t`x_0=b`,
          k
            ? rows(
                t`\eta&=${n(a)}`,
                t`x_{${k - 1}}&\approx ${n(old)}`,
                t`g&\approx ${n(2 * old)}`,
                t`x_{${k}}&\approx ${n(x)}`,
              )
            : t`x_0=${n(x)}`,
        ),
        calc(
          'Effect of repeating the same step',
          '重复更新的效果',
          rows(t`x_t&=(1-2\eta)^t x_0`, t`L_t&=x_t^2`),
          rows(t`1-2\eta&=${n(1 - 2 * a)}`, t`t&=${k}`, t`L_{${k}}&\approx ${n(x * x)}`),
        ),
      ];
    }
    case 'overfitting': {
      const i = at(13),
        q = r.points![i]!,
        pred = sum(r.trace!.coefficients!.map((w, j) => w * q.x ** j));
      return [
        calc(
          'Training point ' + (i + 1),
          '训练点 ' + (i + 1),
          rows(t`\hat y&=\sum_{j=0}^d w_jx^j`, t`e&=y-\hat y`),
          rows(
            t`d&=${a}`,
            t`x&\approx ${n(q.x)}`,
            t`y&\approx ${n(q.y)}`,
            t`\hat y&\approx ${n(pred)}`,
            t`e&\approx ${n(q.y - pred)}`,
          ),
        ),
        calc(
          'Contribution to the training mean',
          '对训练均方误差的贡献',
          rows(t`c_i&=e_i^2/14`, t`L&=\sum_i c_i`),
          rows(t`c_{${i + 1}}&\approx ${n((q.y - pred) ** 2 / 14)}`, t`L&\approx ${n(stat(0))}`),
        ),
      ];
    }
    case 'search': {
      const frontier = r.trace!.frontier!,
        i = at(frontier.length - 1),
        q = frontier[i]![0]!;
      const row = 1 + Math.floor(q.cell / 6),
        col = 1 + (q.cell % 6);
      return [
        calc(
          'Expansion ' + (i + 1) + ' · first in the queue',
          '第 ' + (i + 1) + ' 次扩展 · 队首',
          rows(t`h&=|6-r|+|6-c|`, t`f&=g+wh`),
          rows(
            t`(r,c)&=(${row},${col})`,
            t`h&=${q.estimate}`,
            t`g&=${q.distance}`,
            t`f&=${q.distance}+${n(b)}\cdot ${q.estimate}`,
            t`&=${n(q.distance + b * q.estimate)}`,
          ),
        ),
      ];
    }
    case 'minimax': {
      const list = r.matrix![0]!,
        z = [0, 2, 4, 6].map((i) => Math.max(list[i]!, list[i + 1]!));
      const left = Math.min(z[0]!, z[1]!),
        right = Math.min(z[2]!, z[3]!);
      return [
        calc(
          'Value of the complete tree',
          '完整树的值',
          rows(t`m_i&=\max(l_{2i-1},l_{2i})`, t`L&=\min(m_1,m_2)`, t`R&=\min(m_3,m_4)`),
          rows(t`m&=(${z.join(',')})`, t`L&=${left},\quad R=${right}`),
        ),
        calc(
          'Same root, fewer leaves when pruning helps',
          '剪枝可减少访问，根节点的值不变',
          rows(t`V&=\max(L,R)`, t`N&=N_{\rm seen}+N_{\rm skip}`),
          rows(t`V&=\max(${left},${right})=${stat(0)}`, t`8&=${stat(1)}+${stat(2)}`),
        ),
      ];
    }
    case 'resolution': {
      const links = r.trace!.links!,
        clauses = r.trace!.left!,
        offset = clauses.length - links.length,
        k = at(links.length - 1);
      const [i, j, lit] = links[k]!;
      return [
        calc(
          'Cancel a complementary pair',
          '消去一对互补文字',
          rows(
            t`C_{${i + 1}}&=${formulaClause(clauses[i]!)}`,
            t`C_{${j + 1}}&=${formulaClause(clauses[j]!)}`,
          ),
          rows(
            t`\ell&=${formulaClause([lit])}`,
            t`C_{${offset + k + 1}}&=${formulaClause(clauses[offset + k]!)}`,
          ),
        ),
      ];
    }
    case 'constraints': {
      const steps = r.trace!.domains!,
        i = stage < 2 ? 0 : stage === 2 ? Math.min(steps.length - 1, 1) : steps.length - 1;
      const now =
        stage === 0
          ? [
              [1, 2, 3],
              [1, 2, 3],
              [1, 2, 3],
            ]
          : steps[i]!;
      return [
        calc(
          stage === 0
            ? 'Before the clues'
            : 'Remaining choices after ' + i + (i === 1 ? ' revision' : ' revisions'),
          stage === 0 ? '读入线索前' : '修改 ' + i + ' 次后的候选集合',
          rows(t`S&=\{x\in D_i:\exists y\in D_j,`, t`&\qquad x\ne y\}`, t`D_i&\gets S`),
          rows(...now.map((xs, k) => t`D_{${'XYZ'[k]}}&=${braces(xs)}`)),
        ),
      ];
    }
    case 'knn': {
      const i = at(b - 1),
        ranks = nearest(r.points!, a),
        { p: q, d } = ranks[i]!;
      return [
        calc(
          'Neighbour ' + (i + 1),
          '第 ' + (i + 1) + ' 个邻居',
          rows(t`u&=x_i-x`, t`v&=y_i-0.7`, t`d_i&=\sqrt{u^2+v^2}`),
          rows(
            t`u&\approx ${n(q.x - a)}`,
            t`v&\approx ${n(q.y - 0.7)}`,
            t`d_{${i + 1}}&\approx ${n(d)}`,
          ),
        ),
        calc(
          'Count the first k votes',
          '只数最近的 k 票',
          rows(t`n_c&=\sum_{i=1}^k [y_i^{\rm class}=c]`, t`\hat c&=\arg\max_c n_c`),
          rows(t`k&=${b}`, t`n_0&=${stat(1)},\quad n_2=${stat(2)}`, t`\hat c&=${stat(0)}`),
        ),
      ];
    }
    case 'kmeans': {
      const j = at(a - 1),
        old = r.trace!.before![j]!,
        data = r.points!.slice(0, -a),
        c = r.points![data.length + j]!;
      const chosen = data.filter((_, k) => r.trace!.assignment![k] === j);
      const xy = data.filter((q) => q.group === j);
      const change = chosen.length
        ? rows(
            t`s_x&\approx ${n(sum(chosen.map((q) => q.x)))}`,
            t`s_y&\approx ${n(sum(chosen.map((q) => q.y)))}`,
            t`N&=${chosen.length}`,
          )
        : point(old);
      return [
        calc(
          'C' + j + ' · members used for this mean',
          'C' + j + ' · 参与本次求均值的点',
          chosen.length ? rows(t`s&=\sum_{x\in C_j}x`, t`\mu'_j&=s/N`) : t`\mu'_j=\mu_j`,
          change,
        ),
        calc(
          'New centre and count after reassignment',
          '新中心与重新分配后的点数',
          rows(t`c_i&=\arg\min_j\|x_i-\mu'_j\|`, t`N'_j&=\sum_i[c_i=j]`),
          rows(
            t`\mu'_{${j},x}&\approx ${n(c.x)}`,
            t`\mu'_{${j},y}&\approx ${n(c.y)}`,
            t`N'_{${j}}&=${xy.length}`,
          ),
        ),
      ];
    }
    case 'decision-tree': {
      const s = splitScore(r.points!, a);
      return [
        calc(
          'Gini in each nonempty child',
          '非空子节点的基尼不纯度',
          t`G=\frac{2n_1(n-n_1)}{n^2}`,
          rows(
            ...s.map((v, i) =>
              v.n
                ? t`G_{${'LR'[i]}}&=\frac{${2 * v.n1 * (v.n - v.n1)}}{${v.n ** 2}}\approx ${n(v.g)}`
                : t`n_{${'LR'[i]}}&=0`,
            ),
          ),
        ),
        calc(
          'Weight by child size',
          '按子节点大小加权',
          rows(t`G'&=\sum_j\frac{n_j}{10}G_j`, t`\Delta&=G-G'`),
          rows(
            t`G&\approx ${n(stat(0))}`,
            t`G'&\approx ${n(stat(1))}`,
            t`\Delta&\approx ${metric(stat(2))}`,
          ),
        ),
      ];
    }
    case 'svm': {
      const score = (q: Point) => q.x + a * q.y + b;
      const y = (q: Point) => (q.group ? 1 : -1),
        cost = (q: Point) => Math.max(0, 1 - y(q) * score(q));
      const i = at(r.points!.length - 1),
        q = [...r.points!].sort((x, y) => cost(y) - cost(x))[i]!;
      return [
        calc(
          'Hinge loss · rank ' + (i + 1),
          '铰链损失 · 第 ' + (i + 1) + ' 名',
          rows(t`s&=x_1+w_2x_2+b`, t`\ell&=\max(0,1-ys)`),
          rows(t`s&\approx ${n(score(q))}`, t`y&=${y(q)}`, t`\ell&\approx ${n(cost(q))}`),
        ),
        calc(
          'Objective at the chosen line',
          '这条直线的目标函数值',
          t`J=\frac{1+w_2^2}{2}+\sum_i\ell_i`,
          rows(
            t`\|w\|^2&=${n(1 + a * a)}`,
            t`\sum_i\ell_i&\approx ${n(stat(1))}`,
            t`J&\approx ${n(stat(2))}`,
          ),
        ),
      ];
    }
    case 'backprop': {
      const y = Math.tanh(a * b);
      return [
        calc(
          'Three factors on the way back',
          '反向传播的三个因子',
          rows(t`u&=\tanh(wx)`, t`g&=(u-1)(1-u^2)x`),
          rows(
            t`w&=${n(a)},\quad x=${n(b)}`,
            t`u&\approx ${n(y)}`,
            t`u-1&\approx ${n(y - 1)}`,
            t`1-u^2&\approx ${n(1 - y * y)}`,
            t`g&\approx ${n(stat(1))}`,
          ),
        ),
        calc(
          'Check with a symmetric difference',
          '用中心差分核对',
          rows(t`L(w)&=\tfrac12(u-1)^2`, t`g_h&=\frac{L(w+h)-L(w-h)}{2h}`),
          rows(
            t`h&=10^{-5}`,
            t`L(w)&\approx ${n(stat(0))}`,
            t`g_h&\approx ${n((0.5 * (Math.tanh((a + 1e-5) * b) - 1) ** 2 - 0.5 * (Math.tanh((a - 1e-5) * b) - 1) ** 2) / 2e-5, 7)}`,
          ),
        ),
      ];
    }
    case 'convolution': {
      const { i, j, patch, w, work, answer } = kernel(r, at(8));
      return [
        calc(
          'Row ' + (i + 1) + ', column ' + (j + 1),
          '第 ' + (i + 1) + ' 行第 ' + (j + 1) + ' 列',
          t`X=${matrix(patch, 3)}`,
          t`K=${matrix(w, 3)}`,
        ),
        calc(
          'Multiply in place, then add',
          '对应位置相乘，再相加',
          t`Y=\sum_{ij} X_{ij}K_{ij}`,
          rows(...work.map((line, j) => t`s_{${j + 1}}&=${n(sum(line))}`), t`Y&=${n(answer)}`),
        ),
      ];
    }
    case 'rnn': {
      const i = at(7),
        prev = i ? r.line![i - 1]!.y : 0,
        inp = r.points![i]!.y;
      return [
        calc(
          'State after input ' + (i + 1),
          '第 ' + (i + 1) + ' 次输入后的状态',
          rows(t`z_t&=b x_t+a h_{t-1}`, t`h_t&=\tanh z_t`),
          rows(
            t`b x_t&=${n(inp)}`,
            t`h_{t-1}&\approx ${n(prev)}`,
            t`a h_{t-1}&\approx ${n(a * prev)}`,
            t`z_t&\approx ${n(inp + a * prev)}`,
            t`h_t&\approx ${n(r.line![i]!.y)}`,
          ),
        ),
      ];
    }
    case 'attention': {
      const q = vectors[b]!,
        k = at(2),
        logits = vectors.map((x) => sum(x.map((v, j) => q[j]! * v)) / Math.sqrt(2) / a);
      const weight = r.matrix![b]![k]!,
        out = r.trace!.output![b]!,
        max = Math.max(...logits);
      const z = sum(logits.map((v) => Math.exp(v - max)));
      return [
        calc(
          'Query ' + signals[b] + ' · key ' + signals[k],
          '查询 ' + signals[b] + ' · 键 ' + signals[k],
          rows(t`s_i&=\frac{q^\top k_i}{\sqrt2\,T}`, t`m&=\max_j s_j`, t`Z&=\sum_j e^{s_j-m}`),
          rows(
            t`T&=${n(a)}`,
            t`s_i&\approx ${n(logits[k]!)}`,
            t`m&\approx ${n(max)}`,
            t`Z&\approx ${n(z)}`,
          ),
        ),
        calc(
          'This key’s contribution and full output',
          '该键的贡献与整行输出',
          rows(t`w_i&=e^{s_i-m}/Z`, t`c_i&=w_i v_i`, t`o&=\sum_j c_j`),
          rows(
            t`w_i&\approx ${p(weight)}`,
            t`c_i&\approx ${matrix(
              vectors[k]!.map((x) => [x * weight]),
              5,
            )}`,
            t`o&\approx ${matrix(
              out.map((x) => [x]),
              5,
            )}`,
          ),
        ),
      ];
    }
    case 'bpe': {
      const done = stat(1),
        k = stage === 3 && done ? done - 1 : stage === 0 ? 0 : at(Math.max(0, done - 1));
      const history = r.trace!.words!,
        before = history[k]!,
        after = history[k + 1] ?? before;
      const total = (a: string[][]) => sum(a.map((w) => w.length));
      const first = r.trace!.pairs![k]?.[0];
      const count = sum(before.map((w) => Math.max(0, w.length - 1)));
      const merged = total(before) - total(after);
      return [
        calc(
          'Adjacent positions within words',
          '只数词内相邻位置',
          t`A=\sum_w (|w|-1)`,
          rows(t`N&=${total(before)}`, t`|W|&=${before.length}`, t`A&=${count}`),
        ),
        calc(
          first ? 'Merge ' + (k + 1) + ' · disjoint replacements' : 'No merge yet',
          first ? '第 ' + (k + 1) + ' 轮 · 不重叠替换' : '尚未合并',
          t`N'=N-m`,
          rows(
            ...(first ? [t`c_{\mathrm{max}}&=${first.count}`] : []),
            t`m&=${merged}`,
            t`N'&=${total(after)}`,
          ),
        ),
      ];
    }
    case 'sampling': {
      const i = at(5),
        z = [4, 3, 1, 0, -1, -2],
        kept = i < b;
      const raw = (q: number) => Math.exp((q - z[0]!) / a);
      const denom = sum(z.slice(0, b).map(raw));
      const u = kept ? raw(z[i]!) : 0;
      return [
        calc(
          'Candidate ' + 'ABCDEF'[i] + ' · top ' + b,
          '候选 ' + 'ABCDEF'[i] + ' · 前 ' + b + ' 名',
          rows(
            t`u_i&=\begin{cases}e^{(z_i-4)/T}&i\le k\\0&i>k\end{cases}`,
            t`p_i&=\frac{u_i}{\sum_j u_j}`,
          ),
          rows(
            t`z_i&=${z[i]}`,
            t`T&=${n(a)}`,
            t`u_i&\approx ${n(u)}`,
            t`\sum u_j&\approx ${n(denom)}`,
            t`p_i&\approx ${p(r.matrix![0]![i]!)}`,
          ),
        ),
        calc(
          'Entropy in nats · positive terms only',
          '熵（纳特）· 只对正概率求和',
          t`H=-\sum_{p_j>0}p_j\ln p_j`,
          t`H\approx ${n(stat(0))}`,
        ),
      ];
    }
    case 'diffusion': {
      const i = at(89),
        x = r.points![i]!,
        q = r.points![i + 90]!;
      const root = Math.sqrt(a),
        V = 1 - 0.8 * a;
      const weights = softmax([-2, 2].map((c) => -((x.x - c * root) ** 2 + x.y ** 2) / (2 * V)));
      const score = (root * 2 * (weights[1]! - weights[0]!) - x.x) / V;
      return [
        calc(
          'Point ' + (i + 1) + ' · horizontal score',
          '第 ' + (i + 1) + ' 个点 · 水平得分',
          rows(t`V&=1-0.8\alpha`, t`d&=w_+-w_-`, t`s_x&=\frac{2\sqrt\alpha\,d-x}{V}`),
          rows(
            t`x&\approx ${n(x.x)}`,
            t`V&=${n(V)}`,
            t`w_+&\approx ${p(weights[1]!)}`,
            t`w_-&\approx ${p(weights[0]!)}`,
            t`s_x&\approx ${n(score)}`,
          ),
        ),
        calc(
          'Posterior mean given the noisy point',
          '已知加噪点时的条件均值',
          rows(
            t`s_y&=-y/V`,
            t`\hat x_0&=\frac{x+(1-\alpha)s_x}{\sqrt\alpha}`,
            t`\hat y_0&=\frac{y+(1-\alpha)s_y}{\sqrt\alpha}`,
          ),
          rows(
            t`y&\approx ${n(x.y)}`,
            t`s_y&\approx ${n(-x.y / V)}`,
            t`\hat x_0&\approx ${n(q.x)}`,
            t`\hat y_0&\approx ${n(q.y)}`,
          ),
        ),
      ];
    }
    case 'embeddings': {
      const i = at(5),
        row = r.points![i]!,
        angle = [0, 35, 85, 155, 215, 275][Number(row.label!.slice(1))]!;
      return [
        calc(
          'Rank ' + (i + 1) + ' · ' + row.label,
          '第 ' + (i + 1) + ' 名 · ' + row.label,
          rows(t`\Delta&=\theta_v-\theta_q`, t`s&=\cos\Delta`),
          rows(
            t`\Delta&=${angle}^\circ-${n(a)}^\circ`,
            t`s&\approx ${metric(Math.cos(((angle - a) * Math.PI) / 180))}`,
            t`i&=${i + 1}${i < b ? t`\le` : '>'}${b}`,
          ),
        ),
      ];
    }
    case 'bandits': {
      const pulls = r.trace!.pulls!,
        i = at(pulls.length - 1),
        row = pulls[i]!,
        means = [0.2, 0.4, 0.7];
      const prefix = pulls.slice(0, i + 1).filter((x) => x.arm === row.arm),
        old = prefix.at(-2)?.estimate ?? 0;
      return [
        calc(
          'Pull ' + (i + 1) + ' · arm ' + (row.arm + 1),
          '第 ' + (i + 1) + ' 次 · 拉杆 ' + (row.arm + 1),
          rows(t`n&=\sum_{j\le t}[a_j=a_t]`, t`\mu'&=\mu+\frac{r_t-\mu}{n}`),
          rows(
            t`n&=${prefix.length}`,
            t`r_t&=${row.reward}`,
            t`\mu&\approx ${n(old)}`,
            t`\mu'&\approx ${n(row.estimate)}`,
          ),
        ),
        calc(
          'Pseudo-regret through this pull',
          '截至这次的伪遗憾',
          rows(t`d_t&=0.7-p_{a_t}`, t`R_t&=R_{t-1}+d_t`),
          rows(
            t`d_t&=0.7-${means[row.arm]}`,
            t`R_{t-1}&\approx ${n(r.line![i - 1]?.y ?? 0)}`,
            t`R_t&\approx ${n(r.line![i]!.y)}`,
          ),
        ),
      ];
    }
    case 'qlearning': {
      const trace = r.trace!,
        s = at(15),
        q = trace.directions![s]!,
        last = trace.qUpdate!;
      const max = Math.max(...q);
      return [
        calc(
          'Selected state ' + s + ' · final values',
          '选中状态 ' + s + ' · 最终数值',
          t`V(s)=\max_a Q(s,a)`,
          rows(
            ...q.map(
              (val, j) =>
                t`Q_{${[t`\uparrow`, t`\rightarrow`, t`\downarrow`, t`\leftarrow`][j]}}&\approx ${n(val)}`,
            ),
            t`V(${s})&\approx ${n(max)}`,
          ),
        ),
        calc(
          'Last update from state 0 to ' + last.to,
          '最后一次从状态 0 走向 ' + last.to,
          rows(t`y&=r+0.95V_{\rm old}(s')`, t`Q'&=Q+0.3(y-Q)`),
          rows(
            t`r&=${last.reward}`,
            t`V_{\rm old}&\approx ${n(last.future)}`,
            t`y&\approx ${n(last.target)}`,
            t`Q&\approx ${n(last.old)}`,
            t`Q'&\approx ${n(last.value)}`,
          ),
        ),
      ];
    }
    case 'causal': {
      return [
        calc(
          'Confounder imbalance',
          '混杂变量的组间差异',
          rows(t`d&=P(C=1\mid T=1)`, t`&\quad-P(C=1\mid T=0)`),
          rows(t`d&=${n(a)}-${n(1 - a)}`, t`&=${n(2 * a - 1)}`),
        ),
        calc(
          'Gap before and after adjustment',
          '调整前后的差距',
          rows(t`\Delta&=\tau+bd`, t`\tau&=2`),
          rows(
            t`bd&=${n(b)}\cdot ${par(2 * a - 1)}`,
            t`&=${n(b * (2 * a - 1))}`,
            t`\Delta&=${n(stat(0))}`,
          ),
        ),
      ];
    }
    case 'retrieval': {
      const i = at(9),
        [scores, labels, inc] = r.matrix!,
        N = sum(inc!),
        tp = sum(inc!.map((x, k) => x * labels![k]!));
      return [
        calc(
          'At rank ' + (i + 1) + ' · score and cutoff',
          '第 ' + (i + 1) + ' 名 · 分数与阈值',
          rows(t`I_i&=[s_i\ge t]\,[i\le k]`, t`N&=\sum_j I_j`, t`TP&=\sum_j I_j y_j`),
          rows(
            t`s_i&=${scores![i]}`,
            t`t&=${n(a)},\quad k=${b}`,
            t`I_i&=${inc![i]},\quad y_i=${labels![i]}`,
            t`N&=${N},\quad TP=${tp}`,
          ),
        ),
        calc(
          N ? 'Five relevant items in all' : 'Empty set · precision recorded as zero',
          N ? '全部相关项共五条' : '没有返回项 · 约定精确率为零',
          rows(N ? t`P&=TP/N` : t`P_{\rm demo}&=0`, t`R&=TP/5`, t`F_1&=\frac{2TP}{N+5}`),
          rows(
            t`P&\approx ${p(stat(0))}`,
            t`R&\approx ${p(stat(1))}`,
            t`F_1&\approx ${p(stat(2))}`,
          ),
        ),
      ];
    }
    default:
      throw new Error('Unknown lab');
  }
}

import type { ExperimentId } from '../data/experiments';
import { texRounded as f, texProbability as pct } from './tex-number';
import { items, totals, distribution, type Example, type Four } from './study-frames';
import {
  smallNetwork,
  walkSlope,
  flags,
  mixedRate,
  edgeSignal,
  questionValue,
  feedback,
  child,
  cut,
  forecast,
  smoothed,
  suppress,
  velocity,
  alerts,
  attempts,
  capacity,
  nearestAngle,
  candidates,
  alias,
  retrievalAt,
  noisy,
  historyDemand,
} from './question-math';

const line = (rule: string, value: string) => ({ rule, value });
type Step = ReturnType<typeof line>;
const row = (xs: readonly number[]) => '[' + xs.map((x) => f(x)).join(',') + ']';
const sum = (xs: readonly number[]) => xs.reduce((a, b) => a + b, 0);
const pair = (n: number) => f(n, 5, true);

/** Each phase uses the same slider and intermediate values as the corresponding
 * SVG and Python cell. Keep both lines short enough to typeset side by side. */
export function studyEquations(id: Example, n: number): Four<Step> {
  switch (id) {
    case 'network': {
      const { hidden, logit, p, loss, gradient } = smallNetwork(n);
      return [
        line(String.raw`z_1=wx_1+0.2x_2`, String.raw`${f(n)}+0.1=${f(n + 0.1, 4)}`),
        line(String.raw`h_i=\max(0,z_i)`, String.raw`h=${row(hidden)}`),
        line(
          String.raw`L=\tfrac{1}{2}(p-1)^2`,
          String.raw`\begin{aligned}p&=\sigma(${f(logit, 5)})\approx${pct(p, 5)}\\L&\approx${f(loss, 6)}\end{aligned}`,
        ),
        n === -0.1
          ? line(String.raw`z_1=0,\quad g_{\rm ReLU}(0):=0`, String.raw`g_w=0`)
          : line(
              String.raw`\begin{aligned}\partial_w L&=(p-1)p(1-p)\\&\quad\cdot1.1\,\mathbf1_{\{z_1>0\}}x_1\end{aligned}`,
              String.raw`\partial_w L\approx ${f(gradient, 6)}`,
            ),
      ];
    }
    case 'loop': {
      const current = totals[n]!,
        prior = totals[n - 1]!,
        next = totals[n + 1];
      return [
        line(String.raw`x=${row(items)}`, String.raw`S_0=0`),
        n
          ? line(String.raw`i=n-1`, String.raw`x_{${n - 1}}=${items[n - 1]}`)
          : line('n=0', String.raw`S_0=0`),
        n
          ? line(
              String.raw`S_n=S_{n-1}+x_{n-1}`,
              String.raw`S_{${n}}=${prior}+${items[n - 1]}=${current}`,
            )
          : line(String.raw`\sum_{i\in\varnothing} x_i=0`, 'S_0=0'),
        line(
          String.raw`S_{${n}}=${items.slice(0, n).join('+') || 0}`,
          next === undefined
            ? String.raw`S_5=${current}`
            : String.raw`S_{${n + 1}}=${current}+${items[n]}=${next}`,
        ),
      ];
    }
    case 'matrix':
      return [
        line(
          String.raw`A=\begin{bmatrix}1&s\\0&1\end{bmatrix}`,
          String.raw`s=${f(n)},\quad v=\dbinom11`,
        ),
        line(String.raw`x'=x+sy`, String.raw`1+${pair(n)}\cdot1=${f(1 + n)}`),
        line(String.raw`y'=0x+1y`, String.raw`0\cdot1+1\cdot1=1`),
        line(String.raw`Av=\dbinom{${f(1 + n)}}1`, String.raw`\det A=1`),
      ];
    case 'base': {
      const { tp, fp, posterior } = flags(n);
      return [
        line(String.raw`N=1000,\quad p=${n}\%`, String.raw`Np=${10 * n}`),
        line(String.raw`\mathrm{TP}=0.9Np`, String.raw`0.9\cdot${10 * n}=${tp}`),
        line(String.raw`\mathrm{FP}=0.1N(1-p)`, String.raw`0.1\cdot${1000 - 10 * n}=${fp}`),
        line(
          String.raw`P(M\mid F)=\dfrac{\mathrm{TP}}{\mathrm{TP}+\mathrm{FP}}`,
          String.raw`\dfrac{${tp}}{${tp + fp}}\approx ${pct(posterior, 4)}`,
        ),
      ];
    }
    case 'tree':
      return [
        line(String.raw`\theta=T\,{}^\circ\mathrm C`, String.raw`T=${n}`),
        line(String.raw`b=\mathbf 1_{\{T<20\}}`, String.raw`b=${Number(n < 20)}`),
        line(String.raw`y=40b+80(1-b)`, String.raw`${n}${n < 20 ? '<' : String.raw`\ge`}20`),
        line(
          String.raw`f(T)=\begin{cases}40&T<20\\80&T\ge20\end{cases}`,
          String.raw`f(${n})=${n < 20 ? 40 : 80}`,
        ),
      ];
    case 'overshoot': {
      const path = walkSlope(n, 3),
        q = 1 - 2 * n;
      const update = (i: number) =>
        line(
          String.raw`w_${i}=(1-2\eta)w_${i - 1}`,
          String.raw`${f(q)}\cdot ${pair(path[i - 1]!)}=${f(path[i]!, 6)}`,
        );
      return [
        line(String.raw`L(w)=w^2,\quad L'(w)=2w`, String.raw`1-2\cdot${f(n)}=${f(q)}`),
        update(1),
        update(2),
        update(3),
      ];
    }
    case 'edge': {
      const { lum, response } = edgeSignal(n);
      return [
        line(String.raw`K_{r,:}=[-1,0,1]`, String.raw`X_{r,:}=${row(lum.slice(n, n + 3))}`),
        line(String.raw`c_L=-\sum_{r=1}^3 X_{r1}`, String.raw`-3\cdot${lum[n]}=${-3 * lum[n]!}`),
        line(
          String.raw`c_R=\sum_{r=1}^3 X_{r3}`,
          String.raw`3\cdot${lum[n + 2]}=${3 * lum[n + 2]!}`,
        ),
        line(String.raw`c=c_L+c_R`, String.raw`3(${lum[n + 2]}-${lum[n]})=${response}`),
      ];
    }
    case 'attention':
    case 'sample': {
      const d = distribution(id, n),
        i = id === 'attention' ? 1 : 0;
      return [
        line(String.raw`s=${row(d.scores)}`, String.raw`s_${i + 1}=${f(d.scores[i]!)}`),
        id === 'attention'
          ? line(
              String.raw`r_i=s_i-\max_j s_j`,
              String.raw`r_2=${f(n)}-${pair(d.maximum)}=${f(n - d.maximum)}`,
            )
          : line(String.raw`z_i=s_i/T`, String.raw`z_1=2/${f(n)}\approx ${f(d.scaled[0]!, 4)}`),
        line(
          String.raw`u_i=e^{${id === 'attention' ? 'r_i' : 'z_i-\\max_j z_j'}}`,
          String.raw`\begin{aligned}u_${i + 1}&\approx ${f(d.exp[i]!, 5)}\\\sum_j u_j&\approx ${f(d.denominator, 5)}\end{aligned}`,
        ),
        line(
          String.raw`p_i=\dfrac{u_i}{\sum_j u_j}`,
          String.raw`p_${i + 1}\approx\dfrac{${f(d.exp[i]!, 4)}}{${f(d.denominator, 4)}}\approx ${pct(d.probabilities[i]!, 5)}`,
        ),
      ];
    }
    case 'cache': {
      const T = 2 ** n,
        sizes = questionValue('cache', n);
      return [
        line(String.raw`T=2^{${n}}=${T}`, 'L=8,\\quad d_h=64'),
        line(String.raw`N_K=L H_{\rm KV}d_h`, String.raw`8\cdot2\cdot64=1024`),
        line(String.raw`B_1=2N_K b`, String.raw`2\cdot1024\cdot2=4096\,\mathrm B`),
        line(
          String.raw`B=2TLH_{\rm KV}d_h b`,
          String.raw`B_{H=2}=${sizes[1]! / 2 ** 20}\,\mathrm{MiB}`,
        ),
      ];
    }
    case 'reward': {
      const discount = (i: number) =>
        line(
          String.raw`V_{${i}}=\gamma V_{${i - 1}}`,
          String.raw`${f(n)}\cdot${f(8 * n ** (i - 1), 6)}=${f(8 * n ** i, 6)}`,
        );
      return [
        line(String.raw`V_0=8`, String.raw`\gamma=${f(n)}`),
        discount(1),
        discount(2),
        discount(3),
      ];
    }
    case 'confound': {
      const { a, b } = mixedRate(n);
      return [
        line(String.raw`\Delta_E=p_{B,E}-p_{A,E}`, '0.95-0.90=0.05'),
        line(String.raw`\Delta_H=p_{B,H}-p_{A,H}`, '0.55-0.50=0.05'),
        line(String.raw`w_H=${n}\%`, String.raw`w_E=1-w_H=${100 - n}\%`),
        line(String.raw`p_B=0.95w_E+0.55w_H`, String.raw`p_B=${f(b)},\quad p_A=${f(a)}`),
      ];
    }
  }
}

/** Let a reader verify the quantity in a short experiment without opening Python. */
export function exampleEquation(id: ExperimentId, n: number): Step {
  switch (id) {
    case 'loop':
      return line(
        String.raw`S_n=\sum_{i=0}^{n-1}x_i`,
        String.raw`S_{${n}}=${n ? items.slice(0, n).join('+') + '=' : ''}${totals[n]}`,
      );
    case 'matrix':
      return line(
        String.raw`A_s=\begin{bmatrix}1&s\\0&1\end{bmatrix}`,
        String.raw`A_{${f(n)}}\dbinom11=\dbinom{${f(1 + n)}}1`,
      );
    case 'overshoot':
      return line(
        String.raw`w_k=(1-2\eta)^k w_0`,
        String.raw`w_3=-(${f(1 - 2 * n)})^3=${f(walkSlope(n, 3)[3]!, 6)}`,
      );
    case 'network':
      return studyEquations(id, n)[2];
    case 'attention':
    case 'sample': {
      const d = distribution(id, n),
        i = id === 'attention' ? 1 : 0;
      return line(
        id === 'attention'
          ? String.raw`p_i=\dfrac{e^{s_i}}{\sum_j e^{s_j}}`
          : String.raw`p_i=\dfrac{e^{s_i/T}}{\sum_j e^{s_j/T}}`,
        String.raw`p_${i + 1}\approx ${pct(d.probabilities[i]!, 5)}`,
      );
    }
    case 'reward':
      return line(String.raw`V=8\gamma^3`, String.raw`8\cdot ${f(n)}^3=${f(8 * n ** 3, 6)}`);
    case 'slope':
      return line(String.raw`\dfrac{d}{dx}x^2=2x`, String.raw`2\cdot${pair(n)}=${f(2 * n)}`);
    case 'fit': {
      const [train, test] = questionValue(id, n);
      return line(
        String.raw`\mathrm{MAE}=\dfrac{\sum_i|y_i-\hat y_i|}{N}`,
        String.raw`\begin{aligned}\mathrm{MAE}_7&\approx${f(Math.abs(train!) < 1e-10 ? 0 : train!, 4)}\\\mathrm{MAE}_6&\approx${f(test!, 4)}\end{aligned}`,
      );
    }
    case 'memory':
      return line(
        String.raw`h_t=r h_{t-1},\quad h_0=1`,
        String.raw`h_5=${f(n)}^5\approx${f(n ** 5, 6)}`,
      );
    case 'retrieve': {
      const { relevant, precision, recall } = retrievalAt(n);
      return line(
        String.raw`P_k=\dfrac{h_k}{k},\quad R_k=\dfrac{h_k}{3}`,
        String.raw`\begin{aligned}P_{${n}}&=\dfrac{${relevant}}{${n}}\approx${pct(precision, 4)}\\R_{${n}}&=\dfrac{${relevant}}3\approx${pct(recall, 4)}\end{aligned}`,
      );
    }
    case 'sample-wave':
      return line(
        String.raw`f_a=\min_{m\in\mathbb Z}|5-mf_s|`,
        String.raw`|5-${Math.round(5 / n)}\cdot${n}|=${alias(n)}\,\mathrm{Hz}`,
      );
    case 'noise':
      return line(
        String.raw`y=\sqrt{1-t}\,x+\sqrt{t}\,\epsilon`,
        String.raw`y_{40}\approx${f(noisy(n)[40]!, 5)}`,
      );
    case 'distance': {
      const { which, scores } = nearestAngle(n);
      return line(
        String.raw`s_i=\cos(\theta_i-\theta)`,
        String.raw`s_{\rm ${'ABC'[which]}}=\cos(${candidates[which]}^\circ-${n}^\circ)\approx${f(scores[which]!, 4)}`,
      );
    }
    case 'route':
      return line(String.raw`d=\min(a+2,3+4)`, String.raw`\min(${n + 2},7)=${Math.min(n + 2, 7)}`);
    case 'control':
      return line(
        String.raw`x_{t+1}=x_t+k(1-x_t)`,
        String.raw`x_8=1-${pair(1 - n)}^8\approx ${f(feedback(n)[8]!, 5)}`,
      );
    case 'gene':
      return line(
        String.raw`c=(a_{1:k},b_{k+1:8})`,
        String.raw`\sum_{i=1}^{8} c_i=${sum([...child(n)].map(Number))}`,
      );
    case 'tool':
      return line(String.raw`P=1-2^{-k}`, String.raw`1-2^{-${n}}=${pct(attempts(n).success, 6)}`);
    case 'batch':
      return line(
        String.raw`r=\dfrac{1000\,b}{4+b}`,
        String.raw`r\approx${f(capacity(n).throughput, 2)}\,\mathrm{s}^{-1}`,
      );
    case 'budget':
      return line(
        String.raw`ND=128\cdot10^{18}`,
        String.raw`D=\dfrac{128}{${n}}\cdot10^9\approx${f(128 / n, 3)}\cdot10^9`,
      );
    case 'logic':
      return line(
        String.raw`f(a,b)=\mathbf1_{\{a+b\ge${n}\}}`,
        String.raw`y=${row(questionValue(id, n))}`,
      );
    case 'forecast':
      return line(
        String.raw`\hat y_6=\dfrac1k\sum_{i=6-k}^{5}y_i`,
        String.raw`\hat y_6=\dfrac{${sum(historyDemand.slice(-n))}}{${n}}\approx${f(forecast(n), 3)}`,
      );
    case 'fair': {
      const [a, b] = alerts(n);
      return line(
        String.raw`\mathrm{FPR}=\dfrac{\mathrm{FP}}{\mathrm{FP}+\mathrm{TN}}`,
        String.raw`\mathrm{FPR}_{A,B}=\left(\dfrac{${Math.round(a! * 10)}}{10},\dfrac{${Math.round(b! * 10)}}{10}\right)`,
      );
    }
    case 'momentum':
      return line(
        String.raw`v_t=\beta v_{t-1}+g_t`,
        String.raw`\Delta w_5=-0.1v_5\approx${f(-0.1 * velocity(n).speeds.at(-1)!, 6)}`,
      );
    case 'boxes': {
      const { iou, intersection, union } = suppress(n);
      return line(
        String.raw`\mathrm{IoU}=\dfrac{|A\cap B|}{|A\cup B|}`,
        String.raw`\dfrac{${intersection}}{${union}}\approx${pct(iou, 4)}`,
      );
    }
    case 'smooth':
      return line(
        String.raw`p_i=\dfrac{c_i+k}{8+3k}`,
        String.raw`p_3=\dfrac{${f(n)}}{${f(8 + 3 * n)}}\approx${pct(smoothed(n)[2]!, 5)}`,
      );
    case 'cutoff': {
      const { hits, missed, falseAlarm, precision, recall } = cut(n);
      return line(
        String.raw`P=\dfrac{\mathrm{TP}}{\mathrm{TP}+\mathrm{FP}},\ R=\dfrac{\mathrm{TP}}{\mathrm{TP}+\mathrm{FN}}`,
        String.raw`\begin{aligned}P&=\dfrac{${hits}}{${hits + falseAlarm}}\approx${pct(precision, 4)}\\R&=\dfrac{${hits}}{${hits + missed}}\approx${pct(recall, 4)}\end{aligned}`,
      );
    }
    default:
      return studyEquations(id, n)[3];
  }
}

/** Label the part of the display that the calculation refers to. Positions
 * in prose are one-based, while the Python list above still starts at zero. */
const quantities: Record<ExperimentId, [string, string]> = {
  loop: ['Sum of the first n values', '前 n 项之和'],
  matrix: ['Where the point (1, 1) lands', '点 (1, 1) 移到了哪里'],
  slope: ['Slope at the selected point', '所选点的斜率'],
  base: ['Share of flags that are real matches', '标记的文件中有多少真的匹配'],
  network: ['Prediction and loss for a target of 1', '目标为 1 时的预测与损失'],
  overshoot: ['Weight after three steps', '走三步之后的权重'],
  fit: [
    'Mean absolute miss on 7 training and 6 test days',
    '7 个训练日和 6 个验证日的平均绝对误差',
  ],
  tree: ['Cups to stock at T degrees Celsius', '气温为 T 摄氏度时备多少杯'],
  attention: ['Share for “cat”, the second word', '第二个词 cat 分到的权重'],
  memory: ['Signal left after five steps', '五步后还剩多少信号'],
  sample: ['Chance of “away”, the first choice', '第一个候选词 away 的概率'],
  retrieve: ['Precision and recall for h hits in k results', '前 k 项命中 h 项时的精确率与召回率'],
  edge: ['Right column minus left column', '右列之和减左列之和'],
  'sample-wave': ['Apparent frequency at this sample rate', '按当前速率采样后看到的频率'],
  noise: ['Center pixel, item 40 counting from zero', '中心像素，从零开始编号为 40'],
  distance: ['Highest cosine score', '最大的余弦相似度'],
  route: ['Cost of the cheaper route', '最低路径代价'],
  reward: ['Value of 8 three steps from now', '三步后得到的 8 在今天值多少'],
  control: ['Position at step 8, starting at zero', '从零出发，第 8 步的位置'],
  gene: ['Number of ones in the child', '子代里有几个 1'],
  cache: ['Key and value storage with two KV heads', '两个 KV 头存键和值占用的空间'],
  tool: ['At least one success in k tries', 'k 次内至少成功一次的概率'],
  batch: ['Items processed per second', '每秒处理多少项'],
  budget: ['Tokens D for N parameters', '参数量为 N 时能训练多少词元'],
  logic: ['Outputs for 00, 01, 10 and 11', '依次输入 00、01、10、11 的输出'],
  forecast: ['Day six from the last k days', '用过去 k 天预测第六天'],
  confound: ['Overall scores weighted by easy and hard shares', '按简单题和难题的比例计算总分'],
  fair: ['False alarm rates in groups A and B', '两组各自的误报率'],
  momentum: ['Fifth update at a learning rate of 0.1', '学习率为 0.1 时的第五次更新'],
  boxes: ['Overlap divided by total area covered', '重叠面积占覆盖总面积的比例'],
  smooth: ['Probability of “hat”, the unseen word', '没见过的词 hat 的概率'],
  cutoff: ['Precision and recall at this cutoff', '当前阈值下的精确率与召回率'],
};
export const exampleQuantity = (id: ExperimentId, zh: boolean) => quantities[id][zh ? 1 : 0];

import type { ExperimentKind } from '../../data/paper-experiments';
import type { Locale } from '../types';
import { pen, num, clamp, type Ink } from '../paper-picture';
import { sampleScores, sampleValues } from '../paper-equations';
import { studioSteps } from '../paper-comparison';
import { metrics } from '../change-plot';
import { noisy, shape } from '../question-math';
import * as m from '../paper-lab';

/** An annotated frame of the small example, at exactly one slider setting.
 * The output retains its native unit. Percentages are converted for labels only.
 * x is the displayed input, including a patch side rather than its logarithm. */
export function studioFrame(
  kind: ExperimentKind,
  x: number,
  locale: Locale,
  step: number,
  mode: number,
  focus: number,
) {
  const [first, second] = studioSteps(kind, x, focus, mode);
  const metric = metrics[kind],
    y = metric.read(kind === 'patch' ? Math.log2(x) : x, mode, focus);
  const a = first[2],
    b = second[2];
  const p = pen(locale, [x, a, b, y], step);
  const {
    t,
    marks,
    heading,
    outline,
    label,
    line,
    box,
    dot,
    arrow,
    cell,
    share,
    meter,
    gauge,
    strip,
    ruler,
    graph,
  } = p;
  const ink = (i: number): Ink => (step === i ? 'blue' : 'muted');
  const amount = (v: number, k = 3) => num(Number(v.toFixed(8)), k);
  const degree = (n: number) => amount(n) + '°';
  const percentage = (v: number) => amount(v * 100, 4) + '%';
  const titles = [first[Number(p.zh)], second[Number(p.zh)], metric.axis[Number(p.zh)]];
  const lineAt = (y: number, s: string) => label(160, y, s, 'ink', 14);
  const circ = (theta: number, r: number): [number, number] => [
    82 + r * Math.cos((theta * Math.PI) / 180),
    80 - r * Math.sin((theta * Math.PI) / 180),
  ];
  const dial = () => {
    dot(82, 80, 'edge', 62, true);
    line(15, 80, 149, 80, 'edge', 1);
    line(82, 13, 82, 147, 'edge', 1);
  };
  const rtl = (cy: number, n: string, v: number | string, active: number) => {
    label(161, cy, n, ink(active), 14, 'start');
    label(306, cy, v, ink(active), 15, 'end');
  };
  const choice = (en: string, zh: string) => t(en, zh);
  const calculate = (): string => {
    switch (kind) {
      case 'attention': {
        const r = m.attentionRow(1, mode !== 0, x);
        label(13, 16, t('Word', '位置'), 'muted', 13, 'start');
        label(68, 16, t('Score', '分数'), 'muted', 13);
        label(152, 16, t('Weight', '权重'), ink(0), 13);
        if (step > 0) label(233, 16, t('Value', '值'), ink(1), 13);
        for (let j = 0; j < 4; j++) {
          const cy = 40 + 26 * j,
            blocked = !mode && j >= 2;
          const tone = blocked ? 'muted' : j === focus ? 'gold' : 'blue';
          if (j === focus) box(6, cy - 12, 308, 24, 'gold', false, 5, false);
          label(27, cy, j + 1, tone, 14);
          label(68, cy, amount(r.logits[j]!), tone, 14);
          box(97, cy - 4, 63, 8, 'edge', true, 2, false);
          box(97, cy - 4, 63 * r.weights[j]!, 8, tone, true, 2, false);
          label(190, cy, blocked ? '×' : percentage(r.weights[j]!), tone, 12);
          if (step > 0) label(233, cy, r.values[j]!, tone, 14);
          if (step > 0) label(310, cy, amount(r.weights[j]! * r.values[j]!), ink(1), 12, 'end');
        }
        if (step > 0) label(284, 16, t('Product', '贡献'), ink(1), 12);
        if (step === 0) {
          heading(t('Weight', '权重') + ' · ' + (focus + 1), percentage(a), 144);
          outline(92, 5, 130, 126);
          return mode
            ? t(
                'The denominator adds all four exponentials. The highlighted word gets its own share of that total.',
                '四个分数的指数值都计入分母。高亮词的那一份就是它的权重。',
              )
            : t(
                'Mask words 3 and 4 before normalizing. Their weights stay zero even if one has the highest score.',
                '先遮住词 3 和 4，再做归一化。即使其中一个得分最高，权重仍是零。',
              );
        }
        if (step === 1) {
          heading(t('Weight × value', '权重 × 值') + ' · ' + (focus + 1), amount(b, 5), 144);
          outline(250, 4, 68, 126);
          if (mode)
            return t(
              'Read across the highlighted row. Multiply the weight by the value. The result is that word’s contribution to the output, including its sign.',
              '横着读高亮行。权重乘上值，就是这个词对输出的贡献。值为负时，这一项会拉低总和。',
            );
          return t(
            'Multiply across one row. A masked word still has a value, but zero times that value adds nothing.',
            '横着读一行。被遮住的词仍有值，但权重为零，乘出来的贡献就是零。',
          );
        }
        label(160, 145, t('Output', '输出') + '  ' + amount(r.output, 5), ink(2));
        return mode
          ? choice(
              'All four scores now compete. Multiply each weight by its value and sum the last column.',
              '四个分数都参与竞争。权重乘以值，再把末列相加。',
            )
          : choice(
              'A cross marks a hidden position. Only the first two words can contribute to the sum at word two.',
              '叉号标出不可见的位置。只有前两个词能为第二个词的输出做贡献。',
            );
      }
      case 'gradient': {
        if (!step) {
          cell(42, 80, 'w = ' + num(x), 'muted', 76);
          arrow(85, 80, 115, 80);
          label(100, 57, '× 2', 'ink', 14);
          cell(161, 80, 'u = ' + num(a), 'blue', 78);
          for (const j of [0, 1]) {
            arrow(203, 80, 235, 38 + j * 83, 'gold');
            cell(275, 38 + j * 83, num(j ? 3 * a : a * a), 'gold', 65);
            label(275, 16 + j * 83, j ? '3u' : 'u²', 'ink', 13);
          }
          return t(
            'A single u feeds both branches. Change w once and both branch inputs change together.',
            '一个 u 同时送进两条支路。改一次 w，两条支路的输入一起变。',
          );
        }
        for (const j of [0, 1]) {
          const cy = 42 + j * 80;
          label(267, cy - 24, j ? 'd(3u)/du' : 'd(u²)/du', 'ink', 13);
          cell(267, cy, j ? '3' : num(2 * a), j ? 'gold' : 'blue', 84);
          arrow(221, cy, 180, 80, j ? 'gold' : 'blue');
        }
        cell(143, 80, num(b), 'ink', 62);
        label(143, 43, 'dL/du', 'ink', 14);
        if (step === 1) {
          label(143, 116, num(2 * a) + ' + 3', 'ink', 14);
          return t(
            'Travel back toward u. Its two uses contribute 2u and 3 to the slope. Add them, keeping both signs.',
            '沿箭头回到 u。它在两处出现，分别贡献 2u 和 3。保留符号，把两项相加。',
          );
        }
        arrow(106, 80, 78, 80, 'green');
        label(92, 56, '× 2', 'green', 13);
        cell(41, 80, num(y), 'green', 63);
        label(41, 43, 'dL/dw', 'ink', 14);
        label(94, 125, 'du/dw = 2', 'ink', 14);
        return t(
          'The branch sum is the slope at u. One more link leads back to w. Multiply once by du/dw = 2.',
          '两条支路相加给出对 u 的导数。再退一步才到 w。此时只需乘一次 du/dw = 2。',
        );
      }
      case 'adam':
        if (step === 0) {
          gauge(47, -1, 1, x, t('Gradient', '梯度'));
          gauge(119, -0.1, 0.1, a, t('First moment', '一阶矩'));
          return t(
            'Start the moving average at zero. The first step keeps one tenth of the gradient, including its sign.',
            '移动平均从零起步。第一步留下梯度的十分之一，符号不变。',
          );
        }
        if (step === 1) {
          meter(37, t('Squared gradient', '梯度平方'), x * x, 1, 'gold');
          meter(107, t('Second moment', '二阶矩'), b, 0.001, 'blue', num(b, 5));
          label(160, 143, '0 → 0.001', 'muted', 13);
          return t(
            'The lower scale runs from 0 to 0.001. Opposite gradients have the same square, so they leave the same second moment.',
            '下方刻度从 0 到 0.001。相反的梯度平方相同，留下的二阶矩也相同。',
          );
        }
        gauge(43, -0.1, 0.1, a, t('First moment', '一阶矩'), 0, ink(0));
        gauge(120, 0.97, 1.03, y, t('New weight', '新权重'), 1, ink(2));
        return choice(
          'The upper scale tracks the sign. Squaring the gradient removes its sign from the second moment. The lower scale starts the update at one.',
          '上方刻度显示符号变化。梯度平方后，二阶矩不再含符号。下方从一开始更新。',
        );
      case 'residual': {
        const pos = ruler(-3, 5, 124, 24, 292);
        const row = (cy: number, f: number, end: number, n: string, k: number) => {
          arrow(pos(f), cy, pos(end), cy, ink(k), 4);
          dot(pos(end), cy, ink(k), 4);
          label(14, cy - 17, n, ink(k), 14, 'start');
          label(306, cy - 17, amount(end - f), ink(k), 14, 'end');
        };
        row(35, 0, a, t('Shortcut', '捷径'), 0);
        if (!step)
          return t(
            'Start at zero. The identity path carries the original 2 unchanged.',
            '从零出发。恒等捷径原样传递输入 2。',
          );
        row(83, a, y, 'F(x)', 1);
        line(pos(0), 26, pos(0), 129, 'gold', 1.7, true);
        if (step === 1)
          return t(
            'The second arrow starts at 2. A negative correction points left. A zero correction stays put.',
            '第二支箭头从 2 出发。修正量为负时向左，为零时留在原位。',
          );
        line(pos(y), 88, pos(y), 124, ink(2), 1.5, true);
        dot(pos(y), 124, ink(2), 6);
        return choice(
          'Start at zero. Take the shortcut, then apply the signed correction. The dot below is the sum before activation.',
          '从零出发。先走捷径，再按正负号加上修正。下方的点就是激活前的和。',
        );
      }
      case 'patch': {
        const side = 224 / x;
        box(14, 17, 126, 126, ink(0), false, 0);
        for (let j = 1; j < side; j++) {
          const pos = (126 * j) / side;
          line(14 + pos, 17, 14 + pos, 143, ink(0), 0.85);
          line(14, 17 + pos, 140, 17 + pos, ink(0), 0.85);
        }
        box(14, 17, 126 / side, 126 / side, 'gold', true, 0, false);
        rtl(27, t('Patches', '图块'), a, 0);
        if (!step) {
          rtl(87, t('Per side', '每边'), side, 0);
          label(233, 122, side + ' × ' + side, 'blue', 14);
          return t(
            'The gold patch has the chosen side length. Count how many fit along one edge of the 224-pixel square, then square that count.',
            '金色块的边长由你选择。数一条 224 像素的边能排几块，再把这个数平方。',
          );
        }
        rtl(59, t('Tokens', '词元'), b, 1);
        if (step === 1) {
          cell(230, 102, '+ 1', 'gold', 88);
          return t(
            'The extra class token has no square in the image. It still needs a position in the sequence.',
            '额外的分类词元不占图像中的方格，但在序列里仍要占一个位置。',
          );
        }
        line(161, 105, 305, 105, 'edge', 1.5);
        outline(159, 111, 150, 29, 'blue');
        rtl(91, t('Per row', '每行'), b, 1);
        rtl(125, t('Scores', '分数总数'), y, 2);
        return choice(
          'The colored square is one patch. Add one class token, then pair every token with every token.',
          '色块代表一个图块。加一个分类词元后，把所有词元两两配对，自己也算。',
        );
      }
      case 'contrast': {
        const prob = m.rankLabels(x).probs;
        dial();
        [0, 60, 120].forEach((angle, j) => {
          arrow(82, 80, ...circ(angle, 43), j === focus ? 'gold' : 'muted', 2);
          label(
            ...(j === 0 ? ([135, 66] as [number, number]) : circ(angle, 52)),
            'ABC'[j]!,
            j === focus ? 'gold' : 'ink',
            13,
          );
          if (step < 2 && j <= step)
            rtl(
              36 + 42 * j,
              'ABC'[j]! + ' · ' + t('logit', '分数'),
              amount(5 * m.rankLabels(x).scores[j]!, 5),
              j,
            );
          if (step === 2) rtl(33 + 44 * j, 'ABC'[j]!, percentage(prob[j]!), j === focus ? 2 : j);
        });
        arrow(82, 80, ...circ(x, 39), 'blue', 4);
        if (step < 2) {
          arrow(82, 80, ...circ(60 * step, 43), 'gold', 2);
          label(230, 133, '5 × cos θ', 'ink', 14);
          return step
            ? t(
                'Measure the angle to B instead. As the image turns toward B its cosine, and hence its score, rises.',
                '换成与 B 的夹角。图像越朝向 B，余弦越大，分数越高。',
              )
            : t(
                'A points right. Compare the blue image vector with A, then multiply the cosine of the angle by 5.',
                'A 指向右边。看蓝色图像向量与 A 的夹角，余弦乘 5 得到分数。',
              );
        }
        return choice(
          'The blue arrow represents the image. Turn it toward a caption to change the distribution over all three labels.',
          '蓝箭头表示图像。转向一条描述，三个标签分到的概率都会受影响。',
        );
      }
      case 'bert': {
        [0, 1].slice(0, step + 1).forEach((j) => {
          const cy = 49 + 70 * j;
          lineAt(cy - 28, j ? t('Look both ways', '双向阅读') : t('Left context only', '只看左侧'));
          for (let k = 1; k <= 4; k++) {
            const hidden = k === x,
              seen = j || k < x;
            cell(
              31 + 62 * (k - 1),
              cy,
              hidden ? '?' : seen ? k : '×',
              hidden ? 'gold' : seen ? 'blue' : 'muted',
              51,
            );
          }
          label(286, cy, j ? b : a, ink(j));
        });
        if (!step) {
          lineAt(108, t('Visible', '可见') + ' = ' + x + ' − 1');
          return t(
            'Stop at the question mark. A left-to-right reader can use only the earlier positions.',
            '读到问号就停。按从左到右的顺序预测，只能看此前的位置。',
          );
        }
        if (step === 1)
          return t(
            'The second row can read both sides of the gap. Three positions are visible wherever the gap lies.',
            '第二行可以同时看缺口两边。无论遮住哪里，都能看见其余三个位置。',
          );
        for (let j = x; j < 4; j++) line(11 + 62 * j, 139, 51 + 62 * j, 139, 'green', 3);
        outline(263, 133, 45, 24, 'green');
        label(285, 145, '+' + y, 'green', 13);
        return choice(
          'The question mark is the hidden word. Count how many extra positions are visible in the lower row.',
          '问号是遮住的词。数一数下排能多看到几个位置。',
        );
      }
      case 'rag':
        if (step === 0) {
          share(35, t('Retrieval weight for A', 'A 的检索权重'), x / 100, 'blue');
          share(110, t('A × 0.9', 'A × 0.9'), a, 'blue');
          return t(
            'A predicts the token with probability 0.9. Its contribution is only that fraction of A’s retrieval weight.',
            'A 给这个词元的概率是 0.9。它的贡献只占 A 检索权重的九成。',
          );
        }
        if (step === 1) {
          share(35, t('Retrieval weight for B', 'B 的检索权重'), 1 - x / 100, 'gold');
          share(110, t('B × 0.2', 'B × 0.2'), b, 'gold');
          return t(
            'B gets the remaining retrieval weight. Only a fifth of that goes to the same answer token.',
            '剩余的检索权重归 B。其中只有五分之一给了同一个答案词元。',
          );
        }
        share(33, t('Retrieval weight for A', 'A 的检索权重'), x / 100, 'blue');
        lineAt(84, t('Contribution of A and B', 'A 和 B 的贡献'));
        strip(100, [a, b, Math.max(0, 1 - y)], ['blue', 'gold', 'edge'], 22);
        label(160, 142, amount(a) + ' + ' + amount(b) + ' = ' + percentage(y), ink(2));
        return choice(
          'Blue and gold measure how much each passage adds to the token probability. The rest belongs to other tokens.',
          '蓝色和金色分别表示两段材料对该词元概率的贡献。其余概率属于其他词元。',
        );
      case 'lora': {
        const full = m.lowRank(x).full;
        if (step < 2) {
          const dim = step ? 2048 : 512,
            total = step ? b : a;
          const w = step ? 58 : 108,
            h = step ? 110 : 47;
          box(21, 28, w, h, step ? 'green' : 'blue');
          label(21 + w / 2, 14, step ? 'r = ' + x : dim, 'ink', 13);
          label(21 + w / 2, 28 + h / 2, step ? 'B' : 'A', step ? 'green' : 'blue', 18);
          label(34 + w, 28 + h / 2, step ? dim : 'r = ' + x, 'ink', 13, 'start');
          label(248, 51, step ? '2048 × r' : 'r × 512', 'muted', 14);
          cell(248, 91, total, step ? 'green' : 'blue', 112);
          return step
            ? t(
                'B expands r coordinates to 2,048. Each output row has r trainable entries. Shapes are schematic.',
                'B 把 r 维展开到 2,048 维。每个输出行有 r 个可训练元素。形状仅示意。',
              )
            : t(
                'A reads 512 coordinates into r rows. Count entries before multiplying the matrices. Shapes are schematic.',
                'A 用 r 行读取 512 个坐标。先数矩阵元素，不必做矩阵乘法。形状仅示意。',
              );
        }
        lineAt(17, t('Two trainable factors', '两个可训练的因子'));
        strip(34, [a, b, Math.max(0, 1310720 - y)], ['blue', 'green', 'edge']);
        label(14, 75, 'A · ' + a, ink(0), 14, 'start');
        label(306, 75, 'B · ' + b, ink(1), 14, 'end');
        const pos = 14 + (292 * full) / 1310720;
        line(pos, 29, pos, 60, 'gold', 2.2, true);
        meter(124, t('Full update', '完整更新'), full, 1310720, 'gold', String(full));
        return choice(
          'A and B share the upper bar. The dashed mark is the size of the full update on the same scale.',
          '两个因子合占上方色条。虚线标出同一尺度下完整更新的大小。',
        );
      }
      case 'rope': {
        dial();
        const q = mode * 30,
          k = 90 + 30 * (mode + x);
        if (step < 2) {
          arrow(82, 80, ...circ(90, 45), 'muted', 2);
          arrow(82, 80, ...circ(k, 45), 'blue', 3);
          rtl(30, t('K turn', 'K 旋转'), degree(a), 0);
          if (!step)
            return t(
              'K starts upright. Add the position-dependent rotation to its starting angle of 90°.',
              'K 起初竖直向上。在 90° 的起始方向上加上由位置决定的旋转角。',
            );
          const [hx, hy] = circ(k, 45);
          line(hx, hy, hx, 80, 'gold', 1.3, true);
          line(82, 80, hx, 80, 'gold', 4);
          dot(hx, 80, 'gold', 4);
          rtl(97, t('K, x', 'K 横坐标'), amount(b, 4), 1);
          return t(
            'Drop a perpendicular from the tip of K. The signed horizontal projection is its x-coordinate.',
            '从 K 的端点向水平轴作垂线。水平方向的有符号投影就是横坐标。',
          );
        }
        arrow(82, 80, ...circ(q, 56), 'gold', 3);
        arrow(82, 80, ...circ(k, 45), 'blue', 3);
        rtl(31, t('Q rotation', 'Q 旋转'), degree(q), 0);
        rtl(77, t('K rotation', 'K 旋转'), degree(30 * (mode + x)), 0);
        rtl(121, t('Dot product', '点积'), amount(y), 2);
        return choice(
          'The gold query starts horizontal. The blue key starts vertical. Shift both positions together and watch their angle stay fixed.',
          '金色查询起初水平，蓝色键起初竖直。同步平移两个位置，夹角保持不变。',
        );
      }
      case 'budget':
        if (!step) {
          heading(t('Fixed budget', '固定预算'), '768');
          strip(44, [...Array(6).fill(128)], ['blue', 'muted'], 30);
          label(160, 105, '6 × 128 = 768', 'ink');
          label(160, 137, '× 10¹⁸ FLOPs', 'muted', 13);
          return t(
            'Keep all six blocks of 128. More parameters must share the same total training budget.',
            '六块各计 128，合在一起是固定的训练预算。参数增加也不追加算力。',
          );
        }
        if (step === 1) {
          meter(48, t('Model size (B)', '参数量（十亿）'), x, 16, 'blue');
          meter(
            114,
            t('Cost per billion tokens', '每十亿词元的成本'),
            b,
            96,
            'gold',
            '6 × ' + x + ' = ' + b,
          );
          return t(
            'In the 6ND estimate, each billion tokens costs six times the model size in billions, in units of 10¹⁸ operations.',
            '用 6ND 估算。参数量按十亿计，乘 6 就是每十亿词元的开销，单位是 10¹⁸ 次运算。',
          );
        }
        graph(1, 16, 0, 128, (z) => 128 / z, x, t('Tokens (billions)', '词元数（十亿）'));
        return choice(
          'Move right to spend more on parameters. The curve shows how many billions of tokens fit in the fixed compute budget.',
          '向右移动意味着给参数更多算力。曲线表示固定预算下能训练多少十亿词元。',
        );
      case 'flash': {
        const run = m.blockRead(sampleScores, sampleValues, x);
        const active = run.stages[focus]!;
        sampleScores.forEach((v, j) => {
          const at = 29 + j * 37;
          cell(
            at,
            44,
            v,
            j >= active.start && j < active.start + active.width ? 'gold' : 'muted',
            32,
          );
          if (j > 0 && j % x === 0) line(at - 18.5, 23, at - 18.5, 64, 'blue', 1.4);
        });
        lineAt(15, t('Scores by block', '按块分组的分数'));
        if (!step) {
          heading(t('Blocks', '块数'), '8 / ' + x + ' → ' + a, 102);
          return t(
            'Blue separators divide eight scores into blocks. The last block may contain fewer than the chosen width.',
            '蓝线把八个分数分块。最后一块可能不足设定的宽度。',
          );
        }
        label(14, 88, t('Running maximum', '当前最大值'), 'muted', 14, 'start');
        label(302, 88, active.max, ink(1), 14, 'end');
        label(14, 113, t('Through this block', '截至当前块'), 'gold', 14, 'start');
        label(302, 113, amount(active.output, 5), 'gold', 14, 'end');
        if (step === 1) {
          line(9, 66, 9 + 37 * (active.start + active.width), 66, 'gold', 2);
          return t(
            'Read only through the gold block. The running maximum sets a common scale for the accumulated weights.',
            '只读到金色块为止。到目前为止的最大值为累计权重提供统一尺度。',
          );
        }
        line(13, 66, 303, 66, 'blue', 2);
        outline(7, 128, 303, 25, 'blue');
        label(14, 140, t('All blocks', '所有块'), ink(2), 14, 'start');
        label(302, 140, amount(y, 5), ink(2), 14, 'end');
        return choice(
          'Gold marks the block in focus. The partial result changes with grouping. The final result includes all eight scores.',
          '金色是当前关注的块。分组会改变中间值。最后的结果包含全部八个分数。',
        );
      }
      case 'draft': {
        const r = m.draftAcceptance(x);
        for (let j = 0; j < 3; j++) {
          if (step === 0 && j > 0) continue;
          const cy = 25 + 41 * j;
          label(21, cy + 4, 'ABC'[j]!, 'ink');
          box(42, cy - 9, 204 * r.p[j]!, 10, 'muted', false, 0);
          box(42, cy + 4, 204 * r.q[j]!, 10, 'blue', false, 0);
          box(42, cy - 9, 204 * r.common[j]!, 23, j === focus ? 'gold' : 'green', true, 0, false);
          label(306, cy + 2, percentage(r.common[j]!), ink(2), 14, 'end');
        }
        if (step === 0) {
          p.meter(100, t('Overlap on A', 'A 的重叠量'), a, 100, 'gold', percentage(a / 100));
          return t(
            'The shorter of the two bars gives the mass shared by the target and draft on A.',
            '上方目标分布、下方草稿分布取较短的一段。这就是两者在 A 上的重叠量。',
          );
        }
        if (step === 1) {
          outline(4, 48, 312, 82, 'green');
          lineAt(145, 'B + C · ' + percentage(b / 100));
          return t(
            'Repeat the minimum for B and C separately. Add the two overlaps inside the outline.',
            '分别算出 B 和 C 各自的重叠量，再把框内两行加起来。',
          );
        }
        lineAt(143, t('Total overlap', '总重叠量') + ' · ' + percentage(y));
        return choice(
          'Each row compares the target above with the draft below. The shorter bar sets the accepted mass for that token.',
          '每行上方是目标分布，下方是草稿分布。较短的那根决定这个词元的接纳量。',
        );
      }
      case 'dpo':
        if (!step) {
          gauge(43, -6, 6, x, t('Log odds change', '对数胜算变化'));
          gauge(120, -1.2, 1.2, a, t('Scaled by 0.2', '乘 0.2 后'));
          return t(
            'The two scales differ by a factor of five. Multiplying by 0.2 leaves the sign unchanged.',
            '两条刻度相差五倍。乘以 0.2 后，符号保持不变。',
          );
        }
        if (step === 1) {
          graph(
            -6,
            6,
            0,
            1,
            (z) => 1 / (1 + Math.exp(-0.2 * z)),
            x,
            t('Preference probability', '偏好概率'),
            0.5,
          );
          return t(
            'At zero, the sigmoid gives equal odds. A positive change takes the blue dot above one half.',
            '变化量为零时，两个选项机会相同。变化量为正时，蓝点越过二分之一。',
          );
        }
        graph(
          -6,
          6,
          0,
          1.5,
          (z) => m.dpoLoss(z),
          x,
          t('Loss on one comparison', '单次比较的损失'),
          Math.log(2),
        );
        return choice(
          'The dashed line is the loss at equal odds relative to the reference. Moving right favors the preferred answer more.',
          '虚线表示与参考模型的偏好比相同时的损失。向右表示更偏向获选回答。',
        );
      case 'paging': {
        const count = Math.ceil(x / 8);
        for (let j = 0; j < 4; j++) {
          const cy = 21 + j * 39;
          label(11, cy, t('Page ', '页 ') + (j + 1), j < count ? 'ink' : 'muted', 14, 'start');
          if (!step) {
            box(74, cy - 11, 219, 22, j < count ? 'blue' : 'edge', j < count, 4);
            continue;
          }
          for (let k = 0; k < 8; k++) {
            if (step === 1) {
              box(74 + 28 * k, cy - 11, 23, 22, j < count ? 'blue' : 'edge', j < count, 3);
              continue;
            }
            if (!k && j === count - 1) outline(71, cy - 14, 226, 28, 'gold');
            const used = j * 8 + k < x;
            box(74 + 28 * k, cy - 11, 23, 22, used ? 'blue' : j < count ? 'gold' : 'edge', used, 3);
          }
        }
        if (step === 0)
          return t(
            'Each blue rectangle is one allocated page. Even one extra token can require a whole new page.',
            '每块蓝色长条是一页。哪怕只多一个词元，也可能要新分配一整页。',
          );
        if (step === 1)
          return t(
            'Each allocated page reserves eight slots. Count the blue squares before checking which slots hold tokens.',
            '每页预留八个位置。先数已分配的蓝格，再看哪些位置实际存了词元。',
          );
        return choice(
          'Blue slots hold tokens. Gold outlines mark allocated but unused space. Gray pages have not been allocated.',
          '蓝格已存词元。金色空框是已分配的空位。灰色页尚未分配。',
        );
      }
      case 'group': {
        if (step < 2) {
          for (let i = 0; i < 8; i++)
            cell(27 + 38 * i, 33, i < x ? 1 : 0, i < x ? 'blue' : 'muted', 27);
          if (!step) {
            share(95, t('Mean reward', '平均奖励'), a);
            label(160, 136, x + ' / 8', 'ink', 14);
            return t(
              'Eight binary rewards. Each 1 adds one eighth to the mean.',
              '八个奖励只能取 0 或 1。每多一个 1，均值就多八分之一。',
            );
          }
          meter(88, t('Standard deviation', '标准差'), b, 0.5, 'gold', amount(b, 4));
          label(160, 130, '0 → 0.5', 'muted', 13);
          return t(
            'For binary rewards the spread is greatest at four wins. Eight equal rewards give zero spread.',
            '二元奖励在四胜四负时最分散。八个奖励全相同，标准差为零。',
          );
        }
        const vals = m.advantage(x);
        lineAt(14, t('Advantage within this group', '本组各项的优势'));
        line(11, 79, 309, 79, 'muted');
        vals.forEach((v, i) => {
          const pos = 27 + i * 38,
            cy = 79 - 17 * v;
          line(pos, 79, pos, cy, v < 0 ? 'gold' : 'blue', 14);
          dot(pos, cy, v < 0 ? 'gold' : 'blue', 4);
          label(pos, 141, i < x ? '✓' : '×', i < x ? 'green' : 'muted');
        });
        if (!b)
          return t(
            'All rewards agree. The standard deviation is zero. The display uses zero to mark an undefined standardized advantage.',
            '奖励相同，标准差为零，标准化优势没有定义。图中用零标记这种情况。',
          );
        return choice(
          'Each mark is one answer. The bars show how far its reward sits above or below the group mean in standard deviations.',
          '每个符号代表一条回答。柱子表示奖励比组均值高或低几个标准差。',
        );
      }
      case 'pass':
        lineAt(15, t('One pool, ten programs', '同一批十个程序'));
        for (let i = 0; i < 10; i++)
          cell(25 + i * 30, 46, i < 8 ? '×' : '✓', i < 8 ? 'muted' : 'green', 24, 23);
        if (!step) {
          outline(9, 28, 242, 36, 'muted');
          heading(t('Failures', '未通过'), a, 106, 'muted');
          return t(
            'Set aside the two passing candidates. At most eight different failures can be drawn.',
            '先把两个通过的程序放在一边。最多能抽到八个不同的失败程序。',
          );
        }
        line(14, 68, 14 + 30 * x - 7, 68, 'blue', 3);
        if (step === 1) {
          heading(t('Guaranteed passes', '至少通过'), b, 116, 'green');
          return t(
            'Place all failures first. A draw beyond the eighth must include a pass. This is a minimum count.',
            '把失败程序全排在前面。抽到第九个时才一定有通过的程序。这里算的是保底数量。',
          );
        }
        share(112, t('At least one pass', '至少一个通过'), y, 'green');
        return choice(
          'The line counts draws in the worst order, with failures first. The bar gives the probability for random draws without replacement.',
          '横线标出最坏顺序下抽取的数量，失败排在前面。色条给出不放回随机抽样时的概率。',
        );
      case 'q':
        if (!step) {
          meter(40, t('Reward', '奖励'), 1, 5, 'gold');
          meter(90, t('Discounted future', '折扣后的未来'), 3.6, 5, 'blue');
          strip(118, [1, 3.6, 0.4], ['gold', 'blue', 'edge'], 12);
          label(160, 145, '1 + 0.9 × 4 = 4.6', 'ink', 14);
          return t(
            'The next state is nonterminal. Add today’s reward to the discounted estimate for the best next action.',
            '下一状态还没结束。把眼前奖励与下一步最优动作估值的折扣值相加。',
          );
        }
        if (step === 1) {
          meter(46, t('Remaining gap', '剩余差距'), a - 2, 2.6, 'muted');
          meter(102, t('Correction', '修正量'), b, 2.6, 'blue');
          lineAt(143, num(x) + ' × 2.6');
          return t(
            'Take the chosen fraction of the 2.6 gap. At a learning rate of zero there is no correction.',
            '学习率决定走完 2.6 这个差距的几成。学习率为零时不作修正。',
          );
        }
        gauge(90, 0, 5, y, t('Updated value', '更新后估值'), 2, ink(2));
        label(28, 20, t('Old', '旧值') + ' · 2', 'gold', 14, 'start');
        label(292, 20, t('Target', '目标') + ' · 4.6', 'green', 14, 'end');
        line(265, 79, 265, 100, 'green', 2);
        return choice(
          'At learning rate zero stay on the old value. At one, reach the new target in a single step.',
          '学习率为零，停在旧值。学习率为一，一步就能到达新目标。',
        );
      case 'ppo':
        graph(
          0.2,
          1.8,
          mode ? -2 : 0,
          mode ? 0 : 2,
          (z) => {
            const terms = m.pairClip(z, mode ? -1 : 1);
            return [terms.direct, terms.clipped, terms.min][step]!;
          },
          x,
          [
            t('Raw term', '原始项'),
            t('Clipped term', '裁剪项'),
            t('Clipped objective', '裁剪后目标'),
          ][step]!,
        );
        if (!step)
          return t(
            'Multiply the probability ratio by the signed advantage. A negative advantage makes the line slope down.',
            '概率比乘以带符号的优势。优势为负，直线就向下倾斜。',
          );
        if (step === 1)
          return t(
            'The ratio stops at 0.8 and 1.2. Both ends of this candidate flatten before taking the minimum.',
            '把概率比限制在 0.8 到 1.2。此时这条候选曲线的两头都平了，下一步才取较小值。',
          );
        return choice(
          'The horizontal part shows where this example stops rewarding movement in the same direction. Reverse the advantage to switch sides.',
          '曲线的水平段表示继续朝同一方向移动不再得到奖励。反转优势的符号，观察水平段移到另一边。',
        );
      case 'graph': {
        const g = m.graphStep(x);
        [0, 1, 2].forEach((j) => {
          const cx = 54 + j * 106;
          cell(cx, 32, g.original[j]!, j === 1 ? 'blue' : 'muted', 62);
          for (let k = Math.max(0, j - 1); k <= Math.min(2, j + 1); k++)
            if (step === 2 || (k === focus && (step === 0 ? j !== k : j === k)))
              arrow(
                cx,
                52,
                54 + k * 106,
                107,
                k === focus ? 'blue' : 'edge',
                k === focus ? 2.7 : 1.1,
              );
          if (step === 2 || j === focus)
            cell(
              cx,
              128,
              amount([a, b, g.updated[j]!][step]!, 4),
              j === focus ? 'blue' : 'muted',
              78,
            );
        });
        if (!step)
          return t(
            'Follow only incoming edges from other nodes. Each message is scaled using the degrees of both endpoints, including loops.',
            '只看从别的节点传来的消息。每条消息按两端的度数缩放，数度时仍算上自环。',
          );
        if (step === 1)
          return t(
            'Take the vertical edge alone. Both degrees are the same, so the node divides its own feature by its degree.',
            '单看竖直边。两端度数相同，所以节点自身的特征除以自己的度数。',
          );
        return choice(
          'Top nodes send messages to the row below. Each vertical arrow is a self-loop. Blue arrows arrive at the selected node.',
          '上排节点向下发送消息。竖直箭头是自环，蓝箭头都指向选中的节点。',
        );
      }
      case 'diffuse': {
        const pixels =
          step === 0
            ? shape.map((v) => Math.sqrt(1 - x) * v)
            : step === 1
              ? noisy(1).map((v) => Math.sqrt(x) * v)
              : noisy(x);
        pixels.forEach((v, j) => {
          const cx = 15 + (j % 9) * 15,
            cy = 14 + Math.floor(j / 9) * 15;
          box(cx, cy, 13, 13, 'edge', true, 1, false);
          const w = 11 * clamp(Math.abs(v) / 2);
          box(cx + 6.5 - w / 2, cy + 6.5 - w / 2, w, w, v < 0 ? 'gold' : 'blue', true, 1, false);
          if (j === focus) box(cx - 1, cy - 1, 15, 15, 'ink', false, 0);
        });
        rtl(33, t('Signal', '信号'), amount(a), 0);
        if (step > 0) rtl(80, t('Noise', '噪声'), amount(b), 1);
        if (step === 1) line(159, 54, 305, 54, 'edge', 2);
        if (step === 2) {
          line(159, 103, 305, 103, 'muted', 1.5);
          outline(159, 107, 150, 39);
        }
        if (step === 2) rtl(127, t('Pixel', '像素'), amount(y), 2);
        if (!step)
          return t(
            'Start with the clean image. Multiply each original value by the square root of the remaining signal power. The box marks your pixel.',
            '先看干净图像。每个原值乘以剩余信号功率的平方根。外框标出你选择的像素。',
          );
        if (step === 1)
          return t(
            'Reuse the same noise sample and scale it by the square root of the noise power. Gold marks negative contributions.',
            '复用同一份噪声，乘以噪声功率的平方根。金色表示负贡献。',
          );
        return choice(
          'One fixed noise draw. Blue is positive and gold negative. Square widths show magnitude up to two. The outline marks the selected pixel.',
          '噪声样本固定。蓝色为正，金色为负。方块边长表示绝对值，超过二按二显示。外框标出选中像素。',
        );
      }
    }
  };
  const note = calculate();
  return { marks, note, labels: titles, values: [a, b, y] };
}

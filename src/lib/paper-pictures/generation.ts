import { times, num, type Pen, type Ink } from '../paper-picture';
export function generation(key: string, p: Pen) {
  const {
    x,
    a,
    b,
    c,
    t,
    box,
    label,
    cell,
    arrow,
    line,
    path,
    dot,
    ruler,
    strip,
    step,
    heading,
    gauge,
    meter,
    outline,
  } = p;
  switch (key) {
    case 'reparam': {
      const at = ruler(-4, 5, 126);
      const Y = (v: number) => 126 - 85 * Math.exp(-((v - 1) ** 2) / (2 * x * x));
      if (!step) {
        heading(t('Mean', '均值'), 1, 20, 'gold');
        heading(t('Sample', '样本'), num(a), 55);
        arrow(at(1), 94, at(a), 94);
        line(at(1), 76, at(1), 126, 'gold', 2, true);
        line(at(a), 94, at(a), 126, 'blue', 2, true);
        if (step === 1) dot(at(a), 126);
        break;
      }
      if (step === 2) {
        path(
          Array.from({ length: 181 }, (_, i) => {
            const v = -4 + i / 20;
            return [at(v), 126 - 85 * Math.exp((-v * v) / 2)];
          }),
          'gold',
          2,
          true,
        );
        heading(t('KL (nat)', 'KL（纳特）'), num(c));
      }
      path(
        Array.from({ length: 241 }, (_, i) => {
          const v = -4 + (9 * i) / 240;
          return [at(v), Y(v)];
        }),
        'blue',
      );
      line(at(1), 38, at(1), 126, 'gold', 1.5, true);
      if (step === 1) line(at(a), Y(a), at(a), 126, 'blue', 2);
      if (step === 1) dot(at(a), Y(a), 'blue', 5);
      if (step === 1) label(14, 15, 'z = ' + num(a), 'blue', 14, 'start');
      if (step === 1) label(306, 15, t('Equal peak height', '峰高已归一'), 'muted', 13, 'end');
      break;
    }
    case 'adversary': {
      label(14, 16, t('Bin mass', '落入此格的概率') + ' ' + num(a), 'ink', 14, 'start');
      strip(35, [b, x / 2, 1 - a], ['blue', 'gold', 'edge'], 24);
      if (!step) {
        outline(14, 73, 292 * a, 10);
        heading(t('Both sources', '两种来源'), '0.5 × (0.6 + ' + num(x) + ')', 114);
        break;
      }
      if (step === 1) {
        meter(113, t('Real and in bin', '真实且在格内'), b, 1);
        break;
      }
      line(14, 60, 14, 109, 'muted', 1.2, true);
      line(14 + 292 * a, 60, 306, 109, 'muted', 1.2, true);
      line(14 + 292 * b, 60, 14 + 292 * c, 109, 'blue', 1.6);
      strip(109, [c, 1 - c], ['blue', 'gold'], 21);
      label(160, 147, t('Real given bin', '格内真实占比') + ' ' + num(c), 'blue', 14);
      break;
    }
    case 'accumulate': {
      times(11, (i) => {
        const w = 22,
          h = 82 * 0.8 ** i,
          u = 13 + i * 27;
        if (step === 2) box(u, 41, w, 82 - h, i === x ? 'gold' : 'edge', true, 0, false);
        box(u, 123 - h, w, h, i === x ? 'blue' : 'muted', true, 0, false);
        if (step === 1)
          line(u, 123 - 82 * 0.8 ** (i / 2), u + w, 123 - 82 * 0.8 ** (i / 2), 'gold', 3);
        label(u + w / 2, 143, i, i === x ? 'blue' : 'muted', 13);
      });
      label(14, 14, t('Signal power', '信号功率因子') + ' ' + num(a), 'blue', 14, 'start');
      if (step === 1) label(306, 14, t('Scale ', '系数 ') + num(b), 'gold', 14, 'end');
      if (step === 2) label(306, 14, t('Noise', '噪声') + ' ' + num(c), 'gold', 14, 'end');
      break;
    }
    case 'rgbchain': {
      [1, 2, x].forEach((v, i) => {
        if (!step && i < 2) return;
        const tone = (['gold', 'green', 'blue'] as Ink[])[i]!;
        label(28, 28 + 38 * i, 'RGB'[i]!, tone);
        times(v, (j) => box(52 + 29 * j, 18 + 38 * i, 24, 20, tone, true, 3, false));
        label(305, 28 + 38 * i, v, tone, 14, 'end');
      });
      if (!step) {
        meter(45, t('Blue probability', '蓝色条件概率'), a, 1);
        break;
      }
      if (step === 1) {
        heading(t('Joint probability', '联合概率'), num(b), 140);
        break;
      }
      strip(124, [1, 2, x], ['gold', 'green', 'blue'], 4);
      label(160, 141, t('Bits per channel', '平均每通道比特数') + '  ' + num(c), 'ink', 14);
      break;
    }
    case 'transport': {
      const q = 160 + 118 * x;
      line(160, 32, 160, 127, 'muted', 1.3);
      line(q, 32, q, 127, 'muted', 1.3, true);
      if (step > 0) line(160, 126.4, q, 55.6, 'gold', 2.3);
      line(160, 126.4, q, 126.4, 'blue', 3.3);
      if (step > 0) dot(q, 55.6, 'gold', 4);
      dot(160, 126.4, 'ink', 5);
      dot(q, 126.4, 'blue', 7, true);
      label(14, 14, t('Across', '平移') + ' ' + num(a), 'blue', 14, 'start');
      if (step > 0) label(306, 14, t('Reflected', '反射配对') + ' ' + num(b), 'gold', 14, 'end');
      if (step === 2) {
        line(19, 141, 19 + 111 * a, 141, 'blue', 6);
        line(19 + 111 * a, 141, 19 + 111 * b, 141, 'gold', 6);
        label(306, 141, '+' + num(c), 'gold', 14, 'end');
      }
      break;
    }
    case 'codeboundary': {
      const at = ruler(0, 2, 118);
      line(160, 39, 160, 125, 'muted', 1.5, true);
      line(at(0), 52, at(x), 52, 'blue', 3);
      if (step > 0) line(at(x), 84, at(2), 84, 'gold', 3);
      line(at(x), 47, at(x), 118, 'ink', 2, true);
      dot(at(x), 118, 'ink');
      label(14, 16, t('To 0, squared', '到 0 的距离平方') + ' ' + num(a), 'blue', 14, 'start');
      if (step > 0)
        label(306, 16, t('To 2, squared', '到 2 的距离平方') + ' ' + num(b), 'gold', 14, 'end');
      if (step !== 2) break;
      line(at(a <= b ? 0 : 2), 101, at(x), 101, 'green', 5);
      dot(at(a <= b ? 0 : 2), 101, 'green', 4);
      label(160, 140, t('Cost', '代价') + ' ' + num(c), 'ink', 14);
      break;
    }
    case 'style': {
      const pos = (v: number) => 29 + v * 26;
      label(14, 18, t('First', '第一项') + ' ' + num(a), 'blue', 14, 'start');
      if (step > 0) label(306, 18, t('Second', '第二项') + ' ' + num(b), 'gold', 14, 'end');
      line(159, 39, 159, 105, 'muted', 2, true);
      line(29, 57, 289, 57, 'edge');
      if (step > 0) line(29, 92, 289, 92, 'edge');
      if (step > 0) line(pos(a), 57, pos(b), 92, 'muted', 1.6);
      dot(pos(a), 57, 'blue', 6);
      if (step > 0) dot(pos(b), 92, 'gold', 6);
      if (step !== 2) break;
      line(pos(a), 116, pos(b), 116, 'ink', 2.4);
      dot(pos(a), 116, 'blue', 3);
      dot(pos(b), 116, 'gold', 3);
      label(160, 141, t('Contrast', '对比度') + ' ' + num(c), 'ink', 14);
      break;
    }
    case 'deterministic': {
      if (!step) {
        gauge(47, -1, 1, Math.sqrt(0.75) * x, t('Noise to remove', '要减去的噪声'), 0, 'gold');
        meter(114, t('Clean estimate', '去噪估计'), a, 4);
        break;
      }
      const at = ruler(0, 4, 119);
      label(14, 16, t('Signal term', '信号项') + ' ' + num(b), 'blue', 14, 'start');
      if (step === 2)
        label(
          306,
          16,
          t('Noise term', '噪声项') + ' ' + num(Math.sqrt(0.19) * x),
          'gold',
          14,
          'end',
        );
      arrow(at(0), 51, at(b), 51, 'blue', 3);
      if (step === 1) {
        line(at(b), 51, at(b), 119, 'blue', 1.5, true);
        dot(at(b), 119, 'blue');
        break;
      }
      line(at(b), 51, at(b), 85, 'muted', 1.5, true);
      arrow(at(b), 85, at(c), 85, 'gold', 3);
      line(at(c), 85, at(c), 119, 'muted', 1.5, true);
      dot(at(c), 119, 'green');
      label(160, 141, t('Earlier state', '较早时刻状态') + ' ' + num(c), 'green', 14);
      break;
    }
    case 'scorestep': {
      if (!step) {
        p.graph(-4, 4, -1, 1, (v) => -v / 4, x, t('Log-density slope', '对数密度的斜率'), 0);
        break;
      }
      if (step === 1) {
        gauge(48, -1, 1, a, t('Score', '得分函数'), 0, 'gold');
        gauge(116, -4, 4, b, t('Reverse drift', '逆向漂移'));
        break;
      }
      const at = ruler(-4, 4, 114);
      path(
        Array.from({ length: 101 }, (_, i) => {
          const q = -4 + 0.08 * i;
          return [at(q), 114 - 68 * Math.exp((-q * q) / 8)];
        }),
        'muted',
      );
      label(14, 16, t('Start', '起点') + ' ' + num(x), 'gold', 14, 'start');
      label(306, 16, t('Mean', '均值') + ' ' + num(c), 'blue', 14, 'end');
      line(at(x), 114, at(x), 114 - 68 * Math.exp((-x * x) / 8), 'gold', 1.5, true);
      dot(at(x), 114, 'gold', 4);
      arrow(at(x), 114, at(c), 114, 'blue', 3);
      dot(at(c), 114, 'blue', 3);
      label(160, 142, 'Δt = −0.1', 'muted', 14);
      break;
    }
    case 'latent': {
      label(69, 15, step ? t('Sites ', '位置 ') + b : t('Side ', '边长 ') + a, 'blue', 13);
      if (step === 2) label(246, 15, t('Text', '文本') + ' 77', 'gold', 13);
      const w = 104 / x;
      box(17, 38, 104, 104, 'edge', false, 0);
      if (!step) {
        line(17, 38, 17 + w, 38, 'blue', 4);
        label(220, 82, '256 / ' + x + ' = ' + a, 'blue', 16);
        break;
      }
      box(17, 38, w, w, 'blue', true, 0, false);
      if (step === 1) {
        label(219, 82, a + ' × ' + a, 'blue', 17);
        break;
      }
      arrow(133, 89, 166, 89);
      times(77, (i) =>
        box(188 + (i % 11) * 10.7, 36 + Math.floor(i / 11) * 11, 8, 8, 'gold', true, 1, false),
      );
      label(245, 138, num(c, 8), 'ink', 15);
      break;
    }
    case 'guidance': {
      const at = ruler(0, 2.2, 111);
      label(14, 16, t('Unconditional', '无条件') + ' 0.2', 'muted', 14, 'start');
      label(306, 16, t('Conditional', '有条件') + ' 0.6', 'gold', 14, 'end');
      arrow(at(0.2), 48, at(0.6), 48, 'gold', 3);
      if (!step) {
        heading(t('Scale', '引导系数'), '1 + ' + num(x) + ' = ' + num(a), 81);
        break;
      }
      arrow(at(0.2), 80, at(c), 80, 'blue', 3);
      line(at(0.6), 49, at(0.6), 111, 'gold', 1.6, true);
      line(at(0.2), 49, at(0.2), 111, 'muted', 1.6, true);
      if (step === 1) {
        label(160, 143, t('Span ', '跨度 ') + num(b), 'blue', 15);
        break;
      }
      dot(at(c), 111, 'blue');
      label(160, 142, t('Guided', '引导后') + ' ' + num(c), 'blue', 15);
      break;
    }
    case 'dit': {
      const w = 104;
      if (!step) {
        times(a, (i) => box(14 + (292 * i) / a, 58, 292 / a - 1, 33, 'blue', i === 0, 1));
        heading(t('Patches per row', '每行图块数'), '32 / ' + x + ' = ' + a, 30);
        break;
      }
      box(14, 33, w, w, 'blue', false, 0);
      times(a - 1, (i) => {
        const v = (w * (i + 1)) / a;
        line(14 + v, 33, 14 + v, 137, 'blue', 1);
        line(14, 33 + v, 118, 33 + v, 'blue', 1);
      });
      if (step === 1) {
        label(218, 64, t('Tokens', '词元数'), 'muted', 15);
        label(218, 94, a + ' × ' + a + ' = ' + b, 'blue', 17);
        break;
      }
      arrow(130, 83, 177, 83, 'muted');
      const h = (104 * b) / 1024;
      box(194, 33, w, w, 'edge', false, 0);
      box(194, 33, h, h, 'gold', true, 0, false);
      label(66, 14, t('Tokens', '词元') + ' ' + b, 'blue', 13);
      label(246, 14, t('Pairs', '配对') + ' ' + num(c, 8), 'gold', 13);
      break;
    }
    case 'flowpair': {
      if (!step) {
        p.graph(0, 1, 0, 1, (v) => 1 - 0.9 * v, x, t('Noise scale', '噪声系数'), 0.1);
        break;
      }
      const at = ruler(-2, 3, 115);
      label(14, 15, t('Noise', '噪声') + ' ' + num(b), 'gold', 14, 'start');
      if (step === 2) label(306, 15, t('Data', '数据') + ' ' + num(3 * x), 'blue', 14, 'end');
      arrow(at(0), 47, at(b), 47, 'gold', 3);
      if (step === 1) {
        line(at(b), 47, at(b), 115, 'gold', 1.5, true);
        dot(at(b), 115, 'gold');
        break;
      }
      line(at(b), 47, at(b), 81, 'muted', 1.5, true);
      arrow(at(b), 81, at(c), 81, 'blue', 3);
      line(at(c), 81, at(c), 115, 'muted', 1.5, true);
      dot(at(c), 115, 'green');
      label(160, 143, t('Position', '位置') + ' ' + num(c), 'green', 15);
      break;
    }
    case 'control': {
      if (!step) {
        gauge(48, -4, 4, x, t('Incoming derivative', '传入导数'));
        gauge(119, -12, 12, a, t('Weight derivative', '权重导数'), 0, 'gold');
        break;
      }
      if (step === 1) {
        heading(t('Gradient step', '梯度步'), '−0.1 × (' + num(a) + ')', 28);
        gauge(105, -1.2, 1.2, b, t('New weight', '新权重'), 0, 'gold');
        break;
      }
      cell(48, 29, t('Base 4', '基底 4'), 'muted', 73);
      cell(48, 90, t('Input 3', '输入 3'), 'blue', 73);
      cell(163, 90, '× ' + num(b), 'gold', 87);
      line(84, 29, 263, 29, 'muted');
      arrow(86, 90, 113, 90);
      line(207, 90, 263, 90, 'gold');
      line(263, 29, 263, 44, 'muted');
      line(263, 76, 263, 90, 'gold');
      cell(263, 60, '+', 'ink', 36, 29);
      line(46, 114, 274, 114, 'edge', 3);
      line(160, 109, 160, 119, 'ink');
      line(160, 114, 160 + 95 * b, 114, 'gold', 4);
      dot(160 + 95 * b, 114, 'gold');
      label(14, 136, 'w = ' + num(b), 'gold', 14, 'start');
      label(306, 136, t('Next output', '下次输出') + ' ' + num(c), 'ink', 14, 'end');
      break;
    }
    default:
      return false;
  }
  return true;
}

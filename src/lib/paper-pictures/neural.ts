import { times, num, type Pen } from '../paper-picture';
export function neural(key: string, p: Pen) {
  const {
    x,
    a,
    b,
    c,
    step,
    heading,
    outline,
    meter,
    strip,
    t,
    box,
    label,
    cell,
    arrow,
    line,
    path,
    dot,
    ruler,
    meters,
    share,
    graph,
    focus,
  } = p;
  switch (key) {
    case 'hop': {
      const X = ruler(0, 3, 89);
      line(X(1.5), 77, X(1.5), 98, 'gold', 2, true);
      dot(X(x), 89, 'blue', 6);
      label(Math.max(40, Math.min(280, X(x))), 64, 'θ = ' + num(x), 'blue', 14);
      label(160, 22, t('Input', '输入') + ' 1.5', 'gold', 15);
      if (!step) {
        arrow(X(x), 38, X(1.5), 38, 'gold');
        heading(t('Net input', '净输入'), num(a), 140);
      } else if (step === 1) {
        cell(161, 137, '0 → ' + b, 'blue', 74);
      } else label(160, 132, t('Bit', '状态位') + ' 0 → ' + b + '    ΔE = ' + num(c), 'ink', 16);
      break;
    }
    case 'sigmoid': {
      if (!step) {
        meter(35, t('Distance', '距离'), x - 0.5, 0.5, 'blue');
        meter(92, t('Scaled distance', '放大后的距离'), a, 8, 'gold');
        label(160, 138, '× 16', 'ink');
        break;
      }
      graph(
        0.5,
        1,
        0,
        1,
        (v) => 1 / (1 + Math.exp(-16 * (v - 0.5))),
        x,
        t('Sigmoid', '逻辑函数'),
        1,
      );
      if (step === 2) line(36 + 504 * (x - 0.5), 36, 36 + 504 * (x - 0.5), 124 - 88 * b, 'gold', 3);
      break;
    }
    case 'chain': {
      label(14, 17, t('Gradient across steps', '梯度随步数变化'), 'ink', 14, 'start');
      label(306, 17, num(x ** [10, 50, 100][step]!, 4), 'blue', 15, 'end');
      const top = Math.max(1, c),
        Y = (s: number) => 124 - (85 * x ** s) / top;
      line(28, Y(0), 293, Y(0), 'gold', 1.4, true);
      line(28, 124, 293, 124, 'edge', 1);
      path(Array.from({ length: 101 }, (_, i) => [28 + 2.65 * i, Y(i)]));
      [10, 50, 100].forEach((s, i) => {
        const px = 28 + s * 2.65;
        line(px, Y(s), px, 125, focus(i), 1, true);
        dot(px, Y(s), focus(i), i === step ? 6 : 3);
        label(px, 143, s, focus(i), 14);
      });
      break;
    }
    case 'filters': {
      const side = 103,
        g = side / x;
      box(15, 31, side, side, 'muted', false, 0);
      times(x - 1, (i) => {
        const z = (i + 1) * g;
        line(15 + z, 31, 15 + z, 134, 'edge', 0.75);
        line(15, 31 + z, 118, 31 + z, 'edge', 0.75);
      });
      box(15, 31, 5 * g, 5 * g, 'gold', true, 1);
      label(67, 14, '5 × 5', 'gold', 14);
      arrow(127, 81, 162, 81);
      const size = (94 * a) / x;
      if (!step) {
        p.heading(t('Output side', '输出边长'), a, 148);
        cell(233, 73, x + ' − 5 + 1', 'blue', 102);
        break;
      }
      times(6, (i) =>
        box(
          181 + (5 - i) * 6,
          78 - size / 2 + (3 - i) * 5,
          size,
          size,
          i === 5 ? 'blue' : 'muted',
          false,
          1,
        ),
      );
      if (step === 2) {
        label(160, 148, '26 × ' + b + ' = ' + num(c, 7), 'blue', 14);
        outline(12, 28, 109, 109, 'gold');
      }
      label(241, 15, '6 × ' + a + ' × ' + a, 'blue', 14);
      break;
    }
    case 'bend': {
      if (step === 2) {
        graph(-2, 2, 0, 16, (v) => v ** 4, x, t('Squared error', '平方误差'), 0);
        break;
      }
      graph(-2, 2, 0, 4, (v) => v * v, x, t('Height on curve', '曲线高度'), 0);
      const px = 162 + 63 * x;
      if (step === 1) line(px, 124, px, 124 - 22 * a, 'gold', 2.5, true);
      if (step === 1) dot(px, 124, 'gold', 5);
      break;
    }
    case 'fans': {
      label(56, 17, 100, focus(0), 16);
      label(264, 17, x, focus(0), 16);
      for (const [offset, v] of [
        [46, 100],
        [254, x],
      ] as const)
        box(offset, 140 - (105 * v) / 500, 20, (105 * v) / 500, 'blue', true, 2);
      line(25, 140, 295, 140, 'muted', 1);
      cell(160, 64, t('Layer', '网络层'), 'ink', 71, 38);
      arrow(79, 64, 117, 64);
      arrow(203, 64, 241, 64);
      if (!step) label(160, 103, '100 + ' + x + ' = ' + a, 'ink', 13);
      if (step === 1) {
        label(160, 101, '2 / ' + a, 'ink', 15);
        box(94, 121, 132, 8, 'edge', true, 2, false);
        box(94, 121, (132 * b) / 0.016, 8, 'blue', true, 2, false);
      }
      if (step === 2) {
        label(160, 106, '× ' + num(c), 'blue', 17);
        line(84, 124, 236, 124, 'edge', 3);
        line(160, 117, 160, 131, 'gold');
        dot(84 + c * 76, 124, 'blue', 5);
      }
      break;
    }
    case 'ranking': {
      label(14, 18, t('Ranked scores', '分数名次'), 'ink', 14, 'start');
      label(306, 18, '# ' + a, c ? 'gold' : 'blue', 16, 'end');
      times(11, (j) => {
        const col = j < 5 ? 'blue' : 'muted';
        box(14 + j * 27, 41, 22, 54, j === x ? 'gold' : col, j === x, 5);
        label(25 + j * 27, 112, j + 1, j === x ? 'gold' : col, 13);
      });
      if (!step) {
        outline(9 + 27 * x, 36, 32, 64, 'gold');
        label(160, 139, x + ' + 1 = ' + a, 'ink');
        break;
      }
      line(147, 31, 147, 120, 'ink', 1.5, true);
      if (step === 1) {
        arrow(147, 28, 12 + 27 * a, 28, 'gold');
        heading(t('Spare slots', '剩余名额'), b, 138);
        break;
      }
      label(
        160,
        140,
        c ? t('Outside the top five', '前五名以外') : t('Inside the top five', '进入前五名'),
        c ? 'gold' : 'blue',
        15,
      );
      break;
    }
    case 'clip': {
      const ox = 60,
        oy = 130;
      line(20, oy, 177, oy, 'edge', 1);
      line(ox, 12, ox, 153, 'edge', 1);
      if (step) dot(ox, oy, 'gold', 22, true);
      if (a > 0) arrow(ox, oy, ox + a * 6.6, oy - a * 8.8, 'muted', 2.4);
      if (step === 2) line(ox, oy, ox + c * 6.6, oy - c * 8.8, 'blue', 4);
      if (step === 2) dot(ox + c * 6.6, oy - c * 8.8, 'blue', 5);
      label(224, 26, t('Raw length', '原长度'), 'muted', 14);
      label(224, 55, a, 'ink', 20);
      if (!step) {
        line(ox, oy, ox + a * 6.6, oy, 'muted', 1.5, true);
        line(ox + a * 6.6, oy, ox + a * 6.6, oy - a * 8.8, 'muted', 1.5, true);
        dot(ox, oy, 'muted', 3);
        break;
      }
      if (step === 1) {
        label(224, 92, t('Scale', '缩放系数'), 'gold', 14);
        cell(224, 123, num(b), 'gold', 87);
        break;
      }
      label(224, 92, t('After clipping', '裁剪后'), 'blue', 14);
      label(224, 122, c, 'blue', 20);
      break;
    }
    case 'drop': {
      share(33, t('Keep 8', '保留 8'), x, 'blue');
      if (step === 1) {
        meter(92, t('Mean of squares', '平方的均值'), b, 64, 'gold');
        label(160, 136, '64 × ' + num(x), 'ink');
        break;
      }
      const at = ruler(0, 8, 105);
      line(at(0), 105, at(a), 105, 'blue', 4);
      dot(at(a), 105, 'blue', 5);
      label(160, 79, t('Mean', '均值') + ' ' + num(a), 'ink', 14);
      if (step === 2) {
        strip(124, [c, 16 - c], ['gold', 'edge'], 6, 70, 180);
      }
      if (step === 2) label(160, 144, t('Variance', '方差') + ' ' + num(c), 'gold', 14);
      break;
    }
    case 'batch':
    case 'layer': {
      const batch = key === 'batch';
      const items = [1, batch ? 2 : 3, x];
      items.forEach((z, i) =>
        cell(76 + 84 * i, 26, z, i === 2 ? 'gold' : i === Number(batch) ? 'blue' : 'muted', 64),
      );
      const X = ruler(-6, 8, 104);
      if (step > 0)
        items.forEach((v, j) =>
          line(X(a), 57 + j * 14, X(v), 57 + j * 14, j === Number(batch) ? 'blue' : 'edge', 3),
        );
      items.forEach((v, j) =>
        dot(X(v), 57 + j * 14, j === 2 ? 'gold' : j === Number(batch) ? 'blue' : 'muted', 4.5),
      );
      line(X(a), 49, X(a), 105, 'ink', 1.5, true);
      dot(X(a), 104, 'ink', 4);
      if (step === 2) {
        outline(41 + Number(batch) * 84, 7, 70, 38);
        heading(t('Normalized', '归一化后'), num(c, 5), 141);
      } else if (step === 1)
        label(160, 141, t('Mean', '均值') + ' ' + num(a) + '    σ² ' + num(b), 'ink', 14);
      else heading(t('Mean', '均值'), num(a), 141);
      break;
    }
    case 'slope': {
      if (step > 0) {
        meter(32, t('Retained fraction', '保留比例'), a, 1, 'blue');
        meter(83, t('Variance', '方差'), b, 1 / 64, 'gold', num(b, 6));
        if (step === 2) meter(132, t('Standard deviation', '标准差'), c, 0.125, 'green', num(c, 6));
        break;
      }
      graph(-1, 1, -1, 1, (v) => (v < 0 ? v * x : v), -1, t('Output at −1', '输入 −1 的输出'), 0);
      line(162, 36, 162, 124, 'muted', 1);
      line(36, 124, 162, 80, 'gold', 1.6, true);
      break;
    }
    case 'student': {
      if (!step) {
        const at = ruler(-4, 4, 90);
        for (const v of [-a, 0, a]) dot(at(v), 90, v ? 'gold' : 'blue', 4);
        heading(t('Scaled gap', '缩放分差'), num(a), 21);
        arrow(at(0), 57, at(a), 57);
        label(160, 141, '2 / ' + num(x), 'ink');
        break;
      }
      if (step === 1) {
        const total = [Math.exp(a), 1, Math.exp(-a)];
        strip(55, total, ['muted', 'blue', 'gold'], 23);
        heading(t('Relative total', '相对总量'), num(b), 28);
        label(160, 115, num(total[0]!) + ' + 1 + ' + num(total[2]!), 'ink', 14);
        break;
      }
      meters(
        [t('First', '第一名'), t('Second', '第二名'), t('Third', '第三名')],
        [Math.exp(a) / b, c, Math.exp(-a) / b],
        1,
        ['muted', 'blue', 'muted'],
      );
      break;
    }
    case 'prune': {
      label(14, 15, t('Pruning rounds', '剪枝轮数'), 'ink', 14, 'start');
      label(306, 15, step === 2 ? num(c) + '%' : x, 'blue', 16, 'end');
      times(13, (j) => {
        const h = 0.8 ** j * 84;
        box(17 + j * 22, 120 - h, 15, h, j === x ? 'blue' : 'muted', j <= x, 2);
        if (step > 0 && j === x)
          box(17 + j * 22, 36, 15, Math.max(0, 84 - h), 'gold', step === 2, 2);
        if (j % 3 === 0) label(24 + j * 22, 139, j, j === x ? 'blue' : 'muted', 14);
      });
      if (step === 2) strip(150, [b, a], ['gold', 'edge'], 6);
      break;
    }
    case 'weak': {
      line(37, 129, 165, 129, 'edge', 1.4);
      line(37, 20, 37, 129, 'edge', 1.4);
      const py = 129 - a * 5;
      line(37, 129, 113, 129, 'muted', 4);
      line(113, 129, 113, py, 'gold', 4);
      if (step > 0) line(37, 129, 113, py, 'blue', 2.7);
      dot(113, py, 'blue', 5);
      label(77, 145, 1, 'muted', 14);
      label(219, 30, t('Coefficient', '系数'), 'gold', 14);
      label(219, 57, num(a), 'gold', 19);
      if (!step) break;
      if (step === 1) {
        label(219, 96, t('Squared norm', '范数平方'), 'blue', 14);
        cell(219, 126, num(b), 'blue', 100);
        break;
      }
      label(219, 96, t('Norm', '范数'), 'blue', 14);
      label(219, 123, num(c), 'blue', 19);
      break;
    }
    case 'meta': {
      const at = ruler(0, 6, 78);
      line(at(4), 44, at(4), 86, 'gold', 2, true);
      if (step) line(at(5), 44, at(5), 86, 'green', 2, true);
      arrow(at(0), 78, at(a), 78, 'blue', 4);
      dot(at(a), 78, 'blue', 5);
      label(14, 16, t('Adapted value', '适配值') + '  ' + num(a), 'blue', 15, 'start');
      label(at(4), 26, 4, 'gold', 14);
      if (step) label(at(5), 26, 5, 'green', 14);
      if (!step) break;
      arrow(at(5), 52, at(a), 52, 'green');
      if (step === 2) {
        line(26, 108, 294, 108, 'edge', 2);
        line(at(5), 102, at(5), 113, 'muted');
        line(at(5), 108, at(5 + c), 108, 'blue', 3);
        dot(at(5 + c), 108, 'blue', 4);
      }
      if (step === 1) heading(t('Query gradient', '查询梯度'), b, 135, 'green');
      else label(160, 131, num(b) + ' × (' + num(1 - x) + ') ≈ ' + num(c), 'ink', 16);
      break;
    }
    case 'anchor': {
      if (step < 2) {
        const weighted = step === 0;
        const v = weighted ? 2 * x : x,
          w = weighted ? 8 : 1;
        meter(28, t('Old', '旧任务'), v, v + w, 'gold');
        meter(78, t('New', '新任务'), w, v + w, 'blue');
        strip(103, [v, w], ['gold', 'blue'], 13);
        if (step === 1) line(14 + (292 * v) / (v + w), 98, 14 + (292 * v) / (v + w), 121, 'ink', 2);
        label(160, 140, num(v) + ' + ' + w + ' = ' + num(v + w), 'ink');
        break;
      }
      const at = ruler(2, 8, 103, 32, 288);
      label(32, 39, t('Old', '旧任务'), 'gold', 14);
      label(288, 39, t('New', '新任务'), 'muted', 14);
      line(32, 72, 288, 72, 'edge', 4);
      line(32, 72, at(c), 72, 'gold', 2 + Math.min(x, 8) * 0.6);
      line(at(c), 72, 288, 72, 'muted', 2);
      dot(32, 72, 'gold', 5);
      dot(288, 72, 'muted', 5);
      dot(at(c), 72, 'blue', 7);
      label(Math.min(246, Math.max(78, at(c))), 37, num(c), 'blue', 17);
      label(160, 142, t('Relative importance', '相对权重') + '   ' + num(x) + ' ∶ 1', 'ink', 14);
      break;
    }
    case 'euler': {
      label(14, 15, t('State over time', '状态随时间变化'), 'ink', 14, 'start');
      label(306, 15, 'N = ' + x, 'blue', 15, 'end');
      const X = (v: number) => 28 + 265 * v,
        Y = (v: number) => 126 - 86 * v;
      path(
        Array.from({ length: 101 }, (_, i) => [X(i / 100), Y(Math.exp(-i / 100))]),
        'gold',
        2,
        true,
      );
      path(
        Array.from({ length: x + 1 }, (_, i) => [X(i / x), Y((1 - a) ** i)]),
        'blue',
        2.5,
      );
      for (let i = 0; i <= x; i++)
        if (x <= 20 || i === x) dot(X(i / x), Y((1 - a) ** i), 'blue', 3.5);
      if (!step) {
        box(28, 119, 265 * a, 7, 'blue', true, 1, false);
        label(105, 32, 'Δt = ' + num(a), 'blue', 14);
      } else if (step === 1) dot(X(1), Y(b), 'blue', 6, true);
      else {
        line(X(1), Y(b), X(1), Y(Math.exp(-1)), 'ink', 3);
        label(160, 52, t('Error', '误差') + ' ' + num(c), 'ink', 14);
      }
      line(28, 126, 293, 126, 'edge', 1);
      label(28, 143, 0, 'muted', 13);
      label(160, 143, t('Time', '时间'), 'muted', 14);
      label(293, 143, 1, 'muted', 13);
      break;
    }
    default:
      return false;
  }
  return true;
}

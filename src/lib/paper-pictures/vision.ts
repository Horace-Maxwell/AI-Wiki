import { times, num, type Pen, type Ink } from '../paper-picture';
export function vision(key: string, p: Pen) {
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
    dot,
    ruler,
    strip,
    meter,
    share,
    focus,
    step,
    heading,
    outline,
  } = p;
  switch (key) {
    case 'ratio': {
      if (!step) {
        meter(35, t('Nearest squared', '最近距离的平方'), 16, 100);
        meter(82, t('Runner-up squared', '次近距离的平方'), x * x, 100, 'gold');
        heading(t('Squared ratio', '平方之比'), a, 129);
        break;
      }
      meter(31, t('Nearest', '最近距离'), 4, 10, 'blue');
      meter(80, t('Runner-up', '次近距离'), x, 10, 'gold');
      label(15, 122, t('Ratio', '距离比'), 'ink', 14, 'start');
      label(303, 122, num(b), 'blue', 15, 'end');
      line(15, 142, 305, 142, 'edge', 7);
      if (step === 2) line(247, 131, 247, 153, 'gold', 2);
      dot(15 + 290 * b, 142, 'blue', 5);
      break;
    }
    case 'pooled': {
      label(14, 17, t('Class sizes', '类别大小'), 'ink', 15, 'start');
      label(306, 17, '10 + ' + x, 'ink', 15, 'end');
      strip(31, [10, x], ['gold', 'blue'], 20);
      if (step < 2) {
        heading(t('Correct predictions', '预测正确数'), step ? b : a, 89);
        strip(
          104,
          step ? [5, a, x + 5 - a] : [10, a, x - a],
          step ? ['gold', 'blue', 'edge'] : ['edge', 'blue', 'edge'],
          18,
        );
        if (step === 1) outline(14, 130, (292 * b) / (x + 10), 8);
        break;
      }
      share(99, t('Pooled precision', '合并精确率'), c / 100);
      line(14 + 292 * 0.7, 89, 14 + 292 * 0.7, 127, 'gold', 2, true);
      label(160, 143, t('Equal class weights', '类别等权') + '   70%', 'gold', 14);
      break;
    }
    case 'kernel': {
      if (!step) {
        cell(68, 63, x, 'gold', 64);
        label(125, 63, '×', 'ink', 18);
        cell(183, 63, x, 'blue', 64);
        label(255, 63, '= ' + num(a, 6), 'ink', 14);
        heading(t('Channel pairs', '通道组合数'), num(a, 6), 114);
        break;
      }
      if (step === 2)
        times(7, (i) => times(7, (j) => box(19 + 13 * i, 31 + 13 * j, 11, 11, 'muted', false, 1)));
      if (step === 2) arrow(119, 76, 151, 76, 'blue', 2.2);
      label(14, 13, t('Width', '通道数') + ' ' + x, 'ink', 13, 'start');
      line(96, 13, 304, 13, 'edge', 6);
      line(96, 13, 96 + (208 * x) / 256, 13, 'blue', 6);
      dot(96 + (208 * x) / 256, 13, 'blue', 4);
      times(3, (k) =>
        times(3, (i) =>
          times(3, (j) => box(165 + 47 * k + 13 * i, 56 + 13 * j, 11, 11, 'blue', true, 1, false)),
        ),
      );
      if (step === 1) {
        label(79, 72, t('Field width', '感受野宽度'), 'muted', 14);
        label(79, 98, '3 → 5 → 7', 'blue', 17);
      } else label(64, 142, '49 × ' + a, 'muted', 14);
      label(230, 142, '27 × ' + a, 'blue', 14);
      break;
    }
    case 'reduction': {
      const cap = 192 * 992;
      meter(33, t('Direct 5 × 5', '直接 5 × 5'), 153600, cap, 'muted');
      if (!step) {
        meter(96, t('1 × 1 projection', '1 × 1 通道投影'), a, cap, 'gold', num(a, 6));
        heading(t('Channels', '通道数'), '192 → ' + x, 138);
        break;
      }
      label(14, 74, t('1 × 1   then   5 × 5', '先 1 × 1   再 5 × 5'), 'ink', 14, 'start');
      label(306, 74, num(b, 6), 'blue', 15, 'end');
      strip(89, [a, b - a, cap - b], ['gold', 'blue', 'edge'], 18);
      if (step === 2)
        line(14 + (292 * 153600) / cap, 77, 14 + (292 * 153600) / cap, 117, 'muted', 1.8, true);
      label(160, 136, '192  →  ' + x + '  →  32', 'ink', 16);
      break;
    }
    case 'overlap': {
      const y = 30,
        size = 9.5,
        start = 160 - ((10 + x) * size) / 2;
      box(start, y, 95, 95, 'muted', false, 0);
      box(start + x * size, y, 95, 95, 'blue', false, 0);
      box(start + x * size, y, a * size, step ? 95 : 9.5, 'blue', true, 0, false);
      if (step) {
        times(9, (j) => line(start, y + (j + 1) * size, start + 95, y + (j + 1) * size, 'edge', 1));
      }
      times(9, (j) => line(start + size * (j + 1), y, start + size * (j + 1), y + 95, 'edge', 1));
      label(160, 14, t('Overlap width', '重叠宽') + '  ' + a, 'blue', 14);
      if (!step) {
        heading(t('Shift', '横移'), x, 143);
        break;
      }
      if (step === 1) {
        heading(t('Shared area', '相交面积'), a + ' × 10 = ' + b, 143);
        break;
      }
      strip(130, [b, 200 - 2 * b], ['blue', 'edge'], 6);
      label(160, 148, t('Area', '面积') + '   ' + b + ' / ' + (200 - b), 'ink', 16);
      break;
    }
    case 'pixels': {
      times(100, (i) =>
        box(
          15 + (i % 10) * 12,
          20 + Math.floor(i / 10) * 12,
          10,
          10,
          i < 10 ? (i < 10 - x ? 'blue' : 'gold') : 'edge',
          true,
          1,
          false,
        ),
      );
      [t('Boat', '船'), t('Water', '水'), t('Mean', '平均')].forEach((s, i) => {
        if (i > step) return;
        const tone = focus(i);
        label(153, 27 + 43 * i, s, tone, 14, 'start');
        label(303, 27 + 43 * i, num([a, b, c][i]!), tone, 14, 'end');
        strip(42 + i * 43, [[a, b, c][i]!, 1 - [a, b, c][i]!], [tone, 'edge'], 9, 153, 150);
      });
      break;
    }
    case 'boundaries': {
      label(14, 17, t('Boundary separation', '边界距离和'), 'ink', 14, 'start');
      label(306, 17, a, 'blue', 15, 'end');
      const edge = 52 + 16 * x;
      box(12, 43, 24, 36, 'blue');
      box(edge, 43, 308 - edge, 36, 'gold');
      line(36, 61, edge, 61, 'muted', 1.5, true);
      dot(52, 61, 'ink', 5);
      if (!step) {
        heading(t('Distances', '两段距离'), '1 + ' + x, 115);
        break;
      }
      if (step === 2) {
        heading(t('Base + bonus', '基础权重与额外权重之和'), c, 101);
        strip(117, [1, b, 10 - b], ['gold', 'blue', 'edge'], 15);
        break;
      }
      meter(123, t('Extra weight', '额外权重'), b, 10, 'blue');
      break;
    }
    case 'anchorbox': {
      const y = 31,
        at = (v: number) => 16 + v * 2.4;
      label(160, 14, t('Reference box', '参照框') + '  ·  40', 'muted', 14);
      box(at(40), y, 96, 34, 'muted');
      line(at(60), y - 4, at(60), 126, 'muted', 1.5, true);
      arrow(at(60), 74, at(b), 74, 'gold');
      if (!step) {
        heading(t('Shift (pixels)', '偏移（像素）'), a, 140, 'gold');
        break;
      }
      if (step === 1) {
        line(at(b), 86, at(b), 119, 'blue', 2);
        dot(at(b), 101);
        heading(t('Center', '中心位置'), b, 140);
        break;
      }
      box(at(c), 82, 192, 36, 'blue');
      line(at(b), 82, at(b), 118, 'blue', 2.2);
      label(at(c) + 7, 138, c, 'blue', 14);
      label(at(c + 80) - 5, 138, c + 80, 'blue', 14);
      break;
    }
    case 'gridbox': {
      times(49, (i) =>
        box(
          14 + (i % 7) * 17,
          22 + Math.floor(i / 7) * 17,
          15,
          15,
          i === 24 ? 'blue' : 'muted',
          i === 24,
          1,
        ),
      );
      arrow(135, 81, 165, 81);
      label(
        238,
        28,
        step === 2 ? t('All cells', '所有网格单元') : t('One cell', '一个网格单元'),
        'ink',
        14,
      );
      times(x, (i) => {
        const w = 125 / x;
        box(175 + i * w, 50, w * 0.86, 22, 'blue', true, 2, false);
      });
      if (!step) {
        label(238, 105, '5 × ' + x + ' = ' + a, 'blue', 15);
        break;
      }
      if (step === 2) {
        outline(11, 19, 123, 123);
        label(238, 101, '49 × ' + b, 'ink');
        label(238, 132, '= ' + c, 'blue', 18);
        break;
      }
      strip(78, [a, 20], ['blue', 'gold'], 6, 175, 125);
      label(238, 102, '5 × ' + x + ' + 20', 'ink', 15);
      label(238, 127, '= ' + b, 'blue', 20);
      break;
    }
    case 'groups': {
      label(14, 15, t('Two population shares', '两组人群占比'), 'ink', 14, 'start');
      strip(32, [1 - x, x], ['blue', 'gold'], 20);
      if (step < 2) {
        meter(91, t('Blue share × 1%', '蓝组占比 × 1%'), a, 20);
        if (step === 1) meter(134, t('Gold share × 20%', '金组占比 × 20%'), b, 20, 'gold');
        break;
      }
      label(14, 79, t('Errors per hundred', '每百人错误数'), 'ink', 14, 'start');
      label(306, 79, num(c), 'blue', 14, 'end');
      strip(97, [a, b, 20 - c], ['blue', 'gold', 'edge'], 20);
      label(160, 141, t('Full width', '满刻度') + ' = 20', 'muted', 14);
      break;
    }
    case 'heat': {
      const X = ruler(-2, 3, 120, 32, 207);
      line(X(0), 70, X(0), 126, 'gold', 1.5, true);
      arrow(X(3), 87, X(b), 87, 'muted', 2.3);
      if (!step) {
        heading(t('Change from 3', '相对 3 的变化'), a, 27, 'muted');
        dot(X(3), 87, 'gold', 4);
        break;
      }
      dot(X(b), 120, 'muted', 4);
      if (step === 2) line(X(0), 120, X(c), 120, 'blue', 4);
      if (step === 2) dot(X(c), 120, 'blue', 5);
      label(111, 23, t('Signed evidence', '带符号证据'), 'ink', 14);
      label(111, 49, num(b), 'muted', 17);
      if (step === 1) break;
      box(235, 55, 64, 64, 'muted');
      if (c > 0) if (step === 1) break;
      box(235, 119 - (64 * c) / 3, 64, (64 * c) / 3, 'blue', true, 0, false);
      label(267, 30, t('Heat', '热度'), 'blue', 14);
      label(267, 137, num(c), 'blue', 15);
      break;
    }
    case 'points': {
      const points = [
        [2, 1],
        [0, 4],
        [x, 3],
      ];
      label(51, 18, t('Point', '点'), 'muted', 14);
      label(149, 18, 'x₁', 'muted', 15);
      label(239, 18, 'x₂', 'muted', 15);
      times(3, (i) => {
        label(51, 46 + 30 * i, String.fromCharCode(65 + i), 'ink', 14);
        times(2, (j) => {
          const v = points[i]![j]!;
          cell(
            149 + j * 90,
            46 + 30 * i,
            v,
            j <= step && v === [a, b][j] ? 'blue' : 'muted',
            69,
            24,
          );
        });
      });
      if (step === 2) {
        cell(191, 139, a + ' + ' + b + ' = ' + c, 'blue', 171, 25);
        label(51, 139, t('Sum', '合计'), 'blue');
        break;
      }
      outline(109 + step * 90, 30, 80, 95);
      label(51, 139, t('Max', '最大值'), 'blue', 15);
      label(149, 139, a, 'blue', 17);
      if (step) label(239, 139, b, 'blue', 17);
      break;
    }
    case 'assignment': {
      times(2, (i) =>
        times(2, (j) => {
          if (step < 2 && (step === 0) !== (i === j)) return;
          const win = step < 2 || (i === j ? a : b) === c;
          line(59, 41 + 71 * i, 261, 41 + 71 * j, win ? 'blue' : 'edge', win ? 3.2 : 1.9, !win);
        }),
      );
      times(2, (i) => {
        cell(37, 41 + i * 71, String.fromCharCode(65 + i), 'ink', 37);
        cell(283, 41 + i * 71, i + 1, 'ink', 37);
      });
      if (step === 1) {
        heading(t('Crossed cost', '交叉匹配成本'), b);
      } else label(160, 23, '1', 'ink');
      if (step !== 1) label(160, 133, x, 'ink');
      if (!step) break;
      label(92, 78, 2, 'muted');
      label(229, 78, 2, 'muted');
      break;
    }
    case 'contrast': {
      if (!step) {
        p.graph(
          -1,
          1,
          0,
          Math.exp(5),
          (v) => Math.exp(v / 0.2),
          x,
          t('Partner weight', '正样本权重'),
          1,
        );
        break;
      }
      label(14, 17, t('Three weights', '三个权重'), 'ink', 14, 'start');
      label(306, 17, num(a) + ' + 1 + 1', 'ink', 14, 'end');
      strip(37, [a, 1, 1], ['blue', 'gold', 'muted'], 24);
      if (step === 1) {
        heading(t('Partner share', '正样本占比'), num(b * 100) + '%', 109);
        break;
      }
      meter(113, t('Loss in nats', '损失（奈特）'), c, Math.log(1 + 2 * Math.exp(5)), 'gold');
      break;
    }
    case 'ema': {
      label(14, 17, t('Teacher / student', '教师 / 学生'), 'ink', 14, 'start');
      strip(38, [x, 1 - x], ['gold', 'blue'], 22);
      if (step < 2) {
        meter(92, t('Teacher contribution', '教师贡献'), a, 6, 'gold');
        if (step === 1) meter(136, t('Student contribution', '学生贡献'), b, 6, 'blue');
        break;
      }
      const at = ruler(2, 6, 112, 32, 288);
      line(at(2), 112, at(c), 112, 'blue', 5);
      dot(at(c), 112, 'blue', 5);
      label(at(c), 87, c, 'blue', 15);
      break;
    }
    case 'patches': {
      times(196, (i) =>
        box(
          14 + (i % 14) * 8,
          25 + Math.floor(i / 14) * 8,
          6.5,
          6.5,
          (i * 43) % 196 < a ? 'blue' : 'edge',
          true,
          0.9,
          false,
        ),
      );
      label(70, 13, t('Visible', '可见') + ' ' + a, 'blue', 13);
      if (!step) {
        label(232, 67, t('Masked', '被遮挡'), 'muted');
        label(232, 94, x, 'ink', 18);
        break;
      }
      arrow(135, 80, 179, 80);
      box(191, 25, 112, 112, 'muted', false, 0);
      const w = (112 * a) / 196;
      box(191, 25, w, w, 'blue', true, 0, false);
      if (step === 2) {
        strip(145, [b, 196 ** 2 - b], ['blue', 'edge'], 8, 191, 112);
        label(75, 149, num(c) + '%', 'blue', 14);
      }
      label(247, 13, t('Pairs', '配对') + ' ' + num(b, 6), 'blue', 13);
      break;
    }
    case 'volume': {
      share(34, t('Transmission', '透射率'), a, 'blue');
      if (!step) break;
      if (step === 1) {
        meter(105, t('Foreground', '前景贡献'), b, 1, 'gold');
        break;
      }
      label(14, 82, t('Pixel contributions', '像素贡献'), 'ink', 14, 'start');
      label(306, 82, num(c), 'ink', 15, 'end');
      strip(101, [b, 0.8 * a, Math.max(0, 1 - c)], ['gold', 'blue', 'edge'], 20);
      label(160, 142, '0.2 × (1 − T)  +  0.8 × T', 'muted', 14);
      break;
    }
    case 'splat': {
      label(14, 18, t('Front layer', '前层'), 'ink', 14, 'start');
      label(306, 18, num(x), 'blue', 15, 'end');
      strip(35, [x, a], ['blue', 'edge'], 24);
      if (!step) {
        heading(t('Space left', '剩余占比'), a, 101);
        break;
      }
      if (step === 1) {
        heading(t('Rear contribution', '后层贡献'), b, 95, 'gold');
        strip(110, [x, b, a - b], ['edge', 'gold', 'edge'], 16);
        line(14 + 292 * x, 106, 14 + 292 * x, 133, 'blue', 1.5, true);
        break;
      }
      label(14, 90, t('Front + rear', '前层与后层'), 'ink', 14, 'start');
      label(306, 90, num(c), 'blue', 15, 'end');
      strip(107, [x, b, 1 - c], ['blue', 'gold', 'edge'], 24);
      break;
    }
    case 'masks': {
      const left = b === 0.4;
      [x, 0.6].forEach((v, i) => {
        const tone = (step > 0 && i === Number(!left) ? 'blue' : 'muted') as Ink;
        const start = 30 + 145 * i;
        label(start + 57, 14, t('Mask ', '掩码 ') + (i + 1), tone, 14);
        box(start, 34, 114, step ? 76 : 44, tone, false, 7);
        label(start + 57, 53, t('Score', '预测') + ' ' + num(v), tone, 14);
        if (!step) {
          strip(90, [v, 1 - v], ['blue', 'edge'], 10, start, 114);
          return;
        }
        if (step === 2) strip(117, [i ? 0.9 : 0.4, i ? 0.1 : 0.6], ['gold', 'edge'], 8, start, 114);
        label(start + 57, 86, t('Actual', '实际') + ' ' + (i ? 0.9 : 0.4), tone, 14);
        if (step === 1 && i === Number(!left))
          label(start + 57, 138, t('Selected', '被选中'), 'blue', 15);
      });
      if (!step) heading(t('Score gap', '预测差值'), a, 132);
      if (step === 2) heading(t('Overlap lost', '损失的重叠率'), c, 144, 'gold');
      break;
    }

    default:
      return false;
  }
  return true;
}

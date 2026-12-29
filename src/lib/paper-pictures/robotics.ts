import { times, num, type Pen } from '../paper-picture';
export function robotics(key: string, p: Pen) {
  const {
    x,
    a,
    b,
    c,
    step,
    heading,
    outline,
    t,
    box,
    label,
    arrow,
    line,
    dot,
    ruler,
    strip,
    meter,
  } = p;
  switch (key) {
    case 'steering': {
      times(11, (i) => {
        const q = i - 5,
          v = Math.exp((-q * q) / 8),
          px = 25 + 27 * i;
        if (!step) {
          const height = 3 * q * q;
          box(px - 9, 119 - height, 18, height, x === q ? 'blue' : 'edge', true, 2, false);
        }
        if (step === 2 && Math.abs(q) <= 4)
          box(px - 10, 119 - 76 * v, 20, 76 * v, x === q ? 'blue' : 'edge', true, 3, false);
        if (step) dot(px, 119 - v * 76, 'gold', 3);
        label(px, 141, q, x === q ? 'blue' : 'muted', 13);
        if (x === q) line(px - 8, 122, px + 8, 122, 'blue', 3);
      });
      if (!step) {
        heading(t('Squared distance', '距离平方'), a);
        break;
      }
      if (step === 1) dot(25 + 27 * (x + 5), 119 - b * 76, 'gold', 6, true);
      label(14, 16, t('Smooth', '平滑值') + ' ' + num(b), 'gold', 14, 'start');
      if (step === 2) label(306, 16, t('Target', '目标值') + ' ' + num(c), 'blue', 14, 'end');
      break;
    }
    case 'flock': {
      const z = Math.min(2, 5 - a - b);
      label(14, 15, t('Budget', '预算') + ' 5', 'ink', 14, 'start');
      label(
        306,
        15,
        t('Remaining', '剩余') + ' ' + num(5 - a - (step ? b : 0) - (step === 2 ? z : 0)),
        'muted',
        14,
        'end',
      );
      strip(34, [a, b, z], ['blue', step ? 'gold' : 'edge', step === 2 ? 'green' : 'edge'], 20);
      if (step === 1) {
        line(14 + (292 * a) / 5, 31, 14 + (292 * a) / 5, 60, 'gold', 2);
        line(14 + (292 * (a + b)) / 5, 31, 14 + (292 * (a + b)) / 5, 60, 'gold', 2);
      }
      if (step < 2) {
        heading(
          step ? t('Matching', '速度匹配') : t('Avoidance', '避让'),
          num(step ? b : a),
          98,
          step ? 'gold' : 'blue',
        );
        label(160, 136, step ? 'min(3, 5 − ' + num(a) + ')' : 'min(' + num(x) + ', 5)', 'ink', 15);
        break;
      }
      const at = ruler(-5, 5, 117);
      line(at(0), 100, at(0), 127, 'muted', 1.8, true);
      arrow(at(0), 117, at(c), 117, c >= 0 ? 'blue' : 'gold', 3.5);
      dot(at(c), 117, c >= 0 ? 'blue' : 'gold', 4);
      label(160, 81, t('Signed turn', '转向量') + ' ' + num(c), 'ink', 14);
      break;
    }
    case 'voronoi': {
      const at = ruler(0, 10, 115);
      label(14, 16, t('Boundary', '分界') + ' ' + num(a), 'ink', 14, 'start');
      if (step === 2)
        label(306, 16, t('Right region', '右侧区域') + ' ' + num(100 * c) + '%', 'blue', 14, 'end');
      const l = (1 + x) / 2;
      if (!step) {
        line(at(x), 44, at(9), 44, 'gold', 3);
        dot(at(a), 44, 'ink', 4);
      }
      if (step) strip(43, [l, a - l, b], ['edge', 'gold', 'blue'], 38, 26, 268);
      if (step === 2) {
        times(11, (j) => line(at(j), 102, at(j), 109, j < a ? 'muted' : 'blue', 1.4));
      }
      if (step === 1) label(160, 141, t('Length', '长度') + ' ' + num(b), 'blue', 14);
      line(at(a), 31, at(a), 115, 'ink', 1.6, true);
      [1, x, 9].forEach((v) => {
        dot(at(v), 62, 'ink', 4);
        line(at(v), 84, at(v), 114, 'muted', 1.2, true);
      });
      if (step !== 1) label(160, 141, t('Sample interval', '采样区间'), 'muted', 14);
      break;
    }
    case 'rmsfour': {
      [1, 1, 1, x].forEach((v, i) => {
        if (!step && i < 3) return;
        const side = 10.5 * v;
        box(47 + 73 * i - side / 2, 88 - side, side, side, i === 3 ? 'gold' : 'blue', false, 0);
        label(47 + 73 * i, 105, v * v, i === 3 ? 'gold' : 'blue', 14);
      });
      if (!step) {
        label(113, 70, num(x) + ' × ' + num(x) + ' = ' + num(a), 'gold', 17);
        break;
      }
      if (step === 2) {
        const w = 10.5 * c;
        box(160 - w / 2, 88 - w, w, w, 'green', false, 0);
      }
      label(14, 139, t('Mean area', '平均面积') + ' ' + num(b), 'ink', 14, 'start');
      if (step === 2) label(306, 139, 'RMS ' + num(c), 'gold', 14, 'end');
      break;
    }
    case 'weather': {
      if (!step) {
        meter(35, t('First squared error', '第一处平方误差'), 1, 81, 'gold');
        meter(88, t('Second squared error', '第二处平方误差'), x * x, 81, 'blue');
        heading(t('Mean', '平均'), num(a), 137);
        break;
      }
      const at = ruler(0, 7, 113);
      label(14, 18, 'RMSE ' + num(b), 'blue', 14, 'start');
      label(306, 18, t('Reference', '参照') + ' 5', 'gold', 14, 'end');
      line(at(5), 38, at(5), 116, 'gold', 1.7, true);
      box(26, 49, at(b) - 26, 16, 'blue', true, 2, false);
      box(26, 76, at(5) - 26, 16, 'gold', true, 2, false);
      dot(at(b), 113);
      if (step === 2) {
        arrow(at(5), 100, at(b), 100, 'ink');
        label(160, 143, t('Difference', '相对差') + ' ' + num(c) + '%', 'ink', 14);
      }
      break;
    }
    case 'residualfield': {
      const at = ruler(-1.5, 1.5, 125);
      label(
        14,
        15,
        step ? t('Residual at x', '位置 x 处的残差') : t('Time derivative', '时间导数'),
        'ink',
        14,
        'start',
      );
      (step ? [b, -x - 0.5] : [a, a]).forEach((v, i) => {
        const y = 53 + i * 48,
          tone = i ? 'gold' : 'blue';
        label(14, y - 14, 'x = ' + (i ? '−' : '') + '0.5', tone, 13, 'start');
        label(306, y - 14, v, tone, 14, 'end');
        line(26, y, 294, y, 'edge', 2);
        line(at(0), y, at(v), y, tone, 4);
        dot(at(v), y, tone);
      });
      if (step === 2) {
        outline(5, 28, 310, 39);
        label(306, 15, '(' + num(b) + ')² = ' + num(c), 'blue', 13, 'end');
      }
      line(160, 33, 160, 125, 'muted', 1.6, true);
      break;
    }
    case 'bincenter': {
      const w = 254;
      box(33, 41, w, 26, 'edge', false, 1);
      const offset = x * 256 - a;
      const pt = (v: number) => 33 + w * v;
      label(14, 14, t('Bin', '区间') + ' ' + a, 'ink', 14, 'start');
      label(306, 14, '× 256', 'muted', 14, 'end');
      line(pt(offset), 34, pt(offset), 75, 'gold', 2.8);
      dot(pt(offset), 54, 'gold', 4);
      if (step) line(160, 68, 160, 107, 'blue', 2, true);
      if (step === 2) line(pt(offset), 76, pt(offset), 97, 'gold', 1.6, true);
      if (step === 2) line(pt(offset), 97, 160, 97, 'ink', 2.5);
      label(14, 121, t('Request', '请求值') + ' ' + num(x, 6), 'gold', 14, 'start');
      if (step) label(306, 121, t('Center', '中心') + ' ' + String(b), 'blue', 14, 'end');
      if (step === 2) label(160, 146, t('Error', '误差') + ' ' + num(c) + ' × 10⁻³', 'ink', 14);
      break;
    }
    case 'randomization': {
      label(14, 15, t('Clear', '无干扰') + ' ' + num(1 - x), 'muted', 14, 'start');
      label(306, 15, t('Clutter', '有干扰') + ' ' + num(x), 'gold', 14, 'end');
      strip(30, [1 - x, x], ['edge', 'gold'], 13);
      meter(74, t('With distractor training', '训练含干扰物'), a, 7.2, 'blue', num(a) + ' cm');
      if (!step) break;
      if (step === 2) {
        const left = 14 + (292 * a) / 7.2,
          right = 14 + (292 * b) / 7.2;
        line(left, 83, right, 83, 'green', 3);
        dot(left, 83, 'green', 3);
        dot(right, 83, 'green', 3);
        label(160, 102, 'Δ ' + num(c) + ' cm', 'green', 13, 'middle');
      }
      meter(135, t('Without', '训练不含干扰物'), b, 7.2, 'gold', num(b) + ' cm');
      break;
    }
    case 'replan': {
      times(24, (j) => {
        const u = 15 + j * 12.2;
        box(u, 39, 9.8, 24, Math.floor(j / x) % 2 ? 'gold' : 'blue', true, 1, false);
        if (j % x === 0) dot(u + 5, 30, 'ink', 2.8);
      });
      label(14, 12, t('Plans', '规划次数') + ' ' + a, 'ink', 14, 'start');
      label(306, 12, t('Actions', '动作数') + ' 24', 'ink', 14, 'end');
      if (step) meter(107, t('Network calls', '网络求值'), b, 240);
      if (step === 2)
        times(3, (j) => line(14 + (292 * j) / 2.4, 106, 14 + (292 * j) / 2.4, 124, 'ink', 1.5));
      if (step === 2) label(160, 143, t('Compute', '计算') + ' ' + num(c) + ' s', 'ink', 14);
      break;
    }
    default:
      return false;
  }
  return true;
}

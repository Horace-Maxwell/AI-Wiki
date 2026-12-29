import { times, num, type Pen } from '../paper-picture';
export function inference(key: string, p: Pen) {
  const {
    x,
    a,
    b,
    c,
    t,
    box,
    label,
    cell,
    line,
    path,
    dot,
    curve,
    ruler,
    strip,
    meter,
    share,
    gauge,
    graph,
    focus,
    step,
    heading,
    outline,
  } = p;
  switch (key) {
    case 'normal': {
      const px = 97,
        py = 48,
        d = 23,
        dx = (3 * x) / a,
        dy = 3 / a;

      const cy = py + 3 * d;
      const norm = Math.hypot(1, x),
        delta = 40 / norm;
      line(
        px - delta * (x > 0 ? 0.8 : 1.85),
        cy + delta * x * (x > 0 ? 0.8 : 1.85),
        px + delta * (x < 0 ? 0.8 : 1.85),
        cy - delta * x * (x < 0 ? 0.8 : 1.85),
        'muted',
        2,
      );
      const fx = px + d * dx,
        fy = py + d * dy;
      line(px, py, px, cy, 'gold', 2, true);
      const ux = px + (d * x) / norm,
        uy = py + d / norm;
      if (step === 1) p.arrow(px, py, ux, uy, 'blue');
      if (step === 2) line(px, py, fx, fy, 'blue', 3);

      dot(px, py, 'gold', 5);
      if (step === 2) dot(fx, fy, 'blue', 5);
      dot(px, cy, 'ink', 3);
      label(104, 19, 'y = ' + num(x) + 'x', 'muted', 14);
      label(242, 38, t('Vertical', '竖直距离'), 'gold', 14);
      label(242, 62, '3', 'gold', 19);
      if (step !== 2) {
        label(242, 97, step ? t('Normal length', '法向量长度') : '1 + m²', 'blue', 14);
        label(242, 123, num(step ? b : a), 'blue', 19);
        break;
      }
      label(242, 97, t('Shortest', '垂距'), 'blue', 14);
      label(242, 123, num(c), 'blue', 19);
      break;
    }
    case 'neighbor': {
      if (!step) {
        meter(38, t('Positive tests', '正类测试样本'), x, 1, 'gold');
        meter(87, t('Negative tests', '负类测试样本'), 1 - x, 1);
        heading(t('Minority share', '少数类占比'), a, 132);
        break;
      }
      if (step === 2) {
        heading(t('Fixed choice', '固定预测'), a, 25, 'gold');
        strip(39, [a, 0.5 - a], ['gold', 'edge'], 14);
        heading(t('One neighbor', '一个邻居'), b, 78);
        strip(92, [a, c, Math.max(0, 0.5 - b)], ['gold', 'blue', 'edge'], 14);
        heading(t('Extra loss', '额外损失'), c, 135);
        break;
      }
      const q = [x, 1 - x];
      times(2, (i) =>
        times(2, (j) => {
          const mismatch = i !== j;
          const mass = q[i]! * q[j]!,
            tone = mismatch ? 'blue' : 'muted';
          cell(71 + j * 74, 57 + i * 48, num(mass), tone, 69, 41);
          box(41 + j * 74, 69 + i * 48, 60 * mass, 5, tone, true, 2, false);
        }),
      );
      label(71, 21, '+', 'ink');
      label(145, 21, '−', 'ink');
      label(17, 57, '+');
      label(17, 105, '−');
      label(251, 53, t('Disagree', '标签不同'), 'blue', 14);
      label(251, 87, num(b), 'blue', 24);
      label(108, 141, t('Test × neighbor', '测试 × 邻居'), 'muted', 13);
      break;
    }
    case 'splitmass': {
      label(14, 16, t('Observed group', '观测组'), 'ink', 14, 'start');
      label(306, 16, 125, 'blue', 15, 'end');
      strip(33, [1 - a, a], ['edge', 'blue'], 23);
      if (!step) {
        heading(t('Hidden fraction', '隐含比例'), num(a), 98);
        break;
      }
      label(14, 77, t('Expected hidden count', '隐含期望计数'), 'ink', 14, 'start');
      label(306, 77, num(b), 'blue', 16, 'end');
      if (step === 1) {
        times(125, (i) =>
          box(16 + (i % 25) * 11.6, 98 + Math.floor(i / 25) * 10, 9, 7, 'edge', true, 1, false),
        );
        times(Math.ceil(b), (i) =>
          box(
            16 + (i % 25) * 11.6,
            98 + Math.floor(i / 25) * 10,
            9 * Math.min(1, b - i),
            7,
            'blue',
            true,
            1,
            false,
          ),
        );
        break;
      }
      const at = ruler(0, 1, 125);
      line(at(x), 125, at(c), 125, 'blue', 4);
      dot(at(x), 125, 'gold', 6, true);
      dot(at(c), 125, 'blue', 4);
      label(160, 101, t('Before → after', '更新前 → 更新后'), 'muted', 14);
      break;
    }
    case 'bootstrap': {
      share(33, t('One draw misses it', '一次未抽中'), a, 'gold');
      if (step > 0) share(85, t('All draws miss it', '始终未抽中'), b, 'muted');
      if (step !== 2) break;
      strip(145, [1 - b, b], ['blue', 'edge'], 8);
      label(14, 131, t('Distinct on average', '平均不同记录数'), 'ink', 14, 'start');
      label(306, 131, num(c) + ' / ' + x, 'blue', 17, 'end');
      break;
    }
    case 'sample': {
      if (!step) {
        // Densely sample the bend near 1 without moving the horizontal axis off its linear scale.
        const toX = (v: number) => 28 + (264 * (v - 1)) / 9999,
          toY = (v: number) => 128 - (91 * (Math.log(v / 0.01) - 4)) / 10;
        heading(t('Log term', '对数项'), a);
        line(28, 37, 28, 128, 'muted', 1.3);
        line(28, 128, 292, 128, 'muted', 1.3);
        path(
          Array.from({ length: 129 }, (_, i) => {
            const v = 10 ** (i / 32);
            return [toX(v), toY(v)];
          }),
        );
        line(toX(x), 128, toX(x), toY(x), 'muted', 1.4, true);
        dot(toX(x), toY(x));
        label(28, 145, 1, 'muted', 13);
        label(286, 145, 10000, 'muted', 13);
        label(157, 145, 'x = ' + x, 'blue', 13);
        break;
      }
      const bound = Math.min(1, x * Math.exp(-0.05 * c));
      label(14, 17, t('Before rounding', '取整前'), 'ink', 14, 'start');
      label(306, 17, num(b, 6), 'blue', 16, 'end');
      const at = ruler(c - 1, c, 65, 36, 284);
      line(at(b), 65, 284, 65, 'blue', 4);
      dot(at(b), 65, 'gold', 5);
      if (step === 2) dot(284, 65, 'blue', 5);
      if (step === 1) break;
      meter(
        127,
        t('Bound on failure', '失败概率上界'),
        bound,
        0.01,
        'blue',
        num(100 * bound) + '%',
      );
      break;
    }
    case 'split': {
      if (step === 2) {
        heading(t('Parent entropy (bit)', '父节点熵（比特）'), 1);
        strip(29, [1], ['muted'], 15);
        meter(81, t('Remaining entropy', '剩余熵'), b, 1, 'gold');
        meter(132, t('Information gain', '信息增益'), c, 1);
        break;
      }
      cell(160, 21, '10 + 10', 'ink', 90, 27);
      times(2, (j) => {
        const count = j ? 10 - x : x,
          mid = 85 + j * 150;
        line(140 + j * 40, 35, mid, 58, 'muted', 1.5);
        times(10, (i) => {
          let px = mid - 48 + (i % 5) * 24,
            py = 75 + Math.floor(i / 5) * 24;
          cell(px, py, i < count ? '+' : '−', i < count ? 'blue' : 'gold', 20, 20);
        });
        if (step === 1) {
          strip(118, [b, 1 - b], ['blue', 'edge'], 10, mid - 57, 114);
          label(mid, 144, 'H = ' + num(b), 'blue', 14);
          return;
        }
        label(
          mid,
          132,
          (j ? t('Right', '右') : t('Left', '左')) + '  ' + count + ' / 10',
          'ink',
          14,
        );
      });
      break;
    }
    case 'hinge': {
      if (!step) {
        gauge(47, -2, 2, x, t('Score', '得分'));
        gauge(117, -2, 2, a, t('Margin', '间隔'), 1);
        break;
      }
      graph(
        -2,
        2,
        0,
        6,
        (v) => (step === 1 ? 1 : 2) * Math.max(0, 1 + v),
        x,
        step === 1 ? t('Hinge loss', '合页损失') : t('Cost for y = −1', '标签 −1 的成本'),
      );
      line(99, 37, 99, 124, 'gold', 1.7, true);
      label(119, 42, '−1', 'gold', 14);
      break;
    }
    case 'correlation': {
      box(15, 18, 125, 125, 'edge', true, 1, false);
      times(25, (i) => {
        if (x > 0) box(15, 18 + i * 5, 125, 4.9 * x, 'blue', true, 0, false);
        box(15 + i * 5, 18 + i * 5, 5, 5, 'gold', true, 0, false);
      });
      if (step !== 2) {
        label(229, 31, t('Off diagonal', '非对角项'), 'blue', 14);
        label(229, 59, num(a), 'blue', 18);
        if (step === 1) {
          strip(84, [a, 25, 625 - b], ['blue', 'gold', 'edge'], 14, 158, 146);
          label(231, 122, '+ 25 = ' + num(b), 'ink', 15);
        } else {
          label(229, 108, '600 × ' + num(x), 'ink', 15);
        }
        break;
      }
      strip(149, [24 * x, 1, 24 * (1 - x)], ['blue', 'gold', 'edge'], 7, 15, 125);
      label(224, 24, t('Shared error', '共享误差'), 'blue', 15);
      label(224, 51, num((24 * x) / 25), 'blue', 18);
      label(224, 92, t('Diagonal part', '对角线贡献'), 'gold', 14);
      label(224, 119, '1 / 25', 'gold', 18);
      break;
    }
    case 'boost': {
      share(35, t('Before reweighting', '重加权前错误占比'), x, 'gold');
      if (!step) {
        gauge(112, 0, 2.3, a, t('Learner vote', '投票权重'));
        break;
      }
      if (step === 1) {
        meter(109, t('Mistake weight', '错例权重'), b, 1, 'blue');
        line(14 + x * 292, 105, 14 + x * 292, 128, 'gold');
        break;
      }
      heading(t('Normalizer', '归一化常数'), c, 144, 'green');
      share(105, t('After reweighting', '重加权后错误占比'), b / c, 'blue');
      break;
    }
    case 'shrink': {
      if (!step) {
        gauge(48, -3, 3, x, t('Input', '输入'));
        meter(116, t('Magnitude', '绝对值'), a, 3, 'gold');
        break;
      }
      if (step === 1) {
        gauge(54, -3, 3, x, t('Input', '输入'));
        line(118.333, 44, 201.667, 44, 'gold', 2, true);
        meter(116, t('Retained magnitude', '保留的大小'), b, 3);
        line(14 + (292 * a) / 3, 112, 14 + (292 * a) / 3, 135, 'gold');
        break;
      }
      graph(
        -3,
        3,
        -2,
        2,
        (v) => Math.sign(v) * Math.max(0, Math.abs(v) - 1),
        x,
        t('Fitted coefficient', '拟合系数'),
        0,
      );
      line(120, 80, 204, 80, 'gold', 2, true);
      dot(162 + 42 * x, 124 - 22 * (c + 2), 'blue', 5);
      break;
    }
    case 'ball': {
      const to = (z: number) => 160 + (z - 1) * 19;
      label(
        14,
        16,
        step ? t('Neighbors within ε', '半径内的点') : t('First three points', '前三个点'),
        'ink',
        14,
        'start',
      );
      label(306, 16, step ? b + ' / 5' : a + ' / 3', 'blue', 16, 'end');
      box(to(1 - x), 49, 38 * x, 42, 'blue');
      line(15, 70, 305, 70, 'muted', 1.5);
      (step ? [0, 1, 2, 3, 7] : [0, 1, 2]).forEach((v) => {
        const tone = Math.abs(v - 1) <= x ? 'blue' : 'muted';
        dot(to(v), 70, tone, 6, v === 1);
        label(to(v), 109, v, tone, 14);
      });
      if (step !== 2) break;
      times(5, (i) => box(11 + 13 * i, 131, 10, 13, i < b ? 'blue' : 'edge', true, 1, false));
      line(49, 127, 49, 148, 'gold', 2);
      label(278, 139, num(c), 'ink', 15);
      label(
        160,
        139,
        c >= 0 ? t('Core point', '核心点') : t('Below 3', '不足 3 个'),
        c >= 0 ? 'blue' : 'gold',
        16,
      );
      break;
    }
    case 'candidates': {
      times(20, (i) => {
        const row = Math.floor(i / 10);
        box(20 + (i % 10) * 28, 15 + row * 29, 23, 23, i < x ? 'blue' : 'muted', i < x, 4);
      });
      if (!step) {
        share(113, t('Miss on one draw', '一次未入选'), a, 'muted');
        line(14 + 292 * a, 110, 14 + 292 * a, 135, 'gold');
        break;
      }
      if (step === 1) {
        times(3, (i) => {
          strip(84 + i * 17, [a ** (i + 1), 1 - a ** (i + 1)], ['muted', 'edge'], 9);
        });
        heading(t('Miss on all three', '三次均未入选'), b, 144, 'muted');
        break;
      }
      share(113, t('Offered in three draws', '三次里至少入选一次'), c);
      break;
    }
    case 'leaf': {
      const X = ruler(-18, 12, 66, 26, 294);
      label(14, 16, t('Residuals', '残差'), 'ink', 14, 'start');
      label(306, 16, t('Mean', '均值') + ' ' + num(a), 'blue', 15, 'end');
      [4, 2, x].forEach((v, i) => {
        line(X(v), 36 + i * 9, X(v), 64, 'muted', 1.4);
        dot(X(v), 36 + i * 9, i === 2 ? 'gold' : 'muted', 4);
      });
      dot(X(a), 66, 'blue', 6);
      if (!step) break;
      if (step === 1) {
        gauge(129, -4, 6, b, t('Quarter step', '四分之一步'));
        const to = (v: number) => 35 + 25 * (v + 4);
        line(to(a), 116, to(a), 136, 'gold', 2, true);
        break;
      }
      gauge(129, 4, 8, c, t('Updated prediction', '更新预测'), 6);
      break;
    }
    case 'posterior': {
      share(34, t('Sports in the document', '文档里体育份额'), x, 'gold');
      if (step < 2) {
        meter(90, t('Sports × 0.02', '体育 × 0.02'), a, 0.12, 'gold');
        if (step === 1) meter(135, t('Finance × 0.12', '金融 × 0.12'), b, 0.12);
        break;
      }
      label(14, 88, t('Word origin', '词语来源'), 'ink', 14, 'start');
      label(306, 88, t('Finance', '金融') + ' ' + num(c * 100) + '%', 'blue', 15, 'end');
      strip(105, [a, b], ['gold', 'blue'], 23);
      break;
    }
    case 'pairmap': {
      const X = (q: number) => 25 + q * 44;
      if (step === 2) line(X(0), 113, X(1), 113, 'muted', 3);
      curve('M25 111 Q' + (X(x) / 2 + 12.5) + ' -47 ' + X(x) + ' 111', 'blue', 1 + 7 * a);
      if (step > 0)
        curve('M69 111 Q' + (69 + X(x)) / 2 + ' 31 ' + X(x) + ' 111', 'gold', 1 + 6 * b);
      [0, 1, x].forEach((q, i) => dot(X(q), 113, i === 2 ? 'gold' : 'blue', i === 2 ? 5 : 4));
      label(24, 139, 0);
      label(67, 139, 1);
      label(302, 16, 'x = ' + num(x), 'gold', 15, 'end');
      label(
        13,
        16,
        step === 2 ? 'q = ' + num(c) : step ? 'w(1,x) = ' + num(b) : 'w(0,x) = ' + num(a),
        step === 1 ? 'gold' : 'blue',
        15,
        'start',
      );
      break;
    }
    case 'trials': {
      label(14, 17, t('Target hit rate', '目标命中率'), 'ink', 14, 'start');
      label(306, 17, '≥ 95%', 'blue', 16, 'end');
      const X = (j: number) => 30 + (252 * j) / (c + 1),
        Y = (v: number) => 122 - 81 * v;
      line(30, 122, 282, 122, 'muted', 1.3);
      line(30, Y(0.95), 282, Y(0.95), 'gold', 2, true);
      path(Array.from({ length: c + 2 }, (_, i) => [X(i), Y(1 - (1 - x) ** i)]));
      if (step === 1) {
        line(X(b), Y(0.95), X(b), 122, 'muted', 1.7, true);
        label(141, 100, num(b), 'ink', 15);
      }
      if (step === 2) {
        dot(X(c - 1), Y(1 - (1 - x) ** (c - 1)), 'gold', 5, true);
        dot(X(c), Y(1 - (1 - x) ** c), 'blue', 4);
        label(144, 94, c + ' → ' + num(100 * (1 - (1 - x) ** c)) + '%', 'blue', 14);
      }
      label(31, 141, 0, 'muted', 13);
      label(160, 141, t('Trials', '试验次数'), 'muted', 14);
      label(282, 141, c + 1, 'muted', 13);
      break;
    }
    case 'penalty': {
      if (!step) {
        heading(t('Curvature + penalty', '曲率与惩罚项之和'), a, 41);
        strip(61, [3, x, 20 - a], ['gold', 'blue', 'edge'], 20);
        heading(t('Penalty', '惩罚项'), x, 111);
        break;
      }
      if (step === 1) {
        graph(
          0,
          17,
          -0.3,
          5.5,
          (v) => 16 / (3 + v),
          x,
          t('Benefit before cost', '扣除成本前的收益'),
          1,
        );
        break;
      }
      graph(0, 17, -0.3, 4.5, (v) => 16 / (3 + v) - 1, x, t('Net split gain', '分裂净收益'), 0);
      break;
    }
    case 'region': {
      const v = ruler(0, 1, 80);
      label(14, 15, t('Hidden region', '隐藏区域'), 'muted', 14, 'start');
      if (step === 2) label(306, 15, t('Visible', '可见') + '  0.8', 'gold', 14, 'end');
      dot(v(0.3), 80, 'muted', 3 + 2 * x);
      dot(v(0.95), 80, 'muted', 5);
      if (!step) {
        heading(t('Weighted sum', '加权和'), a, 130);
        break;
      }
      if (step === 2) line(v(0.8), 46, v(0.8), 88, 'gold', 2);
      if (step === 2) line(v(b), 80, v(0.8), 80, 'blue', 3);
      dot(v(b), 80, 'blue', 5);
      if (step === 2) heading(t('Visible − hidden', '可见值减隐藏值'), c, 130);
      else label(160, 130, t('Hidden fit', '拟合隐藏值') + '  ' + num(b), 'blue', 16);
      break;
    }
    case 'bonus': {
      [a, b, c].forEach((v, i) => {
        if (i > step) return;
        const y = 30 + 48 * i;
        label(
          12,
          y,
          [t('A first', 'A 在前'), t('B first', 'B 在前'), t('Mean', '平均')][i]!,
          focus(i),
          14,
          'start',
        );
        line(114, y, 274, y, 'edge', 9);
        line(142, y - 10, 142, y + 10, 'muted', 1);
        line(142, y, 142 + v * 13, y, focus(i), 7);
        label(306, y, v, focus(i), 15, 'end');
      });
      break;
    }
    case 'ece': {
      label(14, 21, t('Population mix', '人群构成'), 'ink', 14, 'start');
      label(306, 21, num(100 * x) + '% / ' + num(100 * (1 - x)) + '%', 'ink', 14, 'end');
      strip(39, [x, 1 - x], ['blue', 'gold'], 19);
      if (!step) {
        meter(111, t('Blue gap (points)', '蓝组贡献（百分点）'), a, 15);
        break;
      }
      label(14, 91, t('Weighted gaps', '加权差距'), 'ink', 14, 'start');
      label(306, 91, num(a) + ' + ' + num(b), 'blue', 16, 'end');
      strip(109, [a, b, 15 - c], ['blue', 'gold', 'edge'], 19);
      if (step === 2) {
        outline(14, 135, (292 * c) / 15, 6, 'green');
        label(160, 148, 'ECE = ' + num(c), 'green', 13);
      }
      break;
    }
    case 'mix': {
      if (!step) {
        share(33, t('Easy share', '简单任务占比'), 1 - x, 'blue');
        meter(109, t('Easy × 90%', '简单任务 × 90%'), a, 100, 'blue', num(a) + '%');
        break;
      }
      share(33, t('No reminder', '无提醒'), 0.72, 'muted');
      label(14, 91, t('Reminder', '有提醒'), 'ink', 14, 'start');
      label(306, 91, num(b) + '%', 'blue', 15, 'end');
      strip(109, [a, 50 * x, 100 - b], ['blue', 'gold', 'edge'], 20);
      if (step === 2) line(14 + 0.72 * 292, 99, 14 + 0.72 * 292, 138, 'muted', 2, true);
      if (step === 2) heading(t('Gap (points)', '差值（百分点）'), c, 147, 'green');
      break;
    }

    default:
      return false;
  }
  return true;
}

import { times, num, type Pen, type Ink } from '../paper-picture';
export function decisions(key: string, p: Pen) {
  const {
    x,
    a,
    b,
    c,
    step,
    heading,
    outline,
    t,
    label,
    cell,
    arrow,
    line,
    path,
    dot,
    ruler,
    strip,
    meter,
    share,
    gauge,
    graph,
  } = p;
  switch (key) {
    case 'temporal': {
      const at = ruler(0, 1, 113);
      label(14, 17, t('Old', '原值') + ' 0.4', 'ink', 14, 'start');
      label(306, 17, t('Target', '目标') + ' ' + num(x), 'gold', 14, 'end');
      line(at(0.4), 36, at(0.4), 115, 'muted', 1.5, true);
      line(at(x), 51, at(x), 113, 'gold', 1, true);
      if (!step) {
        arrow(at(0.4), 60, at(x), 60, 'gold', 3);
        label(160, 143, t('TD error', '时序差分误差') + ' ' + num(a), 'gold', 14);
        break;
      }
      times(11, (i) => dot(at(0.4 + i * b), 51, i === 1 ? 'blue' : 'gold', i === 1 ? 4 : 2));
      arrow(at(0.4), 84, at(c), 84, 'blue', 3);
      if (step === 1) {
        label(160, 143, t('Correction', '修正量') + ' ' + num(b), 'blue', 14);
        break;
      }
      line(at(c), 84, at(c), 113, 'blue', 1.6, true);
      dot(at(c), 113, 'blue');
      label(160, 143, t('New', '新值') + ' ' + num(c), 'blue', 15);
      break;
    }
    case 'baseline': {
      gauge(45, -1, 4, x, t('Baseline vs reward', '基线与奖励'), 3, 'gold');
      if (step === 0) {
        gauge(119, -1, 4, a, t('Reward offset', '奖励差值'));
        break;
      }
      if (step === 1) {
        line(35 + 50 * (a + 1), 107, 35 + 50 * (a + 1), 129, 'muted', 1.6, true);
        gauge(119, -1, 4, b, t('Sample gradient', '样本梯度'));
        break;
      }
      gauge(119, -0.3, 0.3, c, t('Logit step', '对数几率改变量'));
      break;
    }
    case 'optimism': {
      if (!step) {
        graph(1, 39, 0, 10, (v) => (2 * Math.log(100)) / v, x, t('Squared bonus', '奖励项平方'));
        break;
      }
      if (step === 1) {
        meter(48, t('Bonus', '奖励项'), b, 4, 'gold');
        meter(110, t('Four times as many pulls', '拉动次数乘四'), b / 2, 4, 'gold');
        break;
      }
      label(14, 17, t('Mean', '均值') + ' 0.5', 'blue', 14, 'start');
      label(306, 17, t('Bonus', '奖励项') + ' ' + num(b), 'gold', 14, 'end');
      const at = ruler(0, 4, 112);
      strip(51, [0.5, b, 4 - c], ['blue', 'gold', 'edge'], 27, 26, 268);
      line(at(1.092), 34, at(1.092), 112, 'ink', 1.5, true);
      dot(at(c), 112, 'gold');
      label(160, 142, t('Other index', '另一臂的指数') + ' 1.092', 'ink', 14);
      break;
    }
    case 'uct': {
      [a, b].slice(0, step + 1).forEach((v, i) => {
        const y = 34 + i * 62,
          avg = i ? 0.4 : 0.6;
        label(14, y - 15, (i ? 20 : 80) + t(' visits', ' 次访问'), 'ink', 14, 'start');
        label(306, y - 15, v, 'blue', 14, 'end');
        strip(y, [avg, v - avg, 1.4 - v], ['muted', 'blue', 'edge'], 20);
      });
      if (step < 2) {
        outline(6, 4 + step * 62, 308, 59);
        break;
      }
      line(14 + (292 * a) / 1.4, 34, 14 + (292 * a) / 1.4, 118, 'gold', 1.5, true);
      label(160, 142, t('Rare − frequent', '少访问 − 多访问') + '  ' + num(c), 'ink', 14);
      break;
    }
    case 'edgevisits': {
      label(14, 15, t('Visits', '访问占比'), 'ink', 14, 'start');
      label(306, 15, t('Edge', '边缘') + ' ' + num(100 * x) + '%', 'gold', 14, 'end');
      strip(33, [1 - x, x], [step === 1 ? 'edge' : 'blue', step === 0 ? 'edge' : 'gold'], 21);
      if (step < 2) label(160, 69, step ? '× 50' : '× 5', step ? 'gold' : 'blue', 14);
      label(14, 90, t('Errors per 100 visits', '每百次访问的错误数'), 'ink', 14, 'start');
      label(306, 90, [a, b, c][step]!, 'ink', 14, 'end');
      if (step === 0) strip(108, [a, 30 - a], ['blue', 'edge'], 22);
      else if (step === 1) strip(108, [b, 30 - b], ['gold', 'edge'], 22);
      else strip(108, [a, b, 30 - c], ['blue', 'gold', 'edge'], 22);
      label(14, 146, '0', 'muted', 13, 'start');
      label(306, 146, '30', 'muted', 13, 'end');
      break;
    }
    case 'dqn': {
      [2, x].forEach((v, i) => {
        const y = 21 + i * 41;
        cell(42, y, v, v === a ? 'blue' : 'muted', 54);
        line(69, y, 121, 42, v === a ? 'blue' : 'edge', v === a ? 3 : 1.5);
      });
      cell(150, 42, a, 'blue', 58);
      if (!step) {
        heading(t('Maximum', '最大值'), a, 117);
        break;
      }
      arrow(186, 42, 224, 42, 'muted');
      cell(265, 42, b, 'green', 64);
      if (step === 1) {
        label(160, 116, '1 + 0.9 × ' + num(a) + ' = ' + num(b), 'green');
        break;
      }
      gauge(121, 0, 7, b, t('Target vs estimate 3', '目标与估计值 3'), 3, 'green');
      break;
    }
    case 'actorcritic': {
      const X = (v: number) => 30 + 52 * v,
        Y = (v: number) => 36 - v * 9.75;
      label(14, 14, t('Action', '动作') + ' ' + num(a), 'blue', 14, 'start');
      if (step) label(306, 14, t('Slope', '斜率') + ' ' + num(b), 'gold', 14, 'end');
      path(
        Array.from({ length: 101 }, (_, i) => {
          const v = 0.05 * i;
          return [X(v), Y(-((v - 3) ** 2))];
        }),
        'muted',
      );
      const q = Y(-((a - 3) ** 2));
      const w = Math.min(0.44, 2.45 / (Math.abs(b) || 1));
      if (step) line(X(a) - 52 * w, q + 9.75 * b * w, X(a) + 52 * w, q - 9.75 * b * w, 'gold', 3);
      line(X(a), q, X(a), step === 2 ? Math.max(82, q) : 132, 'muted', 1.2, true);
      dot(X(a), q);
      if (step === 2) {
        const py = 113;
        arrow(112, py, 162, py, 'gold');
        label(88, py, num(b), 'gold', 14);
        label(137, py - 16, '× 2', 'ink', 13);
        cell(205, py, num(c), 'blue', 60, 26);
      }
      ruler(0, 5, 132, 30, 290);
      break;
    }
    case 'rollout': {
      label(14, 14, t('Network', '网络') + ' ' + num(1 - x), 'blue', 14, 'start');
      label(306, 14, t('Rollout', '模拟') + ' ' + num(x), 'gold', 14, 'end');
      strip(31, [1 - x, x], ['blue', 'gold'], 19);
      if (!step) {
        meter(101, t('Network term', '网络贡献'), a, 0.6, 'blue');
        break;
      }
      gauge(109, -1, 0.6, b, t('Leaf value', '叶节点价值'));
      if (step === 2) {
        dot(35 + (250 * (1 + c)) / 1.6, 109, 'green', 5, true);
        line(35 + (250 * (1 + c)) / 1.6, 97, 35 + (250 * (1 + c)) / 1.6, 114, 'green', 2, true);
      }
      if (step === 2) label(160, 140, t('New mean', '新均值') + ' ' + num(c), 'green', 14);
      break;
    }
    case 'preferencevote': {
      if (!step) {
        meter(46, 'A', a, Math.max(1, a), 'blue');
        meter(109, 'B', 1, Math.max(1, a), 'gold');
        break;
      }
      share(37, t('Chance of A', '选择 A 的概率'), b);
      line(160, 33, 160, 58, 'gold', 2);
      if (step === 1) {
        label(160, 111, num(a) + ' / (1 + ' + num(a) + ')', 'ink');
        break;
      }
      meter(104, t('Loss for A', '选择 A 的损失'), c, Math.log1p(Math.exp(4)), 'gold');
      label(160, 142, t('Vote', '投票') + ' → A', 'blue', 14);
      break;
    }
    case 'temperature': {
      label(14, 16, t('Visits', '访问次数') + ' 75 : 25', 'ink', 14, 'start');
      strip(34, [3, 1], ['blue', 'gold'], 22);
      if (!step) {
        heading(t('Inverse temperature', '温度的倒数'), '1 / ' + num(x), 93);
        meter(132, t('Exponent', '指数'), a, 4, 'blue');
        break;
      }
      if (step === 1) {
        heading(t('New odds', '新的胜算比'), num(b) + ' ∶ 1', 93);
        strip(112, [b, 1], ['blue', 'gold'], 22);
        break;
      }
      label(
        14,
        93,
        t('Play probability', '落子概率') + ' ' + num(100 * c) + '%',
        'blue',
        14,
        'start',
      );
      label(306, 93, num(100 * (1 - c)) + '%', 'gold', 14, 'end');
      strip(112, [c, 1 - c], ['blue', 'gold'], 22);
      line(233, 106, 233, 141, 'ink', 1.5, true);
      break;
    }
    case 'softvalue': {
      const f = (v: number) => 1 + v - v * Math.log(v) - (1 - v) * Math.log1p(-v);
      if (!step) {
        heading(t('Expected reward', '期望奖励'), num(a));
        const rewardPos = ruler(0, 1, 124, 36, 288);
        line(36, 109, 288, 36, 'gold', 3);
        dot(rewardPos(x), 109 - 73 * x, 'gold');
        line(rewardPos(x), 109 - 73 * x, rewardPos(x), 124, 'muted', 1, true);
        break;
      }
      if (step === 1) {
        graph(
          0.01,
          0.99,
          0,
          0.72,
          (v) => f(v) - (1 + v),
          x,
          t('Entropy bonus', '熵奖励'),
          Math.LN2,
        );
        break;
      }
      graph(0.01, 0.99, 1, 2.33, f, x, t('Reward + entropy', '奖励加熵'));
      const X = (v: number) => 36 + (252 * (v - 0.01)) / 0.98,
        Y = (v: number) => 124 - (88 * (v - 1)) / 1.33;
      line(36, Y(1.01), 288, Y(1.99), 'gold', 2);
      line(X(x), Y(1 + x), X(x), Y(c), 'blue', 2.6);
      dot(X(x), Y(a), 'gold', 4);
      line(X(x) - 6, Y(c), X(x) + 6, Y(c), 'blue', 3);
      break;
    }
    case 'futures': {
      if (!step) {
        gauge(49, 0, 5, 1, t('Logit gap', '原始分差'), 0, 'muted');
        gauge(119, 0, 5, a, t('After scaling', '缩放后'));
        break;
      }
      const at = ruler(-2, 2, 113);
      label(14, 17, '−2 × ' + num(1 - b), 'gold', 14, 'start');
      label(306, 17, '2 × ' + num(b), 'blue', 14, 'end');
      strip(36, [1 - b, b], ['gold', 'blue'], 23, 26, 268);
      dot(at(-2), 113, 'gold', 8, true);
      dot(at(2), 113, 'blue', 8, true);
      if (step === 1) break;
      dot(at(c), 113, 'ink', 4);
      label(160, 85, t('Mean code', '编码均值') + ' ' + num(c), 'ink', 14);
      break;
    }
    case 'discounted': {
      [1, 2, 4].slice(0, step ? 3 : 2).forEach((v, i) => {
        const u = 48 + i * 112,
          tone = (['blue', 'gold', 'green'] as Ink[])[i]!;
        cell(u, 29, v, tone, 51, 31);
        if (i < (step ? 2 : 1)) arrow(u + 30, 29, u + 78, 29, 'muted');
        label(u, 67, '× ' + num(x ** i), tone, 14);
      });
      if (step < 2) {
        if (step === 1) outline(228, 7, 84, 76, 'green');
        heading(
          step ? t('Leaf', '叶节点') : t('Rewards', '即时奖励之和'),
          num(step ? b : a),
          119,
          step ? 'green' : 'blue',
        );
        break;
      }
      strip(93, [1, 2 * x, b, 7 - c], ['blue', 'gold', 'green', 'edge'], 22);
      label(160, 141, t('Root estimate', '根节点估值') + ' ' + num(c), 'ink', 15);
      break;
    }
    case 'matchpoints': {
      label(14, 15, t('Wins', '胜') + ' 155', 'blue', 14, 'start');
      label(160, 15, t('Draws', '平') + ' ' + a, 'muted', 14);
      label(306, 15, t('Losses', '负') + ' ' + x, 'gold', 14, 'end');
      strip(32, [155, a, x], ['blue', 'muted', 'gold'], 23);
      if (!step) {
        label(160, 105, '1000 − 155 − ' + x + ' = ' + a, 'ink');
        break;
      }
      label(14, 92, t('Match points', '比赛积分') + ' ' + num(b), 'ink', 14, 'start');
      if (step === 2) label(306, 92, num(c) + '%', 'blue', 14, 'end');
      strip(110, [155, 0.5 * a, 1000 - b], ['blue', 'muted', 'edge'], 23);
      if (step === 2) line(160, 104, 160, 141, 'ink', 2);
      break;
    }
    default:
      return false;
  }
  return true;
}

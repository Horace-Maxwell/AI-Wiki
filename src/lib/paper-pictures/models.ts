import { times, num, type Pen, type Ink } from '../paper-picture';
export function models(key: string, p: Pen) {
  const {
    x,
    a,
    b,
    c,
    step: s,
    outline,
    heading,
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
    focus,
  } = p;
  switch (key) {
    case 'router': {
      // Both selected already. The second logit is the reference, so
      // subtracting it leaves A at the chosen gap and B at zero.
      const percent = (q: number) => num(q * 100, 5) + '%';
      const relation = x === 0 ? ' = ' : ' ≈ ';
      if (s === 0) {
        heading(t('Score gap A − B', '分差 A − B'), num(x));
        [a, 1].forEach((mass, i) => {
          const y = 54 + i * 42,
            tone = i ? 'gold' : 'blue';
          label(14, y, i ? 'B' : 'A', tone, 15, 'start');
          cell(60, y, i ? 0 : x, tone, 42);
          arrow(88, y, 114, y, 'muted');
          box(122, y - 8, 104 * Math.min(mass / Math.max(a, 1), 1), 16, tone, true, 2, false);
          label(306, y, num(mass), tone, 15, 'end');
        });
        label(160, 139, t('Score → exponential', '分数 → 指数值'), 'ink', 14);
      } else if (s === 1) {
        heading(t('Total mass', '总量'), num(a) + ' + 1');
        meter(51, 'A', b, 1, 'blue', num(a) + ' / ' + num(1 + a) + relation + percent(b));
        meter(96, 'B', 1 - b, 1, 'gold', '1 / ' + num(1 + a) + relation + percent(1 - b));
        strip(129, [b, 1 - b], ['blue', 'gold'], 18);
      } else {
        const terms = [6 * b, 2 * (1 - b)];
        for (const i of [0, 1]) {
          const cy = 35 + 52 * i,
            tone = i ? 'gold' : 'blue';
          label(14, cy - 18, i ? 'B' : 'A', tone, 14, 'start');
          label(44, cy - 18, percent(i ? 1 - b : b) + ' × ' + (i ? 2 : 6), tone, 14, 'start');
          label(306, cy - 18, num(terms[i]!, 5), tone, 15, 'end');
          box(14, cy, 292, 9, 'edge', true, 2, false);
          box(14, cy, (292 * terms[i]!) / 6, 9, tone, true, 2, false);
        }
        strip(115, [...terms, Math.max(0, 6 - c)], ['blue', 'gold', 'edge'], 11);
        heading(t('Weighted sum', '加权和'), num(c, 6), 143, 'ink');
      }
      break;
    }
    case 'zeropart': {
      const h = [a, b, c];
      [0, 1, 2].slice(0, s + 1).forEach((s, i) => {
        const y = 19 + i * 44;
        label(14, y, 'ZeRO-' + (s + 1), 'ink', 14, 'start');
        label(306, y, num(h[s]!, 6) + ' GB', focus(i), 14, 'end');
        strip(
          y + 11,
          [15 / (s === 2 ? x : 1), 15 / (s >= 1 ? x : 1), 90 / x, 120 - h[s]!],
          ['blue', 'gold', 'green', 'edge'],
          14,
        );
      });
      outline(6, 4 + 44 * s, 308, 43);
      label(
        160,
        149,
        t('Per device', '每台设备') + ' · ' + x + ' ' + t('devices', '台'),
        'muted',
        13,
      );
      break;
    }
    case 'scalingbudget': {
      const W = (210 * a) / 100 ** 0.73,
        H = (83 * b) / 100 ** 0.27;
      line(32, 126, 32, 28);
      line(32, 126, 268, 126);
      if (s === 2) box(32, 126 - H, W, H, 'blue', false, 0);
      if (s === 2) label(16, 14, t('Compute', '计算量') + ' × ' + num(c), 'blue', 14, 'start');
      if (s > 0) label(306, 14, t('Tokens', '词元') + ' × ' + num(b), 'gold', 14, 'end');
      if (s > 0) line(32, 126 - H, 32, 126, 'gold', 4);
      if (s === 1) line(32, 126 - H, 32 + W, 126 - H, 'edge', 2, true);
      line(32, 126, 32 + W, 126, 'blue', 4);
      label(160, 144, t('Parameters', '参数') + ' × ' + num(a), 'blue', 14);
      break;
    }
    case 'twopaths': {
      [x, 0.3].slice(0, s + 1).forEach((v, i) => {
        const y = 32 + i * 58,
          tone = i ? 'gold' : 'blue';
        label(13, y, i ? 'B' : 'A', tone, 15, 'start');
        cell(63, y, v, tone, 56);
        label(107, y, '×', 'muted');
        cell(150, y, i ? 0.8 : 0.4, tone, 52);
        arrow(187, y, 218, y, tone);
        cell(265, y, i ? b : a, tone, 72);
        box(36, y + 20, (i ? b : a) * 884, 6, tone, true, 3, false);
      });
      if (s === 2)
        label(
          160,
          141,
          Math.abs(c) < 1e-10
            ? t('Tie', '平局')
            : a > b
              ? t('A leads', 'A 领先')
              : t('B leads', 'B 领先'),
          a > b ? 'blue' : 'gold',
        );
      if (s < 2) outline(5, 7 + s * 58, 310, 55, s ? 'gold' : 'blue');
      break;
    }
    case 'retrievalgap': {
      if (s === 0) {
        meter(45, t('Relevant', '相关'), 1, Math.max(1, a), 'blue');
        meter(107, t('Rival', '对手'), a, Math.max(1, a), 'gold');
        break;
      }
      label(14, 16, t('Relevant', '相关') + ' ' + num(b), 'blue', 14, 'start');
      label(306, 16, t('Rival', '对手') + ' ' + num(1 - b), 'gold', 14, 'end');
      strip(38, [b, 1 - b], ['blue', 'gold'], 27);
      line(160, 32, 160, 71, 'ink', 1.5, true);
      if (s === 1) {
        heading(t('Positive share', '正例占比'), num(100 * b) + '%', 104);
        label(160, 137, '1 / (1 + ' + num(a) + ')', 'ink', 15);
      } else meter(116, t('Loss in nats', '损失（纳特）'), c, Math.log1p(Math.exp(4)), 'gold');
      break;
    }
    case 'mmlu': {
      times(100, (i) => {
        const p = i < x,
          ok = p || (i - x) % 2 === 0;
        box(
          15 + (i % 10) * 13.8,
          12 + Math.floor(i / 10) * 13.8,
          10,
          10,
          p ? 'blue' : 'gold',
          ok && (s > 0 || !p),
          2,
          !ok || (s === 0 && p),
        );
      });
      if (s === 1) outline(175, 17, 128, 33);
      if (s > 0) label(239, 33, 'A · ' + x + ' / ' + x, 'blue', 14);
      label(239, 72, 'B · ' + a + ' / ' + (100 - x), 'gold', 14);
      line(181, 94, 295, 94, 'edge');
      label(
        239,
        121,
        s === 0
          ? 'B = ' + a
          : s === 1
            ? x + ' + ' + a + ' = ' + b
            : t('Pooled', '总体') + ' ' + b + '%',
        'ink',
        14,
      );
      if (s === 2) strip(136, [b, 100 - b], ['blue', 'edge'], 8, 176, 126);
      break;
    }
    case 'capacity': {
      [x, 16 - x].slice(0, s + 1).forEach((v, i) => {
        const y = 26 + i * 54;
        label(14, y, i ? 'B' : 'A', 'ink', 15, 'start');
        times(16, (j) => {
          if (j < 8 || j < v)
            box(
              41 + 16.4 * j,
              y - 11,
              12,
              22,
              j >= 8 ? 'gold' : j < v ? 'blue' : 'muted',
              j < v,
              2,
              j >= v,
            );
        });
        line(170, y - 16, 170, y + 16, 'ink', 2, true);
      });
      if (s < 2) {
        outline(5, 5 + s * 54, 310, 42);
        heading(
          (s ? 'B' : 'A') + ' · ' + t('Processed', '已处理'),
          (s ? b : a) + ' ' + t('of', '个，共') + ' ' + (s ? 16 - x : x),
          134,
        );
        break;
      }
      label(14, 134, t('Processed', '处理') + ' ' + (a + b), 'blue', 14, 'start');
      label(306, 134, t('Skipped', '跳过') + ' ' + c, 'gold', 14, 'end');
      break;
    }
    case 'template': {
      const at = ruler(60, 90, 88);
      line(at(x), 88, at(b), 88, 'edge', 5);
      dot(at(x), 88, 'gold', 7);
      dot(at(b), 88, 'blue', 5);
      line(at(a), 80, at(a), 66, 'ink');
      dot(at(a), 66, 'ink', 4);
      label(14, 18, t('Test A', '测试 A') + ' ' + x, 'gold', 14, 'start');
      label(306, 18, t('Selected B', '选中 B') + ' ' + b, 'blue', 14, 'end');
      label(160, 47, t('Mean', '均值') + ' ' + num(a), 'ink', 14);
      if (s === 1) {
        dot(at(b), 88, 'blue', 10, true);
        dot(at(b), 88, 'blue', 5);
      }
      if (s === 2) arrow(at(a), 71, at(b), 71, 'blue');
      if (s === 2) label(160, 137, t('B minus mean', 'B 减均值') + '  ' + num(c), 'ink', 14);
      break;
    }
    case 'abstain': {
      times(10, (i) => {
        const j = i % 5,
          k = Math.floor(i / 5),
          tone = i < a ? 'blue' : i === 9 ? 'muted' : 'gold';
        cell(43 + 58 * j, 26 + 44 * k, i < a ? '✓' : i === 9 ? '×' : '–', tone, 45, 34);
      });
      label(14, 112, t('Useful', '有用且属实') + ' ' + a, 'blue', 14, 'start');
      label(306, 112, t('Abstained', '弃答') + ' ' + x, 'gold', 14, 'end');
      if (s === 0) break;
      if (s === 1) {
        strip(130, [a, 10 - a], ['blue', 'edge'], 14);
        break;
      }
      strip(130, [a, x, 1], ['blue', 'gold', 'muted'], 14);
      break;
    }
    case 'units': {
      times(x, (i) => {
        box(12 + 37 * i, 18, 32, 60, 'muted', false, 4);
        times(8, (j) => {
          const kept = s === 0 || i * 8 + j < b;
          box(
            17 + 37 * i + (j % 2) * 12,
            23 + 13 * Math.floor(j / 2),
            9,
            9,
            kept ? 'blue' : 'gold',
            kept,
            2,
            !kept,
          );
        });
      });
      if (s === 0) {
        heading(t('Delivered', '送到'), x + ' × 8 = ' + a, 120);
        break;
      }
      if (s === 1)
        times(5, (j) => {
          const i = a - j - 1;
          line(
            17 + 37 * Math.floor(i / 8) + (i % 2) * 12,
            32 + 13 * Math.floor((i % 8) / 2),
            26 + 37 * Math.floor(i / 8) + (i % 2) * 12,
            23 + 13 * Math.floor((i % 8) / 2),
            'gold',
            1.6,
          );
        });
      label(14, 104, t('Kept', '留下') + ' ' + b, 'blue', 14, 'start');
      label(306, 104, t('Returned', '退回') + ' 5', 'gold', 14, 'end');
      if (s === 2) {
        times(b, (i) =>
          line(
            17 + 37 * Math.floor(i / 8) + (i % 2) * 12,
            27.5 + 13 * Math.floor((i % 8) / 2),
            26 + 37 * Math.floor(i / 8) + (i % 2) * 12,
            27.5 + 13 * Math.floor((i % 8) / 2),
            'edge',
            2,
          ),
        );
      }
      if (s === 2) label(160, 137, b + ' × 2 kg = ' + c + ' kg', 'ink', 16);
      break;
    }
    case 'rewardcost': {
      if (s === 0) {
        meter(33, t('Reference', '参考策略'), 1, 4, 'gold');
        meter(84, t('Policy', '当前策略'), 4, 4, 'blue');
        heading(t('Log ratio', '对数比'), 'ln(4) ≈ ' + num(a), 132);
        break;
      }
      const at = ruler(-0.5, 1, 102, 35, 285);
      label(14, 17, t('Raw reward', '原始奖励') + ' 1', 'blue', 14, 'start');
      label(306, 17, t('Penalty', '惩罚') + ' ' + num(b), 'gold', 14, 'end');
      line(at(0), 44, at(0), 109, 'muted', 1.6, true);
      line(at(0), 54, at(1), 54, 'blue', 7);
      arrow(at(1), 78, at(c), 78, 'gold', 3);
      if (s === 1) {
        label(160, 142, 'β × ln(4) ≈ ' + num(b), 'gold', 15);
        break;
      }
      line(at(c), 78, at(c), 102, 'green', 1.8, true);
      dot(at(c), 102, 'green');
      label(160, 142, t('Reward', '奖励') + ' ' + num(c), 'green', 15);
      break;
    }
    case 'voters': {
      ['✓✓×', '✓×✓', '×✓✓', '✓✓✓'].forEach((votes, i) => {
        if (s === 0 && i === 3) return;
        cell(48 + 74 * i, 24, votes, i === 3 ? 'green' : 'blue', 64, 34);
      });
      strip(
        65,
        [a / 3, a / 3, a / 3, s ? b : 0, Math.max(0, 1 - (s ? c : a))],
        ['blue', 'muted', 'blue', 'green', 'edge'],
        20,
      );
      if (s < 2) {
        outline(s ? 232 : 9, 2, s ? 78 : 226, 44, s ? 'green' : 'blue');
        heading(
          s ? t('All three', '三票全对') : t('Exactly two', '恰好两票对'),
          num(s ? b : a),
          120,
        );
        break;
      }
      label(14, 119, t('Single', '单票') + ' ' + num(x), 'ink', 14, 'start');
      label(306, 119, t('Majority', '多数票') + ' ' + num(c), 'blue', 14, 'end');
      line(14 + x * 292, 56, 14 + x * 292, 94, 'gold', 2);
      break;
    }
    case 'judgeclip': {
      const pos = (v: number) => 25 + 270 * v;
      [x, b].slice(0, s + 1).forEach((v, i) => {
        const y = 45 + 65 * i;
        label(
          14,
          y - 24,
          (i ? t('Clipped', '截断后') : t('Raw', '截断前')) + ' ' + num(v),
          'ink',
          14,
          'start',
        );
        if (!i || s === 2)
          label(306, y - 24, t('Gradient', '梯度') + ' ' + num(i ? c : a), 'blue', 14, 'end');
        line(25, y, 295, y, 'edge', 3);
        line(pos(0.4), y, pos(0.6), y, 'gold', 10);
        line(pos(0.7), y - 8, pos(0.7), y + 8, 'ink', 2);
        if (!i || s === 2) arrow(pos(v), y, pos(0.7), y, 'blue');
        dot(pos(v), y, 'blue');
      });
      label(160, 143, t('Prediction', '预测值') + ' 0.7', 'ink', 14);
      break;
    }
    case 'mandatory': {
      times(4, (i) => cell(49 + i * 74, 30, i < x ? '✓' : '–', i < x ? 'blue' : 'muted', 56, 37));
      meter(78, t('Partial credit', '部分得分'), a, 1, 'blue');
      if (s === 0) break;
      if (s === 2) {
        const from = 14 + 292 * b,
          end = 14 + 292 * a;
        line(from, 99, end, 99, 'gold', 3);
        dot(end, 99, 'gold', 3);
        label(160, 112, 'Δ ' + num(c), 'gold', 13);
      }
      meter(138, t('All conditions', '全部满足'), b, 1, 'green');
      break;
    }
    case 'toolgate': {
      const at = ruler(0, 7, 102);
      if (s === 2)
        label(14, 19, t('Pass at loss ≤ 2.5', '通过条件为损失 ≤ 2.5'), 'ink', 14, 'start');
      if (s === 2) {
        line(at(0), 58, at(2.5), 58, 'green', 6);
        line(at(2.5), 58, at(7), 58, 'edge', 6);
        line(at(2.5), 42, at(2.5), 106, 'green', 1.6, true);
      }
      [4, 6].forEach((v) => {
        dot(at(v), 58, 'gold');
        label(at(v), 35, v, 'gold', 13);
      });
      if (!s) {
        heading(t('Lower loss', '较小损失'), a, 139, 'gold');
        break;
      }
      arrow(at(4), 81, at(x), 81, 'blue');
      dot(at(x), 102, 'blue');
      if (s === 1) {
        heading(t('Gain', '增益'), b, 139);
        break;
      }
      label(
        160,
        139,
        c >= 0 ? t('Keep example', '保留样本') : t('Discard example', '舍弃样本'),
        c >= 0 ? 'green' : 'muted',
      );
      break;
    }
    case 'middle': {
      times(9, (i) => {
        const tone = i + 1 === x ? 'blue' : 'muted',
          u = 18 + i * 32;
        const d = Math.min(i, 8 - i);
        const h = s === 0 ? 6 : s === 1 ? 5 * d * 3 : (90 - 5 * d) * 0.85;
        box(u, 127 - h, 25, h, tone, true, 3, false);
        label(u + 12.5, 143, i + 1, tone, 13);
      });
      if (s === 0) {
        const start = 30.5 + 32 * (x - 1),
          end = x <= 5 ? 30.5 : 286.5;
        arrow(start, 84, end, 84, 'blue');
        times(a + 1, (i) => dot(start + (x <= 5 ? -1 : 1) * 32 * i, 97, 'blue', 3));
      }
      if (s === 1) label(14, 17, t('Penalty', '扣分') + ' ' + b, 'ink', 14, 'start');
      if (s === 2)
        label(14, 17, t('Synthetic accuracy', '示例准确率') + ' ' + c + '%', 'ink', 14, 'start');
      label(306, 17, t('Distance', '距离') + ' ' + a, 'blue', 14, 'end');
      break;
    }
    case 'doublequant': {
      meter(27, t('One scale per block', '每块一个比例因子'), a, 4, 'gold');
      if (!s) break;
      meter(79, t('Two levels', '两级量化'), b, 4, 'blue');
      if (s === 1) break;
      label(14, 119, t('Per weight', '每个权重'), 'ink', 14, 'start');
      label(306, 119, num(c) + ' ' + t('bits saved', '比特节省量'), 'green', 14, 'end');
      strip(135, [b, c], ['blue', 'green'], 13);
      break;
    }
    case 'treewidth': {
      [6, b, b].slice(0, s + 1).forEach((v, j) => {
        const y = 22 + 46 * j;
        label(14, y, t('Level ', '第 ') + (j + 1) + t('', ' 层'), 'ink', 14, 'start');
        times(v, (i) =>
          box(
            90 + (i % 3) * 7 + Math.floor(i / 6) * 30,
            y + (i % 6 >= 3 ? 2 : -7),
            5,
            6,
            j === 0 ? 'gold' : 'blue',
            true,
            1,
            false,
          ),
        );
        label(302, y, v, 'ink', 14, 'end');
      });
      if (s === 2) label(160, 145, t('Proposals', '共提出') + ' ' + c, 'ink', 14);
      break;
    }
    case 'verify': {
      [
        [0.9, x, 0.9],
        [0.8, 0.8, 0.8],
      ].forEach((scores, j) => {
        if (j > s) return;
        const y = 18 + 54 * j;
        let prob = 1;
        scores.forEach((v, i) => {
          const u = 12 + 95 * i;
          prob *= v;
          label(u + 42, y, '× ' + num(v), i === 1 && !j ? 'gold' : 'muted', 14);
          box(u, y + 13, 84, 11, 'edge', true, 2, false);
          box(u, y + 13, 84 * prob, 11, j ? 'green' : 'blue', true, 2, false);
        });
      });
      label(14, 135, 'A = ' + num(a), 'blue', 15, 'start');
      if (s === 2) {
        line(202 + 84 * a, 49, 202 + 84 * b, 49, 'ink', 2);
        dot(202 + 84 * a, 49, 'blue', 3);
        dot(202 + 84 * b, 49, 'green', 3);
      }
      if (s === 2) label(160, 135, 'Δ ' + num(c), 'ink', 14);
      if (s > 0) label(306, 135, 'B = ' + num(b), 'green', 15, 'end');
      break;
    }
    case 'ssm': {
      label(14, 18, t('Old weight', '旧权重') + ' ' + num(a), 'blue', 14, 'start');
      label(306, 18, t('Input weight', '输入权重') + ' ' + num(1 - a), 'gold', 14, 'end');
      strip(36, [a, 1 - a], ['blue', 'gold'], 21);
      if (!s) break;
      if (s === 1) {
        meter(
          104,
          t('From old state', '旧状态贡献'),
          b,
          8,
          'blue',
          '8 × ' + num(a) + ' ≈ ' + num(b),
        );
        break;
      }
      label(14, 88, t('State', '状态值') + ' ' + num(c), 'ink', 14, 'start');
      label(306, 88, '8α + 2(1−α)', 'ink', 14, 'end');
      strip(107, [b, 2 * (1 - a), Math.max(0, 8 - c)], ['blue', 'gold', 'edge'], 19);
      line(14 + 292 / 4, 101, 14 + 292 / 4, 130, 'ink', 1.6, true);
      label(14 + 292 / 4, 145, '2', 'ink', 13);
      break;
    }
    case 'issuegate': {
      times(100, (i) =>
        box(
          14 + (i % 10) * 13.8,
          12 + Math.floor(i / 10) * 13.8,
          10.5,
          10.5,
          i < c ? (s === 2 ? 'green' : 'edge') : i < x ? (s ? 'gold' : 'edge') : 'muted',
          true,
          2,
          false,
        ),
      );
      [
        [t('Unapplied', '未能应用'), a],
        [t('Failed', '测试失败'), b],
        [t('Resolved', '已解决'), c],
      ].forEach(([k, v], j) => {
        if (j > s) return;
        const tone = (['muted', 'gold', 'green'] as Ink[])[j]!;
        dot(177, 36 + 43 * j, tone, 5);
        label(191, 36 + 43 * j, k!, tone, 13, 'start');
        label(306, 36 + 43 * j, v!, tone, 14, 'end');
      });
      break;
    }
    case 'memoryrank': {
      [a, b].slice(0, s + 1).forEach((v, j) => {
        const y = 31 + 50 * j;
        label(14, y - 14, j ? t('Breakfast', '早餐') : t('Promise', '承诺'), 'ink', 14, 'start');
        label(306, y - 14, v, 'ink', 14, 'end');
        strip(
          y,
          j ? [1, 0.1, 0.2, 2.1 - b] : [0.2, 0.9, x, Math.max(0, 2.1 - a)],
          ['muted', 'gold', 'blue', 'edge'],
          17,
        );
      });
      if (s > 0) line(14 + (292 * 1.3) / 2.1, 26, 14 + (292 * 1.3) / 2.1, 106, 'ink', 1.6, true);
      if (s === 2) {
        arrow(14 + (292 * b) / 2.1, 113, 14 + (292 * a) / 2.1, 113, 'blue');
        dot(14 + (292 * a) / 2.1, 113);
      }
      if (s === 2) label(160, 136, t('Lead of promise', '承诺的领先值') + ' ' + num(c), 'blue', 14);
      break;
    }
    default:
      return false;
  }
  return true;
}

import { times, num, type Pen, type Ink } from '../paper-picture';
export function foundations(key: string, p: Pen) {
  const {
    x,
    a,
    b,
    c,
    step,
    heading,
    outline,
    share,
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
    graph,
    focus,
  } = p;
  switch (key) {
    case 'diagonal': {
      const bits = (n: number) => n.toString(2).padStart(3, '0');
      const flip = bits(c),
        source = bits(x);
      label(79, 15, t('Three rows', '三条前缀'), 'muted', 14);
      ['001', '111', '010'].forEach((s, i) =>
        times(3, (j) =>
          cell(
            36 + 42 * j,
            47 + 37 * i,
            i === j ? source[j]! : s[j]!,
            i === j ? 'blue' : 'muted',
            33,
            29,
          ),
        ),
      );
      arrow(150, 83, 182, 83);
      label(245, 35, t('Diagonal', '对角线'), 'blue', 14);
      times(3, (i) => {
        cell(204 + i * 41, 61, source[i]!, 'blue', 34);
        if (source[i] === '1') {
          line(27 + i * 42, 58 + i * 37, 45 + i * 42, 58 + i * 37, 'blue', 3);
          line(195 + i * 41, 72, 213 + i * 41, 72, 'blue', 3);
        }
        if (step < 2 && Number(i > 0) !== step) return;
        arrow(204 + i * 41, 81, 204 + i * 41, 95, 'gold');
        cell(
          204 + i * 41,
          116,
          flip[i]!,
          step === 2 || Number(i > 0) === step ? 'gold' : 'muted',
          34,
        );
        if (flip[i] === '1') line(195 + i * 41, 127, 213 + i * 41, 127, 'gold', 3);
      });
      label(
        245,
        145,
        step === 2
          ? t('Code', '编码') + ' ' + c
          : step === 1
            ? flip[1] + ' × 2 + ' + flip[2] + ' = ' + b
            : '4 × ' + a,
        'gold',
        14,
      );
      break;
    }
    case 'veto': {
      times(3, (i) => {
        let y = 24 + i * 36;
        line(63, y, 151, 75, i < a ? 'blue' : 'edge', i < a ? 2.8 : 1.5);
        cell(41, y, Number(i < a), i < a ? 'blue' : 'muted');
      });
      if (step > 0) {
        line(61, 134, 151, 90, b ? 'gold' : 'muted', 2, true);
        cell(41, 134, b, b ? 'gold' : 'muted');
        label(117, 136, t('Veto', '否决'), 'gold', 14);
      }
      cell(169, 81, '≥ 2', 'ink', 58, 43);
      if (step < 2) {
        label(263, 46, step ? t('Block?', '否决？') : t('Count', '计数'), 'ink', 14);
        cell(263, 81, step ? b : a, step ? 'gold' : 'blue');
        break;
      }
      arrow(201, 81, 245, 81, c ? 'blue' : 'muted');
      cell(271, 81, c, c ? 'blue' : 'muted', 42, 42);
      label(271, 40, t('Next', '下一拍'), 'muted', 14);
      break;
    }
    case 'coin': {
      const H = (p: number) =>
        p <= 0 || p >= 1 ? 0 : -p * Math.log2(p) - (1 - p) * Math.log2(1 - p);
      if (step < 2) {
        const part = (v: number) => (v > 0 ? -v * Math.log2(v) : 0);
        graph(
          0,
          1,
          0,
          1,
          (v) => part(step ? 1 - v : v),
          x,
          step ? t('Tails · bits', '反面 · 比特') : t('Heads · bits', '正面 · 比特'),
        );
        break;
      }
      graph(0, 1, 0, 1, H, x, t('Entropy · bits', '熵 · 比特'));
      line(162, 35, 162, 124, 'gold', 1, true);
      dot(162, 36, 'gold', 4, true);
      break;
    }
    case 'sampling': {
      if (!step) {
        strip(37, [0.7, 0.3], ['blue', 'gold'], 24);
        heading(t('Correct', '正确') + ' · 70%', t('Wrong', '错误') + ' · 30%');
        label(160, 101, '0.7 × 0.3 = ' + num(a), 'ink');
        break;
      }
      if (step === 1) {
        meter(34, t('One trial', '单次'), a, 0.21, 'gold');
        meter(92, t('Average', '平均'), b, 0.21);
        label(160, 138, num(a) + ' / ' + x, 'ink');
        break;
      }
      const v = ruler(0, 100, 101, 35, 285);
      label(14, 17, t('One standard deviation', '一个标准差'), 'ink', 14, 'start');
      label(306, 17, '±' + num(c), 'blue', 15, 'end');
      box(v(70 - c), 60, v(70 + c) - v(70 - c), 36, 'blue', false, 3);
      line(v(70), 53, v(70), 104, 'blue', 2.5);
      label(v(70), 40, '70%', 'blue', 14);
      label(
        160,
        140,
        t('Expected count', '期望正确数') + '  ' + num(0.7 * x) + ' / ' + x,
        'ink',
        14,
      );
      break;
    }
    case 'branches':
    case 'select': {
      const depth = key === 'select' ? 4 : 6;
      const base = key === 'select' ? 10 : 30;
      const shown = step === 0 ? depth / 2 : depth;
      label(
        14,
        15,
        step === 2
          ? key === 'select'
            ? t('Work ratio', '工作量之比')
            : t('Seconds', '秒数')
          : t('Leaves', '叶节点数') + ' · ' + shown,
        'ink',
        14,
        'start',
      );
      label(306, 15, num([a, b, c][step]!, 9), 'blue', 15, 'end');
      times(shown + 1, (i) => {
        const cx = 25 + (i * 270) / depth;
        const level = (f: number) => (Math.log10(1 + f ** i) * 87) / Math.log10(1 + base ** depth);
        box(cx - 12, 122 - level(base), 24, level(base), 'muted', false, 2);
        box(cx - 8, 122 - level(x), 16, level(x), 'blue', true, 2, false);
        if (step === 2 && i === depth) outline(cx - 16, 30, 32, 97, 'gold');
        label(cx, 139, i, 'muted', 13);
      });
      break;
    }
    case 'words': {
      label(14, 18, t('Binary words', '可用编码'), 'ink', 14, 'start');
      label(306, 18, step < 2 ? x : x + ' / ' + c, 'blue', 16, 'end');
      const cols = Math.min(32, c),
        rows = c / cols,
        gap = Math.min(9, 260 / cols);
      times(step < 2 ? x : c, (i) => {
        box(
          160 - (cols * gap) / 2 + (i % cols) * gap,
          76 - (rows * gap) / 2 + Math.floor(i / cols) * gap,
          gap - 1.4,
          gap - 1.4,
          i < x ? 'blue' : 'muted',
          i < x,
          1,
        );
      });
      if (!step) {
        label(160, 140, 'log₂ ' + x + ' ≈ ' + num(a), 'ink', 14);
        break;
      }
      if (step === 1) {
        const w = 180 / b;
        times(b, (j) => box(70 + j * w, 119, w - 4, 16, 'gold', false, 2));
        label(160, 149, b + t(' bits', ' 位'), 'gold', 13);
        break;
      }
      outline(
        160 - (cols * gap) / 2 - 4,
        76 - (rows * gap) / 2 - 4,
        cols * gap + 7,
        rows * gap + 7,
      );
      label(160, 140, b + t(' bits', ' 位') + ' · ' + (c - x) + t(' spare', ' 个空位'), 'ink', 15);
      break;
    }
    case 'scan': {
      label(
        16,
        17,
        [
          t('One scan', '一轮扫描'),
          t('Five scans', '五轮扫描'),
          t('Excess checks', '多余检查') + ' ' + c,
        ][step]!,
        'ink',
        15,
        'start',
      );
      label(
        304,
        17,
        step === 2 ? t('Per scan', '每轮') : t('Useful / read', '有用 / 已读'),
        'muted',
        13,
        'end',
      );
      times(step ? 5 : 1, (i) => {
        label(19, 45 + i * 24, i + 1, 'muted', 13);
        strip(39 + i * 24, [1, a - 1], ['blue', step === 2 ? 'gold' : 'edge'], 12, 36, 203);
        if (step === 2) outline(36 + 203 / a, 36 + i * 24, 203 - 203 / a, 18, 'gold');
        label(306, 45 + i * 24, step === 2 ? num(a - 1) : '1 / ' + a, 'ink', 13, 'end');
      });
      break;
    }
    case 'copy': {
      label(14, 16, t('Copies per append', '每次复制量'), 'ink', 15, 'start');
      label(306, 16, step === 2 ? 'Σ ' + c : step === 1 ? num(b) : a, 'blue', 15, 'end');
      const pad = 280 / x;
      times(x, (i) => {
        const h = (i * 90) / Math.max(1, x - 1);
        box(20 + i * pad, 124 - h, pad * 0.85, h, i === x - 1 ? 'gold' : 'blue', true, 1, false);
      });
      line(20, 124, 300, 124, 'muted', 1);
      if (step) line(20, x > 1 ? 79 : 124, 300, x > 1 ? 79 : 124, 'gold', 2, true);
      label(20, 142, 1, 'muted', 13);
      if (step === 2) outline(16, 30, 288, 98, 'blue');
      if (step) label(160, 142, t('Mean', '平均') + ' ' + num(b), 'gold', 14);
      if (x > 1) label(297, 142, x, 'muted', 13);
      break;
    }
    case 'pairs':
    case 'anchors': {
      const n = Math.min(10, x),
        gap = 111 / n;
      times(n, (i) =>
        times(n, (j) => {
          if (!step && i > 0) return;
          if (step === 2 && i > j) return;
          const tone: Ink = i === j ? 'edge' : j > i ? 'blue' : 'gold';
          box(
            14 + j * gap,
            23 + i * gap,
            Math.max(1, gap - 2),
            Math.max(1, gap - 2),
            tone,
            i <= j || step === 1,
            2,
          );
        }),
      );
      label(
        216,
        38,
        key === 'pairs' ? t('Clause pairs', '子句对') : t('Anchor pairs', '锚词对'),
        'ink',
        15,
      );
      if (step === 1) outline(11, 20, 116, 116);
      if (step === 2) line(14, 23, 125, 134, 'muted', 1.7, true);
      label(216, 75, [a, b, c][step]!, 'blue', 26);
      label(
        216,
        109,
        !step
          ? t('Row 1', '第 1 行') + ' · ' + n
          : t('Grid shows', '方阵示意') + ' ' + n + ' × ' + n,
        'muted',
        13,
      );
      break;
    }
    case 'paths': {
      const direct = b === 0 ? 'blue' : 'muted',
        via = b ? 'blue' : 'muted';
      if (!step) {
        meter(38, 'S → A', a, 14, 'blue', '4 + ' + num(x) + ' = ' + a);
        meter(102, 'S → G', 10, 14, 'gold');
        break;
      }
      line(63, 86, 140, 48, via, 3);
      line(180, 48, 257, 86, via, 3);
      line(63, 96, 257, 96, direct, 3);
      cell(43, 96, 'S', 'ink');
      cell(160, 38, 'A', via);
      cell(277, 96, 'G', 'ink');
      if (step === 1) outline(b ? 134 : 252, b ? 20 : 74, b ? 52 : 50, 44);
      label(160, 15, 'f = ' + a, focus(0), 14);
      label(96, 49, 4, via);
      label(224, 49, 3, via);
      label(160, 114, 10, direct);
      if (step === 2) label(160, 140, (b ? 'S → A → G' : 'S → G') + '   ·   ' + c, 'blue', 17);
      break;
    }
    case 'prover': {
      meter(29, t('Unchanged work (s)', '不变耗时（秒）'), a, 123, 'gold');
      if (!step) break;
      meter(77, t('Proof work (s)', '证明耗时（秒）'), b, 123);
      if (step === 1) break;
      label(14, 114, t('Total (s)', '总时间（秒）'), 'ink', 14, 'start');
      label(306, 114, c, 'ink', 15, 'end');
      strip(130, [a, b, Math.max(0, 123 - c)], ['gold', 'blue', 'edge'], 14);
      break;
    }
    case 'slots': {
      const ns = [6 - a - b, a, b],
        inks: Ink[] = ['blue', 'gold', 'muted'];
      times(6, (i) => {
        const k = i < ns[0]! ? 0 : i < 6 - b ? 1 : 2;
        cell(40 + 48 * i, 53, ['✓', '?', '·'][k]!, inks[k]!, 37, 48);
      });
      if (step < 2) {
        const slot = step === 0 ? 1 : 2;
        outline(11 + slot * 100, 85, 98, 63, step ? 'muted' : 'gold');
      } else {
        line(24, 20, 24 + (6 - a - b) * 48 - 11, 20, 'blue', 3);
      }
      [t('Checked', '已核实'), t('Guessed', '猜测'), t('Empty', '空白')].forEach((s, i) => {
        label(60 + 100 * i, 104, s, inks[i]!, 14);
        label(60 + 100 * i, 130, ns[i]!, inks[i]!, 18);
      });
      break;
    }
    case 'tables': {
      times(8, (i) => cell(34 + 36 * i, 41, i < x ? '✓' : '?', i < x ? 'blue' : 'gold', 29, 37));
      if (!step) {
        heading(t('Unfixed replies', '未定回答'), a, 102, 'gold');
        break;
      }
      label(160, 83, t('Possible answer tables', '可能的应答表'), 'muted', 14);
      if (step === 2) {
        line(14 + 292 / b, 139, 14 + 292 / b, 154, 'ink', 1.5);
        strip(142, [1, c], ['gold', 'blue'], 8);
        label(160, 120, b + ' − 1 = ' + c, 'blue', 22);
        break;
      }
      strip(142, [b, 256 - b], ['blue', 'edge'], 8);
      label(160, 120, '2' + '⁰¹²³⁴⁵⁶⁷⁸'[a] + ' = ' + b, 'blue', 23);
      break;
    }
    case 'sensor': {
      if (!step) {
        share(58, t('Sensor gain', '测量增益'), a);
        dot(14 + 292 * a, 67, 'ink', 4);
        label(160, 120, '4 / (4 + ' + x + ')', 'ink', 16);
        break;
      }
      if (step === 1) {
        meter(40, t('Full gap', '总差距'), 4, 4, 'muted');
        meter(93, t('Correction', '修正量'), b, 4);
        label(160, 139, '4 × ' + num(a) + ' ≈ ' + num(b), 'ink', 14);
        break;
      }
      const v = ruler(10, 14, 106, 40, 280);
      label(40, 144, t('Prior', '预测'), 'muted', 14);
      label(280, 144, t('Sensor', '读数'), 'muted', 14);
      line(40, 78, 280, 78, 'edge', 7);
      line(40, 78, v(c), 78, 'blue', 7);
      dot(v(c), 78, 'blue', 7);
      label(Math.max(53, Math.min(267, v(c))), 54, num(c), 'blue', 19);
      label(160, 16, t('Pull toward 14', '向 14 靠近') + '   ' + num(100 * a) + '%', 'ink', 14);
      break;
    }
    case 'override': {
      label(12, 20, t('Message by tick', '逐拍消息'), 'ink', 14, 'start');
      label(308, 20, t('Return', '恢复') + ' ' + a, 'blue', 14, 'end');
      times(10, (i) => {
        const on = i >= 3 && i < a;
        label(30 + i * 29, 54, i, 'muted', 13);
        cell(30 + i * 29, 83, on ? 'B' : 'A', on ? 'gold' : 'blue', 24, 35);
      });
      if (!step) {
        line(103, 108, 103, 117, 'gold');
        label(160, 136, '3 + ' + x + ' = ' + a, 'gold');
        break;
      }
      if (step === 1) {
        if (b > 0) outline(15 + a * 29, 61, 29 * b, 43, 'blue');
        heading(t('Later A', '后续 A'), b, 136);
        break;
      }
      strip(107, [3, 10 - c, b], ['blue', 'gold', 'blue'], 8);
      label(160, 132, 'A × ' + c + '     B × ' + (10 - c), 'ink', 17);
      break;
    }
    case 'clock': {
      label(14, 18, t('Time (s)', '时长（秒）'), 'ink', 14, 'start');
      label(306, 18, x + ' + ' + (120 - x), 'blue', 15, 'end');
      strip(34, [x, 120 - x], ['blue', step ? 'gold' : 'edge']);
      if (step === 1) {
        line(14 + (292 * x) / 120, 56, 14 + (292 * a) / (a + b), 72, 'gold', 2, true);
      }
      if (step === 2) {
        line(14, 60, 306, 60, 'edge', 3);
        dot(14 + (292 * (c - 100)) / 100, 60, 'blue', 4);
      }
      label(14, 86, t('Positions (M)', '局面（百万）'), 'ink', 14, 'start');
      label(306, 86, step ? num(a) + ' + ' + num(b) : num(a), 'blue', 15, 'end');
      strip(102, [a, b], ['blue', step ? 'gold' : 'edge']);
      label(
        160,
        142,
        step === 2 ? num(c) + ' M/s' : t('Tactical   /   quiet', '战术局面  /  平静局面'),
        'ink',
        14,
      );
      break;
    }
    default:
      return false;
  }
  return true;
}

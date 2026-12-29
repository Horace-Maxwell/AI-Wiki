import { times, num, type Pen } from '../paper-picture';
export function audit(key: string, p: Pen) {
  const {
    x,
    a,
    b,
    c,
    t,
    box,
    label,
    line,
    dot,
    ruler,
    strip,
    meter,
    gauge,
    step,
    heading,
    outline,
  } = p;
  switch (key) {
    case 'anonymity': {
      [2, 4, 6].forEach((n, j) => {
        if (j > step) return;
        const y = 23 + 39 * j;
        label(20, y, 'ABC'[j]!, 'ink', 14);
        times(n, (i) => box(49 + i * 33, y - 10, 25, 20, n < x ? 'gold' : 'blue', true, 3, false));
        label(305, y, n < x ? '×' : '✓', n < x ? 'gold' : 'blue', 17, 'end');
      });
      line(44 + (x - 1) * 33, 9, 44 + (x - 1) * 33, 116, 'ink', 1.5, true);
      if (step < 2) {
        heading(step ? 'B' : 'A', step ? b : a, 140, 'gold');
        break;
      }
      label(160, 140, t('Affected', '受影响行数') + ' ' + c + ' / 12', 'ink', 14);
      break;
    }
    case 'baseflags': {
      if (step < 2) {
        meter(37, t('True flags', '正确标记'), a, 9000);
        if (step === 1) meter(82, t('False flags', '错误标记'), b, 9000, 'gold');
        strip(112, [x, 100 - x], ['blue', 'edge'], 15);
        heading(t('Prevalence', '总体占比'), num(x) + '%', 144);
        break;
      }
      label(14, 16, t('True flags', '正确标记') + ' ' + num(a), 'blue', 14, 'start');
      label(306, 16, t('False flags', '错误标记') + ' ' + num(b), 'gold', 14, 'end');
      strip(37, [a, b], ['blue', 'gold'], 24);
      label(14, 92, t('True share', '标记中属实的比例'), 'ink', 14, 'start');
      label(306, 92, num(c) + '%', 'blue', 14, 'end');
      strip(112, [x, 100 - x], ['blue', 'edge'], 15);
      label(
        160,
        145,
        t('Present in all cases', '全部样本中的占比') + ' ' + num(x) + '%',
        'muted',
        14,
      );
      break;
    }
    case 'individualfair': {
      const at = ruler(0, 1, 116);
      label(14, 16, t('Selection', '入选') + ' ' + num(a), 'blue', 14, 'start');
      if (step > 0) label(306, 16, t('Rejection', '未入选') + ' ' + num(b), 'gold', 14, 'end');
      [0.6, 0.4].forEach((v, i) => {
        if (i > step) return;
        const y = 52 + 41 * i,
          q = i ? 1 - x : x,
          tone = i ? 'gold' : 'blue';
        line(26, y, 294, y, 'edge', 2);
        box(at(v - 0.1), y - 11, 53.6, 22, tone, false, 0);
        line(at(v), y - 10, at(v), y + 10, tone, 2);
        line(at(v), y, at(q), y, tone, 2.6);
        dot(at(q), y, tone, 5);
      });
      if (step !== 2) break;
      const end = Math.min(0.7, Math.max(0.5, x));
      line(at(end), 34, at(x), 34, 'green', 5);
      dot(at(end), 34, 'green', 3);
      label(160, 143, t('Excess', '超出量') + ' ' + num(c), 'ink', 14);
      break;
    }
    case 'marginbound': {
      if (!step) {
        meter(45, t('Input radius', '输入半径'), x, 1.2);
        meter(110, t('First bound', '第一段上界'), a, 1.2, 'gold');
        break;
      }
      meter(32, t('Bound on score change', '分数变化上界'), b, 1.2, 'gold');
      line(160, 29, 160, 51, 'ink', 2);
      if (step === 1) {
        heading(t('Initial margin', '初始间隔'), 0.6, 86, 'muted');
        break;
      }
      gauge(106, -0.6, 0.6, c, t('Remaining margin bound', '剩余间隔下界'));
      label(
        160,
        143,
        c > 0
          ? t('Strictly positive', '严格为正')
          : t('Tie possible by this bound', '界限无法排除平局'),
        c > 0 ? 'green' : 'gold',
        14,
      );
      break;
    }
    case 'federate': {
      label(14, 17, 'A · ' + x, 'blue', 14, 'start');
      label(306, 17, 'B · ' + (100 - x), 'gold', 14, 'end');
      strip(37, [x, 100 - x], ['blue', 'gold'], 22, 26, 268);
      if (step < 2) {
        meter(93, t('A contribution', 'A 的贡献'), a, 6);
        if (step === 1) meter(136, t('B contribution', 'B 的贡献'), b, 6, 'gold');
        break;
      }
      const at = ruler(2, 6, 115);
      line(160, 99, 160, 121, 'muted', 1.6, true);
      dot(at(c), 115, 'ink', 6);
      label(160, 85, t('Global weight', '全局权重') + ' ' + num(c), 'ink', 14);
      break;
    }
    case 'clipnoise': {
      const pos = (v: number) => 160 + 14 * v;
      [x, a].forEach((v, i) => {
        const y = 40 + i * 53;
        label(14, y - 21, i ? t('Clipped', '裁剪后') : t('Original', '原值'), 'ink', 14, 'start');
        label(306, y - 21, v, i ? 'blue' : 'gold', 14, 'end');
        line(pos(-9), y, pos(9), y, 'edge', 2);
        box(pos(-2), y - 8, 56, 16, 'muted', false, 0);
        dot(pos(v), y, i ? 'blue' : 'gold', 5);
      });
      line(pos(x), 46, pos(a), 87, 'muted', 1.5, true);
      if (!step) break;
      if (step === 1) {
        line(pos(a), 124, pos(b), 124, 'blue', 3);
        dot(pos(b), 124);
        label(160, 146, t('Sum ', '和 ') + num(b), 'blue', 14);
        break;
      }
      line(pos(-9), 118, pos(9), 118, 'edge', 2);
      line(pos(0), 111, pos(0), 124, 'ink', 1.5, true);
      line(pos(0), 118, pos(c), 118, 'green', 3);
      dot(pos(c), 118, 'green', 4);
      label(160, 141, t('Noisy average', '加噪均值') + ' ' + num(c), 'ink', 14);
      break;
    }
    case 'auditflags': {
      [80, a].forEach((v, i) => {
        if (!step && !i) return;
        const y = 36 + 53 * i;
        label(
          14,
          y - 17,
          i ? t('Nonmembers correct', '非成员判对数') : t('Members correct', '成员判对数'),
          'ink',
          14,
          'start',
        );
        label(306, y - 17, v, 'blue', 14, 'end');
        strip(y, [v, 100 - v], ['blue', 'gold'], 17);
      });
      if (!step) break;
      if (step === 1) {
        heading(t('Correct in total', '判断正确总数'), b, 137);
        break;
      }
      strip(116, [b, 200 - b], ['blue', 'gold'], 7);
      label(160, 138, t('Accuracy', '准确率') + ' ' + num(c) + '%', 'ink', 14);
      break;
    }
    case 'opportunity': {
      label(14, 18, t('Positives', '正例') + ' ' + x, 'blue', 14, 'start');
      label(306, 18, t('Negatives', '负例') + ' ' + (100 - x), 'gold', 14, 'end');
      strip(36, [x, 100 - x], ['blue', 'gold'], 24);
      line(14 + 2.92 * x, 60, 14 + 2.92 * x, 92, 'muted', 1.3, true);
      if (!step) {
        strip(92, [a, 100 - a], ['blue', 'edge'], 21);
        heading(t('Selected positives', '入选正例'), a, 140);
        break;
      }
      strip(92, [a, x - a, b, 100 - x - b], ['blue', 'edge', 'gold', 'edge'], 21);
      if (step === 1) {
        heading(t('Selected negatives', '入选负例'), b, 140, 'gold');
        break;
      }
      strip(118, [a, b, 100 - c], ['blue', 'gold', 'edge'], 6);
      label(160, 140, t('Selected', '入选比例') + ' ' + c + '%', 'ink', 14);
      break;
    }
    case 'sideeffects': {
      if (!step) {
        heading(t('Cost in three parts', '三项成本之和'), a, 40, 'gold');
        times(3, (j) => box(14 + 97.33 * j, 75, 29.2 * x, 22, 'gold', true));
        times(3, (j) => label(14 + 97.33 * j, 122, num(x), 'gold', 14, 'start'));
        break;
      }
      label(14, 16, t('Fast route', '快速路线') + ' ' + num(b), 'blue', 14, 'start');
      label(306, 16, t('Cost', '代价') + ' ' + num(a), 'gold', 14, 'end');
      strip(35, [b, x, x, x], ['blue', 'gold', 'gold', 'gold'], 24);
      [1, 2].forEach((j) =>
        line(14 + (b + j * x) * 29.2, 35, 14 + (b + j * x) * 29.2, 59, 'edge', 1.5),
      );
      label(14, 93, t('Careful route', '谨慎路线') + ' 8', 'ink', 14, 'start');
      strip(111, [8, 2], ['muted', 'edge'], 19);
      if (step === 2) line(14 + 8 * 29.2, 28, 14 + 8 * 29.2, 138, 'ink', 1.7, true);
      if (step === 2) heading(t('Fast − careful', '快速减谨慎'), c, 145, 'green');
      break;
    }
    case 'calibration': {
      if (!step) {
        meter(46, t('Positive fraction', '正例占比'), x, 1, 'muted');
        meter(109, t('Positive contribution', '正例贡献'), a, 1);
        break;
      }
      label(14, 16, t('Mean score', '平均分') + ' ' + num(b), 'ink', 14, 'start');
      strip(35, [a, 0.2 * (1 - x), 1 - b], ['blue', 'gold', 'edge'], 22);
      if (step === 1) {
        heading(t('Other contribution', '其余样本的贡献'), num(0.2 * (1 - x)), 101, 'gold');
        break;
      }
      label(14, 94, t('Positive fraction', '正例占比') + ' ' + num(x), 'ink', 14, 'start');
      strip(113, [x, 1 - x], ['muted', 'edge'], 22);
      line(14 + 292 * b, 32, 14 + 292 * b, 64, 'ink', 1.6, true);
      line(14 + 292 * x, 106, 14 + 292 * x, 142, 'ink', 1.6, true);
      break;
    }
    case 'slices': {
      label(14, 16, t('Images', '图片数') + ' 100', 'ink', 14, 'start');
      label(306, 16, num(x) + ' / ' + num(100 - x), 'blue', 14, 'end');
      strip(34, [x, 100 - x], ['blue', 'gold'], 22);
      if (step < 2) {
        meter(94, t('Blue × 20%', '蓝组 × 20%'), a, 20);
        if (step === 1) meter(138, t('Gold × 1.25%', '金组 × 1.25%'), b, 20, 'gold');
        break;
      }
      label(14, 91, t('Expected errors', '预期错误数') + ' ' + num(c), 'ink', 14, 'start');
      strip(110, [a, b, 20 - c], ['blue', 'gold', 'edge'], 18);
      label(14, 145, '0', 'muted', 13, 'start');
      label(306, 145, '20', 'muted', 13, 'end');
      break;
    }
    case 'discovery': {
      if (!step) {
        meter(41, t('True flags', '正确标记'), a, 20);
        heading(t('Labeled smiles', '标为微笑的图像'), 20, 101, 'muted');
        break;
      }
      label(14, 19, t('Flagged smiles', '标记为微笑') + ' ' + (a + b), 'ink', 14, 'start');
      label(306, 19, 'τ = ' + num(x / 10), 'ink', 14, 'end');
      strip(39, [a, b, 40 - a - b], ['blue', 'gold', 'edge'], 20);
      if (step === 1) {
        heading(t('False flags', '错误标记'), b, 106, 'gold');
        break;
      }
      label(
        14,
        92,
        t('False among flags', '阳性结果中的误报') + ' ' + num(c) + '%',
        'gold',
        14,
        'start',
      );
      strip(112, [a, b], ['blue', 'gold'], 22);
      break;
    }
    case 'missinglabels': {
      label(14, 15, t('Checked', '已核实') + ' ' + x, 'ink', 14, 'start');
      label(306, 15, t('Missing', '待核实') + ' ' + (1000 - x), 'gold', 14, 'end');
      if (!step) {
        strip(32, [a, 100 - a], ['blue', 'edge'], 21, 26, 268);
        meter(102, t('Lower limit', '下限'), a, 100, 'blue', num(a) + '%');
        break;
      }
      strip(32, [a, 100 - x / 10, 0.005 * x], ['blue', 'gold', 'edge'], 21, 26, 268);
      const at = ruler(0, 100, 113);
      if (step === 1) {
        dot(at(b), 113, 'gold', 4);
        line(at(b), 53, at(b), 113, 'gold', 1.5, true);
        label(160, 140, t('Upper limit ', '上限 ') + num(b) + '%', 'gold', 14);
        break;
      }
      line(at(a), 53, at(a), 113, 'blue', 1.5, true);
      line(at(b), 53, at(b), 113, 'gold', 1.5, true);
      line(at(a), 113, at(b), 113, 'gold', 4);
      dot(at(b), 113, 'gold', 4);
      dot(at(a), 113, 'blue', 4);
      label(160, 139, t('Gap (points) ', '差值（百分点）') + num(c), 'ink', 15);
      break;
    }
    case 'energy': {
      label(14, 16, t('Equipment', '设备') + ' ' + num(a) + ' kWh', 'blue', 14, 'start');
      if (!step) {
        strip(38, [a, 790 - a], ['blue', 'edge'], 23);
        heading(t('Trials', '试验次数'), x, 102);
        break;
      }
      label(306, 16, t('Total', '总计') + ' ' + num(b) + ' kWh', 'ink', 14, 'end');
      strip(38, [a, b - a, 790 - b], ['blue', 'gold', 'edge'], 23);
      label(
        14,
        86,
        t('Facility overhead', '设施额外用电') + ' ' + num(b - a) + ' kWh',
        'gold',
        14,
        'start',
      );
      if (step === 2)
        meter(
          130,
          t('Historical estimate', '按历史系数估算'),
          c,
          0.954 * 790,
          'green',
          num(c, 6) + ' lb',
        );
      break;
    }
    case 'queue': {
      const at = ruler(0, 20, 100);
      label(14, 17, t('Cutoff in tenths', '阈值（十分位）') + ' ' + a, 'ink', 14, 'start');
      if (step) label(306, 17, t('Queue ', '队列 ') + (step === 1 ? b : c), 'blue', 14, 'end');
      box(at(a), 50, at(20) - at(a), 39, 'blue', false, 0);
      (step === 2 ? [2, 8, 12, 18] : step ? [2, 8] : []).forEach((v) => {
        dot(at(v), 70, v >= a ? 'blue' : 'muted', 5);
        label(at(v), 39, v, v >= a ? 'blue' : 'muted', 13);
      });
      line(at(a), 51, at(a), 101, 'gold', 2);
      label(160, 142, t('Doubled scores × 10', '分数翻倍后乘 10'), 'ink', 14);
      break;
    }
    case 'union': {
      const at = (v: number) => 23 + 5.48 * v;
      label(14, 14, 'A  30', 'blue', 14, 'start');
      label(306, 14, 'B  20', 'gold', 14, 'end');
      box(23, 35, 30 * 5.48, 22, 'blue', true, 1, false);
      if (step > 0) box(at(a), 71, 20 * 5.48, 22, 'gold', true, 1, false);
      line(at(a), 28, at(a), 111, 'ink', 1.3, true);
      line(at(30), 28, at(30), 111, 'ink', 1.3, true);
      if (step < 2) {
        heading(
          step ? t('Only B', '仅 B') : t('Only A', '仅 A'),
          step ? b : a,
          139,
          step ? 'gold' : 'blue',
        );
        break;
      }
      strip(106, [a, x, b, 50 - c], ['blue', 'green', 'gold', 'edge'], 14, 23, 274);
      label(160, 143, t('Distinct failures', '去重后的失败数') + ' ' + c, 'ink', 14);
      break;
    }
    case 'dedup': {
      times(40, (j) =>
        box(
          14 + (j % 10) * 29.6,
          12 + Math.floor(j / 10) * 19,
          24,
          14,
          j < a ? 'blue' : 'gold',
          true,
          2,
          false,
        ),
      );
      label(14, 111, t('Distinct', '去重后') + ' ' + a, 'blue', 14, 'start');
      label(306, 111, t('Repeats', '重复') + ' ' + x, 'gold', 14, 'end');
      if (!step) break;
      if (step === 1) {
        strip(129, [a, x], ['blue', 'gold'], 16);
        break;
      }
      strip(129, [a, x, 60], ['blue', 'gold', 'edge'], 16);
      outline(14, 123, 292 * 0.4, 28);
      break;
    }
    default:
      return false;
  }
  return true;
}

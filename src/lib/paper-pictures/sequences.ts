import { times, num, type Pen } from '../paper-picture';
export function sequences(key: string, p: Pen) {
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
    cell,
    arrow,
    line,
    dot,
    ruler,
    strip,
    meter,
  } = p;
  switch (key) {
    case 'hmm': {
      cell(51, 28, 'A · 0.3', 'blue', 77);
      if (step) cell(51, 100, 'B · 0.2', 'gold', 77);
      if (a > 0) line(91, 28, 173, 65, 'blue', a * 38);
      if (step) line(91, 100, 173, 65, 'gold', 0.16 * 38);
      dot(173, 65, 'ink', 6);
      label(172, 32, 'B', 'ink', 15);
      if (step < 2) {
        cell(263, 65, num(step ? b : a), step ? 'ink' : 'blue', 87);
        label(161, 110, step ? num(a) + ' + 0.16' : '0.3 × ' + num(x), 'ink', 14);
        strip(133, [a, step ? 0.16 : 0, 0.46 - (step ? b : a)], ['blue', 'gold', 'edge'], 15);
        break;
      }
      line(179, 65, 236, 65, 'green', c * 38);
      cell(274, 65, num(c), 'green', 70);
      label(205, 101, '× 0.5', 'green', 15);
      strip(133, [a, 0.16, 0.46 - b], ['blue', 'gold', 'edge'], 15);
      break;
    }
    case 'ctc': {
      ['AA', 'A–', '–A', '––'].forEach((s, i) => {
        if (i > [0, 2, 3][step]!) return;
        const v = [a, b / 2, b / 2, (1 - x) ** 2][i]!,
          tone = i === 0 ? 'blue' : i === 3 ? 'muted' : 'gold',
          u = 46 + 76 * i;
        cell(u, 24, s, tone, 57, 29);
        box(u - 14, 104 - v * 55, 28, v * 55, tone, true, 3, false);
        label(u, 117, v, tone, 13);
      });
      if (!step) {
        label(194, 76, 'AA → A', 'blue', 18);
        break;
      }
      if (step === 1) {
        outline(89, 4, 144, 129, 'gold');
        label(164, 146, 'A– + –A', 'gold', 13);
        break;
      }
      strip(135, [a, b, Math.max(0, 1 - c)], ['blue', 'gold', 'muted'], 13);
      break;
    }
    case 'dilation': {
      const last = Math.min(5, x),
        n = 2 ** last;
      times(last + 1, (k) => {
        const width = n >> k;
        times(width, (j) => {
          const pos = 300 - ((width - 1 - j) * 2 ** k * 280) / (n - 1),
            y = 124 - (84 * k) / last;
          if (k > 0) {
            const u = (280 / (n - 1)) * 2 ** (k - 1);
            line(pos, y, pos - u, y + 84 / last, 'blue', 1.4);
            line(pos, y, pos, y + 84 / last, 'muted', 1);
          }
          dot(pos, y, k ? 'blue' : 'ink', 2.8);
        });
      });
      label(
        14,
        15,
        x <= 5 ? t('Causal links', '因果连接') : t('Last 5 layers', '末五层'),
        'ink',
        14,
        'start',
      );
      if (step === 1) outline(13, 117, 294, 14);
      if (step === 2) line(20, 132, 300, 132, 'gold', 2);
      label(
        306,
        15,
        step === 2
          ? num(c) + ' ms'
          : step === 1
            ? t('Span', '跨度') + ' ' + b
            : t('Delays', '累计延迟') + ' ' + a,
        'blue',
        14,
        'end',
      );
      label(14, 146, x <= 5 ? t('Oldest', '最早') : t('Earlier', '较早'), 'muted', 13, 'start');
      label(306, 146, t('Now', '当前'), 'ink', 13, 'end');
      break;
    }
    case 'distractors': {
      times(100, (i) =>
        box(
          16 + 13.4 * (i % 10),
          15 + 13.1 * Math.floor(i / 10),
          9.8,
          9.8,
          i < x ? 'gold' : 'edge',
          true,
          2,
          false,
        ),
      );
      if (!step) {
        label(229, 55, x + ' × exp(−2)', 'gold', 14);
        cell(229, 100, num(a), 'gold', 112);
        break;
      }
      dot(228, 32, 'blue', 8);
      label(228, 62, t('Target', '目标'), 'blue', 14);
      strip(84, [b, 1 - b], ['blue', 'gold'], 17, 163, 135);
      if (step === 2) {
        strip(141, [c, 3 - c], ['gold', 'edge'], 7, 163, 135);
        label(230, 126, t('Loss', '损失') + ' ' + num(c), 'blue', 14);
      } else label(230, 126, num(100 * b) + '%', 'blue', 15);
      break;
    }
    case 'wer': {
      label(14, 17, t('Edits', '编辑次数') + ' ' + a, 'ink', 14, 'start');
      label(306, 17, t('Reference', '参照') + ' 10', 'muted', 14, 'end');
      times(14, (i) => {
        const pos = 13 + 21 * i;
        if (i < 10) box(pos, 37, 17, 21, 'muted', false, 3);
        if (i < a)
          box(pos, 71, 17, 21, i === 0 ? 'green' : i === 1 ? 'gold' : 'blue', true, 3, false);
      });
      if (step === 2) line(221, 30, 221, 101, 'ink', 1.5, true);
      label(14, 129, t('Insertions', '插入') + ' ' + x, 'blue', 14, 'start');
      if (!step) outline(6, 66, 10 + 21 * a, 31);
      if (step === 1) label(306, 129, a + ' / 10 = ' + num(b), 'blue', 15, 'end');
      if (step === 2) label(306, 129, 'WER ' + num(c) + '%', 'ink', 15, 'end');
      break;
    }
    case 'factors': {
      const at = ruler(1, 5, 112);
      label(14, 15, t('Bias baseline', '基准值') + ' ' + num(a), 'blue', 14, 'start');
      if (step) label(306, 15, t('Interaction', '交互项') + ' +0.5', 'gold', 14, 'end');
      arrow(at(3.8), 45, at(a), 45, 'blue', 3);
      line(at(a), 45, at(a), 78, 'muted', 1.5, true);
      if (!step) {
        dot(at(a), 45, 'blue');
        break;
      }
      arrow(at(a), 78, at(c), 78, 'gold', 3);
      if (step === 1) {
        label(160, 141, '0.6 − 0.1 = 0.5', 'gold', 14);
        break;
      }
      line(at(c), 78, at(c), 112, 'muted', 1.5, true);
      dot(at(c), 112, 'gold');
      label(160, 140, t('Prediction', '预测评分') + ' ' + num(c), 'ink', 14);
      break;
    }
    case 'films': {
      label(14, 16, t('Five stars', '五星') + ' × ' + num(x), 'blue', 14, 'start');
      label(306, 16, t('Two stars', '二星') + ' × 0.2', 'gold', 14, 'end');
      if (!step) {
        meter(68, '5 × ' + num(x), 5 * x, 5, 'blue');
        meter(121, '2 × 0.2', 0.4, 5, 'gold');
        break;
      }
      strip(37, [0.2, x], ['gold', 'blue'], 22, 26, (268 * b) / 1.2);
      if (step === 1) {
        heading(t('Total weight', '总权重'), num(b), 94);
        label(160, 129, '0.2 + ' + num(x), 'ink');
        break;
      }
      const at = ruler(2, 5, 113);
      dot(at(c), 113, 'blue', 6);
      label(160, 84, t('Prediction', '预测评分') + ' ' + num(c), 'ink', 15);
      break;
    }
    case 'normalizer': {
      label(14, 15, t('Document', '文档') + ' × ' + num(x), 'ink', 14, 'start');
      label(306, 15, t('Average', '平均') + ' × 1', 'gold', 14, 'end');
      const w = 57.5 * x;
      box(16, 34, w, 32, 'muted', false, 2);
      times(3, (i) => dot(16 + ((i + 0.5) * w) / 3, 50, 'blue', Math.min(w / 8, 4)));
      line(73.5, 29, 73.5, 73, 'gold', 2, true);
      if (!step) {
        heading(t('Length factor', '长度因子'), num(a), 112);
        break;
      }
      if (step === 1) {
        meter(112, t('Adjusted count', '调整后词频'), b, 3 / 0.4375, 'gold');
        break;
      }
      meter(108, t('Term score', '词项得分'), c, 1);
      label(160, 143, t('Adjusted count', '调整后词频') + ' ' + num(b), 'ink', 14);
      break;
    }
    case 'translating': {
      const at = ruler(2, 8, 113);
      label(14, 16, t('Head', '头实体') + ' 2 → 5', 'blue', 14, 'start');
      label(306, 16, t('Known tail', '已知尾实体') + ' 5.5', 'green', 14, 'end');
      arrow(at(2), 44, at(5), 44, 'blue', 3);
      if (step === 2) box(at(3.5), 72, at(6.5) - at(3.5), 23, 'gold', false, 0);
      line(at(5), 44, at(5), 113, 'blue', 1.6, true);
      dot(at(5.5), 83, 'green');
      if (!step) {
        dot(at(5), 44, 'blue');
        break;
      }
      line(at(5), 113, at(x), 113, 'gold', 3);
      dot(at(x), 113, 'ink', 5);
      if (step === 1) {
        label(160, 143, t('Distance', '距离') + ' ' + num(b), 'ink', 14);
        break;
      }
      label(160, 142, t('Loss', '损失') + ' ' + num(c), 'ink', 14);
      break;
    }
    case 'graphmix': {
      if (step < 2) {
        if (!step) {
          label(160, 24, t('From score to weight', '分数变为权重'), 'ink', 14);
          cell(61, 76, num(x), 'blue', 86);
          arrow(111, 76, 191, 76);
          label(151, 57, 'exp', 'muted', 14);
          cell(253, 76, num(a), 'blue', 95);
          break;
        }
        heading(t('Total weight', '总权重'), num(b));
        strip(48, [1, 1, a], ['gold', 'green', 'blue'], 24);
        label(160, 111, '1 + 1 + ' + num(a), 'ink', 15);
        break;
      }
      [1, 4, 7].forEach((v, i) => {
        const y = 23 + i * 47,
          w = i === 2 ? a / b : 1 / b,
          tone = i === 2 ? 'blue' : i === 1 ? 'green' : 'gold';
        cell(34, y, v, tone, 40, 30);
        line(57, y, 173, 70, tone, 18 * w + 0.7);
      });
      dot(173, 70, 'ink', 6);
      arrow(183, 70, 220, 70, 'muted');
      cell(265, 70, c, 'blue', 75, 36);
      strip(139, [1, 1, a], ['gold', 'green', 'blue'], 13);
      break;
    }
    case 'messages': {
      const pos = [48, 159, 270];
      ['A', 'B', 'C'].forEach((s, i) => label(pos[i]!, 13, s, 'ink', 13));
      [[1, 2, x], [a, b], [c]].forEach((values, j) => {
        if (j === 2 && step < 2) return;
        values.forEach((v, i) => {
          if (j === 1 && i > step) return;
          const u = pos[i]!,
            y = 39 + 49 * j;
          if (j > 0) {
            arrow(u, y - 33, u, y - 17, 'muted', 1.4);
            arrow(u + 84, y - 34, u + 25, y - 16, i === 1 || j === 2 ? 'blue' : 'muted', 1.8);
            if (i === 1) arrow(u - 84, y - 34, u - 25, y - 16, 'muted', 1.4);
          }
          const tone = i + j === 2 ? 'blue' : 'muted';
          cell(u, y, v, tone, 51, 28);
          line(u, y + 8, u, y + 12, tone, 1);
          if (v !== 0) line(u, y + 10, u + 1.8 * v, y + 10, tone, 2.5);
        });
      });
      break;
    }
    case 'hierarchy': {
      times(6, (i) => {
        if (step < 2 && i > x) return;
        const y = 139 - i * 25,
          v = 65536 / 16 ** i,
          tone = i === x ? 'blue' : 'muted';
        label(13, y, i, tone, 13, 'start');
        box(42, y - 5, step === 0 ? 20 + 24 * i : 180 - 30 * i, 10, tone, true, 2, false);
        if (step === 1 && i === x) outline(33, y - 11, 277, 22);
        label(
          306,
          y,
          step === 0 ? '× ' + num(16 ** i, 8) : step === 1 ? '1 / ' + num(16 ** i, 8) : v,
          tone,
          13,
          'end',
        );
      });
      break;
    }
    default:
      return false;
  }
  return true;
}

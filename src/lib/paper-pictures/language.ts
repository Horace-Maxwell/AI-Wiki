import { times, num, type Pen } from '../paper-picture';
export function language(key: string, p: Pen) {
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
    share,
    gauge,
    graph,
  } = p;
  switch (key) {
    case 'lexical': {
      if (!step) {
        heading(t('One of three sources', '三个可能来源之一'), '1 / 3');
        times(3, (i) =>
          cell(62 + 98 * i, 54, i === 2 ? x : i ? 0.2 : 0.1, i === 2 ? 'blue' : 'muted', 70),
        );
        arrow(258, 73, 258, 93);
        cell(258, 114, num(a), 'blue', 84);
        label(14, 114, num(x) + ' × 1/3', 'ink', 15, 'start');
        break;
      }
      [0.1, 0.2, x].forEach((v, i) => {
        const y = 26 + 46 * i;
        cell(38, y, num(v), i === 2 ? 'blue' : 'muted', 52);
        if (v) line(68, y, 180, 72, i === 2 ? 'blue' : 'gold', v * 9 + 0.8);
      });
      dot(180, 72, 'ink', 6);
      label(253, 55, t('Total', '总量'), 'muted', 14);
      cell(253, 88, num(b), 'ink', 83);
      if (step === 2) strip(141, [0.1, 0.2, x], ['muted', 'gold', 'blue'], 13);
      break;
    }
    case 'brevity': {
      label(14, 15, t('Length', '长度') + ' ' + x, 'ink', 14, 'start');
      label(306, 15, t('Reference', '参照') + ' 10', 'gold', 14, 'end');
      times(14, (i) => box(17 + 20.6 * i, 35, 16, 20, i < x ? 'blue' : 'edge', true, 2, false));
      line(221, 30, 221, 60, 'gold', 2.4);
      if (!step) {
        gauge(107, -1.5, 0, a, t('Log penalty', '对数惩罚'));
        break;
      }
      meter(83, t('Length factor', '长度系数'), b, 1, 'gold');
      if (step === 2) meter(132, t('Score', '得分'), c, 1);
      break;
    }
    case 'surprise': {
      const v = Math.log(2);
      if (!step) {
        meter(53, t('Word probability', '词的概率'), x, 1, 'gold');
        meter(112, t('Surprise (nat)', '信息量（纳特）'), a, Math.log(100));
        break;
      }
      label(14, 16, t('Total surprise', '总信息量') + '  (nat)', 'ink', 14, 'start');
      label(306, 16, v + a, 'ink', 15, 'end');
      const u = 292 / (Math.log(100) + v);
      strip(33, [v, a], ['gold', 'blue'], 25, 14, u * (v + a));
      line(14 + u * b, 61, 14 + u * b, 87, 'green', 2.4, true);
      box(14, 89, u * b, 15, 'green', true, 2, false);
      label(14, 130, t('Mean', '平均值') + ' ' + num(b), 'green', 14, 'start');
      if (step === 2) {
        arrow(133, 130, 172, 130, 'green');
        label(306, 130, 'exp → ' + num(c), 'ink', 15, 'end');
      }
      break;
    }
    case 'neighbors': {
      const at = ruler(-5, 3, 41);
      line(at(x), 41, at(2), 41, 'gold', 5);
      dot(at(x), 41, 'gold');
      dot(at(2), 41, 'gold');
      dot(at(a), 41, 'blue', 5);
      label(160, 15, t('Midpoint', '中点') + ' ' + num(a), 'blue');
      if (!step) {
        heading(t('Neighbor positions', '相邻词的位置'), num(x) + ', 2', 107, 'gold');
        break;
      }
      if (step === 1) {
        gauge(117, -3, 5, b, t('Score gap', '得分差'));
        break;
      }
      share(110, t('Candidate probability', '候选词概率'), c);
      line(160, 106, 160, 132, 'gold', 2);
      break;
    }
    case 'negativepair': {
      if (!step) {
        gauge(51, -5, 5, x, t('Score', '得分'));
        share(113, t('Odds', '几率') + '  ' + num(a) + ' : 1', b);
        line(160, 110, 160, 134, 'gold');
        break;
      }
      graph(
        -5,
        5,
        step === 2 ? -1 : 0,
        step === 2 ? 0 : 1,
        (v) => (step === 2 ? -1 : 1) / (1 + Math.exp(-v)),
        x,
        step === 2 ? t('Score gradient', '分数梯度') : t('Sigmoid of score', '分数的 sigmoid 值'),
        step === 2 ? -0.5 : 0.5,
      );
      break;
    }
    case 'cooccurrence': {
      meter(28, t('Weight', '权重'), a, 1, 'gold');
      if (!step) {
        meter(104, t('Count (max 200)', '计数（最多 200）'), x, 200);
        line(160, 97, 160, 124, 'gold', 2);
        break;
      }
      gauge(89, -2.5, 3, b, t('Residual', '残差'));
      if (step === 2) meter(139, t('Weighted square', '加权平方'), c, 6, 'green');
      break;
    }
    case 'ngrams': {
      const w = 16.5;
      times(a, (i) =>
        cell(
          22 + w * i,
          19,
          i === 0 ? '‹' : i === a - 1 ? '›' : '·',
          i === 0 || i === a - 1 ? 'gold' : 'muted',
          15,
          23,
        ),
      );
      if (!step) {
        outline(12, 38, 18 * a + 2, 9, 'gold');
        heading(t('Letters + boundaries', '字母数与边界标记数之和'), x + ' + 2 = ' + a, 83);
        break;
      }
      [3, 4, 5, 6].forEach((k, j) => {
        if (step === 1 && j > 1) return;
        const y = 51 + j * 27;
        const count = Math.max(0, a - k + 1);
        if (!count) line(22, y, 22 + (a - 1) * w, y, 'edge', 2, true);
        if (count) {
          times(count, (i) => dot(22 + w * i, y, k <= 4 ? 'blue' : 'green', 3.2));
          line(22 + (count - 1) * w, y, 22 + (a - 1) * w, y, k <= 4 ? 'blue' : 'green', 3);
        }
        label(305, y, k + ' → ' + count, 'ink', 13, 'end');
      });
      if (step === 1) {
        heading(t('Starts across both rows', '两行共有的起点数'), b, 126);
      } else {
        label(305, 19, t('Sum ', '合计 ') + c, 'green', 13, 'end');
      }
      break;
    }
    case 'reverseorder': {
      const pos = (i: number) => 11 + 17.5 * i;
      [x, a].forEach((start, j) => {
        const y = 45 + 75 * j;
        label(14, y - 28, j ? t('Reversed', '逆序') : t('Forward', '正序'), 'ink', 14, 'start');
        if (step < 2)
          label(
            306,
            y - 28,
            step ? t('Target ', '目标 ') + b : t('Source ', '源词 ') + start,
            step ? 'gold' : 'blue',
            14,
            'end',
          );
        else
          label(306, y - 28, t('Gap', '间隔') + ' ' + (b - start), j ? 'blue' : 'muted', 14, 'end');
        times(step ? 16 : 8, (i) =>
          box(
            pos(i + 1) - 7,
            y,
            14,
            18,
            i + 1 === start ? 'blue' : i + 1 === b ? 'gold' : i < 8 ? 'edge' : 'muted',
            true,
            2,
            false,
          ),
        );
        if (step !== 2) return;
        line(pos(start), y + 20, pos(start), y + 30, 'blue', 1.6);
        line(pos(start), y + 30, pos(b), y + 30, 'blue', 1.6);
        line(pos(b), y + 30, pos(b), y + 20, 'blue', 1.6);
      });
      break;
    }
    case 'alignment': {
      if (!step) {
        const hi = Math.max(a, 1);
        meter(53, t('First weight', '第一项权重'), 1, hi, 'gold');
        meter(110, t('Second weight', '第二项权重'), a, hi);
        break;
      }
      label(14, 20, t('First', '第一项') + ' × ' + num(1 - b), 'gold', 14, 'start');
      label(306, 20, t('Second', '第二项') + ' × ' + num(b), 'blue', 14, 'end');
      strip(42, [1 - b, b], ['gold', 'blue'], 23, 26, 268);
      if (step === 1) {
        heading(t('Sum of shares', '占比之和'), '1', 106);
        break;
      }
      const at = ruler(2, 8, 116);
      line(at(c), 104, at(c), 116, 'blue', 2, true);
      dot(at(c), 116, 'blue');
      label(160, 92, t('Context', '上下文') + ' ' + num(c), 'ink', 14);
      break;
    }
    case 'prefix': {
      ['p', 't'].forEach((letter, i) => {
        const y = 22 + 45 * i;
        ['m', 'a', letter, '#'].forEach((s, j) =>
          cell(24 + 28 * j, y, s, j < 2 ? 'blue' : 'muted', 23, 26),
        );
        if (step < 2) {
          outline(9, y - 16, step ? 115 : 58, 32);
          label(309, y, '× ' + (i ? x : 4), 'ink', 14, 'end');
          return;
        }
        arrow(128, y, 153, y);
        ['ma', letter, '#'].forEach((s, j) =>
          cell([181, 219, 247][j]!, y, s, j ? 'muted' : 'blue', j ? 23 : 42, 26),
        );
        label(309, y, '× ' + (i ? x : 4), 'ink', 14, 'end');
      });
      if (!step) {
        heading(t('Copies of ma', 'ma 出现次数'), a, 117);
        break;
      }
      if (step === 1) {
        meter(128, t('Units before merge', '合并前的单元数'), b, 56);
        break;
      }
      label(14, 111, t('Units after merge', '合并后的单元') + ' ' + c, 'blue', 14, 'start');
      label(306, 111, t('Saved', '节省') + ' ' + a, 'gold', 14, 'end');
      strip(126, [c, a, 56 - b], ['blue', 'gold', 'edge'], 18);
      break;
    }
    case 'layerblend': {
      label(14, 14, '−1 × ' + num(a), 'gold', 14, 'start');
      label(306, 14, '3 × ' + num(x), 'blue', 14, 'end');
      strip(30, [a, x], ['gold', 'blue'], 15);
      const at = (v: number) => 44 + 62 * (v + 1);
      [b, c].forEach((v, j) => {
        if (j >= step) return;
        const y = 86 + 54 * j;
        label(
          14,
          y - 19,
          (j ? 'γ × ' + num(b) : t('Blend', '混合值')) + ' = ' + num(v),
          'ink',
          14,
          'start',
        );
        line(44, y, 292, y, 'edge', 3);
        line(at(0), y - 7, at(0), y + 7, 'gold');
        line(at(0), y, at(v), y, 'blue', 3);
        dot(at(v), y);
      });
      if (!step) heading(t('Sum of weights', '权重之和'), num(a) + ' + ' + num(x) + ' = 1', 94);
      break;
    }
    case 'auxiliary': {
      if (!step) {
        gauge(88, -2, 2, a, t('Auxiliary term', '辅助项'));
        break;
      }
      label(14, 17, t('Label log probability', '标签对数概率') + ' −0.4', 'gold', 14, 'start');
      label(306, 17, 'λ × (−2)', 'blue', 14, 'end');
      const at = ruler(-2.4, 2.4, 80, 31, 289);
      line(at(0), 47, at(0), 124, 'muted', 1.5, true);
      line(at(0), 63, at(-0.4), 63, 'gold', 9);
      line(at(-0.4), 63, at(b), 63, 'blue', 9);
      dot(at(b), 80, 'blue', 4);
      if (step === 1) {
        heading(t('Combined objective', '联合目标'), b, 139);
        break;
      }
      dot(at(c), 80, 'green', 4);
      arrow(at(b), 114, at(c), 114, 'green');
      label(160, 140, t('Flip the sign', '取相反数') + '  ' + num(b) + ' → ' + num(c), 'ink', 14);
      break;
    }
    case 'conditioned': {
      label(14, 16, t('Kept mass', '保留质量') + ' ' + num(a), 'ink', 14, 'start');
      label(306, 16, t('Removed', '移除') + ' ' + num(x), 'muted', 14, 'end');
      strip(34, [0.3, Math.max(0, a - 0.3), x], ['blue', 'gold', 'edge'], 21);
      if (!step) {
        outline(14, 66, 292 * a, 10);
        heading(t('Answer mass', '答案的概率'), 0.3, 107);
        break;
      }
      line(14, 55, 14, 108, 'muted', 1.2, true);
      line(14 + 292 * a, 55, 306, 108, 'muted', 1.2, true);
      line(14 + 0.3 * 292, 55, 14 + b * 292, 108, 'blue', 1.6);
      strip(108, [b, Math.max(0, 1 - b)], ['blue', 'gold'], 21);
      if (step === 2) {
        line(14 + 0.3 * 292, 106, 14 + 0.3 * 292, 132, 'ink', 2, true);
        line(14 + 0.3 * 292, 98, 14 + b * 292, 98, 'green', 4);
        heading(t('Probability gain', '概率增量'), '+' + num(c), 146, 'green');
        break;
      }
      label(160, 146, t('New share', '新占比') + ' ' + num(100 * b) + '%', 'blue', 15);
      break;
    }
    case 'sentinels': {
      label(14, 15, t('Input length', '输入长度') + ' ' + a, 'ink', 14, 'start');
      times(a, (i) =>
        box(
          14 + i * 7.3,
          35,
          5.9,
          23,
          i > 0 && i <= 2 * x && i % 2 === 1 ? 'gold' : 'blue',
          true,
          1,
          false,
        ),
      );
      if (!step) {
        heading(t('Gaps', '缺口数'), x, 97, 'gold');
        break;
      }
      label(14, 89, t('Target length', '目标长度') + ' ' + b, 'ink', 14, 'start');
      let z = 0;
      times(x, (i) => {
        box(14 + z++ * 7.3, 107, 5.9, 23, 'gold', true, 1, false);
        times(Math.floor(6 / x) + (i < 6 % x ? 1 : 0), () =>
          box(14 + z++ * 7.3, 107, 5.9, 23, 'blue', true, 1, false),
        );
      });
      box(14 + z * 7.3, 107, 5.9, 23, 'green', true, 1, false);
      if (step === 2) {
        strip(140, [a, b], ['blue', 'gold'], 11);
        label(306, 119, t('Total', '合计') + ' ' + c, 'ink', 15, 'end');
      }
      break;
    }
    case 'tokenf1': {
      times(10, (i) =>
        box(16 + i * 29, 14, 23, 18, i < 2 ? 'blue' : i < a ? 'gold' : 'edge', true, 3, false),
      );
      if (!step) {
        outline(14, 39, 29 * a - 4, 9);
        heading(t('Predicted tokens', '预测词元数'), a, 85);
        heading(t('Matched tokens', '匹配词元数'), 2, 117);
        break;
      }
      meter(60, t('Precision', '精确率'), b, 1, 'gold');
      meter(101, t('Recall', '召回率'), 1, 1, 'green');
      if (step === 2) meter(140, 'F1', c, 1);
      break;
    }
    default:
      return false;
  }
  return true;
}

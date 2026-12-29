import positions from '../data/paper-chart-pages.json';
import type { Locale } from './types';

export type ChartSources = {
  pages: { href: string; label: string; page: number }[];
  note?: string;
};

// Refer to the file's PDF pages, which can differ from the printed folios.
// Keep these references separate from the broader claim-by-claim reading trail.
const notes: Partial<Record<keyof typeof positions, [string, string]>> = {
  'lines-planes-closest-fit-systems': [
    'Pearson gives a negative slope. Take its magnitude and round 0.54556 to four decimals to get 0.5456.',
    '皮尔逊算出的是负斜率。取绝对值后，把 0.54556 四舍五入到小数点后四位，得到 0.5456。',
  ],
  'bagging-predictors': [
    'Page 5 gives the single tree. Page 17 varies the number of trees in the vote.',
    '第 5 页列出单棵树的误差，第 17 页改变参与投票的树的数量。',
  ],
  'batch-normalization': [
    'Each unit stands for a million updates. For example, 2.1 means 2,100,000 steps.',
    '图中按百万步计。例如 2.1 表示更新了 2,100,000 步。',
  ],
  'mastering-game-go-deep-neural': [
    'Count the wins against Fan Hui separately in each set of five games. The players had different amounts of time in the two sets.',
    '对阵樊麾的两组比赛各有五局。按组数胜局，两组的用时规则不同。',
  ],
  'mastering-atari-go-chess-shogi': [
    'Use the rounded medians in the text. With a human score of 1, 731% becomes 731 ÷ 100 = 7.31.',
    '这里用正文中取整的中位数。把人类得分记为 1，731% 就是 731 ÷ 100 = 7.31。',
  ],
  'wav2vec-2-0': [
    'Page 6 covers 10 minutes through 100 hours of labels. Page 7 gives the 960-hour result.',
    '第 6 页给出标注量从 10 分钟到 100 小时的结果，第 7 页给出 960 小时的结果。',
  ],
  'efficient-robust-approximate-nearest-neighbor': [
    'Multiply hours by 60. The 5.6-hour run took 336 minutes. The last row already uses minutes.',
    '小时数乘以 60 就是分钟数。5.6 小时合 336 分钟，最后一行原本就用分钟。',
  ],
  graphcast: [
    'Page 5 counts all targets. On page 7 the authors exclude pressure levels and count again.',
    '第 5 页统计全部预报目标。第 7 页依次去掉部分气压层，再算一遍。',
  ],
  'physics-informed-deep-learning-part': [
    'The paper writes the errors in scientific notation. Move the decimal point four places left to read 6.7 × 10⁻⁴ as 0.00067.',
    '原表用科学记数法。将小数点向左移四位，6.7 × 10⁻⁴ 就写成了 0.00067。',
  ],
  'membership-inference-attacks-against-machine': [
    'Read 0.92 as 92%. A fall to 0.89 means a loss of 3 percentage points.',
    '原表的 0.92 表示 92%。降到 0.89，准确率就下降了 3 个百分点。',
  ],
};

export function chartSources(id: string, source: string, locale: Locale): ChartSources {
  if (!Object.hasOwn(positions, id)) return { pages: [] };
  const key = id as keyof typeof positions;
  const zh = locale === 'zh';
  return {
    pages: positions[key].map((page) => ({
      href: source + '#page=' + page,
      label: zh ? 'PDF 第 ' + page + ' 页' : 'PDF p. ' + page,
      page,
    })),
    note: notes[key]?.[zh ? 1 : 0],
  };
}

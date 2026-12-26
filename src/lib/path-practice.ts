import { texNumber as n } from './tex-number';
import type { Scenario } from '../data/trails';

export const changes: Record<Scenario, [number, number, number, number, string, string]> = {
  proposal: [0, 2, 1, 0, 'Read the proposal', '读提案'],
  validation: [0, 3, 1, 0, 'Fresh test results', '查看新题得分'],
  hours: [0, 2, 1, 0, 'Check the schedule', '核对时间表'],
  prices: [1, 6, 1, 2, 'Pens in order A', '订单 A 里的笔数'],
  slope: [0, 4, 0.25, 2, 'Weight w', '权重 w'],
  reward: [0, 1, 0.1, 0.5, 'Learning rate α', '学习率 α'],
  center: [4, 20, 1, 10, 'Held-out value', '测试值'],
  rank: [1, 8, 1, 4, 'Results returned', '返回条数'],
  canary: [1, 50, 1, 1, 'Traffic to new version (%)', '新版流量占比（%）'],
  scale: [1, 16, 1, 4, 'Square root of key width √dₖ', '键维度的平方根 √dₖ'],
  seeds: [1, 3, 1, 3, 'Pairs included', '纳入的配对数'],
  shift: [70, 100, 1, 84, 'Accuracy on C (%)', '相机 C 准确率（%）'],
};
export const ranking = [true, false, true, true, false, true, true, true];
export const pairs = [
  [79, 81],
  [81, 80],
  [81, 83],
] as const;
export const fmt = (n: number, digits = 2) => String(+n.toFixed(digits)).replace('-', '−');
export const signed = (n: number) => (n > 0 ? '+' : '') + fmt(n);
export function prices(pens: number) {
  return [pens * 2 + 3 * 3, pens * 4 + 3 * 2];
}
export const L = (w: number) => (w - 3) ** 2 + 3 * w;
export const slope = (w: number) => (L(w + 0.01) - L(w - 0.01)) / 0.02;
export const bellman = (alpha: number) => 2 + alpha * (1 + 0.5 * Math.max(6, 3) - 2);
export const mean = (test?: number) =>
  test === undefined ? (2 + 4 + 6) / 3 : (2 + 4 + 6 + test) / 4;
export function rankAt(k: number) {
  const count = ranking.slice(0, k).filter(Boolean).length;
  return { count, p: (100 * count) / k, r: (100 * count) / ranking.filter(Boolean).length };
}
export function newVersion(share: number) {
  const requests = (10000 * share) / 100,
    failed = requests * 0.2;
  return { requests, failed, pooled: failed / 100 };
}
export const scaled = (root: number) => 8 / Math.sqrt(root * root);
export function avgChange(n: number) {
  return pairs.slice(0, n).reduce((s, [a, b]) => s + b - a, 0) / n;
}
/** Keep non-numerical stops focused on the primary evidence. All inputs are
 * finite stops from changes or the validated, one-use language handoff. */
export function trailEquation(scene: Scenario, x: number, zh: boolean) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  const pair = (label: string, rule: string, value: string) => ({ label, rule, value });
  switch (scene) {
    case 'prices': {
      const [a, b] = prices(x);
      return pair(
        t('Price of the same order in dollars', '同一笔订单，两家的金额（美元）'),
        String.raw`[${x},3]\begin{bmatrix}2&4\\3&2\end{bmatrix}`,
        String.raw`=[${a},${b}]`,
      );
    }
    case 'slope':
      return pair(
        t('Add the two paths', '同一个 w，两条路径相加'),
        String.raw`L'(w)=2(w-3)+3`,
        String.raw`L'(${n(x)})=${n(2 * (x - 3))}+3=${n(2 * x - 3)}`,
      );
    case 'reward':
      return pair(
        t('Move a fraction of the way to the target', '朝目标走一小步'),
        String.raw`\begin{aligned}y&=r+\gamma\max_{a'}Q(s',a')\\Q'&=Q+\alpha(y-Q)\end{aligned}`,
        String.raw`2+${n(x)}(4-2)=${n(bellman(x))}`,
      );
    case 'center':
      return pair(
        t('Fit the mean on training rows only', '均值只用训练数据估计'),
        String.raw`\bar x=\frac{2+4+6}{3}=4`,
        String.raw`x_{\rm test}-\bar x=${x}-4=${x - 4}`,
      );
    case 'rank': {
      const { count, p, r } = rankAt(x);
      return pair(
        t('Returned versus relevant', '一个分母是返回条数，另一个是全部相关条数'),
        String.raw`P@${x}=\frac{${count}}{${x}}\approx ${n(p, 1)}\%`,
        String.raw`R@${x}=\frac{${count}}{6}\approx ${n(r, 1)}\%`,
      );
    }
    case 'canary': {
      const { failed, requests, pooled } = newVersion(x);
      return pair(
        t('Same failures, different denominators', '相同的失败次数，不同的分母'),
        String.raw`p_{\rm new}=\frac{${failed}}{${requests}}=20\%`,
        String.raw`p_{\rm all}=\frac{${failed}}{10\,000}=${n(pooled, 3)}\%`,
      );
    }
    case 'scale':
      return pair(
        t('Scale one attention score', '缩放一个注意力分数'),
        String.raw`s=\frac{q^\top k}{\sqrt{d_k}}`,
        String.raw`s=\dfrac{8}{\sqrt{${x * x}}}\approx ${n(scaled(x), 3)}`,
      );
    case 'seeds': {
      const diff = pairs.slice(0, x).map(([a, b]) => b - a);
      return pair(
        t('Mean change in percentage points', '平均变化，单位是百分点'),
        String.raw`\bar\Delta=\frac1n\sum_{i=1}^n(b_i-a_i)`,
        String.raw`\bar\Delta=\frac{${diff.map((v) => n(v, 1, true)).join('+')}}{${x}}=${n(avgChange(x))}`,
      );
    }
    case 'shift':
      return pair(
        t('Margin above the target, in percentage points', '超出目标的百分点数，负数表示未达标'),
        String.raw`m=100(p_C-0.90)`,
        String.raw`m=${x}-90=${x - 90}`,
      );
    default:
      return undefined;
  }
}

export function explainChange(id: Scenario, x: number, zh: boolean) {
  const t = (en: string, cn: string) => (zh ? cn : en);
  switch (id) {
    case 'proposal':
      return [
        t(
          'August 31, 1955. The date belongs to the document.',
          '1955 年 8 月 31 日。这是文件上的日期。',
        ),
        t(
          'Summer 1956. The team requested two months for research.',
          '1956 年夏。团队提议用两个月做研究。',
        ),
        t(
          'A research plan tells you what people hoped to find. To check the outcome, look for later reports.',
          '计划写的是研究者希望发现什么。要核对成果，就得再查后来的报告。',
        ),
      ][x]!;
    case 'validation':
      return [
        t(
          'B won the selection round. Lock your choice before seeing any test scores.',
          '选拔赛里 B 胜出。看测试分数前先定下模型。',
        ),
        t(
          'B gets 84 out of 100 on a fresh set. A different sample can change the score.',
          'B 在新题上答对 84 道。一换样本，成绩就可能变。',
        ),
        t(
          'For comparison, A gets 86. If you switch to A now, you have used this test to select a model.',
          '再看 A，它答对 86 道。如果改选 A，这批测试题就参与了挑模型。',
        ),
        t(
          'C gets 83. This invented example shows a reversal can happen. A single test cannot establish the true ranking.',
          'C 答对 83 道。这组假设数据说明排名可能翻转。一次测试无法断定真实名次。',
        ),
      ][x]!;
    case 'hours':
      return [
        t('The bot gives a time without a source.', '机器人给了时间，没给出处。'),
        t(
          'The regular schedule says 20:00. Is today an ordinary day?',
          '常规时间表写着 20:00。今天照常开放吗？',
        ),
        t(
          'Tonight’s notice for the same branch announces early closing at 18:00.',
          '这家分馆今天公告，今晚提前至 18:00 闭馆。',
        ),
      ][x]!;
    case 'prices':
      return `Y = ${x} × 4 + 3 × 2 = $${prices(x)[1]}.   X = $${prices(x)[0]}.`;
    case 'slope':
      return (
        `[L(${fmt(x + 0.01)}) − L(${fmt(x - 0.01)})] / 0.02 ≈ ${fmt(slope(x))}. ` +
        t('Compare with the sum of both slopes.', '和两条路的斜率之和对照。')
      );
    case 'reward':
      return (
        `Q′ = 2 + ${x} × (4 − 2) = ${fmt(bellman(x))}. ` +
        t('The target stays at 4.', '目标固定为 4。')
      );
    case 'center':
      return t(
        `Clean input = ${x} − 4 = ${x - 4}. With leakage the mean moves to ${fmt(mean(x))}, giving ${fmt(x - mean(x))}.`,
        `正确输入 = ${x} − 4 = ${x - 4}。混入测试值后均值变成 ${fmt(mean(x))}，得到 ${fmt(x - mean(x))}。`,
      );
    case 'rank': {
      const { p, r, count } = rankAt(x);
      return t(
        `Precision ${count}/${x} ≈ ${fmt(p, 1)}%. Recall ${count}/6 ≈ ${fmt(r, 1)}%.`,
        `精确率 ${count}/${x} ≈ ${fmt(p, 1)}%。召回率 ${count}/6 ≈ ${fmt(r, 1)}%。`,
      );
    }
    case 'canary': {
      const c = newVersion(x);
      return t(
        `${c.failed} failures in ${c.requests} new-version requests. The pooled error rate is ${fmt(c.pooled)}%. The new version still fails 20%.`,
        `新版的 ${c.requests} 次请求中失败了 ${c.failed} 次。整体失败率为 ${fmt(c.pooled)}%，新版仍是 20%。`,
      );
    }
    case 'scale':
      return (
        `dₖ = ${x * x}.   8 / √${x * x} ≈ ${fmt(scaled(x), 3)}. ` +
        t('Hold the dot product fixed.', '这里固定点积。')
      );
    case 'seeds':
      return t(
        `Mean change = ${signed(avgChange(x))} percentage points. Notice how one pair changes the average.`,
        `平均变化为 ${signed(avgChange(x))} 个百分点。看看一对数据能把平均值改变多少。`,
      );
    case 'shift':
      return x >= 90
        ? t(
            'This set meets the target. The result for another camera is still open.',
            '这份数据达标了。另一台相机上的表现还要另测。',
          )
        : t(
            `${90 - x} percentage points short on C. Check lighting and framing as possible explanations.`,
            `C 上差 ${90 - x} 个百分点。可以从光照和取景入手排查。`,
          );
  }
}

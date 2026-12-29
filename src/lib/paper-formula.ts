import type { Locale } from './types';

/** Localize prose inside TeX without editing variable names, function names,
 * indices or the number of rows in the versioned research record. */
const labels = new Map(
  Object.entries({
    'on output digits': '输出数字相同',
    'correct identification': '辨认正确',
    White: '白方',
    Black: '黑方',
    'at closure': '达到闭包时',
    ' is unsatisfiable': ' 不可满足',
    'for a conjunctive positive goal': '目标是正命题的合取时',
    otherwise: '其他情况',
    operator: '操作者',
    system: '系统',
    'one record absent': '指定记录未被抽中',
    ' bad consistent ': ' 与样本一致但误差大的 ',
    'named feature offered': '指定特征入选候选集',
    'hit by ': '命中所需次数不超过 ',
    'for ': '当 ',
    'mask tokens': '遮挡词元',
    match: '匹配',
    keep: '保留',
    hit: '命中',
    win: '胜',
    loss: '负',
    ' satisfies ': ' 满足 ',
    '-anonymity': '-匿名',
    present: '已收录',
    flag: '被标记',
    '(binary)': '（二元情形）',
    width: '区间宽度',
  }),
);
export function paperFormula(tex: string, locale: Locale): string {
  if (locale === 'en') return tex;
  return tex.replace(/\\text\{([^{}]+)\}/g, (_, label: string) => {
    const translated = labels.get(label);
    if (!translated) throw Error('Unknown paper equation label ' + label);
    return '\\text{' + translated + '}';
  });
}

/** The main displays are single lines or an aligned group. A cases expression
 * is a single operation, including its internal line separators. */
export function mainLines(tex: string): number {
  if (!tex.startsWith('\\begin{aligned}')) return 1;
  return tex.replace(/\\begin\{cases\}[\s\S]*?\\end\{cases\}/g, '').split('\\\\').length;
}

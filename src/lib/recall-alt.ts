import type { Locale } from './types';
import type { WorkPicture } from './recall';

/** Describe the data that are visible. Before an attempt hidden numbers
 * stay hidden in the accessibility tree too. */
export function recallAlt(d: WorkPicture, locale: Locale, show: boolean): string {
  const t = (en: string, zh: string) => (locale === 'en' ? en : zh);
  const val = (x: string | number) => (show ? x : '?');
  const join = (xs: (string | number)[]) => xs.join(' · ');
  const marked = (i: number) => t('Selected ', '选中 ') + i;
  const small = (n: number) => (n > 0 && n < 0.00001 ? '<0.00001' : String(+n.toFixed(5)));
  switch (d.type) {
    case 'layers':
    case 'flow': {
      const result = d.names.map((name, i) => name + ' = ' + (i ? val(d.values[i]!) : d.values[0]));
      if (d.type === 'layers' && show)
        result.push(t('Gradients ', '梯度 ') + d.weights!.join(', '));
      return join(result);
    }
    case 'fork':
      return join([
        'a = ' + d.x,
        'b = ' + d.y,
        'h₁ = ' + val(d.h1),
        'h₂ = ' + val(d.h2),
        'out = ' + val(d.out),
      ]);
    case 'slots':
      return join(
        d.labels.map(
          (label, i) =>
            (d.active.includes(i) ? t('Selected ', '选中 ') : '') +
            label +
            ' = ' +
            val(d.values[i]!),
        ),
      );
    case 'bars':
      return join(
        d.labels.map(
          (label, i) =>
            label +
            ' = ' +
            val(
              d.percent
                ? d.values[i]! < 1 && d.values[i]! >= 0.99999995
                  ? '>99.99999%'
                  : small(d.values[i]! * 100) + '%'
                : small(d.values[i]!),
            ),
        ),
      );
    case 'curve': {
      const y = d.f(d.x);
      return join([
        'x = ' + d.x,
        'y = ' + val(Number.isFinite(y) ? small(y) : t('undefined', '无定义')),
        ...(show && d.slope !== undefined
          ? [t('Tangent slope ', '切线斜率 ') + small(d.slope)]
          : []),
        ...(d.shift !== undefined
          ? [t('Second curve shifted by ', '另一条曲线的平移量 ') + d.shift]
          : []),
      ]);
    }
    case 'grid':
      return join([
        t('Image patch ', '图块 ') + join(d.a.map((row) => row.join(', '))),
        t('Filter ', '滤波器 ') + join(d.b.map((row) => row.join(', '))),
        t('First column ', '起始列 ') + d.accent,
        t('Output ', '输出 ') + val(d.value),
      ]);
    case 'shape':
      return join([
        'A ' + d.a + ' × ' + d.b,
        'B ' + d.c + ' × ' + d.d,
        show ? (d.b === d.c ? d.a + ' × ' + d.d : d.b + ' ≠ ' + d.c) : '?',
      ]);
    case 'steps':
      return join(
        d.values.map((v, i) => String(i === d.active ? marked(i + 1) : i + 1) + ' ' + val(v)),
      );
    case 'bag':
      return join([
        t('Red ', '红 ') + d.red,
        t('Blue ', '蓝 ') + d.blue,
        t('Green ', '绿 ') + d.green,
        ...(show && d.without ? [t('Red excluded', '排除红球')] : []),
      ]);
  }
}

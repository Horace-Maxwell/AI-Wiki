import { memo, useMemo } from 'react';
import { renderToString } from 'katex';

/** Authored LaTeX and finite numeric substitutions only. Retain the MathML
 * and TeX annotation when a variable changes. Never take raw learner input. */
export default memo(function Formula({ tex, display = false }: { tex: string; display?: boolean }) {
  const html = useMemo(
    () =>
      renderToString(tex, {
        throwOnError: true,
        trust: false,
        maxExpand: 300,
        maxSize: 15,
        displayMode: display,
        output: 'htmlAndMathml',
        strict: 'error',
      }),
    [tex, display],
  );
  return (
    <span
      className={display ? 'live-tex live-display' : 'live-tex'}
      dangerouslySetInnerHTML={{ __html: html }}
    />
  );
});
export function texNumber(n: number, digits = 6, group = false) {
  if (!Number.isFinite(n)) throw Error('Expected a finite number');
  const value = Number(n.toFixed(digits));
  const pretty = String(value).replace(
    /e([+-]?\d+)$/,
    (_, exp) => '\\times 10^{' + Number(exp) + '}',
  );
  return group && value < 0 ? '(' + pretty + ')' : pretty;
}

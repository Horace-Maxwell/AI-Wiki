import { memo, useMemo } from 'react';
import { renderToString } from 'katex';

/** Keep a nonzero, very small probability visible. Round only the readout. */
export function texRounded(n: number, digits = 3, group = false) {
  if (n !== 0 && Math.abs(n) < 10 ** -digits) {
    const [base, exp] = n.toExponential(2).split('e');
    const s = Number(base) + '\\times10^{' + Number(exp) + '}';
    return group && n < 0 ? '(' + s + ')' : s;
  }
  return texNumber(n, digits, group);
}
export function texProbability(n: number, digits = 3) {
  if (n < 0 || n > 1) throw Error('Expected a probability');
  if (n < 1 && Number(n.toFixed(digits)) === 1) return '1-' + texRounded(1 - n, digits);
  return texRounded(n, digits);
}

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

import type { Sign } from './notation';

/** Optional visual cue. Use only the HTML paint layer, leaving the
 * accessible MathML, source annotations, links and glyph metrics intact.
 * A missing glyph match must never change the underlying calculation. */
const glyph: Partial<Record<Sign, string[]>> = {
  independent: ['⊥'],
  repeated: ['∗'],
  unify: ['≐'],
  identified: ['≡'],
  times: ['×'],
  dot: ['⋅', '·'],
  limit: ['lim'],
  sine: ['sin'],
  cosine: ['cos'],
  tanh: ['tanh'],
  implication: ['⇒', '⟹'],
  arrow: ['→', '⟶'],
  timescale: ['O'],
  brackets: ['[', ']'],
  equality: ['='],
  conjunction: ['⋀', '∧'],
  transpose: ['⊤'],
  partial: ['∂'],
  gradient: ['∇'],
  sum: ['∑'],
  product: ['∏'],
  integral: ['∫', '∬', '∭'],
  logarithm: ['ln', 'log'],
  exponential: ['exp'],
  softmax: ['softmax'],
  expectation: ['E'],
  variance: ['Var', 'var'],
  probability: ['Pr'],
  given: ['∣', '|'],
  norm: ['∥', '‖'],
  pairwise: ['⊙'],
  belongs: ['∈'],
  real: ['R'],
  intersection: ['∩'],
  union: ['∪'],
  subset: ['⊆'],
  forall: ['∀'],
  exists: ['∃'],
  negate: ['¬'],
  both: ['∧'],
  either: ['∨'],
  equivalent: ['⇔', '⟺'],
  less: ['≤', '⩽'],
  more: ['≥', '⩾'],
  approx: ['≈'],
  update: ['←'],
  abs: ['∣', '|'],
  floor: ['⌊', '⌋'],
  ceil: ['⌈', '⌉'],
  maximum: ['max'],
  minimum: ['min'],
  argmax: ['argmax', 'arg', 'max'],
  argmin: ['argmin', 'arg', 'min'],
};
export function markSign(root: HTMLElement, key?: Sign) {
  const paint = root.querySelectorAll<HTMLElement>('.katex-html');
  let first: HTMLElement | undefined;
  for (const group of paint) {
    for (const old of group.querySelectorAll('.mr-mark')) old.classList.remove('mr-mark');
    if (!key) continue;
    const mark = (e: Element) => {
      e.classList.add('mr-mark');
      first ??= e as HTMLElement;
    };
    if (key === 'labelled') {
      group.querySelectorAll('.x-arrow .hide-tail').forEach(mark);
      continue;
    }
    if (key === 'matrix' || key === 'array') {
      for (const node of group.querySelectorAll('.mtable')) mark(node);
      continue;
    }
    if (key === 'choose') {
      for (const frac of group.querySelectorAll('.mfrac'))
        if (!frac.querySelector('.frac-line')) mark(frac);
      continue;
    }
    if (key === 'fraction' || key === 'root') {
      group
        .querySelectorAll(key === 'fraction' ? '.mfrac .frac-line' : '.sqrt .hide-tail')
        .forEach(mark);
      continue;
    }
    if (key === 'hat') {
      // In the locked KaTeX build wide accents are SVGs. Distinguish
      // hats from a tilde or an arrow in the same expression.
      for (const cap of group.querySelectorAll('.accent .svg-align svg')) {
        if (/^0 0 (?:1062 239|2364 (?:300|360|420))$/.test(cap.getAttribute('viewBox') ?? ''))
          mark(cap.parentElement!);
      }
      for (const head of group.querySelectorAll('.accent .accent-body'))
        if (head.textContent === '^') mark(head);
      continue;
    }
    if (key === 'index' || key === 'power') {
      // In KaTeX, a subscript occupies the first row of a two-row vlist.
      // A superscript is the last item. Skip operator limits and dimensions.
      if (key === 'index') {
        for (const below of group.querySelectorAll(
          ':is(.mop.op-limits,.munder) > .vlist-t2 > .vlist-r:first-child > .vlist > :first-child > .sizing',
        )) {
          if (below.textContent?.trim()) mark(below);
        }
      }
      for (const part of group.querySelectorAll('.msupsub')) {
        if (
          key === 'power' &&
          ['∫', '∏', '∑', '∬', '∭', '⋀', '⋁', '⋃', '⋂'].includes(
            part.previousElementSibling?.textContent ?? '',
          )
        )
          continue;
        const table = part.firstElementChild;
        const firstLine = table?.querySelector(':scope > .vlist-r > .vlist');
        if (!firstLine || !table) continue;
        const low = table.classList.contains('vlist-t2');
        if (key === 'index' && low) {
          const sub = firstLine.firstElementChild?.lastElementChild;
          if (sub) mark(sub);
        }
        if (key === 'power' && (!low || firstLine.childElementCount > 1)) {
          if (part.previousElementSibling?.classList.contains('mathbb')) continue;
          const sup = firstLine.lastElementChild?.lastElementChild;
          if (sup && /^[1-9]\d*$/.test(sup.textContent || '')) mark(sup);
        }
      }
      continue;
    }
    if (key === 'unequal') {
      for (const rel of group.querySelectorAll('.mrel')) {
        if (rel.textContent?.includes('\ue020') && rel.textContent.includes('=')) mark(rel);
      }
      continue;
    }
    if (key === 'norm' || key === 'abs') {
      const width = key === 'norm' ? '0.556em' : '0.333em';
      for (const line of group.querySelectorAll('.delimsizing svg'))
        if (line.getAttribute('width') === width) mark(line.parentElement!);
    }
    const matches = glyph[key];
    if (!matches) continue;
    for (const el of group.querySelectorAll('span')) {
      const str = el.textContent ?? '';
      if (
        !matches.includes(str) &&
        // KaTeX can combine a bar and the adjacent parenthesis into a single delimiter.
        !(
          key === 'abs' &&
          ((el.classList.contains('mopen') && /^[|∣]\(+$/.test(str)) ||
            (el.classList.contains('mclose') && /^\)+[|∣]$/.test(str)))
        ) &&
        !(key === 'transpose' && /^[′]+⊤$/.test(str)) &&
        !(key === 'negate' && str.startsWith('¬') && str.length <= 3)
      )
        continue;
      if ((key === 'real' || key === 'expectation') && !el.classList.contains('mathbb')) continue;
      if ((key === 'transpose' || key === 'repeated') && !el.closest('.msupsub')) continue;
      if (el.closest('.mtext')) continue;
      if (el.childElementCount && !el.classList.contains('mop')) continue;
      if (!el.parentElement?.closest('.mr-mark')) mark(el);
    }
  }
  // Only pan the equation itself. The reader might be inside a dialog.
  const box =
    first?.closest<HTMLElement>('.map-equation,.proof-eq') ??
    first?.closest<HTMLElement>('.katex-display,.live-tex');
  if (!box || !first || box.scrollWidth <= box.clientWidth + 1) return;
  const viewport = box.getBoundingClientRect(),
    token = first.getBoundingClientRect();
  if (token.left < viewport.left + 4 || token.right > viewport.right - 4)
    box.scrollLeft += (token.left + token.right - viewport.left - viewport.right) / 2;
}

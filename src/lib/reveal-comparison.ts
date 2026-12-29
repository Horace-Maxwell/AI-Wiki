/** Reveal an exercise comparison in one viewport when it fits. The site
 * puts its selectors below the bars and the portable reader puts them above.
 * Measure after selection because the new labels can wrap to another line. */
export function revealComparison(figure: HTMLElement) {
  const first = figure.querySelector('select');
  if (!first) return;
  first.focus({ preventScroll: true });

  const nav = figure.closest('.paper')?.querySelector('.paper-nav');
  const top = Math.max(0, nav?.getBoundingClientRect().bottom ?? 0);
  const bottom = document.documentElement.clientHeight;
  if (bottom <= top) {
    first.scrollIntoView({ block: 'center', behavior: 'instant' });
    return;
  }

  const title = figure.querySelector('figcaption h3');
  const controls = figure.querySelector('.proof-compare, .compare-select') ?? first;
  const result = figure.querySelector('.proof-reason, #difference') ?? controls;
  const bars = figure.querySelector('.proof-bars, .bands') ?? controls;
  const selected = figure.querySelectorAll(
    '.proof-bars [data-ref="true"], .proof-bars [aria-pressed="true"], [data-band][data-pick="base"], [data-band][data-pick="other"]',
  );

  // Prefer a complete picture. On a very short screen keep keyboard
  // focus visible even when the rows will need a little scrolling.
  for (const group of [
    [figure],
    ...(title ? [[title, bars, controls, result]] : []),
    [bars, controls, result],
    [...selected, controls, result],
    [...selected, controls],
    [controls, result],
    [controls],
    [first],
  ]) {
    const bounds = group.map((el) => el.getBoundingClientRect());
    const start = Math.min(...bounds.map((r) => r.top));
    const end = Math.max(...bounds.map((r) => r.bottom));
    // Leave a little room around an entire card. In a tight viewport the
    // two selected rows and the arithmetic take priority over that space.
    const margin = group[0] === figure || group[0] === title ? 12 : 5;
    if (end - start > bottom - top - 2 * margin && group[0] !== first) continue;
    const offset = (start + end - top - bottom) / 2;
    window.scrollBy({ top: offset, behavior: 'instant' });
    break;
  }
}

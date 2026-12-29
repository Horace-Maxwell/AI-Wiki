/** Work only in the KaTeX paint layer. No TeX parsing from the reader,
 * replacements in MathML, IDs in the formula or estimates of what x means. */
export function installPaperKey(container: HTMLElement, display: HTMLElement) {
  const root = container.querySelector<HTMLDetailsElement>('details.variable-key');
  if (!root) return;
  const group = root.querySelector<HTMLElement>('.key-choices')!;
  const buttons = [...group.querySelectorAll('button')];
  const entries = [...root.querySelectorAll<HTMLElement>('dl > div')];
  const all = entries.length;
  const paint = display.querySelector<HTMLElement>('.katex-html');
  if (!paint || all + 1 !== buttons.length) return;
  const leaves = [...paint.querySelectorAll<HTMLElement>('.mord')].filter(
    (v) => !v.childElementCount && !v.closest('.mtext'),
  );
  const pair = new Set(['TP', 'TN', 'FP', 'FN']);
  const taken = new Set<HTMLElement>();
  const groups = new Map<string, HTMLElement[]>();
  // TP in a confusion matrix is one label. Its P must not light up as the
  // projection P on the preceding line of the FCN paper.
  for (const a of leaves) {
    if (!['T', 'F'].includes(a.textContent || '')) continue;
    const next = a.nextElementSibling;
    const b = next?.firstElementChild ?? next;
    if (!(b instanceof HTMLElement) || !b.matches('.mord') || b.childElementCount) continue;
    const name = a.textContent! + b.textContent!;
    if (!pair.has(name) || !buttons.some((c) => c.dataset.glyph === name)) continue;
    const pieces = groups.get(name) ?? [];
    pieces.push(a, b);
    groups.set(name, pieces);
    taken.add(a);
    taken.add(b);
  }
  const matches = entries.map((_, i) => {
    const name = buttons[i]!.dataset.glyph!;
    if (groups.has(name)) return groups.get(name)!;
    const same = leaves.filter(
      (v) => !taken.has(v) && (v.textContent === name || v.textContent === '/' + name),
    );
    // Prefer the main variable over a same-letter index. Some symbols,
    // e.g. the count c in pass@k, occur only inside another expression.
    const main = same.filter((v) => !v.classList.contains('mtight'));
    return main.length ? main : same;
  });
  let active = 0;
  const lookup = new Map<HTMLElement, number>();
  for (const [i, set] of matches.entries()) for (const el of set) lookup.set(el, i);
  const render = (move: boolean) => {
    for (const [i, btn] of buttons.entries())
      btn.setAttribute('aria-pressed', String(i === active));
    entries.forEach((block, i) => {
      block.hidden = active !== all && i !== active;
    });
    for (const [part, i] of lookup) part.classList.toggle('key-lit', root.open && i === active);
    if (!root.open || !move) return;
    if (active === all) {
      display.scrollLeft = 0;
      return;
    }
    if (display.clientWidth >= display.scrollWidth - 1) return;
    const edge = display.getBoundingClientRect();
    const positions = matches[active]!.map((v) => v.getBoundingClientRect());
    if (
      !positions.length ||
      positions.some((b) => b.left > edge.left + 6 && b.right < edge.right - 6)
    )
      return;
    const b = positions[0]!;
    display.scrollLeft += (b.left + b.right - edge.left - edge.right) / 2;
  };
  const choose = (i: number) => {
    const hits = matches[i];
    if (hits?.length) {
      const rows = hits
        .map((v) => v.closest<HTMLElement>('[data-equation-line]'))
        .filter((v): v is HTMLElement => !!v);
      if (rows.length && !rows.some((v) => v.classList.contains('proof-selected'))) {
        const controls = container.querySelectorAll<HTMLButtonElement>(
          '[data-line-controls] button',
        );
        // Keep the chosen all-lines view. Otherwise show the first line
        // that actually contains the requested term.
        if (
          controls.length &&
          controls[controls.length - 1]!.getAttribute('aria-pressed') !== 'true'
        )
          controls[Number(rows[0]!.dataset.equationLine) - 1]?.click();
      }
    }
    active = i;
    if (!root.open) root.open = true;
    render(true);
  };
  buttons.forEach((btn, i) => btn.addEventListener('click', () => choose(i)));
  group.addEventListener('keydown', (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const i = buttons.indexOf(e.target as HTMLButtonElement);
    if (i < 0) return;
    const next = (
      {
        ArrowRight: (i + 1) % buttons.length,
        ArrowLeft: (i + all) % buttons.length,
        Home: 0,
        End: all,
      } as Record<string, number>
    )[e.key];
    if (next === undefined) return;
    e.preventDefault();
    buttons[next]!.focus({ preventScroll: true });
    choose(next);
  });
  const summary = root.querySelector('summary')!;
  root.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape' || !root.open) return;
    e.preventDefault();
    e.stopPropagation();
    root.open = false;
    summary.focus({ preventScroll: true });
  });
  root.addEventListener('toggle', () => render(root.open));
  for (const [part, i] of lookup) {
    part.classList.add('key-glyph');
    part.addEventListener('click', (event) => {
      if (window.getSelection()?.isCollapsed === false) return;
      // A hit on a specific line takes priority when the glyph repeats.
      event.stopPropagation();
      const row = part.closest<HTMLElement>('[data-equation-line]');
      if (row)
        container
          .querySelectorAll<HTMLButtonElement>('[data-line-controls] button')
          [Number(row.dataset.equationLine) - 1]?.click();
      choose(i);
    });
  }
  group.hidden = false;
  render(false);
}

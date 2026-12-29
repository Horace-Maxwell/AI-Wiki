import { attachSymbols } from './notation-control';
import { installPaperKey } from './paper-key';
import { scrollEquation } from './formula-outline';

/** Scope this to the analysis, not the numerical example. The original MathML
 * stays readable. If the typesetter's structure changes, the text still works. */
export function installPaperEquation(root: HTMLElement) {
  const formula = root.querySelector<HTMLElement>('.proof-eq')!;
  const holder = root.querySelector<HTMLElement>('#paper-notation')!;
  const tex = formula.querySelector('annotation[encoding="application/x-tex"]')?.textContent;
  if (!tex) return;
  const zh = document.documentElement.lang.startsWith('zh');
  attachSymbols(holder, tex, zh, zh ? '论文公式' : 'Paper equation', 'proof-symbols', formula);
  const hint = root.querySelector<HTMLElement>('#paper-pan')!;
  watchEquation(formula, hint);
  installMathFocus(root, formula);
  installPaperKey(root, formula);
  const share = root.querySelector<HTMLButtonElement>('[data-copy-equation]')!;
  const label = share.textContent;
  const source = root.querySelector<HTMLElement>('.proof-source code')!;
  let timer: number;
  share.hidden = false;
  share.addEventListener('click', async () => {
    clearTimeout(timer);
    try {
      await navigator.clipboard.writeText(source.textContent!);
      share.textContent = zh ? '已复制' : 'Copied';
    } catch {
      source.focus({ preventScroll: true });
      const range = document.createRange(),
        sel = getSelection();
      range.selectNodeContents(source);
      sel?.removeAllRanges();
      sel?.addRange(range);
      share.textContent = zh ? '请按 Ctrl+C 或 ⌘C' : 'Use Ctrl+C or ⌘C';
    }
    timer = window.setTimeout(() => {
      share.textContent = label;
    }, 3200);
  });
  const disclosure = root.querySelector<HTMLDetailsElement>('.proof-source')!;
  disclosure.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && disclosure.open) {
      e.preventDefault();
      disclosure.open = false;
      disclosure.querySelector('summary')?.focus();
    }
  });
  const notes = [...root.querySelectorAll<HTMLElement>('[data-equation-note]')];
  const controls = root.querySelector<HTMLElement>('[data-line-controls]');
  if (!controls || notes.length < 2) return;
  const buttons = [...controls.querySelectorAll<HTMLButtonElement>('button')];
  const first = formula.querySelector<HTMLElement>('.katex-html .mtable');
  const columns = first
    ? [
        ...first.querySelectorAll<HTMLElement>(
          ':scope > [class^="col-align-"] > .vlist-t > .vlist-r:first-child > .vlist',
        ),
      ]
    : [];
  const lines = notes.map((_, i) =>
    columns.flatMap((column) => {
      const row = column.children.length === notes.length ? column.children[i] : undefined;
      return row instanceof HTMLElement ? [row] : [];
    }),
  );
  function select(n: number, user = true) {
    const all = n === notes.length;
    notes.forEach((note, i) => {
      note.hidden = i !== n && !all;
      lines[i]?.forEach((row) => row.classList.toggle('proof-selected', i === n));
    });
    buttons.forEach((button, i) => button.setAttribute('aria-pressed', String(i === n)));
    root.dataset.readingLine = String(n + 1);
    if (all && user) formula.scrollLeft = 0;
    if (!all && formula.scrollWidth > formula.clientWidth) {
      const part = lines[n]?.find((span) => span.textContent?.replace(/\s|\u200b/g, ''));
      if (part) {
        const x = part.getBoundingClientRect().left - formula.getBoundingClientRect().left;
        if (x < 0 || x > formula.clientWidth * 0.56 || (n === 0 && user))
          formula.scrollLeft += x - 12;
      }
    }
  }
  buttons.forEach((btn, n) => btn.addEventListener('click', () => select(n)));
  controls.addEventListener('keydown', (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const i = buttons.indexOf(e.target as HTMLButtonElement);
    if (i === -1) return;
    const next = (
      {
        ArrowRight: (i + 1) % buttons.length,
        ArrowLeft: (i + buttons.length - 1) % buttons.length,
        Home: 0,
        End: buttons.length - 1,
      } as Record<string, number>
    )[e.key];
    if (next === undefined) return;
    e.preventDefault();
    buttons[next]?.focus({ preventScroll: true });
    select(next);
  });
  for (const [i, column] of lines.entries())
    for (const part of column) {
      part.dataset.equationLine = String(i + 1);
      part.addEventListener('click', () => {
        if (getSelection()?.isCollapsed !== false) select(i);
      });
    }
  controls.hidden = false;
  select(0, false);
}

function watchEquation(formula: HTMLElement, hint: HTMLElement) {
  function measure() {
    const wide = formula.scrollWidth > formula.clientWidth + 1;
    hint.hidden = !wide;
    if (wide) {
      formula.tabIndex = 0;
      formula.setAttribute('aria-describedby', hint.id);
    } else {
      formula.removeAttribute('tabindex');
      formula.removeAttribute('aria-describedby');
    }
  }
  // The hint changes the slot and body height. Defer its update until
  // after ResizeObserver has delivered all changes in this layout pass.
  let frame = 0;
  const observer = new ResizeObserver(() => {
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(measure);
  });
  observer.observe(formula);
  observer.observe(formula.querySelector('.katex-display')!);
  document.fonts.ready.then(measure);
  formula.addEventListener('keydown', scrollEquation);
}

/** The second equation is in a native disclosure below the paper. Let a
 * keyboard reader inspect it without changing the main formula's focus. */
export function installStepAnswer(root: HTMLDetailsElement) {
  const formula = root.querySelector<HTMLElement>('.seq-math');
  const tex = formula?.querySelector('annotation[encoding="application/x-tex"]')?.textContent;
  if (!formula || !tex) return;
  const zh = document.documentElement.lang.startsWith('zh');
  const holder = root.querySelector<HTMLElement>('#seq-notation')!;
  const enable = () => {
    if (!root.open) return;
    root.removeEventListener('toggle', enable);
    attachSymbols(
      holder,
      tex,
      zh,
      zh ? '解答公式' : 'Worked answer equation',
      'seq-signs',
      formula,
    );
    watchEquation(formula, root.querySelector<HTMLElement>('#seq-pan')!);
  };
  root.addEventListener('toggle', enable);
  enable();
}

/** Move the typeset node into the native modal. The TeX, current line, symbol
 * controls and keyboard handlers remain a single instance in the document. */
function installMathFocus(root: HTMLElement, formula: HTMLElement) {
  const panel = root.parentElement!;
  const open = panel.querySelector<HTMLButtonElement>('.paper-math-open');
  const dialog = panel.querySelector<HTMLDialogElement>('.paper-math');
  if (!open || !dialog || !dialog.showModal) return;
  const slot = dialog.querySelector<HTMLElement>('[data-full-equation]')!;
  const close = dialog.querySelector<HTMLButtonElement>('[data-dismiss]')!;
  const fit = dialog.querySelector<HTMLButtonElement>('[data-fit]')!;
  const smaller = dialog.querySelector<HTMLButtonElement>('[data-smaller]')!;
  const larger = dialog.querySelector<HTMLButtonElement>('[data-larger]')!;
  const value = dialog.querySelector<HTMLOutputElement>('output')!;
  const math = formula.querySelector<HTMLElement>('.katex-html')!;
  const article = panel.closest<HTMLElement>('.research-guide')!;
  const work = article.querySelector<HTMLElement>('[data-walk]')!;
  const target = dialog.querySelector<HTMLParagraphElement>('.paper-math-walk p')!;
  const space = document.createElement('div');
  space.setAttribute('aria-hidden', 'true');
  space.className = 'paper-math-space';
  let active = false,
    auto = true,
    saved = 0,
    anchor = 0,
    zoom = 100,
    base = 20;
  const minimum = 14,
    maximum = 48;
  function render(size: number, center = false) {
    const oldWidth = Math.max(1, formula.scrollWidth);
    const mid = (formula.scrollLeft + formula.clientWidth / 2) / oldWidth;
    const px = Math.min(maximum, Math.max(minimum, size));
    formula.style.fontSize = px + 'px';
    zoom = (100 * px) / base;
    value.value = Math.round(zoom) + '%';
    fit.setAttribute('aria-pressed', String(auto));
    smaller.disabled = px <= minimum;
    larger.disabled = px >= maximum;
    formula.scrollLeft = center
      ? 0
      : Math.max(0, mid * formula.scrollWidth - formula.clientWidth / 2);
  }
  function resize() {
    if (!dialog?.open || !auto || !formula.clientWidth) return;
    // At a known size, measure the typeset span itself (no wrapper min-width).
    formula.style.fontSize = base + 'px';
    const width = math.getBoundingClientRect().width;
    if (!width) return;
    const down = (size: number) => Math.floor(10 * size) / 10;
    render(Math.min(32, down((base * (formula.clientWidth - 18)) / width)), true);
    // The ink bounds of a raised index or a radical can extend past the
    // measured KaTeX span. Check the laid-out scroll area as well. Stop at
    // the reading floor, where horizontal scrolling is intentional.
    for (let i = 0; i < 3; i++) {
      const available = formula.clientWidth;
      const used = formula.scrollWidth;
      const size = parseFloat(formula.style.fontSize);
      if (!available || used <= available + 1 || size <= minimum) break;
      render(down((size * (available - 2)) / used), true);
    }
  }
  // A vertical scrollbar can narrow the body without changing the header.
  // Watch the actual equation slot, filtering out height-only changes.
  let fitToken = 0,
    lastWidth = 0;
  const observer = new ResizeObserver(([entry]) => {
    if (!entry || !dialog.open || !auto || !entry.contentRect.width) return;
    const width = entry.contentRect.width;
    if (width === lastWidth) return;
    lastWidth = width;
    cancelAnimationFrame(fitToken);
    fitToken = requestAnimationFrame(resize);
  });
  const adjust = (ratio: number) => {
    auto = false;
    render(((zoom * base) / 100) * ratio);
  };
  smaller.addEventListener('click', () => adjust(0.8));
  larger.addEventListener('click', () => adjust(1.25));
  fit.addEventListener('click', () => {
    auto = true;
    resize();
  });
  open.hidden = false;
  open.addEventListener('click', () => {
    if (active) return;
    active = true;
    saved = formula.scrollLeft;
    anchor = formula.getBoundingClientRect().top;
    base = parseFloat(getComputedStyle(formula).fontSize);
    space.style.height = root.getBoundingClientRect().height + 'px';
    root.before(space);
    slot.append(root);
    target.textContent = work.textContent;
    auto = true;
    dialog.showModal();
    dialog.scrollTop = 0;
    dialog.querySelector('.paper-math-body')!.scrollTop = 0;
    resize();
    observer.observe(slot);
    document.fonts.ready.then(resize);
    close.focus({ preventScroll: true });
  });
  // Native focus restoration happens before the queued close event. Put
  // the live formula back in the same task, including on keyboard dismissal.
  // A width change can reflow the entire article above the equation.
  const restore = () => {
    if (!active || dialog.open) return;
    active = false;
    observer.disconnect();
    cancelAnimationFrame(fitToken);
    lastWidth = 0;
    formula.style.removeProperty('font-size');
    space.replaceWith(root);
    target.replaceChildren();
    formula.scrollLeft = saved;
    open.focus({ preventScroll: true });
    const nav = article.closest('.paper')?.querySelector('.paper-nav');
    const top = Math.max(0, nav?.getBoundingClientRect().bottom ?? 0) + 12;
    const rect = formula.getBoundingClientRect();
    const button = open.getBoundingClientRect();
    // Preserve the prior offset when possible. Keep both the equation
    // and the keyboard target in view if they still fit together.
    const last = button.bottom - rect.top;
    const bottom = innerHeight - 12;
    const available = bottom - top;
    const height = last <= available ? last : rect.height;
    const desired = Math.max(top, Math.min(anchor, bottom - height));
    if (Math.abs(rect.top - desired) > 1)
      window.scrollBy({ top: rect.top - desired, behavior: 'instant' });
  };
  const dismiss = () => {
    dialog.close();
    restore();
  };
  close.addEventListener('click', dismiss);
  dialog.addEventListener('cancel', (event) => {
    event.preventDefault();
    dismiss();
  });
  dialog.addEventListener('click', (e) => {
    if (e.target !== dialog) return;
    const b = dialog.getBoundingClientRect();
    if (e.clientX < b.left || e.clientX > b.right || e.clientY < b.top || e.clientY > b.bottom)
      dismiss();
  });
  dialog.addEventListener('close', restore);
}

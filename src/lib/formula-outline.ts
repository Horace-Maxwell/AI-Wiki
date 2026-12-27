// WebKit does not always scroll a focused overflow container with arrow keys.
export function scrollEquation(event: KeyboardEvent) {
  if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey || event.defaultPrevented)
    return;
  if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
  const el = event.currentTarget as HTMLElement;
  if (event.target !== el || el.scrollWidth <= el.clientWidth + 1) return;
  event.preventDefault();
  const step = Math.max(32, Math.round(el.clientWidth / 4));
  el.scrollLeft += event.key === 'ArrowRight' ? step : -step;
}

/** Link the article’s own display math to a compact, on-demand equation list.
 * Clone the already typeset lines only while the list is in use. */
export function formulaIndex(dialog: HTMLDialogElement, lines: HTMLElement[], zh: boolean) {
  const open = document.querySelector<HTMLAnchorElement>('[data-formula-open]')!;
  const rows = dialog.querySelector<HTMLElement>('[data-formula-rows]')!;
  const template = dialog.querySelector<HTMLTemplateElement>('[data-formula-row]')!;
  const all = dialog.querySelector<HTMLButtonElement>('[data-formula-all]')!;
  const fallback = dialog.querySelector<HTMLTextAreaElement>('.formula-fallback')!;
  const papers = lines.map((line) => line.closest<HTMLElement>('.equation-paper')!);
  const tex = papers.map((p) => p.querySelector('code')!.textContent!);
  const copyLabel = (button: HTMLButtonElement, value: () => string, area: HTMLTextAreaElement) => {
    const label = button.querySelector('span')!;
    const normal = label.textContent;
    let timeout: number;
    button.addEventListener('click', async () => {
      button.focus({ preventScroll: true });
      const text = value();
      clearTimeout(timeout);
      area.hidden = true;
      delete button.dataset.copied;
      try {
        await navigator.clipboard.writeText(text);
        label.textContent = zh ? '已复制' : 'Copied';
        button.dataset.copied = '';
      } catch {
        area.hidden = false;
        area.value = text;
        area.focus({ preventScroll: true });
        area.select();
        label.textContent = zh ? '已选中，请手动复制' : 'Selected. Copy manually.';
      }
      timeout = window.setTimeout(() => {
        label.textContent = normal;
        delete button.dataset.copied;
      }, 2400);
    });
  };
  for (const [i, sheet] of papers.entries()) {
    const area = fallback.cloneNode() as HTMLTextAreaElement;
    const share = sheet.querySelector<HTMLButtonElement>('.formula-share')!;
    const source = sheet.querySelector<HTMLElement>('.equation-source')!;
    source.append(area);
    copyLabel(
      share,
      () => {
        const url = new URL(location.pathname, location.origin);
        url.hash = lines[i]!.id;
        return url.href;
      },
      area,
    );
    sheet.querySelector('.equation-toggle')!.addEventListener('click', () => {
      area.hidden = true;
    });
  }
  copyLabel(all, () => tex.map((s) => '$$\n' + s + '\n$$').join('\n\n'), fallback);
  const size = new ResizeObserver((entries) => {
    for (const { target } of entries) {
      const node = target as HTMLElement;
      const wide = node.scrollWidth > node.clientWidth + 1;
      const hint = node.nextElementSibling as HTMLElement;
      hint.hidden = !wide;
      node.tabIndex = wide ? 0 : -1;
      if (wide) node.setAttribute('aria-describedby', hint.id);
      else node.removeAttribute('aria-describedby');
    }
  });
  function fill() {
    const headings = [...document.querySelectorAll<HTMLElement>('.article-prose h2[id]')];
    const content = document.createDocumentFragment();
    lines.forEach((line, i) => {
      const title = headings
        .filter((h) => !!(h.compareDocumentPosition(line) & Node.DOCUMENT_POSITION_FOLLOWING))
        .at(-1);
      const section = template.content.firstElementChild!.cloneNode(true) as HTMLElement;
      const link = section.querySelector<HTMLAnchorElement>('[data-formula-target]')!;
      link.href = '#' + line.id;
      link.querySelector('span')!.textContent =
        '(' + (i + 1) + ')' + (title ? '   ' + title.textContent : '');
      const preview = section.querySelector<HTMLElement>('[data-formula-preview]')!;
      // Keep the MathML, avoid duplicate DOM IDs and avoid affecting the count of displayed equations.
      const math = line.querySelector<HTMLElement>('.katex')!.cloneNode(true) as HTMLElement;
      for (const child of math.querySelectorAll('[id]')) child.removeAttribute('id');
      for (const mark of math.querySelectorAll('.mr-mark')) mark.classList.remove('mr-mark');
      preview.append(math);
      const hint = document.createElement('p');
      hint.className = 'formula-hint';
      hint.hidden = true;
      hint.id = 'formula-hint-' + (i + 1);
      hint.textContent = zh
        ? '↔ 左右滑动或用方向键查看整行'
        : '↔ Scroll or use arrow keys to see the full line';
      preview.after(hint);
      preview.addEventListener('keydown', scrollEquation);
      size.observe(preview);
      link.addEventListener('click', (event) => {
        if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey || event.button !== 0)
          return;
        event.preventDefault();
        dialog.close();
        if (location.hash !== link.hash) location.hash = link.hash;
        line.focus({ preventScroll: true });
        line.scrollIntoView({ block: 'center' });
      });
      content.append(section);
    });
    rows.replaceChildren(content);
  }
  open.setAttribute('aria-haspopup', 'dialog');
  open.setAttribute('aria-controls', dialog.id);
  open.addEventListener('click', (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey || e.shiftKey || e.button !== 0) return;
    e.preventDefault();
    size.disconnect();
    fill();
    fallback.hidden = true;
    dialog.showModal();
    rows.scrollTop = 0;
  });
  dialog.addEventListener('close', () => {
    if (!dialog.open) {
      size.disconnect();
      rows.replaceChildren();
    }
  });
  dialog.querySelector('[data-formula-close]')!.addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', (e) => {
    if (e.target !== dialog) return;
    const b = dialog.getBoundingClientRect();
    if (e.clientX < b.left || e.clientX > b.right || e.clientY < b.top || e.clientY > b.bottom)
      dialog.close();
  });
}

/** Local filters for long, pre-rendered reading lists. Only supported parameters
 * are restored. Both languages share the ids and search the same bilingual text. */
export const normalize = (s: string) =>
  s
    .normalize('NFKC')
    .toLowerCase()
    .replace(/[\u2010-\u2015−]/g, '-')
    .replace(/\s+/gu, ' ')
    .trim();
export function browse(
  root: HTMLElement,
  match: (e: HTMLElement, fields: Record<string, string>) => boolean,
  label: (count: number) => string,
  onResults?: (rows: HTMLElement[]) => void,
) {
  const form = root.querySelector<HTMLFormElement>('[data-filters]')!;
  const controls = [
    ...form.querySelectorAll<HTMLInputElement | HTMLSelectElement>('input[name],select[name]'),
  ];
  const rows = [...root.querySelectorAll<HTMLElement>('[data-result]')];
  const db = rows.map((row) => normalize(row.dataset.index || ''));
  const count = root.querySelector<HTMLElement>('[data-count]')!;
  const empty = root.querySelector<HTMLElement>('[data-empty]')!;
  const reset = root.querySelector<HTMLButtonElement>('[data-reset]')!;
  const query = form.querySelector<HTMLInputElement>('[name=q]')!;
  const params = () => Object.fromEntries(controls.map((c) => [c.name, c.value.trim()]));
  const active = () => Object.values(params()).some(Boolean);
  function write(removeHash: boolean) {
    const url = new URL(location.href);
    for (const [name, value] of Object.entries(params())) {
      if (value) url.searchParams.set(name, value);
      else url.searchParams.delete(name);
    }
    if (removeHash) url.hash = '';
    if (url.href !== location.href) history.replaceState(history.state, '', url);
  }
  function show() {
    const entries = params();
    const words = normalize(entries.q || '')
      .split(' ')
      .filter(Boolean);
    const visible = rows.filter((row, i) => {
      const included = match(row, entries) && words.every((w) => db[i]!.includes(w));
      if (row.hidden === included) row.hidden = !included;
      return included;
    });
    count.textContent = label(visible.length);
    empty.hidden = visible.length !== 0;
    reset.disabled = !active();
    root.toggleAttribute('data-filtered', active());
    onResults?.(visible);
  }
  function clear(updateAddress = false) {
    for (const c of controls) c.value = '';
    if (updateAddress) write(true);
    show();
  }
  function restore() {
    const url = new URL(location.href);
    for (const c of controls) {
      const candidate = url.searchParams.get(c.name) ?? '';
      c.value =
        c instanceof HTMLSelectElement
          ? ([...c.options].find((o) => o.value === candidate)?.value ?? '')
          : candidate.slice(0, 160);
    }
    show();
    const target = document.getElementById(location.hash.slice(1));
    if (target && root.contains(target) && target.closest('[hidden]')) {
      clear();
      write(false);
      target.scrollIntoView({ block: 'start', behavior: 'instant' });
    }
  }
  function update() {
    write(true);
    show();
  }
  for (const control of controls)
    control.addEventListener(control === query ? 'input' : 'change', update);
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    update();
    rows
      .find((row) => !row.hidden)
      ?.querySelector<HTMLElement>('h2 a,h3 a')
      ?.focus();
  });
  form.addEventListener('reset', (e) => {
    e.preventDefault();
    clear(true);
    query.focus({ preventScroll: true });
  });
  root.querySelector('[data-empty-reset]')?.addEventListener('click', () => form.reset());
  window.addEventListener('popstate', restore);
  window.addEventListener('pageshow', (event) => {
    if (event.persisted) restore();
  });
  restore();
  return { restore, update, clear, write, rows };
}

/** Copy a clean permalink even when the visible list has temporary filters. */
export function permalinkButtons(root: HTMLElement, zh: boolean) {
  const info = root.querySelector<HTMLElement>('[data-copy-status]')!;
  const manual = root.querySelector<HTMLInputElement>('[data-manual-link]')!;
  let timer = 0,
    serial = 0;
  root.addEventListener('click', async (event) => {
    const target = event.target;
    if (!(target instanceof Element)) return;
    const button = target.closest<HTMLButtonElement>('[data-permalink]');
    if (!button) return;
    const token = ++serial;
    const url = new URL(location.pathname, location.origin);
    url.hash = button.dataset.permalink!;
    clearTimeout(timer);
    root.querySelector('[data-copied]')?.removeAttribute('data-copied');
    manual.hidden = true;
    try {
      await navigator.clipboard.writeText(url.href);
      if (token !== serial) return;
      button.dataset.copied = '';
      info.textContent = zh ? '已复制链接' : 'Link copied';
      timer = window.setTimeout(() => {
        delete button.dataset.copied;
        info.textContent = '';
      }, 2300);
    } catch {
      if (token !== serial) return;
      info.textContent = zh ? '请复制下方地址' : 'Copy the selected address';
      manual.value = url.href;
      manual.hidden = false;
      manual.focus({ preventScroll: true });
      manual.select();
    }
  });
  manual.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      e.preventDefault();
      manual.hidden = true;
      info.textContent = '';
      const id = new URL(manual.value).hash.slice(1);
      document.getElementById(id)?.querySelector<HTMLButtonElement>('[data-permalink]')?.focus();
    }
  });
}
/** If a shortcut points outside the current results, preserve them in browser
 * history. Modified clicks retain the ordinary link behavior. */
export function allowJumps(links: Iterable<HTMLAnchorElement>, clear: () => void) {
  for (const link of links)
    link.addEventListener('click', (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0)
        return;
      const target = document.getElementById(link.hash.slice(1));
      if (!target?.closest('[hidden]')) return;
      event.preventDefault();
      window.history.pushState(null, '', location.pathname + link.hash);
      clear();
      target.focus({ preventScroll: true });
      target.scrollIntoView({ block: 'start' });
    });
}

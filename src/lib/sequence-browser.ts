import { loadProgress, progressKey } from './progress';

export function setupSequenceBrowser(root: HTMLDetailsElement) {
  const zh = document.documentElement.lang.startsWith('zh');
  const t = (en: string, cn: string) => (zh ? cn : en);
  const controls = root.querySelector<HTMLElement>('.seq-controls')!;
  const select = controls.querySelector<HTMLSelectElement>('select')!;
  const shortcuts = Array.from(controls.querySelectorAll('a'));
  const choices = Array.from(root.querySelectorAll<HTMLDetailsElement>('.sequence'));
  const byAnchor = new Map(choices.map((item) => ['#' + item.id, item]));
  const initial = choices[0]!;
  let selected = initial;
  // A marked paper and a correct prediction are independent observations.
  function sync() {
    if (!root.open) return;
    const p = loadProgress();
    const read = new Set(p.paperRead);
    const checks = p.paperChecks ?? {};
    const rows = Array.from(selected.querySelectorAll<HTMLElement>('[data-step-paper]'));
    const strip = selected.querySelectorAll<HTMLElement>('.seq-strip i');
    let completed = 0,
      attempts = 0,
      retry = 0;
    let next: HTMLAnchorElement | undefined;
    rows.forEach((row, i) => {
      const id = row.dataset.stepPaper!;
      const done = read.has(id);
      if (done) completed++;
      else next ??= row.querySelector<HTMLAnchorElement>('a')!;
      const guess = checks[id];
      const state = row.querySelector<HTMLElement>('.seq-state')!;
      if (guess !== undefined) attempts++;
      if (guess === false) retry++;
      state.textContent = [
        done ? t('Read', '已读') : '',
        guess === false
          ? t('Retry prediction', '预测待重试')
          : guess
            ? t('Prediction correct', '预测正确')
            : '',
      ]
        .filter(Boolean)
        .join(' · ');
      state.hidden = !state.textContent;
      row.classList.toggle('seq-done', done);
      row.classList.toggle('seq-retry', guess === false);
      strip[i]!.classList.toggle('read', done);
    });
    const n = rows.length;
    const counts = selected.querySelector<HTMLElement>('.seq-counts')!;
    counts.querySelector('[role=status]')!.textContent = t(
      `${completed} of ${n} marked read`,
      `已读 ${completed} / ${n} 篇`,
    );
    counts.querySelector('.seq-tally')!.textContent =
      t(`${attempts} predictions`, `已预测 ${attempts} 篇`) +
      (retry ? t(` · ${retry} to retry`, ` · 待重试 ${retry} 篇`) : '');
    counts.hidden = false;
    // Always link directly. A failed save must never prevent navigation.
    const action = selected.querySelector<HTMLAnchorElement>('.seq-resume')!;
    const failed = selected.querySelector<HTMLAnchorElement>('.seq-retry a');
    const target = next ?? failed ?? rows[0]!.querySelector<HTMLAnchorElement>('a')!;
    action.href = target.href;
    if (!next && failed) action.hash = 'predict';
    const name = target.querySelector('strong')!.textContent!;
    const label = next
      ? completed
        ? t('Next unread', '接着读')
        : t('Start', '开始读')
      : failed
        ? t('Retry', '再试一次')
        : t('Read again', '重读');
    action.querySelector('span')!.textContent = label + ' · ' + name;
    action.hidden = false;
  }
  function show(item: HTMLDetailsElement) {
    selected = item;
    select.value = item.id.slice('route-'.length);
    for (const other of choices) {
      const on = other === item;
      other.hidden = !on;
      other.open = on;
    }
    for (const link of shortcuts) {
      if (link.hash === '#' + selected.id) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    }
    sync();
  }
  function replace(hash: string) {
    const url = new URL(location.href);
    url.hash = hash;
    try {
      history.replaceState(history.state, '', url);
    } catch {}
  }
  function restore(align = false) {
    const path = byAnchor.get(location.hash);
    if (path || location.hash === '#routes') root.open = true;
    show(path ?? selected);
    if (align && (path || location.hash === '#routes')) {
      requestAnimationFrame(() => root.scrollIntoView({ block: 'start', behavior: 'instant' }));
    }
  }
  // The native nested disclosures and fragment links work before this module loads.
  root.dataset.enhanced = '';
  controls.hidden = false;
  const historyReturn = performance
    .getEntriesByType('navigation')
    .some((entry) => (entry as PerformanceNavigationTiming).type === 'back_forward');
  restore(!historyReturn);
  root.addEventListener('toggle', () => {
    if (root.open) {
      sync();
      if (!byAnchor.has(location.hash)) replace(selected.id);
    } else if (byAnchor.has(location.hash) || location.hash === '#routes') replace('');
  });
  function choose(item: HTMLDetailsElement) {
    show(item);
    replace(item.id);
  }
  select.addEventListener('change', () =>
    choose(byAnchor.get('#route-' + select.value) ?? initial),
  );
  for (const link of shortcuts)
    link.addEventListener('click', (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      choose(byAnchor.get(link.hash)!);
    });
  document
    .querySelector<HTMLAnchorElement>('.library-actions a[href="#routes"]')
    ?.addEventListener('click', (e) => {
      if (!e.ctrlKey && !e.altKey && !e.shiftKey && !e.metaKey) root.open = true;
    });
  window.addEventListener('hashchange', () => {
    restore(true);
    if (root.open && location.hash === '#routes') replace(selected.id);
  });
  window.addEventListener('pageshow', () => restore());
  window.addEventListener('storage', (event) => {
    if (!event.key || event.key === progressKey) sync();
  });
  window.addEventListener('aiwiki:progress', sync);
}

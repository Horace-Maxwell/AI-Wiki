import { setupRunComparison } from './run-comparison';
import {
  loadProgress,
  recordPaperCheck,
  saveProgress,
  progressKey,
  type Progress,
} from './progress';

const zh = () => document.documentElement.lang.startsWith('zh');

/** Jump between settings in this document. Keep edits in a running Python
 * cell intact and preserve unrelated chart and reading parameters. */
export function applyPaperSetting(link: HTMLAnchorElement) {
  const request = new URL(link.href);
  const target = document.getElementById(request.hash.slice(1));
  if (!target || request.origin !== location.origin || request.pathname !== location.pathname)
    return false;
  const url = new URL(location.href);
  for (const name of ['sample', 'case', 'part', 'focus', 'mode', 'view'])
    url.searchParams.delete(name);
  for (const [key, value] of request.searchParams) url.searchParams.set(key, value);
  url.hash = request.hash;
  try {
    if (url.href !== location.href) history.pushState(history.state, '', url);
  } catch {
    return false;
  }
  // A below-fold island can still be waiting for its bundle. It reads this
  // same URL at mount, so the first click works in either load order.
  window.dispatchEvent(new Event('aiwiki:paper-preset'));
  target.focus({ preventScroll: true });
  target.scrollIntoView({ block: 'start', behavior: 'instant' });
  return true;
}

export function installPrediction(box: HTMLElement) {
  const paper = box.dataset.prediction!;
  const cn = zh();
  const t = (en: string, cnText: string) => (cn ? cnText : en);
  const answers = box.querySelector<HTMLElement>('.predict-answers')!;
  const buttons = [...answers.querySelectorAll<HTMLButtonElement>('[data-guess]')];
  const details = box.querySelector<HTMLDetailsElement>('details')!;
  const status = box.querySelector<HTMLElement>('.predict-status')!;
  const links = box.querySelector<HTMLElement>('.predict-links')!;
  const actual = box.dataset.result;
  const steps = box.querySelector<HTMLDetailsElement>('.predict-steps')!;
  const pair = steps.querySelector<HTMLElement>('[data-pair-start]')!;
  const frames = [...pair.querySelectorAll<HTMLElement>('[data-frame]')];
  const stages = [...pair.querySelectorAll<HTMLButtonElement>('[data-pair-stage]')];
  const runs = [...pair.querySelectorAll<HTMLButtonElement>('[data-pair-run]')];
  const firstChange = Number(pair.dataset.pairStart);
  let stage = firstChange,
    run = 1;
  function show(k: number, j: number) {
    if (!Number.isInteger(k) || !Number.isInteger(j) || !stages[k] || !runs[j]) return;
    stage = k;
    run = j;
    for (const f of frames) {
      const active = f.dataset.frame === k + '-' + j;
      f.setAttribute('aria-hidden', String(!active));
      f.inert = !active;
    }
    stages.forEach((b, i) => b.setAttribute('aria-pressed', String(i === k)));
    runs.forEach((b, i) => b.setAttribute('aria-pressed', String(i === j)));
    for (const [i, tr] of [...steps.querySelectorAll('tbody tr')].entries()) {
      [...tr.querySelectorAll('td')].forEach((c, col) =>
        c.toggleAttribute('data-current', i === k && col === j),
      );
    }
  }
  stages.forEach((b, k) => b.addEventListener('click', () => show(k, run)));
  runs.forEach((b, j) => b.addEventListener('click', () => show(stage, j)));
  show(stage, run);
  pair.hidden = false;
  setupRunComparison();
  function currentTurn() {
    // The URL holds the current section, never a guess or a grade.
    if (location.hash === '#predict') return;
    try {
      const url = new URL(location.href);
      url.hash = 'predict';
      history.replaceState(history.state, '', url);
    } catch {
      /* Links still work without history access. */
    }
  }
  const resultText = box.querySelector('summary b')!.textContent!;
  const values = [...box.querySelectorAll('.predict-value strong')]
    .map((v) => v.textContent!)
    .join(' → ');
  function render(pick?: string, stored = true) {
    const correct = pick === actual;
    for (const button of buttons) {
      button.setAttribute('aria-pressed', String(pick === button.dataset.guess));
      button.setAttribute('aria-disabled', String(!!pick));
      button.toggleAttribute('data-correct', !!pick && actual === button.dataset.guess);
      button.toggleAttribute('data-miss', !!pick && !correct && pick === button.dataset.guess);
    }
    box.toggleAttribute('data-answered', !!pick);
    status.firstElementChild!.textContent =
      pick && pick !== 'reveal'
        ? [
            correct
              ? t('Correct.', '答对了。')
              : t(
                  'You picked ' +
                    buttons
                      .find((b) => b.dataset.guess === pick)!
                      .textContent!.trim()
                      .toLowerCase() +
                    '.',
                  '你选了“' +
                    buttons.find((b) => b.dataset.guess === pick)!.textContent!.trim() +
                    '”。',
                ),
            stored ? '' : t('Could not save in this browser.', '浏览器未能保存本次结果。'),
          ]
            .filter(Boolean)
            .join(' ')
        : '';
    status.lastElementChild!.textContent =
      pick && pick !== 'reveal' ? ' ' + resultText + ' ' + values : '';
    box.dataset.pick = pick ?? '';
    box.dataset.recorded = String(stored);
    if (pick) details.open = true;
  }
  const revealed = () => {
    if (details.open && !box.dataset.pick) {
      currentTurn();
      render('reveal');
    }
  };
  details.addEventListener('toggle', revealed);
  revealed();
  // Keep an open solution on a deliberate language switch. A plain URL or
  // shared link never contains the answer or changes an attempt record.
  const key = 'aiwiki.paper-turn.' + paper;
  const allowed = ['up', 'same', 'down', 'reveal'];
  try {
    const saved = sessionStorage.getItem(key);
    if (saved) {
      sessionStorage.removeItem(key);
      const last = JSON.parse(saved);
      if (
        last.language === (cn ? 'zh' : 'en') &&
        Number.isFinite(last.at) &&
        Date.now() >= last.at &&
        Date.now() - last.at < 60000 &&
        allowed.includes(last.pick) &&
        location.hash === '#predict'
      ) {
        render(last.pick, last.saved === true);
        details.open = last.open === true;
        steps.open = last.steps === true;
        show(last.stage, last.run);
      }
    }
  } catch {
    /* The exercise also works without session storage. */
  }
  document.addEventListener('click', (event) => {
    if (
      event.defaultPrevented ||
      event.ctrlKey ||
      event.metaKey ||
      event.altKey ||
      event.shiftKey ||
      event.button ||
      !(event.target instanceof Element)
    )
      return;
    const link = event.target.closest<HTMLAnchorElement>(
      'a[data-language-switch],a[data-guide-language]',
    );
    if (!link || !box.dataset.pick || location.hash !== '#predict') return;
    try {
      sessionStorage.setItem(
        key,
        JSON.stringify({
          language: cn ? 'en' : 'zh',
          at: Date.now(),
          pick: box.dataset.pick,
          open: details.open,
          steps: steps.open,
          stage,
          run,
          saved: box.dataset.recorded !== 'false',
        }),
      );
    } catch {
      /* Storage is optional. */
    }
  });
  for (const btn of buttons)
    btn.addEventListener('click', () => {
      const guess = btn.dataset.guess!;
      if (details.open || box.hasAttribute('data-answered')) {
        revealed();
        return;
      }
      currentTurn();
      render(guess, recordPaperCheck(paper, guess === actual));
    });
  box.querySelector('[data-again]')!.addEventListener('click', () => {
    render();
    steps.open = false;
    show(firstChange, 1);
    details.open = false;
    buttons[0]?.focus({ preventScroll: true });
    box.scrollIntoView({ block: 'nearest' });
  });
  for (const a of box.querySelectorAll<HTMLAnchorElement>(
    '[data-run],[data-inspect],[data-frame-link]',
  )) {
    a.addEventListener('click', (event) => {
      if (
        event.defaultPrevented ||
        event.button ||
        event.altKey ||
        event.metaKey ||
        event.shiftKey ||
        event.ctrlKey
      )
        return;
      if (applyPaperSetting(a)) event.preventDefault();
    });
  }
  answers.hidden = false;
  links.hidden = false;
}

export function installPaperRecord(root: HTMLElement) {
  const id = root.dataset.recordPaper!;
  const buttons = [...root.querySelectorAll<HTMLButtonElement>('[data-paper-field]')];
  const msg = root.querySelector<HTMLElement>('[role="status"]')!;
  const end = document.querySelector<HTMLButtonElement>('[data-sequence-mark]');
  const note = document.querySelector<HTMLElement>('.seq-save');
  if (end && end.dataset.sequenceMark === id) buttons.push(end);
  const fieldOf = (b: HTMLButtonElement) =>
    (b === end ? 'paperRead' : b.dataset.paperField) as 'paperRead' | 'paperBookmarks';
  function reflect(p: Progress) {
    for (const b of buttons)
      b.setAttribute('aria-pressed', String((p[fieldOf(b)] ?? []).includes(id)));
  }
  const sync = () => reflect(loadProgress());
  for (const b of buttons)
    b.addEventListener('click', () => {
      const field = fieldOf(b);
      const p = loadProgress();
      const values = p[field] ?? [];
      const on = values.includes(id);
      p[field] = on ? values.filter((x) => x !== id) : [...values, id];
      if (saveProgress(p)) {
        reflect(p);
        msg.textContent = '';
        if (note) note.textContent = '';
      } else {
        const message = b === end && note ? note : msg;
        message.textContent = zh()
          ? '此浏览器无法保存改动。'
          : 'This browser could not save the change.';
      }
    });
  window.addEventListener('storage', (e) => {
    if (!e.key || e.key === progressKey) sync();
  });
  window.addEventListener('pageshow', sync);
  window.addEventListener('aiwiki:progress', sync);
  sync();
  root.hidden = false;
  if (end && end.dataset.sequenceMark === id) end.hidden = false;
}

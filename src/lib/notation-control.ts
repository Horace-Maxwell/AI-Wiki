import { notation, signs } from './notation';
import '../styles/read-symbols.css';

/** One inline disclosure shared by static articles and live calculations.
 * It owns no lesson variables. On a slider change keep the reader's place
 * if the available operations are unchanged. No extra KaTeX until opened. */
export function attachSymbols(
  parent: HTMLElement,
  tex: string,
  zh: boolean,
  label: string,
  id: string,
  source = parent.querySelector<HTMLElement>('.equation-line'),
) {
  const items = notation(tex);
  const previous = parent.querySelector<HTMLElement>(':scope > .math-read');
  const key = (zh ? 'zh' : 'en') + '|' + items.join(',');
  const active = previous?.querySelector<HTMLElement>('.mr-panel:not([hidden])');
  if (active)
    active.dispatchEvent(
      new Event(previous?.dataset.signs === key ? 'symbols:update' : 'symbols:clear'),
    );
  if (!items.length) {
    previous?.remove();
    return;
  }
  const local = zh ? '读懂符号' : 'Read the symbols';
  const title = local + ' · ' + label;
  if (previous?.dataset.signs === key) {
    previous.querySelector('button')!.setAttribute('aria-label', title);
    return;
  }
  const panel = document.createElement('div');
  panel.dataset.signs = key;
  panel.className = 'math-read';
  const trigger = document.createElement('button');
  trigger.type = 'button';
  trigger.className = 'mr-trigger';
  trigger.setAttribute('aria-expanded', 'false');
  trigger.setAttribute('aria-controls', id);
  trigger.setAttribute('aria-label', title);
  const tag = document.createElement('span');
  tag.textContent = local;
  const sample = document.createElement('span');
  sample.className = 'mr-sample';
  sample.setAttribute('aria-hidden', 'true');
  sample.dir = 'ltr';
  sample.textContent =
    items
      .slice(0, 3)
      .map((k) => signs[k])
      .join('  ') + (items.length > 3 ? ' …' : '');
  trigger.append(tag, sample);
  const body = document.createElement('div');
  body.className = 'mr-panel';
  body.id = id;
  body.hidden = true;
  function expand(yes: boolean) {
    body.hidden = !yes;
    body.dispatchEvent(new Event(yes ? 'symbols:update' : 'symbols:clear'));
    trigger.setAttribute('aria-expanded', String(yes));
  }
  const hint = document.createElement('div');
  const message = zh ? '正在准备小例子…' : 'Preparing the example…';
  hint.textContent = message;
  body.append(hint);
  panel.append(trigger, body);
  panel.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && !body.hidden) {
      e.preventDefault();
      e.stopPropagation();
      expand(false);
      trigger.focus();
    }
  });
  let ready = false;
  trigger.addEventListener('click', async () => {
    trigger.focus({ preventScroll: true });
    expand(Boolean(body.hidden));
    if (body.hidden || ready) return;
    ready = true;
    hint.setAttribute('role', 'status');
    hint.textContent = message;
    try {
      const { showSymbols } = await import('./notation-view');
      if (panel.isConnected && source) showSymbols(body, items, zh, source);
    } catch {
      ready = false;
      body.replaceChildren(hint);
      hint.textContent = zh
        ? '例子暂时无法打开。可收起后重试。'
        : 'The example could not load. Close and reopen to try again.';
    }
  });
  if (previous) previous.replaceWith(panel);
  else parent.append(panel);
}

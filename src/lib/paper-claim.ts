import type { Locale } from './types';
import type { EvidenceCheck } from '../data/paper-evidence/types';

/** Keep the same order online, in the offline reader and in notebooks, in both languages.
 * The ungraded question is intentionally readable without JavaScript. */
export function claimFor(id: string, task: EvidenceCheck, lang: Locale) {
  const t = (en: string, zh: string) => (lang === 'zh' ? zh : en);
  const target = Array.from(id).reduce((n, c) => (31 * n + c.charCodeAt(0)) % 997, 1) % 2;
  const choices = [task.claim[lang], task.overreach[lang]];
  if (target) choices.reverse();
  return {
    title: t('Which conclusion holds up?', '哪个结论有依据？'),
    hint: t('Choose one, then check your reasoning.', '先选一项，再核对理由。'),
    reference: t('Show the reasoning', '查看理由'),
    correct: t('That follows from the evidence.', '这个判断有依据。'),
    miss: t('That goes beyond the evidence.', '这句话超出了证据范围。'),
    answer: t('Supported', '有依据'),
    again: t('Try again', '再选一次'),
    choices,
    target,
    reason: task.why[lang],
  };
}

export function enableClaim(root: HTMLElement) {
  const choices = [...root.querySelectorAll<HTMLInputElement>('input[name=claim]')];
  const result = root.querySelector<HTMLElement>('[data-verdict]')!;
  const details = root.querySelector('details')!;
  const retry = root.querySelector<HTMLButtonElement>('[data-rethink]')!;
  const target = root.dataset.supports!;
  const render = (choice: string) => {
    const message = choice === target ? root.dataset.yes! : root.dataset.no!;
    result.textContent = choice ? message : '';
    root.dataset.chosen = choice;
    retry.hidden = !choice;
    if (choice) details.open = true;
  };
  for (const option of choices) option.addEventListener('change', () => render(option.value));
  retry.addEventListener('click', () => {
    choices.forEach((input) => (input.checked = false));
    render('');
    details.open = false;
    choices[0]!.focus({ preventScroll: true });
    root.scrollIntoView({ block: 'nearest' });
  });
  root.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && details.open) {
      details.open = false;
      details.querySelector('summary')?.focus({ preventScroll: true });
      e.stopPropagation();
    }
  });
  // Browser history may restore the native radio selection before pageshow.
  const recover = () => {
    const choice = choices.find((input) => input.checked);
    if (choice && root.dataset.chosen !== choice.value) render(choice.value);
  };
  recover();
  window.addEventListener('pageshow', recover);
}

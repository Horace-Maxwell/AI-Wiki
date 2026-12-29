// This file also runs under file:// with the network disconnected.
// The build emits a single classic script. It needs no storage, fetch or server.
import { installPaperKey } from '../paper-key';
import { setupRunComparison } from '../run-comparison';
import { enableClaim } from '../paper-claim';
import { setupEvidence } from './evidence';
import { setupStudio } from './StudioSession';
(() => {
  'use strict';
  const $ = (key) => document.getElementById(key);
  const zh = document.documentElement.lang === 'zh';
  const filters = document.querySelector('.filters');
  const language = document.querySelector('.language');
  if (filters) {
    const clean = (s) =>
      s
        .normalize('NFKC')
        .toLowerCase()
        .replace(/[‐‑–—-]/g, ' ')
        .trim()
        .replace(/\s+/g, ' ');
    const paths = Array.from(document.querySelectorAll('[data-path]'), (group) => ({
      group,
      rows: Array.from(group.querySelectorAll('[data-terms]'), (li) => ({
        li,
        text: clean(li.textContent + ' ' + li.dataset.terms),
      })),
    }));
    const apply = () => {
      const selected = $('paths').value,
        terms = clean($('query').value).split(' ');
      let n = 0;
      for (const { group, rows } of paths) {
        let num = 0;
        for (const { li, text } of rows) {
          li.hidden = !!(
            (selected && selected !== group.dataset.path) ||
            terms.some((word) => !text.includes(word))
          );
          if (!li.hidden) num++;
        }
        group.hidden = !num;
        n += num;
      }
      $('empty').hidden = n > 0;
      $('total').textContent = zh ? n + ' 篇' : n + (n === 1 ? ' paper' : ' papers');
      const target = new URL(language.href);
      for (const [k, v] of [
        ['path', selected],
        ['q', $('query').value],
      ]) {
        if (v) target.searchParams.set(k, v);
        else target.searchParams.delete(k);
      }
      language.href = target.href;
    };
    const parameters = new URL(location.href).searchParams;
    $('query').value = parameters.get('q') ?? '';
    $('paths').value = parameters.get('path') ?? '';
    if ($('paths').selectedIndex < 0) $('paths').value = '';
    $('query').addEventListener('input', apply);
    $('paths').addEventListener('change', apply);
    $('reset').addEventListener('click', () => {
      $('query').value = '';
      $('paths').value = '';
      apply();
      $('query').focus();
    });
    filters.hidden = false;
    apply();
    const item = document.getElementById(location.hash.slice(1));
    if (item?.matches('[data-path]')) item.scrollIntoView();
    return;
  }
  setupRunComparison();
  enableClaim($('claim-check'));
  installPaperKey($('method'), $('method').querySelector('.math'));
  setupEvidence(document.querySelector('[data-evidence]'), zh ? 'zh' : 'en', language);
  const cases = Array.from(document.querySelectorAll('[data-case]'));
  const slider = $('case');
  const buttons = Array.from(document.querySelectorAll('[data-go]'));
  const choices = Array.from(document.querySelectorAll('[data-guess]'));
  const studio = setupStudio(document.querySelector('[data-studio]'), zh ? 'zh' : 'en', () =>
    show(Number(slider.value)),
  );
  const show = (i) => {
    if (!cases[i]) return;
    slider.value = i;
    const { input, out, py } = cases[i].dataset;
    const dest = new URL(language.href);
    const current = studio?.change(i, dest);
    const code = current?.code ?? py;
    $('current-code').hidden = false;
    $('current-code').querySelector('code').textContent = code;
    const save = $('save-current');
    save.href =
      'data:text/plain;charset=utf-8,' +
      encodeURIComponent(
        '# AI Wiki · MIT · https://github.com/Horace-Maxwell/AI-Wiki\n' + code + '\n',
      );
    save.download = $('try').dataset.slug + '-' + (i + 1) + '.py';
    slider.setAttribute('aria-valuetext', input);
    $('in').textContent = input;
    $('out').textContent = current?.result ?? out;
    for (const [j, entry] of cases.entries()) entry.hidden = j !== i;
    for (const b of buttons) b.setAttribute('aria-pressed', String(Number(b.dataset.go) === i));
    dest.searchParams.set('case', String(i + 1));
    dest.hash = location.hash;
    language.href = dest.href;
  };
  for (const b of buttons) b.addEventListener('click', () => show(Number(b.dataset.go)));
  $('revert').addEventListener('click', () => {
    studio?.reset();
    show(Number(buttons[0].dataset.go));
  });
  for (const b of choices)
    b.addEventListener('click', () => {
      const ok = b.dataset.guess === $('result').dataset.correct;
      $('feedback').textContent = ok
        ? zh
          ? '预测正确。看看是哪一步决定了结果。'
          : 'Correct. Which step made the difference?'
        : zh
          ? '再看一下两列数字，找出哪里发生了变化。'
          : 'Check the two columns. Where did the numbers change?';
      for (const other of choices) other.setAttribute('aria-pressed', String(other === b));
      $('result').open = true;
    });
  const update = () => show(Number(slider.value));
  slider.addEventListener('input', update);
  window.addEventListener('hashchange', () => (language.hash = location.hash));
  const index = Number(new URL(location.href).searchParams.get('case')) - 1;
  if (Number.isInteger(index) && cases[index]) show(index);
  else update();
  document.querySelector('.dial').hidden = false;
  document.querySelector('.choices').hidden = false;
})();

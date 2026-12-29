import { revealComparison } from '../reveal-comparison';
import type { Review } from '../../data/research/review';
import type { Locale } from '../types';
import { contrast, rangeOf, readComparison } from '../research-comparison';
import { evidenceRows } from '../paper-portable';

type Plot = Review['comparison'];
/** The offline table is the accessible source of the drawing. Swap rows,
 * zoom in on close scores, or reset. The static reading refers to the
 * initial pair. The chart never implies that the source supplied an example. */
export function setupEvidence(figure: HTMLElement, lang: Locale, other: HTMLAnchorElement) {
  const zh = lang === 'zh';
  const plot: Plot = JSON.parse(figure.dataset.evidence!);
  const { rows, unit } = evidenceRows(plot, lang);
  const t = (en: string, cn: string) => (zh ? cn : en);
  const range = rangeOf(plot);
  const get = <E extends HTMLElement>(id: string) => figure.querySelector<E>('#' + id)!;
  const first = get<HTMLSelectElement>('basis'),
    second = get<HTMLSelectElement>('versus');
  const flip = get<HTMLButtonElement>('exchange'),
    restore = get<HTMLButtonElement>('restore');
  const scale = get<HTMLButtonElement>('magnify');
  const bars = [...figure.querySelectorAll<HTMLElement>('[data-band]')];
  const note = get('difference');
  let {
    pair: [a, b],
    zoom,
  } = readComparison(plot, location.search);
  const print = (n: number) => n.toFixed(plot.precision).replace(/^-/, '−');
  const task = document.getElementById('compare-task');
  const showTask = task?.querySelector<HTMLButtonElement>('.trial-load');
  if (task instanceof HTMLDetailsElement && showTask) {
    const follow = () => {
      if (location.hash === '#compare-task') task.open = true;
    };
    follow();
    window.addEventListener('hashchange', follow);
    showTask.hidden = false;
    showTask.addEventListener('click', () => {
      a = Number(task.dataset.first);
      b = Number(task.dataset.second);
      draw();
      revealComparison(figure);
    });
  }
  const work = document.getElementById('row-work');
  const expand = work?.querySelector<HTMLButtonElement>('.row-toggle');
  const lines = work?.querySelectorAll<HTMLElement>('[data-row-index]');
  let all = false;
  function drawWork() {
    if (!work || !expand || !lines) return;
    expand.hidden = !all && lines.length === 2 && a !== b;
    expand.setAttribute('aria-pressed', String(all));
    expand.textContent = (all ? work.dataset.showSelected : work.dataset.showAll)!;
    lines.forEach((line, i) => {
      const pick = i === a && i === b ? 2 : i === a ? 0 : i === b ? 1 : -1;
      line.dataset.role = String(pick);
      line.hidden = !all && pick < 0;
      line.querySelector('[data-row-tag]')!.textContent =
        [work.dataset.refLabel, work.dataset.compareLabel, work.dataset.sameLabel][pick] ?? '';
    });
  }
  expand?.addEventListener('click', () => {
    all = !all;
    drawWork();
  });
  function draw() {
    drawWork();
    if (task && showTask) {
      const match = a === Number(task.dataset.first) && b === Number(task.dataset.second);
      showTask.dataset.current = String(match);
      showTask.querySelector('span')!.textContent = (
        match ? showTask.dataset.shown : showTask.dataset.choose
      )!;
    }
    first.value = String(a);
    second.value = String(b);
    const min = zoom ? range.low : range.min,
      max = zoom ? range.high : range.max;
    const at = (v: number) => (100 * (v - min)) / (max - min || 1);
    scale.hidden = !range.dots;
    scale.setAttribute('aria-pressed', String(zoom));
    figure.dataset.zoom = String(zoom);
    get('from').textContent = print(min);
    get('until').textContent = print(max);
    get('axis-note').textContent = zoom
      ? t('Magnified range. Read position from left to right.', '局部放大。点越靠右，数值越大。')
      : t('The bars start at zero.', '所有条形从零开始。');
    for (const [j, bar] of bars.entries()) {
      const value = rows[j]!.value;
      bar.dataset.pick = j === a && j === b ? 'both' : j === a ? 'base' : j === b ? 'other' : '';
      const x = at(value);
      const zero = at(0);
      bar.style.setProperty('--start', (zoom ? x : Math.min(zero, x)) + '%');
      bar.style.setProperty('--size', (zoom ? 0 : Math.abs(zero - x)) + '%');
      bar.style.setProperty('--origin', zero + '%');
      const marker = bar.querySelector<HTMLElement>('em')!;
      marker.textContent = [
        j === a ? t('Reference', '基准') : null,
        j === b ? t('Compare', '对比') : null,
      ]
        .filter(Boolean)
        .join(' · ');
    }
    const delta = contrast(plot, a, b);
    const slope = plot.direction;
    const verdict =
      a === b
        ? t('Same row.', '选择了同一行。')
        : delta === 0
          ? t('Tied at the displayed precision.', '按显示精度，两项持平。')
          : slope === 'neutral'
            ? delta > 0
              ? t('The comparison value is larger.', '第二个数更大。')
              : t('The comparison value is smaller.', '第二个数更小。')
            : (slope === 'higher') === delta > 0
              ? t('The comparison scores better on this measure.', '按这项指标，对比项更好。')
              : t('The reference scores better on this measure.', '按这项指标，基准项更好。');
    const term = (i: number) =>
      rows[i]!.value < 0 ? '(' + print(rows[i]!.value) + ')' : print(rows[i]!.value);
    note.textContent = term(b) + ' − ' + term(a) + ' = ' + print(delta) + unit + '  ' + verdict;
    const url = new URL(other.href);
    url.searchParams.set('rows', a + 1 + '-' + (b + 1));
    if (zoom) url.searchParams.set('scale', 'dots');
    else url.searchParams.delete('scale');
    other.href = url.href;
  }
  first.addEventListener('change', () => {
    a = first.selectedIndex;
    draw();
  });
  second.addEventListener('change', () => {
    b = second.selectedIndex;
    draw();
  });
  flip.addEventListener('click', () => {
    [a, b] = [b, a];
    draw();
  });
  restore.addEventListener('click', () => {
    [a, b] = plot.pair;
    zoom = false;
    draw();
  });
  scale.addEventListener('click', () => {
    zoom = !zoom;
    draw();
  });
  draw();
  figure.hidden = false;
}

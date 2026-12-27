import { drawSketch } from './notation-svg';
import { drawNotation } from './notation-drawings';
import { render } from 'katex';
import { symbols } from '../data/notation-examples';
import { signs, type Sign } from './notation';
import { markSign } from './notation-mark';
import { scrollEquation } from './formula-outline';

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls: string, text?: string) {
  const item = document.createElement(tag);
  item.className = cls;
  if (text !== undefined) item.textContent = text;
  return item;
}
function choice(text: string, description: string) {
  const b = el('button', 'mr-choice', text);
  b.type = 'button';
  b.setAttribute('aria-label', description);
  return b;
}
export function showSymbols(body: HTMLElement, items: Sign[], zh: boolean, source: HTMLElement) {
  const lang = zh ? 'zh' : 'en';
  const terms = el('div', 'mr-terms');
  terms.setAttribute('role', 'group');
  terms.setAttribute('aria-label', zh ? '选择一个符号' : 'Choose a symbol');
  const head = el('div', 'mr-name');
  const line = el('div', 'mr-meaning');
  const stage = el('div', 'mr-stage');
  const display = el('div', 'mr-formula');
  display.dir = 'ltr';
  display.tabIndex = -1;
  display.setAttribute('role', 'group');
  display.setAttribute(
    'aria-label',
    zh ? '符号算例，可用方向键横移' : 'Example formula, use left and right arrows to scroll',
  );
  display.addEventListener('keydown', scrollEquation);
  const notice = el(
    'div',
    'mr-swipe',
    zh ? '左右滑动或用方向键看完整算例' : 'Swipe or use the arrow keys for the full example.',
  );
  notice.hidden = true;
  function fit() {
    const wide = display.clientWidth > 0 && display.scrollWidth > display.clientWidth + 1;
    notice.hidden = !wide;
    display.tabIndex = wide ? 0 : -1;
  }
  const observer = new ResizeObserver(fit);
  observer.observe(display);
  body.addEventListener('symbols:clear', () => observer.disconnect());
  body.addEventListener('symbols:update', () => {
    if (!body.hidden) observer.observe(display);
  });
  const counter = el('span', 'mr-instruction', zh ? '换个例子' : 'Try another case');
  const choices = el('div', 'mr-cases');
  choices.setAttribute('role', 'group');
  choices.setAttribute('aria-label', counter.textContent!);
  const options = ['A', 'B'].map((k) => choice(k, (zh ? '小例子 ' : 'Example ') + k));
  choices.append(...options);
  const bar = el('div', 'mr-bar');
  bar.append(counter, choices);
  const live = el('div', 'mr-live');
  live.setAttribute('aria-live', 'polite');
  live.setAttribute('aria-atomic', 'true');
  const scene = el('div', 'mr-sketch');
  stage.append(bar, display, notice, scene);
  live.append(head, line, stage);
  let selected = items[0]!;
  let current = 0;
  const mark = () => {
    if (!body.hidden) markSign(source, selected);
  };
  body.addEventListener('symbols:update', mark);
  body.addEventListener('symbols:clear', () => markSign(source));
  const buttons = items.map((k) => choice(signs[k], signs[k] + ' · ' + symbols[k][lang][0]));
  terms.append(...buttons);
  body.replaceChildren(terms, live);
  function fill(index: number) {
    current = index;
    options.forEach((b, i) => b.setAttribute('aria-pressed', String(i === index)));
    // Only trusted examples in the hand-written table enter the renderer.
    render(symbols[selected].cases[index]!, display, {
      output: 'htmlAndMathml',
      trust: false,
      strict: 'error',
      throwOnError: true,
      displayMode: false,
      maxExpand: 300,
      maxSize: 15,
    });
    const diagram = drawNotation(selected, lang, index === 1);
    scene.dataset.example = selected;
    scene.dataset.case = String(index);
    scene.replaceChildren(drawSketch(diagram));
    display.scrollLeft = 0;
    fit();
  }
  function select(k: Sign) {
    selected = k;
    mark();
    buttons.forEach((b, i) => b.setAttribute('aria-pressed', String(items[i] === k)));
    const [title, detail] = symbols[k][lang];
    head.textContent = title;
    line.textContent = detail;
    fill(0);
  }
  buttons.forEach((b, i) =>
    b.addEventListener('click', () => {
      if (items[i] !== selected) select(items[i]!);
    }),
  );
  options.forEach((b, i) =>
    b.addEventListener('click', () => {
      if (i !== current) fill(i);
    }),
  );
  select(selected);
}

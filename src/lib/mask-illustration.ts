import { causalExample, maskFrame } from './causal-example';

/** Visualize exactly the first attention row, from the same three word vectors
 * as the chapter. The bars show unrounded values. The guided labels round them
 * as in the original scene, and the sandbox offers a more precise readout. */
export function maskIllustration(
  prefix: string,
  zh: boolean,
  pause: () => void,
  report: (values: string) => void,
) {
  const graph = document.createElement('div');
  graph.className = 'mask-demo';
  const name = zh ? '词' : 'word ';
  const columns = [0, 1, 2];
  graph.innerHTML = `
 <div class="mask-words">${columns
   .map(
     (i) => `<div>
   <b>${name}${i + 1}</b><span><i></i><i></i></span></div>`,
   )
   .join('')}
 </div>
 <div class="mask-axis" aria-hidden="true">
   ${[100, 50, 0].map((n) => `<div style="bottom:${n}%"><span>${n}%</span></div>`).join('')}
 </div>
 <div class="mask-bars">
 ${columns
   .map(
     (i) => `<div><div class="mask-column"><b></b>
 <svg class="anim-svg" viewBox="0 0 110 100" preserveAspectRatio="none" aria-hidden="true">
 <defs>
 <linearGradient id="${prefix}edge${i}"><stop stop-color="var(--high)"/><stop offset=".12" stop-color="var(--bar)"/><stop offset=".5" stop-color="var(--well)"/><stop offset=".88" stop-color="var(--bar)"/><stop offset="1" stop-color="var(--high)"/></linearGradient>
 <linearGradient id="${prefix}shade${i}" x2="0" y2="1"><stop stop-color="var(--high)" stop-opacity=".9"/><stop offset=".25" stop-color="var(--bar)" stop-opacity=".2"/><stop offset="1" stop-color="var(--well)" stop-opacity=".6"/></linearGradient>
 </defs>
 <path d="M1 100V6Q1 0 10 0H100Q109 0 109 6V100Z" fill="url(#${prefix}edge${i})"/>
 <path d="M1 100V6Q1 0 10 0H100Q109 0 109 6V100Z" fill="url(#${prefix}shade${i})" stroke="var(--rim)" stroke-width="1.3" vector-effect="non-scaling-stroke"/>
 </svg></div></div>`,
   )
   .join('')}
 </div>
 <div class="mask-equation"><span></span><strong></strong></div>
 `;
  const cards = Array.from(graph.querySelectorAll<HTMLElement>('.mask-words div'));
  const bars = Array.from(graph.querySelectorAll<HTMLElement>('.mask-column'));
  const title = graph.querySelector('.mask-equation span')!,
    result = graph.querySelector('.mask-equation strong')!;
  const panel = document.createElement('div');
  panel.className = 'mask-edit';
  const manual = document.createElement('button');
  manual.type = 'button';
  manual.className = 'mask-try';
  manual.textContent = zh ? '自己改词 3' : 'Change word 3';
  manual.setAttribute('aria-controls', prefix + 'try');
  manual.setAttribute('aria-expanded', 'false');
  const inputs = document.createElement('div');
  inputs.id = prefix + 'try';
  inputs.hidden = true;
  inputs.innerHTML = `<div class="mask-inputs">
 <label>${zh ? '词 3 的第一个数' : 'First number of word 3'} <b>1</b><input type="range" min="-4" max="8" step=".25" value="1"></label>
 <label><input type="checkbox"/>${zh ? '遮住后文' : 'Hide future words'}</label>
 <button type="button">${zh ? '重置' : 'Reset'}</button>
 </div><div class="mask-sums" aria-live="polite"></div>`;
  panel.append(manual, inputs);
  const [slider, mask] = inputs.querySelectorAll('input');
  const sums = inputs.querySelector('.mask-sums')!,
    number = inputs.querySelector('b')!;
  const take = (v: number | string) => String(v).replace('-', '−');
  let step = 0,
    other = 1;
  function draw(model: ReturnType<typeof causalExample>, masked: boolean, custom = false) {
    const { keys, mix, out } = model;
    const changed = keys[2][0] !== 1 || keys[2][1] !== 1;
    graph.dataset.reveal = String(step);
    graph.dataset.masked = String(masked);
    graph.dataset.changed = String(changed);
    graph.setAttribute('role', 'img');
    graph.setAttribute(
      'aria-label',
      zh
        ? `词 1 对三个词的注意力权重为 ${mix.map((v) => (100 * v).toFixed(2) + '%').join('、')}，输出为 (${out.map((x) => x.toFixed(3)).join(', ')})。`
        : `Word 1 attends to the three words with weights ${mix.map((v) => (100 * v).toFixed(2) + '%').join(', ')}. Its output is (${out.map((x) => x.toFixed(3)).join(', ')}).`,
    );
    mix.forEach((v, i) => {
      const fields = cards[i]!.querySelectorAll('i');
      keys[i].forEach((x, j) => (fields[j]!.textContent = take(x)));
      const bar = bars[i]!;
      bar.style.setProperty('--p', String(v));
      bar.dataset.zero = String(v === 0);
      bar.querySelector('b')!.textContent =
        masked && i > 0
          ? zh
            ? '遮住 · 0%'
            : 'Hidden · 0%'
          : v > 0 && v < (custom ? 0.0005 : 0.005)
            ? custom
              ? '<0.1%'
              : '<1%'
            : `${(100 * v).toFixed(custom ? 1 : 0)}%`;
    });
    title.textContent = zh ? '词 1 的新向量' : 'New vector for word 1';
    result.textContent = `[${out.map((v) => take(v.toFixed(custom ? 3 : 2))).join(', ')}]`;
    if (custom) {
      number.textContent = take(Number(slider.value));
      const eq = mix.map((w, i) => `${w.toFixed(4)} × (${take(keys[i][0])})`).join(' + ');
      sums.textContent = zh
        ? `第一个数 ≈ ${eq} ≈ ${out[0].toFixed(3)}。${masked ? '词 1 只能看到自己。试着改变滑块，看结果会不会变。' : '词 1 的查询是 [1, 0]，每个分数就是对应词的第一个数除以 √2。对这三个分数做 softmax 就得到权重。'}`
        : `First coordinate ≈ ${eq} ≈ ${out[0].toFixed(3)}. ${masked ? 'Word 1 sees only itself. Move the slider and check whether its output changes.' : 'Word 1 queries with [1, 0]. Divide the first number of each word by √2, then apply softmax to get the weights.'}`;
    }
  }
  const change = () => {
    draw(causalExample(Number(slider.value), other, mask.checked), mask.checked, true);
    report([slider.value, other, +mask.checked].join(','));
  };
  const toggle = (active: boolean) => {
    inputs.hidden = !active;
    manual.setAttribute('aria-expanded', String(active));
    manual.textContent = active
      ? zh
        ? '回到分步演示'
        : 'Back to guided steps'
      : zh
        ? '自己改词 3'
        : 'Change word 3';
    panel.closest('.anim-box')?.classList.toggle('mask-custom', active);
  };
  const frame = (i: number) => {
    step = i;
    if (!inputs.hidden) {
      toggle(false);
      report('');
    }
    draw(maskFrame(i), i >= 3);
  };
  manual.onclick = () => {
    if (!inputs.hidden) {
      frame(step);
      return;
    }
    pause();
    const model = maskFrame(step);
    other = model.keys[2][1];
    slider.value = String(model.keys[2][0]);
    mask.checked = step >= 3;
    toggle(true);
    change();
    slider.focus({ preventScroll: true });
  };
  slider.oninput = change;
  mask.onchange = change;
  inputs.querySelector('button')!.onclick = () => {
    slider.value = '1';
    other = 1;
    mask.checked = false;
    change();
  };
  function restore(parts: number[]) {
    if (
      parts.length !== 3 ||
      parts[0] < -4 ||
      parts[0] > 8 ||
      !Number.isInteger(parts[0] * 4) ||
      ![-3, 1].includes(parts[1]) ||
      ![0, 1].includes(parts[2])
    )
      return;
    pause();
    slider.value = String(parts[0]);
    other = parts[1];
    mask.checked = Boolean(parts[2]);
    toggle(true);
    change();
  }
  return { graph, frame, panel, manual, inputs, restore };
}

import { branchExample } from './branch-example';
import '../styles/branch.css';

function num(n: number) {
  return String(+n.toFixed(6)).replace('-', '−');
}
function factor(n: number) {
  return n < 0 ? '(' + num(n) + ')' : num(n);
}

/** The curved arrows reflect the same five actual edges in both directions.
 * Horizontal placement and node widths stay fixed while values change. */
export function branchIllustration(
  prefix: string,
  zh: boolean,
  pause: () => void,
  report: (values: string) => void,
) {
  const graph = document.createElement('div');
  graph.className = 'fork-demo';
  const nodes = [
    ['w', 58, 108, 76, 'w'],
    ['u', 220, 108, 131, 'u = wx'],
    ['a', 469, 54, 137, 'a = u²'],
    ['b', 469, 163, 137, 'b = 3u'],
    ['L', 722, 108, 143, 'L = a + b'],
  ] as const;
  const edges = [
    ['shared', 'M98 108H152', 'M152 108H98'],
    ['upper', 'M286 100C325 100 341 54 398 54', 'M398 54C341 54 325 100 286 100'],
    ['lower', 'M286 116C325 116 341 163 398 163', 'M398 163C341 163 325 116 286 116'],
    ['upper', 'M539 54C594 54 602 100 649 100', 'M649 100C602 100 594 54 539 54'],
    ['lower', 'M539 163C594 163 602 116 649 116', 'M649 116C602 116 594 163 539 163'],
  ] as const;
  graph.innerHTML = `
 <div class="fork-direction"><b></b><span></span></div>
 <svg role="img" class="fork-graph" viewBox="0 0 812 215" width="812" height="215">
  <defs>
   ${['#54e6ff', '#ffda73', '#c9a2ff'].map((col, i) => `<marker id="${prefix}dir${i}" markerWidth="4.6" markerHeight="4.6" viewBox="0 0 10 10" refX="9" refY="5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10 2 5Z" fill="${col}"/></marker>`).join('')}
   ${[
     ['#2272ce', '#0b224e', '#134faf'],
     ['#795df3', '#211664', '#5537b3'],
     ['#077a92', '#0b274a', '#056684'],
   ]
     .map(
       ([a, b, c], i) =>
         `<linearGradient id="${prefix}case${i}" x1="0" y1="0" x2="0" y2="1"><stop stop-color="${a}"/><stop offset=".38" stop-color="${b}"/><stop offset=".76" stop-color="${b}"/><stop offset="1" stop-color="${c}"/></linearGradient>`,
     )
     .join('')}
  </defs>
  ${edges.map(([name, forward, backward], i) => `<g class="fork-edge ${name}" style="--edge:${i}"><path d="${forward}" marker-end="url(#${prefix}dir0)"/><path d="${backward}" marker-end="url(#${prefix}dir${name === 'lower' ? 2 : 1})"/><path d="${forward}" pathLength="1"/><path d="${backward}" pathLength="1"/></g>`).join('')}
  <g class="fork-factors">
   <text x="125" y="85">× x</text>
   <text x="327" y="44"></text>
   <text x="327" y="188"></text>
   <text x="614" y="47"></text>
   <text x="614" y="186"></text>
  </g>
  ${nodes
    .map(
      (
        [key, x, y, width, eq],
        i,
      ) => `<g class="fork-node fork-${key}" transform="translate(${x} ${y})">
   <rect x="${-width / 2}" y="-39" width="${width}" height="78" rx="${i === 0 ? 38 : 27}" fill="url(#${prefix}case${i < 2 ? 0 : i === 4 ? 2 : 1})"/>
   <text y="-4">${eq}</text><text class="fork-value" y="26"></text>
  </g>`,
    )
    .join('')}
 </svg>
 <svg role="img" class="fork-graph fork-mobile" viewBox="0 0 404 256" width="404" height="256">
  <defs>
   ${['#54e6ff', '#ffda73', '#c9a2ff'].map((col, i) => `<marker id="${prefix}mini${i}" markerWidth="4.8" markerHeight="4.8" viewBox="0 0 10 10" refX="9" refY="5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10 2 5Z" fill="${col}"/></marker>`).join('')}
  </defs>
  ${(
    [
      ['shared', 'M91 37H157', 'M157 37H91'],
      ['upper', 'M203 61C203 86 95 75 95 103', 'M95 103C95 75 203 86 203 61'],
      ['lower', 'M256 61C256 88 309 78 309 103', 'M309 103C309 78 256 88 256 61'],
      ['upper', 'M95 153C95 187 155 172 155 201', 'M155 201C155 172 95 187 95 153'],
      ['lower', 'M309 153C309 187 249 172 249 201', 'M249 201C249 172 309 187 309 153'],
    ] as const
  )
    .map(
      ([name, f, b]) =>
        `<g class="fork-edge ${name}"><path d="${f}" marker-end="url(#${prefix}mini0)"/><path d="${b}" marker-end="url(#${prefix}mini${name === 'lower' ? 2 : 1})"/><path d="${f}" pathLength="1"/><path d="${b}" pathLength="1"/></g>`,
    )
    .join('')}
  <g class="fork-factors"><text x="123" y="28"/><text x="76" y="78"/><text x="336" y="78"/><text x="79" y="192"/><text x="325" y="192"/></g>
  ${nodes
    .map(([key], i) => {
      const [x, y, width] = [
        [48, 37, 88],
        [246, 37, 173],
        [95, 128, 176],
        [309, 128, 176],
        [202, 226, 214],
      ][i];
      return `<g class="fork-node fork-${key}" transform="translate(${x} ${y})">
    <rect fill="url(#${prefix}case${i < 2 ? 0 : i === 4 ? 2 : 1})" x="${-width / 2}" y="-23" width="${width}" height="46" rx="17"/>
    <text y="7"></text></g>`;
    })
    .join('')}
 </svg>
 <div class="fork-math"><div></div><div></div></div>`;
  const picture = graph.querySelector('svg')!;
  const values = graph.querySelectorAll('.fork-value');
  const factors = graph.querySelectorAll('.fork-factors text');
  const mobile = graph.querySelector('svg.fork-mobile')!;
  const small = mobile.querySelectorAll('.fork-node text');
  // A hidden SVG cannot reliably supply paints to the second drawing on Safari.
  picture.querySelectorAll('linearGradient').forEach((g) => {
    const clone = g.cloneNode(true) as SVGLinearGradientElement;
    clone.id = g.id + '-small';
    mobile.querySelector('defs')!.append(clone);
  });
  mobile
    .querySelectorAll('rect')
    .forEach((r) => r.setAttribute('fill', r.getAttribute('fill')!.replace(')', '-small)')));
  const math = graph.querySelector('.fork-math')!;
  const phase = graph.querySelector('.fork-direction b')!;
  const info = graph.querySelector('.fork-direction span')!;
  const panel = document.createElement('div');
  panel.className = 'fork-edit';
  panel.innerHTML = `<button type="button" class="fork-try mask-try" aria-expanded="false" aria-controls="${prefix}adjust"></button>
  <div class="fork-inputs" id="${prefix}adjust" hidden>
   <div>${['w', 'x'].map((_, i) => `<label><span>${zh ? (i ? '输入 x' : '权重 w') : i ? 'Input x' : 'Weight w'} <strong></strong></span><input type="range" min="${i ? -3 : -2}" max="${i ? 3 : 2}" step="0.5" value="${i ? 2 : 1}"/></label>`).join('')}</div>
   <div class="fork-test"><button type="button">${zh ? '让两路抵消' : 'Make the paths cancel'}</button><button type="button">${zh ? '重置' : 'Reset'}</button><a href="/${zh ? 'zh' : 'en'}/explainers/backpropagation/?step=dh">${zh ? '查看完整网络' : 'See a full network'} →</a></div>
   <output aria-live="polite"></output>
  </div>`;
  const inputs = panel.querySelector<HTMLElement>('.fork-inputs')!;
  const manual = panel.querySelector('button')!;
  const [weight, input] = Array.from(inputs.querySelectorAll('input'));
  const [wLabel, xLabel] = Array.from(inputs.querySelectorAll('strong'));
  const [cancel, reset] = Array.from(inputs.querySelectorAll('button'));
  const feedback = inputs.querySelector('output')!;
  let step = 0;
  const render = (w: number, x: number, custom = false) => {
    const v = branchExample(w, x);
    const i = custom ? 3 : step;
    const reverse = i > 0;
    graph.dataset.frame = String(i);
    phase.textContent = reverse
      ? zh
        ? '← 反向传播'
        : '← Backward'
      : zh
        ? '正向计算 →'
        : 'Forward →';
    info.textContent = (
      zh
        ? ['先算 u，再走两路', '只看平方这一路', '两路相加', '用微小的改动核对']
        : ['Compute u once', 'Follow the square', 'Add at the fork', 'Check with a small nudge']
    )[i];
    picture.setAttribute(
      'aria-label',
      `w = ${num(w)}, x = ${num(x)}, u = wx = ${num(v.u)}, a = u² = ${num(v.a)}, b = 3u = ${num(v.b)}, L = a + b = ${num(v.L)}. ${info.textContent}`,
    );
    mobile.setAttribute('aria-label', picture.getAttribute('aria-label')!);
    nodes.forEach(([key], j) => {
      small[j].textContent = [
        `w = ${num(w)}`,
        `u = wx = ${num(v.u)}`,
        `a = u² = ${num(v.a)}`,
        `b = 3u = ${num(v.b)}`,
        `L = a + b = ${num(v.L)}`,
      ][j];
      values[j].textContent = num(v[key]);
    });
    const edgeLabels = reverse
      ? ['× x', '2u', i >= 2 ? '3' : '', '1', i >= 2 ? '1' : '']
      : ['× x', '( )²', '× 3', '+', '+'];
    factors.forEach((f, j) => (f.textContent = edgeLabels[j % 5]));
    const equation = [
      ['L = u² + 3u', `${num(v.a)} + ${num(v.b)} = <b>${num(v.L)}</b>`],
      ['∂L/∂a × da/du = 1 × 2u', `1 × ${num(2 * v.u)} = <b>${num(2 * v.u)}</b>`],
      [
        'dL/dw = (2u + 3) × x',
        `(<em>${num(2 * v.u)}</em> + <i>3</i>) × ${factor(x)} = <b>${num(v.dw)}</b>`,
      ],
      [
        `dL/dw = <em>2ux</em> + <i>3x</i> = <b>${num(v.dw)}</b>`,
        `<span class="fork-quotient"><span>${num(v.right)} − ${factor(v.left)}</span><span>0.02</span></span> ≈ <b>${num(v.estimate)}</b>`,
      ],
    ][i];
    math.firstElementChild!.innerHTML = equation[0];
    math.lastElementChild!.innerHTML = equation[1];
    if (!custom) return;
    wLabel.textContent = num(w);
    xLabel.textContent = num(x);
    const via = zh
      ? `上路贡献 ${num(v.throughA)}，下路贡献 ${num(v.throughB)}。`
      : `The square contributes ${num(v.throughA)} and the triple contributes ${num(v.throughB)}. `;
    feedback.textContent =
      via +
      (x === 0
        ? zh
          ? '输入为零，改权重也不会改变输出。'
          : 'With x = 0, changing w has no effect.'
        : v.dw === 0
          ? zh
            ? '两路刚好抵消。斜率为零，两路的斜率各自都不为零。'
            : 'The paths cancel exactly. Each slope is nonzero, yet the total is zero.'
          : zh
            ? `合计 ${num(v.dw)}。用 w ± 0.01 算出的斜率也为 ${num(v.estimate)}。`
            : `Together they give ${num(v.dw)}. The slope from w ± 0.01 is ${num(v.estimate)} too.`);
  };
  const toggle = (open: boolean) => {
    inputs.hidden = !open;
    manual.setAttribute('aria-expanded', String(open));
    manual.textContent = open
      ? zh
        ? '回到分步演示'
        : 'Back to guided steps'
      : zh
        ? '自己改 w 和 x'
        : 'Change w and x';
    panel.closest('.anim-box')?.classList.toggle('mask-custom', open);
  };
  const frame = (n: number) => {
    step = n;
    if (!inputs.hidden) {
      toggle(false);
      report('');
    } else if (!manual.textContent) toggle(false);
    render(1, 2);
  };
  const update = () => {
    render(+weight.value, +input.value, true);
    report([weight.value, input.value].join(','));
  };
  function restore(parts: number[]) {
    if (
      parts.length !== 2 ||
      Math.abs(parts[0]) > 2 ||
      Math.abs(parts[1]) > 3 ||
      parts.some((n) => !Number.isInteger(n * 2))
    )
      return;
    pause();
    weight.value = String(parts[0]);
    input.value = String(parts[1]);
    toggle(true);
    update();
  }
  manual.onclick = () => {
    if (!inputs.hidden) {
      frame(step);
      return;
    }
    pause();
    toggle(true);
    update();
    weight.focus({ preventScroll: true });
  };
  weight.oninput = input.oninput = update;
  cancel.onclick = () => {
    weight.value = '-0.5';
    input.value = '3';
    update();
  };
  reset.onclick = () => {
    weight.value = '1';
    input.value = '2';
    update();
  };
  return { graph, frame, inputs, manual, panel, restore };
}

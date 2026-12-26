/**
 * Stepped-scene player for AI-Wiki animations (see editorial/visual-pass/ANIMATION-STANDARD.md).
 *
 * Markup (written by scripts/apply-visual-pass.py):
 *   <figure data-anim="/anim/<topic>/<name>.json" data-lang="en">
 *     <img src="/anim/<topic>/<name>-en.svg" alt="..."> <figcaption>...</figcaption>
 *   </figure>
 * The <img> is the final frame; the player swaps in a live SVG and step controls.
 */
import '../styles/diagram.css';
import '../styles/mask-demo.css';
import { maskIllustration } from './mask-illustration';
type Bi = { en: string; zh: string };
type Val = number | string | Bi;
type Attrs = Record<string, Val>;
interface El {
  id: string;
  t: string;
  a: Attrs;
}
interface Step {
  cap: Bi;
  set?: Record<string, Attrs>;
}
interface Scene {
  v: number;
  w: number;
  h: number;
  bg: string;
  title: Bi;
  els: El[];
  steps: Step[];
}

const NS = 'http://www.w3.org/2000/svg';
const reduce = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const isBi = (v: unknown): v is Bi => typeof v === 'object' && v !== null && 'en' in v;
const ease = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

function hex(c: string) {
  const m = /^#([0-9a-f]{6})$/i.exec(c);
  return m ? [0, 2, 4].map((i) => parseInt(m[1].slice(i, i + 2), 16)) : null;
}
function lerp(a: Val, b: Val, t: number): Val {
  if (typeof a === 'number' && typeof b === 'number') return a + (b - a) * t;
  if (typeof a === 'string' && typeof b === 'string') {
    const ca = hex(a),
      cb = hex(b);
    if (ca && cb)
      return (
        '#' +
        ca
          .map((x, i) =>
            Math.round(x + (cb[i] - x) * t)
              .toString(16)
              .padStart(2, '0'),
          )
          .join('')
      );
    const na = a.match(/-?\d*\.?\d+(?:e-?\d+)?/g),
      nb = b.match(/-?\d*\.?\d+(?:e-?\d+)?/g);
    const sa = a.split(/-?\d*\.?\d+(?:e-?\d+)?/),
      sb = b.split(/-?\d*\.?\d+(?:e-?\d+)?/);
    if (na && nb && na.length === nb.length && sa.join('|') === sb.join('|')) {
      return sa
        .map((s, i) => s + (i < na.length ? (+na[i] + (+nb[i] - +na[i]) * t).toFixed(2) : ''))
        .join('');
    }
  }
  return t < 0.5 ? a : b;
}

function states(scene: Scene): Record<string, Attrs>[] {
  const base: Record<string, Attrs> = {};
  for (const e of scene.els) base[e.id] = { ...e.a };
  const out: Record<string, Attrs>[] = [];
  let cur = base;
  for (const s of scene.steps) {
    cur = Object.fromEntries(
      Object.entries(cur).map(([k, v]) => [k, { ...v, ...(s.set?.[k] || {}) }]),
    );
    out.push(cur);
  }
  return out;
}

// Subscripts Unicode cannot spell (J_f, vec_F, S_{tλ}): one-letter or Greek base (or "vec"), then _x or _{...}.
// Keep in step with _SUBPAT in scripts/animkit.py, which writes the same markup into the static SVGs.
const SUB = /(?<![A-Za-z_])(vec|[A-Za-zα-ωΑ-Ω])_(\{([^{}]+)\}|([A-Za-z0-9]+)(?![A-Za-z0-9_]))/g;
function runs(s: string): [string, boolean][] {
  const out: [string, boolean][] = [];
  let i = 0;
  for (const m of s.matchAll(SUB)) {
    out.push([s.slice(i, m.index) + m[1], false], [m[3] ?? m[4], true]);
    i = m.index! + m[0].length;
  }
  out.push([s.slice(i), false]);
  return out.filter(([x]) => x);
}
function setText(node: SVGElement, s: string) {
  if (node.getAttribute('data-t') === s) return;
  node.setAttribute('data-t', s);
  node.textContent = '';
  let down = false;
  for (const [x, sub] of runs(s)) {
    if (!sub && !down) {
      node.append(x);
      continue;
    }
    const t = document.createElementNS(NS, 'tspan');
    if (sub) {
      t.setAttribute('dy', '0.25em');
      t.setAttribute('font-size', '75%');
    } else t.setAttribute('dy', '-0.1875em');
    t.textContent = x;
    node.append(t);
    down = sub;
  }
}
function setCaption(el: HTMLElement, s: string) {
  el.textContent = '';
  for (const [x, sub] of runs(s)) {
    if (!sub) {
      el.append(x);
      continue;
    }
    const t = document.createElement('sub');
    t.textContent = x;
    el.append(t);
  }
}

// Keep the seven authored roles and numeric values. Only the interiors of
// solid shapes get light, so line dimensions, masks and axes stay exact.
const surfaces: Record<string, [string, string, string]> = {
  '#172136': ['#273f74', '#16294e', '#122243'],
  '#6cb6ff': ['#a1edff', '#60baff', '#4597ff'],
  '#5ad1b3': ['#95ffe0', '#59d4ba', '#30baae'],
  '#c39bff': ['#e3ccff', '#c69eff', '#ab86f8'],
  '#ff7a70': ['#ffac8a', '#ff8176', '#ff636a'],
  '#ffd866': ['#fff59d', '#ffda6d', '#ffb942'],
};
function apply(node: SVGElement, a: Attrs, lang: 'en' | 'zh') {
  for (const [k, raw] of Object.entries(a)) {
    const v = isBi(raw) ? raw[lang] : raw;
    if (k === 'text') setText(node, String(v));
    else if (k === 'o') node.setAttribute('opacity', String(v));
    else if (
      k === 'fill' &&
      typeof v === 'string' &&
      Object.hasOwn(surfaces, v) &&
      ['rect', 'circle'].includes(node.tagName)
    )
      node.setAttribute('fill', 'url(#' + node.dataset.markerPrefix + 'paint' + v.slice(1) + ')');
    else if (k === 'fill' && v === '#8b97ad' && node.tagName === 'text')
      node.setAttribute('fill', '#adc3e6');
    else
      node.setAttribute(
        k,
        typeof v === 'number'
          ? String(Math.round(v * 100) / 100)
          : String(v).replace('url(#ah', 'url(#' + node.dataset.markerPrefix + 'ah'),
      );
  }
}

export async function mountDiagram(fig: HTMLElement, index: number, signal?: AbortSignal) {
  const prefix = 'frame' + index + '-';
  const lang = (fig.dataset.lang === 'zh' ? 'zh' : 'en') as 'en' | 'zh';
  const zh = lang === 'zh';
  let scene: Scene;
  try {
    const response = await fetch(fig.dataset.anim!, { signal });
    if (!response.ok) throw new Error('Scene unavailable');
    scene = await response.json();
    if (!scene.steps.length || !scene.els.length) throw new Error('Empty diagram');
  } catch {
    if (signal?.aborted) return;
    // The pre-rendered final frame and its caption stay available offline.
    const retry = document.createElement('button');
    retry.className = 'button';
    retry.type = 'button';
    retry.textContent = zh ? '重新加载步骤' : 'Retry loading steps';
    retry.onclick = () => {
      retry.remove();
      mountDiagram(fig, index, signal);
    };
    fig.append(retry);
    return;
  }
  if (signal?.aborted) return;
  const st = states(scene);
  const svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('viewBox', `0 0 ${scene.w} ${scene.h}`);
  svg.setAttribute('role', 'img');
  svg.setAttribute(
    'aria-label',
    fig.querySelector('img')?.getAttribute('alt') || scene.title[lang],
  );
  svg.classList.add('anim-svg');
  svg.style.setProperty('--scene-height', String(scene.h));
  const defs = document.createElementNS(NS, 'defs');
  defs.innerHTML = ['#8b97ad', '#ffd866', '#6cb6ff', '#5ad1b3', '#ff7a70', '#c39bff', '#eef2f8']
    .map(
      (c) =>
        `<marker id="${prefix}ah${c.slice(1)}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="${c}"/></marker>`,
    )
    .join('');
  defs.innerHTML += Object.entries(surfaces)
    .map(
      ([id, [rim, face, shade]]) =>
        `<linearGradient id="${prefix}paint${id.slice(1)}" x2="0" y2="1"><stop stop-color="${rim}"/><stop offset=".33" stop-color="${face}"/><stop offset="1" stop-color="${shade}"/></linearGradient>`,
    )
    .join('');
  svg.append(defs);
  const nodes: Record<string, SVGElement> = {};
  for (const e of scene.els) {
    const n = document.createElementNS(NS, e.t) as SVGElement;
    n.dataset.markerPrefix = prefix;
    nodes[e.id] = n;
    svg.append(n);
  }
  const mask =
    fig.dataset.anim === '/anim/transformer/causal-mask-blocks-future-leak.json'
      ? maskIllustration(prefix, zh, () => stop())
      : null;
  // Some frames introduce an attribute (a new outline, dash pattern, etc.).
  // Going backwards must remove it, even if it is missing from the base record.
  const introduced = Object.entries(st.at(-1)!).flatMap(([id, attrs]) =>
    Object.keys(attrs)
      .filter((key) => !(key in st[0][id]))
      .map((key) => ({ id, key })),
  );
  const show = (k: number) => {
    if (mask) {
      mask.frame(k);
      return;
    }
    for (const { id, key } of introduced)
      if (!(key in st[k][id])) nodes[id].removeAttribute(key === 'o' ? 'opacity' : key);
    for (const id in nodes) apply(nodes[id], st[k][id], lang);
  };

  const stage = document.createElement('div');
  stage.className = 'anim-stage';
  stage.append(mask?.graph ?? svg);
  const cap = document.createElement('p');
  cap.className = 'anim-cap';
  cap.setAttribute('aria-live', 'polite');
  const bar = document.createElement('div');
  bar.className = 'anim-bar';
  const mk = (label: string, cls: string) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = cls;
    b.setAttribute('aria-label', label);
    bar.append(b);
    return b;
  };
  const play = mk(zh ? '播放' : 'Play', 'anim-play');
  const prev = mk(zh ? '上一步' : 'Previous step', 'anim-prev');
  const next = mk(zh ? '下一步' : 'Next step', 'anim-next');
  const icon = (path: string) =>
    `<svg width="19" height="19" viewBox="0 0 24 24" fill="none" aria-hidden="true" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"><path d="${path}"/></svg>`;
  prev.innerHTML = icon('M15 5l-7 7 7 7');
  next.innerHTML = icon('M9 5l7 7-7 7');
  const dots = document.createElement('div');
  dots.className = 'anim-dots';
  bar.append(dots);
  const count = document.createElement('span');
  count.className = 'anim-count';
  bar.append(count);
  const dotEls = scene.steps.map((_, i) => {
    const d = document.createElement('button');
    d.type = 'button';
    d.className = 'anim-dot';
    d.setAttribute('aria-label', zh ? `第 ${i + 1} 步` : `Step ${i + 1}`);
    d.title = scene.steps[i].cap[lang];
    d.onclick = () => {
      stop();
      go(i);
    };
    dots.append(d);
    return d;
  });

  const transcript = document.createElement('div');
  transcript.className = 'anim-transcript';
  const summary = mk(zh ? '查看每一步的说明' : 'Step-by-step transcript', 'transcript-toggle');
  summary.innerHTML =
    icon('M6 3h12a2 2 0 012 2v14a2 2 0 01-2 2H6a2 2 0 01-2-2V5a2 2 0 012-2ZM8 8h8M8 12h8M8 16h4') +
    '<span>' +
    (zh ? '逐步说明' : 'Transcript') +
    '</span>';
  summary.title = summary.getAttribute('aria-label')!;
  const list = document.createElement('ol');
  list.id = prefix + 'captions';
  summary.setAttribute('aria-controls', list.id);
  const reveal = (open: boolean) => {
    list.hidden = !open;
    summary.setAttribute('aria-expanded', String(open));
  };
  reveal(false);
  summary.onclick = () => {
    const open = Boolean(list.hidden);
    if (open) stop();
    reveal(open);
  };
  const lines = scene.steps.map((step, i) => {
    const li = document.createElement('li');
    const button = document.createElement('button');
    button.type = 'button';
    const number = document.createElement('span');
    number.textContent = String(i + 1);
    const explanation = document.createElement('span');
    setCaption(explanation, step.cap[lang]);
    button.append(number, explanation);
    button.onclick = () => {
      stop();
      go(i);
      if (stage.getBoundingClientRect().bottom < 120) stage.scrollIntoView({ block: 'center' });
    };
    li.append(button);
    list.append(li);
    return button;
  });
  // A click or key activates a single stop. Dragging the track previews
  // the nearest step without replaying a chain of interrupted transitions.
  let pointer: { id: number; x: number; moved: boolean } | null = null;
  dots.addEventListener('pointerdown', (event) => {
    if (!event.isPrimary || event.button !== 0) return;
    pointer = { id: event.pointerId, x: event.clientX, moved: false };
  });
  dots.addEventListener('pointermove', (event) => {
    if (!pointer || event.pointerId !== pointer.id) return;
    if (!pointer.moved && Math.abs(event.clientX - pointer.x) < 5) return;
    if (!pointer.moved) {
      stop();
      dots.setPointerCapture(pointer.id);
      pointer.moved = true;
    }
    const bounds = dots.getBoundingClientRect();
    const index = Math.min(
      dotEls.length - 1,
      Math.max(0, Math.floor(((event.clientX - bounds.left) * dotEls.length) / bounds.width)),
    );
    if (k !== index) {
      k = index;
      show(k);
      label();
    }
  });
  const release = () => {
    pointer = null;
  };
  for (const type of ['pointerup', 'pointercancel', 'lostpointercapture', 'pointerleave'])
    dots.addEventListener(type, release);
  transcript.append(list);
  const speed = document.createElement('select');
  speed.className = 'anim-speed';
  speed.setAttribute('aria-label', zh ? '播放速度' : 'Playback speed');
  for (const factor of [0.5, 1, 1.5, 2])
    speed.add(new Option(factor + '×', String(factor), false, factor === 1));
  const examples = mask
    ? [
        zh
          ? '词 1 要从这三个向量里取信息。它现在能看到所有的词。'
          : 'Word 1 can use all three vectors. The bars show how much it takes from each word.',
        zh
          ? '词 1 和词 3 得分相同，各占约 40%。词 1 的第一个数从 1 变成了 0.80。'
          : 'Words 1 and 3 tie at about 40% each. The first number of word 1 changes from 1 to 0.80.',
        zh
          ? '只把词 3 换成 [8, −3]。词 1 的第一个数就从 0.80 跳到了 7.92。'
          : 'Change just word 3 to [8, −3]. The first number of word 1 jumps from 0.80 to 7.92.',
        zh
          ? '把词 3 换回来，再遮住后文。词 1 只能读到自己，权重是 100%。'
          : 'Put word 3 back and hide future words. Word 1 now assigns 100% of its attention to itself.',
        zh
          ? '再次修改词 3。词 1 的结果还是 [1, 0]。你能找到变化没传过来的原因吗？'
          : 'Change word 3 again. Word 1 still outputs [1, 0]. Which two weights keep the change out?',
        zh
          ? '词 2 和词 3 的权重都为零。训练时把目标错开一位，再遮住未来的位置，模型就看不到要预测的词。'
          : 'Both later weights are zero. Shift the target one place and mask the future so the answer stays out of view.',
      ]
    : null;
  if (examples)
    lines.forEach((btn, i) => setCaption(btn.lastElementChild as HTMLElement, examples[i]!));
  let k = 0,
    raf = 0,
    timer = 0,
    playing = false,
    auto = !reduce();
  const label = () => {
    setCaption(cap, examples?.[k] ?? scene.steps[k].cap[lang]);
    count.textContent = `${k + 1} / ${scene.steps.length}`;
    dotEls.forEach((d, i) => {
      d.classList.toggle('on', i === k);
      d.classList.toggle('past', i < k);
      d.setAttribute('aria-pressed', String(i === k));
      lines[i]!.setAttribute('aria-pressed', String(i === k));
    });
    if (modal.open && !list.hidden) {
      const row = lines[k]!.getBoundingClientRect(),
        wrap = transcript.getBoundingClientRect();
      if (row.top < wrap.top || row.bottom > wrap.bottom)
        transcript.scrollTop += row.top - wrap.top - 8;
    }
    prev.disabled = k === 0;
    next.disabled = k === scene.steps.length - 1;
    play.classList.toggle('paused', playing);
    play.classList.toggle('replay', !playing && k === scene.steps.length - 1);
    play.innerHTML = playing
      ? icon('M8 5v14M16 5v14')
      : k === scene.steps.length - 1
        ? icon('M3 5v6h6M4 10a8 8 0 118 10 8 8 0 01-7-4')
        : '<svg width="21" height="21" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4Q6 2 8 3L21 11Q23 12 21 13L8 21Q6 22 6 20Z" fill="currentColor"/></svg>';
    play.setAttribute(
      'aria-label',
      playing
        ? zh
          ? '暂停'
          : 'Pause'
        : k === scene.steps.length - 1
          ? zh
            ? '重新播放'
            : 'Replay'
          : zh
            ? '播放'
            : 'Play',
    );
  };
  const go = (to: number) => {
    cancelAnimationFrame(raf);
    const fromIndex = k,
      from = st[k];
    k = to;
    label();
    if (mask || reduce() || Math.abs(to - fromIndex) > 1) {
      show(k);
      return;
    }
    // Repaint only the changing attributes. Large matrices often have 200+
    // stationary labels. No layout reads are needed on the animation path.
    const moving = Object.keys(nodes).flatMap((id) => {
      const a = from[id],
        b = st[k][id];
      const keys = [...new Set([...Object.keys(a), ...Object.keys(b)])].filter(
        (key) => a[key] !== b[key],
      );
      return keys.length ? [{ id, a, b, keys }] : [];
    });
    if (!moving.length) return;
    const t0 = performance.now(),
      dur = 700 / Number(speed.value);
    const frame = (now: number) => {
      const t = Math.max(0, Math.min(1, (now - t0) / dur)),
        e = ease(t);
      for (const { id, a, b, keys } of moving) {
        const mix: Attrs = {};
        for (const key of keys) {
          const va = isBi(a[key]) ? (a[key] as Bi)[lang] : a[key],
            vb = isBi(b[key]) ? (b[key] as Bi)[lang] : b[key];
          if (key === 'text') mix[key] = (e < 0.5 ? va : vb) ?? '';
          else if (va === undefined || vb === undefined) mix[key] = (vb ?? va)!;
          else mix[key] = lerp(va, vb, e);
        }
        // text swaps fade through the midpoint
        if (
          a.text !== undefined &&
          b.text !== undefined &&
          JSON.stringify(a.text) !== JSON.stringify(b.text)
        ) {
          const origin = e < 0.5 ? a : b;
          mix.o = (typeof origin.o === 'number' ? origin.o : 1) * Math.abs(1 - 2 * e);
        }
        apply(nodes[id], mix, lang);
      }
      if (t < 1) raf = requestAnimationFrame(frame);
      else show(k);
    };
    raf = requestAnimationFrame(frame);
  };
  const hold = () =>
    (Math.max(2700, (examples?.[k] ?? scene.steps[k].cap[lang]).length * (zh ? 150 : 55)) + 700) /
    Number(speed.value);
  const tick = () => {
    if (!playing) return;
    if (k >= scene.steps.length - 1) {
      stop();
      return;
    }
    go(k + 1);
    if (k === scene.steps.length - 1) {
      playing = false;
      label();
    } else timer = window.setTimeout(tick, hold());
  };
  const start = () => {
    auto = false;
    if (mask && !mask.inputs.hidden) mask.frame(k);
    if (k === scene.steps.length - 1) {
      show(0);
      k = 0;
      label();
    }
    playing = true;
    label();
    clearTimeout(timer);
    timer = window.setTimeout(tick, hold());
  };
  function stop() {
    auto = false;
    playing = false;
    clearTimeout(timer);
    cancelAnimationFrame(raf);
    if (!mask) show(k);
    label();
  }
  speed.onchange = () => {
    box.style.setProperty('--motion-time', String(640 / Number(speed.value)) + 'ms');
    if (playing) {
      clearTimeout(timer);
      timer = window.setTimeout(tick, hold());
    }
  };
  play.onclick = () => (playing ? stop() : start());
  prev.onclick = () => {
    stop();
    if (k > 0) go(k - 1);
  };
  next.onclick = () => {
    stop();
    if (k < scene.steps.length - 1) go(k + 1);
  };

  const img = fig.querySelector('picture, img');
  const head = document.createElement('p');
  head.className = 'anim-title';
  head.textContent = mask
    ? zh
      ? '为什么要遮住下一个词？'
      : 'Why hide the next word?'
    : scene.title[lang];
  const box = document.createElement('div');
  box.className = 'anim-box';
  const top = document.createElement('div');
  top.className = 'anim-head';
  const expand = document.createElement('button');
  expand.className = 'anim-expand';
  expand.type = 'button';
  const enlarge = zh ? '放大图解' : 'Enlarge';
  const setExpand = (open: boolean) => {
    const label = open ? (zh ? '关闭' : 'Close') : enlarge;
    expand.innerHTML =
      icon(open ? 'M5 5l14 14M19 5L5 19' : 'M15 3h6v6M3 9V3h6M3 15v6h6M21 15v6h-6') +
      '<span>' +
      label +
      '</span>';
    expand.setAttribute('aria-label', label);
    expand.title = label;
  };
  setExpand(false);
  expand.setAttribute('aria-haspopup', 'dialog');
  const modal = document.createElement('dialog');
  modal.className = 'anim-modal';
  modal.setAttribute('aria-label', scene.title[lang]);
  const placeholder = document.createElement('div');
  placeholder.className = 'anim-placeholder';
  const keys = document.createElement('small');
  keys.className = 'anim-keys';
  keys.textContent = zh
    ? '← → 切换步骤 · 空格播放或暂停 · Esc 退出'
    : '← → change step · Space plays or pauses · Esc closes';
  top.append(head, expand, speed);
  box.append(top, stage, cap);
  if (mask) {
    stage.append(mask.panel);
    box.classList.add('with-mask');
    dots.querySelectorAll('button').forEach((d, i) => (d.title = examples![i]!));
  }
  box.append(bar, transcript);
  box.setAttribute('role', 'group');
  box.setAttribute('aria-label', scene.title[lang]);
  box.tabIndex = 0;
  box.addEventListener('keydown', (e) => {
    if (
      e.altKey ||
      e.metaKey ||
      e.ctrlKey ||
      e.target === speed ||
      e.target instanceof HTMLInputElement
    )
      return;
    if (e.key === ' ' && e.target === box) {
      e.preventDefault();
      play.click();
      return;
    }
    const to = (
      { ArrowLeft: k - 1, ArrowRight: k + 1, Home: 0, End: scene.steps.length - 1 } as Record<
        string,
        number
      >
    )[e.key];
    if (to === undefined) return;
    e.preventDefault();
    stop();
    go(Math.min(scene.steps.length - 1, Math.max(0, to)));
    if (e.target instanceof HTMLElement && e.target.classList.contains('anim-dot'))
      dotEls[k]?.focus();
    if (e.target instanceof HTMLElement && e.target.closest('.anim-transcript')) lines[k]?.focus();
  });
  // The transcript may grow after a jump. Keep the transport controls
  // stable as captions change line count on narrow screens.
  const ghost = document.createElement('div');
  ghost.className = 'anim-ghost';
  ghost.setAttribute('aria-hidden', 'true');
  for (const line of lines) ghost.append(line.lastElementChild!.cloneNode(true));
  const captions = document.createElement('div');
  captions.className = 'anim-captions';
  cap.before(captions);
  captions.append(ghost, cap);
  let wasOpen = false;
  expand.onclick = () => {
    if (modal.open) {
      modal.close();
      return;
    }
    stop();
    wasOpen = !list.hidden;
    placeholder.style.height = box.offsetHeight + 'px';
    box.replaceWith(placeholder);
    setExpand(true);
    expand.removeAttribute('aria-haspopup');
    box.append(keys);
    modal.append(box);
    modal.showModal();
    reveal(true);
    label();
    box.focus({ preventScroll: true });
  };
  modal.onclose = () => {
    stop();
    keys.remove();
    setExpand(false);
    expand.setAttribute('aria-haspopup', 'dialog');
    placeholder.replaceWith(box);
    reveal(wasOpen);
    expand.focus({ preventScroll: true });
  };
  modal.addEventListener('click', (event) => {
    if (event.target === modal) modal.close();
  });
  if (img) img.replaceWith(box);
  else fig.prepend(box);
  document.body.append(modal);
  fig.classList.add('anim-live');

  k = 0;
  show(0);
  label();
  const io = new IntersectionObserver(
    (entries) => {
      if (modal.open) return;
      for (const entry of entries) {
        if (
          entry.isIntersecting &&
          entry.intersectionRatio >= 0.55 &&
          auto &&
          !document.hidden &&
          !reduce()
        )
          start();
        if (!entry.isIntersecting && playing) stop();
      }
    },
    { threshold: [0, 0.55] },
  );
  io.observe(stage);
  document.addEventListener(
    'visibilitychange',
    () => {
      if (document.hidden && playing) stop();
    },
    { signal },
  );
  window.matchMedia('(prefers-reduced-motion: reduce)').addEventListener(
    'change',
    () => {
      if (reduce()) stop();
    },
    { signal },
  );
  signal?.addEventListener(
    'abort',
    () => {
      stop();
      io.disconnect();
      modal.onclose = null;
      modal.close();
      modal.remove();
    },
    { once: true },
  );
}

export function initAnimations() {
  const figs = [...document.querySelectorAll<HTMLElement>('figure[data-anim]:not(.anim-live)')];
  if (!figs.length) return;
  figs.forEach((f, i) => {
    if (!f.id) f.id = i ? `diagram-${i + 1}` : 'diagram';
  });
  const io = new IntersectionObserver(
    (en) => {
      for (const x of en)
        if (x.isIntersecting) {
          io.unobserve(x.target);
          mountDiagram(x.target as HTMLElement, figs.indexOf(x.target as HTMLElement));
        }
    },
    { rootMargin: '400px 0px' },
  );
  figs.forEach((f, i) => {
    // Readers can reach the first player by keyboard even when the exercise above is tall.
    if (i === 0) void mountDiagram(f, i);
    else io.observe(f);
    if (location.hash === '#' + f.id) f.scrollIntoView({ block: 'start', behavior: 'instant' });
  });
}

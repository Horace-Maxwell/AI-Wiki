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

function apply(node: SVGElement, a: Attrs, lang: 'en' | 'zh') {
  for (const [k, raw] of Object.entries(a)) {
    const v = isBi(raw) ? raw[lang] : raw;
    if (k === 'text') setText(node, String(v));
    else if (k === 'o') node.setAttribute('opacity', String(v));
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
  const bg = document.createElementNS(NS, 'rect');
  Object.entries({ width: scene.w, height: scene.h, rx: 14, fill: scene.bg }).forEach(([k, v]) =>
    bg.setAttribute(k, String(v)),
  );
  svg.append(bg);
  const defs = document.createElementNS(NS, 'defs');
  defs.innerHTML = ['#8b97ad', '#ffd866', '#6cb6ff', '#5ad1b3', '#ff7a70', '#c39bff', '#eef2f8']
    .map(
      (c) =>
        `<marker id="${prefix}ah${c.slice(1)}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="${c}"/></marker>`,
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
  const show = (k: number) => {
    for (const id in nodes) apply(nodes[id], st[k][id], lang);
  };

  const stage = document.createElement('div');
  stage.className = 'anim-stage';
  stage.append(svg);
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
  const prev = mk(zh ? '上一步' : 'Previous step', 'anim-prev');
  const play = mk(zh ? '播放' : 'Play', 'anim-play');
  const next = mk(zh ? '下一步' : 'Next step', 'anim-next');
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
    d.onclick = () => {
      stop();
      go(i);
    };
    dots.append(d);
    return d;
  });

  const transcript = document.createElement('details');
  transcript.className = 'anim-transcript';
  const summary = document.createElement('summary');
  summary.textContent = zh ? '每一步的说明' : 'Step-by-step transcript';
  const list = document.createElement('ol');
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
  transcript.append(summary, list);
  const speed = document.createElement('select');
  speed.className = 'anim-speed';
  speed.setAttribute('aria-label', zh ? '播放速度' : 'Playback speed');
  for (const factor of [0.5, 1, 1.5, 2])
    speed.add(new Option(factor + '×', String(factor), false, factor === 1));
  bar.append(speed);
  let k = 0,
    raf = 0,
    timer = 0,
    playing = false,
    auto = !reduce();
  const label = () => {
    setCaption(cap, scene.steps[k].cap[lang]);
    count.textContent = `${k + 1} / ${scene.steps.length}`;
    dotEls.forEach((d, i) => {
      d.classList.toggle('on', i === k);
      d.setAttribute('aria-pressed', String(i === k));
      lines[i]!.setAttribute('aria-pressed', String(i === k));
    });
    prev.disabled = k === 0;
    next.disabled = k === scene.steps.length - 1;
    play.classList.toggle('paused', playing);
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
    if (reduce() || Math.abs(to - fromIndex) > 1) {
      show(k);
      return;
    }
    const t0 = performance.now(),
      dur = 700 / Number(speed.value);
    const frame = (now: number) => {
      const t = Math.min(1, (now - t0) / dur),
        e = ease(t);
      for (const id in nodes) {
        const a = from[id],
          b = st[k][id],
          mix: Attrs = {};
        for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) {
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
          const base = typeof b.o === 'number' ? b.o : 1;
          mix.o = base * Math.abs(1 - 2 * e);
        }
        apply(nodes[id], mix, lang);
      }
      if (t < 1) raf = requestAnimationFrame(frame);
      else show(k);
    };
    raf = requestAnimationFrame(frame);
  };
  const hold = () =>
    (Math.max(2200, scene.steps[k].cap[lang].length * (zh ? 150 : 55)) + 700) / Number(speed.value);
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
    show(k);
    label();
  }
  speed.onchange = () => {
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
  head.textContent = scene.title[lang];
  const box = document.createElement('div');
  box.className = 'anim-box';
  const top = document.createElement('div');
  top.className = 'anim-head';
  const expand = document.createElement('button');
  expand.className = 'anim-expand';
  expand.type = 'button';
  const enlarge = zh ? '放大图解' : 'Enlarge';
  expand.textContent = enlarge;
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
  top.append(head, expand);
  box.append(top, stage, cap, bar, transcript);
  box.setAttribute('role', 'group');
  box.setAttribute('aria-label', scene.title[lang]);
  box.tabIndex = 0;
  box.addEventListener('keydown', (e) => {
    if (e.altKey || e.metaKey || e.ctrlKey || e.target === speed) return;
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
  });
  let wasOpen = false;
  expand.onclick = () => {
    if (modal.open) {
      modal.close();
      return;
    }
    stop();
    wasOpen = transcript.open;
    placeholder.style.height = box.offsetHeight + 'px';
    box.replaceWith(placeholder);
    expand.textContent = zh ? '关闭' : 'Close';
    expand.removeAttribute('aria-haspopup');
    box.append(keys);
    modal.append(box);
    modal.showModal();
    transcript.open = true;
    box.focus({ preventScroll: true });
  };
  modal.onclose = () => {
    stop();
    keys.remove();
    expand.textContent = enlarge;
    expand.setAttribute('aria-haspopup', 'dialog');
    placeholder.replaceWith(box);
    transcript.open = wasOpen;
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

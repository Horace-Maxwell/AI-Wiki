/**
 * Stepped-scene player for AI-Wiki animations (see editorial/visual-pass/ANIMATION-STANDARD.md).
 *
 * Markup (written by scripts/apply-visual-pass.py):
 *   <figure data-anim="/anim/<topic>/<name>.json" data-lang="en">
 *     <img src="/anim/<topic>/<name>-en.svg" alt="..."> <figcaption>...</figcaption>
 *   </figure>
 * The <img> is the final frame; the player swaps in a live SVG and step controls.
 */
type Bi = { en: string; zh: string };
type Val = number | string | Bi;
type Attrs = Record<string, Val>;
interface El { id: string; t: string; a: Attrs }
interface Step { cap: Bi; set?: Record<string, Attrs> }
interface Scene { v: number; w: number; h: number; bg: string; title: Bi; els: El[]; steps: Step[] }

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
    const ca = hex(a), cb = hex(b);
    if (ca && cb) return '#' + ca.map((x, i) => Math.round(x + (cb[i] - x) * t).toString(16).padStart(2, '0')).join('');
    const na = a.match(/-?\d*\.?\d+(?:e-?\d+)?/g), nb = b.match(/-?\d*\.?\d+(?:e-?\d+)?/g);
    const sa = a.split(/-?\d*\.?\d+(?:e-?\d+)?/), sb = b.split(/-?\d*\.?\d+(?:e-?\d+)?/);
    if (na && nb && na.length === nb.length && sa.join('|') === sb.join('|')) {
      return sa.map((s, i) => s + (i < na.length ? (+na[i] + (+nb[i] - +na[i]) * t).toFixed(2) : '')).join('');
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
    cur = Object.fromEntries(Object.entries(cur).map(([k, v]) => [k, { ...v, ...(s.set?.[k] || {}) }]));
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
    if (!sub && !down) { node.append(x); continue; }
    const t = document.createElementNS(NS, 'tspan');
    if (sub) { t.setAttribute('dy', '0.25em'); t.setAttribute('font-size', '75%'); }
    else t.setAttribute('dy', '-0.1875em');
    t.textContent = x; node.append(t); down = sub;
  }
}
function setCaption(el: HTMLElement, s: string) {
  el.textContent = '';
  for (const [x, sub] of runs(s)) {
    if (!sub) { el.append(x); continue; }
    const t = document.createElement('sub'); t.textContent = x; el.append(t);
  }
}

function apply(node: SVGElement, a: Attrs, lang: 'en' | 'zh') {
  for (const [k, raw] of Object.entries(a)) {
    const v = isBi(raw) ? raw[lang] : raw;
    if (k === 'text') setText(node, String(v));
    else if (k === 'o') node.setAttribute('opacity', String(v));
    else node.setAttribute(k, typeof v === 'number' ? String(Math.round(v * 100) / 100) : String(v));
  }
}

async function mount(fig: HTMLElement) {
  const lang = (fig.dataset.lang === 'zh' ? 'zh' : 'en') as 'en' | 'zh';
  const zh = lang === 'zh';
  let scene: Scene;
  try { scene = await (await fetch(fig.dataset.anim!)).json(); } catch { return; }
  const st = states(scene);
  const svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('viewBox', `0 0 ${scene.w} ${scene.h}`);
  svg.setAttribute('role', 'img');
  svg.setAttribute('aria-label', fig.querySelector('img')?.getAttribute('alt') || scene.title[lang]);
  svg.classList.add('anim-svg');
  const bg = document.createElementNS(NS, 'rect');
  Object.entries({ width: scene.w, height: scene.h, rx: 14, fill: scene.bg }).forEach(([k, v]) => bg.setAttribute(k, String(v)));
  svg.append(bg);
  const defs = document.createElementNS(NS, 'defs');
  defs.innerHTML = ['#8b97ad', '#ffd866', '#6cb6ff', '#5ad1b3', '#ff7a70', '#c39bff', '#eef2f8']
    .map((c) => `<marker id="ah${c.slice(1)}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="${c}"/></marker>`).join('');
  svg.append(defs);
  const nodes: Record<string, SVGElement> = {};
  for (const e of scene.els) {
    const n = document.createElementNS(NS, e.t) as SVGElement;
    nodes[e.id] = n; svg.append(n);
  }
  const show = (k: number) => { for (const id in nodes) apply(nodes[id], st[k][id], lang); };

  const stage = document.createElement('div'); stage.className = 'anim-stage'; stage.append(svg);
  const cap = document.createElement('p'); cap.className = 'anim-cap'; cap.setAttribute('aria-live', 'polite');
  const bar = document.createElement('div'); bar.className = 'anim-bar';
  const mk = (label: string, cls: string) => { const b = document.createElement('button'); b.type = 'button'; b.className = cls; b.setAttribute('aria-label', label); bar.append(b); return b; };
  const prev = mk(zh ? '上一步' : 'Previous step', 'anim-prev');
  const play = mk(zh ? '播放' : 'Play', 'anim-play');
  const next = mk(zh ? '下一步' : 'Next step', 'anim-next');
  const dots = document.createElement('div'); dots.className = 'anim-dots'; bar.append(dots);
  const count = document.createElement('span'); count.className = 'anim-count'; bar.append(count);
  const dotEls = scene.steps.map((_, i) => {
    const d = document.createElement('button'); d.type = 'button'; d.className = 'anim-dot';
    d.setAttribute('aria-label', zh ? `第 ${i + 1} 步` : `Step ${i + 1}`);
    d.onclick = () => { stop(); go(i); }; dots.append(d); return d;
  });

  let k = 0, raf = 0, timer = 0, playing = false;
  const label = () => {
    setCaption(cap, scene.steps[k].cap[lang]);
    count.textContent = `${k + 1} / ${scene.steps.length}`;
    dotEls.forEach((d, i) => d.classList.toggle('on', i === k));
    prev.disabled = k === 0; next.disabled = k === scene.steps.length - 1;
    play.classList.toggle('paused', playing);
    play.setAttribute('aria-label', playing ? (zh ? '暂停' : 'Pause') : k === scene.steps.length - 1 ? (zh ? '重新播放' : 'Replay') : (zh ? '播放' : 'Play'));
  };
  const go = (to: number) => {
    cancelAnimationFrame(raf);
    const from = st[k]; k = to; label();
    if (reduce()) { show(k); return; }
    const t0 = performance.now(), dur = 700;
    const frame = (now: number) => {
      const t = Math.min(1, (now - t0) / dur), e = ease(t);
      for (const id in nodes) {
        const a = from[id], b = st[k][id], mix: Attrs = {};
        for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) {
          const va = isBi(a[key]) ? (a[key] as Bi)[lang] : a[key], vb = isBi(b[key]) ? (b[key] as Bi)[lang] : b[key];
          if (key === 'text') mix[key] = (e < 0.5 ? va : vb) ?? '';
          else if (va === undefined || vb === undefined) mix[key] = (vb ?? va)!;
          else mix[key] = lerp(va, vb, e);
        }
        // text swaps fade through the midpoint
        if (a.text !== undefined && b.text !== undefined && JSON.stringify(a.text) !== JSON.stringify(b.text)) {
          const base = typeof b.o === 'number' ? b.o : 1;
          mix.o = base * Math.abs(1 - 2 * e);
        }
        apply(nodes[id], mix, lang);
      }
      if (t < 1) raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);
  };
  const hold = () => Math.max(2200, scene.steps[k].cap[lang].length * (zh ? 150 : 55)) + 700;
  const tick = () => {
    if (!playing) return;
    if (k >= scene.steps.length - 1) { stop(); return; }
    go(k + 1); timer = window.setTimeout(tick, hold());
  };
  const start = () => {
    if (reduce()) return;
    if (k === scene.steps.length - 1) { show(0); k = 0; label(); }
    playing = true; label(); clearTimeout(timer); timer = window.setTimeout(tick, hold());
  };
  function stop() { playing = false; clearTimeout(timer); label(); }
  play.onclick = () => (playing ? stop() : start());
  prev.onclick = () => { stop(); if (k > 0) go(k - 1); };
  next.onclick = () => { stop(); if (k < scene.steps.length - 1) go(k + 1); };

  const img = fig.querySelector('picture, img');
  const head = document.createElement('p'); head.className = 'anim-title'; head.textContent = scene.title[lang];
  const box = document.createElement('div'); box.className = 'anim-box';
  box.append(head, stage, cap, bar);
  if (img) img.replaceWith(box); else fig.prepend(box);
  fig.classList.add('anim-live');

  if (reduce()) { k = scene.steps.length - 1; show(k); label(); return; }
  k = 0; show(0); label();
  const io = new IntersectionObserver((en) => {
    if (en.some((x) => x.isIntersecting && x.intersectionRatio > 0.55)) { io.disconnect(); start(); }
  }, { threshold: [0.55] });
  io.observe(stage);
}

export function initAnimations() {
  const figs = [...document.querySelectorAll<HTMLElement>('figure[data-anim]:not(.anim-live)')];
  if (!figs.length) return;
  const io = new IntersectionObserver((en) => {
    for (const x of en) if (x.isIntersecting) { io.unobserve(x.target); mount(x.target as HTMLElement); }
  }, { rootMargin: '400px 0px' });
  figs.forEach((f) => io.observe(f));
}

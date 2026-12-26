/** Check final SVG geometry, including steps that never occur in a static thumbnail.
 * Native Chrome metrics on the current platform. Bounding boxes are a screening tool:
 * ascenders and descenders may share white space. See --details for review cases. */
import { chromium } from '@playwright/test';
import { globSync, readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { stripTypeScriptTypes } from 'node:module';
const source = stripTypeScriptTypes(readFileSync('src/lib/diagram-frame.ts', 'utf8'));
const diagrams = globSync('public/anim/*/*.json').sort();
const root = readFileSync('src/styles/global.css', 'utf8').split('}')[0] + '}';
const browser = await chromium.launch({ channel: process.env.CI ? undefined : 'chrome' });
try {
  const page = await browser.newPage({ reducedMotion: 'reduce' });
  await page.setContent(
    `<style>${root}${readFileSync('src/styles/diagram.css', 'utf8')}</style><svg class="anim-svg"></svg>`,
  );
  await page.addScriptTag({
    type: 'module',
    content: source + '\n globalThis.paint={apply,states, NS,measureFrames};',
  });
  await page.waitForFunction(() => Reflect.get(window, 'paint'));
  const report = { scenes: 0, frames: 0, texts: 0, clipped: [], overlap: [], extents: [] };
  for (let i = 0; i < diagrams.length; i += 40) {
    const rows = diagrams
      .slice(i, i + 40)
      .map((file) => [file.slice(12, -5), JSON.parse(readFileSync(file, 'utf8'))]);
    const result = await page.evaluate((rows) => {
      const svg = document.querySelector('svg');
      const { apply, states, NS, measureFrames } = Reflect.get(window, 'paint');
      const clipped = new Map(),
        overlap = new Map(),
        extents = [];
      let texts = 0,
        frames = 0;
      for (const [id, s] of rows) {
        const timeline = states(s, '/anim/' + id + '.json');
        svg.setAttribute('viewBox', `0 0 ${s.w} ${s.h}`);
        svg.setAttribute('width', s.w);
        svg.setAttribute('height', s.h);
        for (const lang of ['en', 'zh']) {
          const wrap = document.createElementNS(NS, 'g');
          document.documentElement.lang = lang;
          svg.replaceChildren(wrap);
          const cam = measureFrames(svg, s, timeline, lang);
          const frameElements = timeline.map((frame) => {
            const batch = document.createElementNS(NS, 'g');
            wrap.append(batch);
            const visible = [];
            for (const entry of s.els) {
              const attrs = frame[entry.id];
              if (!+attrs.o) continue;
              const el = document.createElementNS(NS, entry.t);
              apply(el, attrs, lang);
              batch.append(el);
              if (entry.t === 'text' && el.textContent.trim() && +attrs.o >= 0.4)
                visible.push([el, entry.id]);
            }
            return visible;
          });
          const b = wrap.getBBox(),
            left = Math.floor(b.x),
            right = Math.ceil(b.x + b.width),
            top = Math.floor(b.y),
            bottom = Math.ceil(b.y + b.height);
          extents.push({ id, lang, left, top, right, bottom, h: s.h });
          frameElements.forEach((group, k) => {
            frames++;
            const boxes = group.map(([el, key]) => {
              const { x, y, width: w, height: h } = el.getBBox();
              const t = el.textContent,
                info = { id, lang, k: k + 1, key, t };
              texts++;
              const cut = Math.max(
                cam.x - x,
                cam.y - y,
                x + w - cam.x - cam.width,
                y + h - cam.y - cam.height,
              );
              if (cut > 1)
                clipped.set([id, lang, key].join('/'), { ...info, cut: +cut.toFixed(2) });
              return { x, y, w, h, info };
            });
            for (let a = 0; a < boxes.length; a++) {
              const r = boxes[a];
              for (const q of boxes.slice(a + 1)) {
                const dx = Math.min(r.x + r.w, q.x + q.w) - Math.max(r.x, q.x);
                const dy = Math.min(r.y + r.h, q.y + q.h) - Math.max(r.y, q.y);
                if (dx > 1 && dy > 0.45 * Math.min(r.h, q.h)) {
                  const key = [id, lang, r.info.key, q.info.key].join('/');
                  if ((overlap.get(key)?.dx ?? 0) < dx)
                    overlap.set(key, {
                      ...r.info,
                      other: q.info.key,
                      otherText: q.info.t,
                      dx: +dx.toFixed(2),
                      dy: +dy.toFixed(2),
                    });
                }
              }
            }
          });
        }
      }
      return {
        frames,
        texts,
        clipped: [...clipped.values()],
        overlap: [...overlap.values()],
        extents,
      };
    }, rows);
    report.scenes += rows.length;
    for (const key of ['frames', 'texts']) report[key] += result[key];
    for (const key of ['clipped', 'overlap', 'extents']) report[key].push(...result[key]);
  }
  if (process.argv.includes('--details')) {
    mkdirSync('.cache', { recursive: true });
    writeFileSync('.cache/diagram-geometry.json', JSON.stringify(report));
  }
  console.log(
    JSON.stringify({
      ...report,
      clipped: report.clipped.length,
      overlap: report.overlap.length,
      extents: undefined,
    }),
  );
  if (
    !report.scenes ||
    !report.frames ||
    !report.texts ||
    report.clipped.length ||
    report.overlap.length
  )
    process.exitCode = 1;
} finally {
  await browser.close();
}

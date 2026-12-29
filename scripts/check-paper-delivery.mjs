/** Read-only. Compare a loopback preview or the published paper edition with
 * the selected checkout. No cookies, authentication, redirects or writes.
 * Only first-party files are requested. Never run code from the archive. */
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { setTimeout as delay } from 'node:timers/promises';
import { unzipSync } from 'fflate';

const flags = process.argv.slice(2);
const live = flags[0] === '--production';
assert(
  flags.length <= 1 && (flags.length === 0 || live || /^--port=\d{4,5}$/.test(flags[0])),
  'Use --production or --port=4421',
);
const base = live
  ? 'https://ai-wiki.horace-maxwell-dong.workers.dev'
  : 'http://127.0.0.1:' + (flags[0]?.slice(7) ?? '4421');
const local = (p) => readFileSync('dist' + p + (p.endsWith('/') ? 'index.html' : ''));
const digest = (b) => createHash('sha256').update(b).digest('hex');
const sizeCap = 25 * 1024 ** 2;
let requests = 0,
  retries = 0;
const unique = new Set();
async function read(path) {
  assert(/^\/(?:[A-Za-z0-9._-]+\/)*[A-Za-z0-9._-]*$/.test(path) && !path.includes('..'));
  const url = base + path;
  for (let i = 0; ; i++) {
    let response, body;
    try {
      requests++;
      response = await fetch(url, { redirect: 'error', signal: AbortSignal.timeout(45000) });
      if ([408, 429, 500, 502, 503, 504].includes(response.status) && i < 2) {
        await response.body?.cancel();
        retries++;
        await delay(
          Math.min(
            30000,
            Math.max(1500 * (i + 1), (Number(response.headers.get('retry-after')) || 0) * 1000),
          ),
        );
        continue;
      }
      assert.equal(response.status, 200, path + ' HTTP ' + response.status);
      assert(Number(response.headers.get('content-length') ?? 0) <= sizeCap, path);
      body = Buffer.from(await response.arrayBuffer());
    } catch (e) {
      if (i >= 2 || (response?.status && response.status !== 200) || e.code === 'ERR_ASSERTION')
        throw new Error(path + ' ' + e.message, { cause: e });
      retries++;
      await delay(900 * (i + 1));
      continue;
    }
    assert(body.length && body.length <= sizeCap, path);
    unique.add(path);
    return body;
  }
}
async function each(paths, fn) {
  const entries = paths.values();
  await Promise.all(
    Array.from({ length: 3 }, async () => {
      for (const key of entries) await fn(key);
    }),
  );
}
const pack = '/examples/ai-wiki-papers.zip';
const bytes = await read(pack);
let uncompressed = 0,
  entries = 0;
const archived = unzipSync(bytes, {
  filter(entry) {
    uncompressed += entry.originalSize;
    entries++;
    assert(uncompressed < 160 * 1024 ** 2 && entries < 2000);
    assert(
      /^[a-z0-9_./-]+$/i.test(entry.name) &&
        !entry.name.includes('..') &&
        entry.originalSize < 4 * 1024 ** 2,
    );
    return true;
  },
});
const names = Object.keys(archived);
assert.equal(names.length, entries);
const text = (path) => Buffer.from(archived[path]).toString('utf8');
const sums = new Map(
  text('SHA256SUMS')
    .trim()
    .split('\n')
    .map((line) => [line.slice(66), line.slice(0, 64)]),
);
assert.equal(sums.size, names.length - 1);
for (const name of names)
  if (name !== 'SHA256SUMS') assert.equal(digest(archived[name]), sums.get(name), name);
const manifest = JSON.parse(text('manifest.json'));
assert.deepEqual(manifest.locales, ['en', 'zh']);
const paths = manifest.paths;
const ids = paths.flatMap((p) => p.order);
const guides = JSON.parse(readFileSync('src/data/papers.json', 'utf8'));
assert.equal(paths.length, 32);
assert.equal(ids.length, 200);
assert.deepEqual([...ids].sort(), guides.map((p) => p.id).sort());
assert.equal(new Set(ids).size, ids.length);
assert.equal(
  text('manifest.json'),
  Buffer.from(
    unzipSync(local(pack), { filter: (x) => x.name === 'manifest.json' })['manifest.json'],
  ).toString(),
);
assert.match(text('assets/pack.js'), /data-compare-step/);
assert.match(text('assets/pack.css'), /\.run-dialog/);
const scripts = new Set(),
  css = new Set();
let pages = 0,
  notebooks = 0,
  exact = 0,
  figures = 0,
  controls = 0;
function notebookEdition(buffer) {
  // The PNG encoder can differ across build hosts. All localized text, code,
  // math, attachment names, metadata and sequence positions must still agree.
  const data = JSON.parse(buffer);
  let attached = 0;
  for (const cell of data.cells) {
    for (const a of Object.values(cell.attachments ?? {})) {
      const png = Buffer.from(a['image/png'], 'base64');
      assert.equal(png.subarray(1, 4).toString(), 'PNG');
      a['image/png'] = [png.readUInt32BE(16), png.readUInt32BE(20)];
      attached++;
    }
  }
  assert.equal(attached, 7);
  return data;
}
function quantities(html) {
  return [
    ...html.matchAll(
      /data-frame="(\d-\d)"|data-compare-row="(\d)"|<annotation encoding="application\/x-tex">([^<]*)<\/annotation>|data-result="(same|up|down)"/g,
    ),
  ].map((m) => m[0]);
}
for (const lang of manifest.locales) {
  const index = (await read('/' + lang + '/papers/')).toString();
  assert.equal(index.split('id="route-').length - 1, paths.length);
  assert.equal(index.split('jump-predict').length - 1, ids.length);
  for (const id of ids) assert(index.includes('/' + lang + '/papers/' + id + '/'), id);
  await each(ids, async (id) => {
    const route = '/' + lang + '/papers/' + id + '/';
    const nb = '/' + lang + '/examples/papers/' + id + '.ipynb';
    const html = (await read(route)).toString();
    const reference = local(route).toString();
    assert(
      html.includes('<html lang="' + lang) &&
        html.includes('id="run-compare"') &&
        html.includes(nb),
      route,
    );
    assert.equal(html.split('data-compare-step=').length - 1, 3, route);
    for (const k of [0, 1, 2])
      assert.equal(html.split('data-frame="' + k + '-').length - 1, 2, route);
    assert(html.includes('<annotation encoding="application/x-tex">'), route);
    assert.deepEqual(quantities(html), quantities(reference), route);
    for (const m of html.matchAll(/(?:src|component-url|href)="(\/_astro\/[\w.-]+\.(js|css))"/g)) {
      (m[2] === 'js' ? scripts : css).add(m[1]);
    }
    if (!live) assert.equal(digest(html), digest(reference), route);
    pages++;
    const book = await read(nb);
    assert.equal(digest(book), sums.get(lang + '/' + id + '.ipynb'), nb + ' vs served ZIP');
    assert(text(lang + '/' + id + '.html').includes('id="run-compare"'), nb);
    const ref = local(nb);
    if (digest(book) === digest(ref)) exact++;
    else {
      assert(live, nb);
      assert.deepEqual(notebookEdition(book), notebookEdition(ref), nb + ' vs checked source');
    }
    const saved = notebookEdition(book);
    assert.equal(saved.metadata.aiwiki.locale, lang);
    assert.equal(saved.metadata.aiwiki.paper, id);
    notebooks++;
    figures += 7;
  });
  console.log(lang, ids.length, 'guides and matched notebooks');
}
const controlAssets = [];
await each([...scripts, ...css], async (url) => {
  const asset = await read(url);
  assert(!/^\s*<!doctype/i.test(asset.subarray(0, 64).toString()), url);
  if (url.endsWith('.js') && asset.includes('data-compare-step') && asset.includes('run-compare')) {
    controlAssets.push([url, digest(asset)]);
    controls++;
  }
});
assert(controls > 0);
assert.equal(notebooks, 400);
console.log(
  JSON.stringify({
    base,
    requests,
    retries,
    resources: unique.size,
    zip: digest(bytes),
    localZip: digest(local(pack)),
    files: names.length,
    pages,
    notebooks,
    exact,
    figures,
    css: css.size,
    scripts: scripts.size,
    controlAssets,
  }),
);

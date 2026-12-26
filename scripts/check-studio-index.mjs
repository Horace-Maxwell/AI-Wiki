/** Run after npm run build. Static links do not include client-created
 * search results, diagram previews, or optional "try Python" destinations. */
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
const load = (path) => JSON.parse(readFileSync(path, 'utf8'));
const base = process.argv[2] ?? 'dist';
const report = load('docs/coverage.json').actual;
const languages = ['en', 'zh'];
const idSet = new Set(
  readFileSync('src/data/catalogue.txt', 'utf8')
    .split(/\n/)
    .filter((l) => l.includes('|'))
    .map((l) => l.split('|')[0]),
);
const byLang = [];
const equations = new Map();
for (const lang of languages) {
  const scenes = load(join(base, lang, 'visual-index.json'));
  const resources = load(join(base, lang, 'resource-index.json'));
  const cache = new Map();
  function check(path, fragment = '') {
    assert(path.startsWith('/' + lang + '/') && !path.includes('..'), path);
    if (!cache.has(path)) {
      const file = join(base, path, 'index.html');
      assert(existsSync(file), 'Missing file ' + file);
      cache.set(path, readFileSync(file, 'utf8'));
    }
    const page = cache.get(path);
    if (fragment)
      assert(page.includes('id="' + fragment + '"'), 'Missing ' + path + '#' + fragment);
    return page;
  }
  const unique = (items, key) => new Set(items.map((x) => x[key])).size;
  assert.equal(unique(scenes, 'id'), scenes.length);
  assert.equal(unique(scenes, 'url'), scenes.length);
  assert.equal(unique(scenes, 'topic'), report.bilingualTopics);
  for (const [volume, entries] of Object.entries(Object.groupBy(scenes, (s) => s.volume))) {
    const sprite = readFileSync(join(base, 'covers', volume + '.svg'), 'utf8');
    assert.equal((sprite.match(/<svg x="/g) ?? []).length, entries.length);
    assert(!/NaN|Infinity|undefined/.test(sprite), volume);
    const extras = load(join(base, lang, 'catalogue', volume + '.json'));
    const keys = entries
      .filter((s) => s.anchor === 'diagram')
      .map((s) => s.topic)
      .sort();
    assert.deepEqual(Object.keys(extras).sort(), keys);
    for (const key of keys) {
      const details = extras[key];
      assert(details.example.trim() && details.why.trim(), key);
      if (details.lesson) check('/' + lang + '/learn/' + details.lesson.id + '/');
      for (const [before] of details.before) check('/' + lang + '/wiki/' + before + '/');
    }
    entries.forEach(({ cover }, index) =>
      assert.deepEqual(cover, { volume, index, length: entries.length }),
    );
  }
  for (const item of scenes) {
    const page = check('/' + lang + '/wiki/' + item.topic + '/', item.anchor);
    assert(page.includes('data-anim="' + item.url + '"'), item.url);
    if (item.anchor === 'diagram') {
      const lines = [
        ...page.matchAll(/<span class="katex-display"([^>]*)>([\s\S]*?)<\/annotation>/g),
      ];
      assert.equal(lines.length, (page.match(/class="katex-display"/g) ?? []).length, item.topic);
      const formulas = lines.map(([, properties, content], i) => {
        assert(
          properties.includes('id="equation-' + (i + 1) + '"'),
          item.topic + ' missing display anchor ' + (i + 1),
        );
        const tex = content.split('<annotation encoding="application/x-tex">')[1];
        assert(tex?.trim(), item.topic + ' empty formula ' + (i + 1));
        assert(!content.includes('class="katex-display"'), item.topic + ' missing math semantics');
        return tex;
      });
      assert.equal(
        page.includes('id="formula-index"'),
        formulas.length > 0,
        item.topic + ' equation navigator',
      );
      if (lang === 'en') equations.set(item.topic, formulas);
      else
        assert.deepEqual(
          formulas,
          equations.get(item.topic),
          item.topic + ' bilingual display math',
        );
      const opening = page.indexOf('id="diagram"');
      assert(
        opening > 0 && opening < page.indexOf('id="plain-title"'),
        item.topic + ' introductory diagram',
      );
      assert.equal(page.match(/\bid="diagram"/g)?.length, 1, item.topic + ' unique diagram id');
      assert(page.includes('class="article-diagram-recap"'), item.topic + ' original caption');
      const fragment = page.slice(opening, page.indexOf('</figure>', opening));
      assert(
        fragment.includes('src="' + item.image + '"') && /alt="[^"]+"/.test(fragment),
        item.topic + ' static image',
      );
    }
    assert(item.alt.trim() && item.name.trim() && item.count > 0, item.id);
    assert(existsSync(join(base, item.image)), item.image);
    const scene = load(join(base, item.url));
    assert.equal(scene.steps.length, item.count);
    for (const step of scene.steps) assert(step.cap[lang]?.trim(), item.url);
    if (item.demo) {
      check('/' + lang + '/explainers/' + item.demo.id + '/');
      assert(item.demo.title?.trim(), item.id);
    }
    if (item.code) check('/' + lang + '/wiki/' + item.topic + '/', 'implementation');
    assert(page.includes('data-note-key="wiki/' + item.topic + '"'), item.topic);
  }
  for (const r of resources) {
    const url = new URL(r.href, 'https://example.org');
    assert.equal(url.origin, 'https://example.org', r.href);
    const page = check(url.pathname, decodeURIComponent(url.hash.slice(1)));
    assert(r.title?.trim() && r.summary?.trim(), r.href);
    assert(
      r.topics.length > 0 && r.topics.every((t) => idSet.has(t)),
      'Missing topic on ' + r.href,
    );
    if (r.kind === 'paper') {
      assert(page.includes('class="paper-moving"'), r.href + ' lacks illustration');
      assert(page.includes('/' + lang + '/study/'), r.href + ' lacks study path');
    }
    if (['paper', 'lesson', 'lab', 'explainer', 'project'].includes(r.kind)) {
      assert(
        page.includes('data-note-key="' + url.pathname.slice(4, -1) + '"'),
        r.href + ' lacks notes',
      );
    }
  }
  const kind = Object.fromEntries(
    [...new Set(resources.map((r) => r.kind))]
      .sort()
      .map((k) => [k, resources.filter((r) => r.kind === k).length]),
  );
  byLang.push({
    kind,
    urls: resources.map((r) => r.href.slice(4)).sort(),
    diagrams: scenes
      .map(
        (s) =>
          s.id +
          ' ' +
          s.url +
          ' ' +
          s.anchor +
          ' ' +
          s.count +
          ' ' +
          s.cover.volume +
          ' ' +
          s.cover.index,
      )
      .sort(),
  });
  console.log(
    lang,
    JSON.stringify({
      resources: resources.length,
      ...kind,
      diagrams: scenes.length,
      topics: unique(scenes, 'topic'),
      pythonTopics: unique(
        scenes.filter((s) => s.code),
        'topic',
      ),
    }),
  );
}
assert.deepEqual(byLang[0], byLang[1]);
const counts = Array.from(equations.values(), (v) => v.length);
console.log(
  counts.filter(Boolean).length,
  'article pairs with math,',
  counts.reduce((s, n) => s + n, 0),
  'matching TeX lines with numbered fragments per language.',
);
console.log(
  'Bilingual resource paths, diagram IDs, ordered step counts, fragments and local assets checked.',
);

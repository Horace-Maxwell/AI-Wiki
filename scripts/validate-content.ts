import { readFileSync, readdirSync, writeFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { volumes } from '../src/data/volumes';
import { sources } from '../src/data/sources';
import { labs } from '../src/data/labs';
import { timeline, timelineDirections } from '../src/data/timeline';
import { timelineDateIssue } from '../src/lib/timeline-date';
import { paths } from '../src/data/paths';
import { edition, type PaperGuide } from '../src/lib/types';
import { paperThemes } from '../src/data/paper-themes';
import { lessonOrder } from '../src/data/lessons';
import { createHash } from 'node:crypto';
import guides from '../src/data/topic-guides.json';
import aliases from '../src/data/aliases.json';
import type { Project } from '../src/lib/projects';
import paperList from '../src/data/papers.json';
import { research } from '../src/data/research';
import { inspectResearch, type ResearchManifest } from './research-review';
import reviewRecords from '../src/data/reviews.json';
import { checks as quizzes } from '../src/data/checks';
import { prerequisites, relatedPairs, historicalInfluences } from '../src/data/relationships';
const projects = readdirSync('src/data/projects')
  .filter((name) => name.endsWith('.json'))
  .map((name) => JSON.parse(readFileSync(join('src/data/projects', name), 'utf8')) as Project);
const errors: string[] = [];
const ensure = (condition: unknown, message: string) => {
  if (!condition) errors.push(message);
};
const catalogue = new Map<string, { volume: string; zh: string; en: string }>();
let volume = '';
for (const line of readFileSync('src/data/catalogue.txt', 'utf8').split('\n')) {
  if (line.startsWith('# ')) {
    volume = line.slice(2);
    continue;
  }
  if (!line.trim()) continue;
  const [id, zh, en] = line.split('|');
  ensure(!catalogue.has(id), `Duplicate topic ${id}`);
  ensure(id && zh && en && /^[a-z0-9-]+$/.test(id), `Malformed topic ${line}`);
  catalogue.set(id, { volume, zh, en });
}
ensure(
  catalogue.size === edition.topics,
  `Catalogue must contain ${edition.topics} topics, found ${catalogue.size}`,
);
for (const v of volumes)
  ensure(
    [...catalogue.values()].filter((t) => t.volume === v.id).length === v.target,
    `Volume ${v.id} does not match its target`,
  );
const sourceIds = new Set(sources.map((s) => s.id));
const papers = paperList as PaperGuide[];
ensure(new Set(papers.map((p) => p.id)).size === papers.length, 'Duplicate paper guide');
for (const p of papers) {
  ensure(sourceIds.has(p.source), `Paper guide ${p.id} names unknown source ${p.source}`);
  ensure(
    p.topics.length > 0 && p.topics.every((t) => catalogue.has(t)),
    `Paper guide ${p.id} names an unknown topic`,
  );
  ensure(
    paperThemes.some((t) => t.id === p.theme),
    `Paper guide ${p.id} has no theme`,
  );
  ensure(
    p.lesson === null || lessonOrder.some((o) => o.lesson.id === p.lesson),
    `Paper guide ${p.id} names an unknown lesson`,
  );
  ensure(
    p.where.length === p.en.found.length + 1 && p.en.found.length === p.zh.found.length,
    `Paper guide ${p.id} needs a place in the paper for every result`,
  );
}
for (const [id, names] of Object.entries(aliases)) {
  ensure(catalogue.has(id), `Unknown alias owner ${id}`);
  ensure(
    names.length > 0 && names.every((name) => name.trim() === name && name.length > 0),
    `Invalid aliases ${id}`,
  );
  ensure(
    new Set(names.map((name) => name.toLowerCase())).size === names.length,
    `Duplicate aliases ${id}`,
  );
}
for (const [id, guide] of Object.entries(guides)) {
  ensure(catalogue.has(id), `Unknown topic guide ${id}`);
  ensure(
    guide.objectives.length >= 2 && guide.objectives.every((g) => g.zh && g.en),
    `Missing learning objectives ${id}`,
  );
  for (const source of guide.sources)
    ensure(sourceIds.has(source), `Unknown guide source ${id}/${source}`);
}
const batches: { id: string; target: number; topics: string[] }[] = [];
for (const file of readdirSync('docs/batches').filter((name) => name.endsWith('.json'))) {
  const batch = JSON.parse(readFileSync(join('docs/batches', file), 'utf8'));
  ensure(
    batch.target === 50 &&
      batch.topics.length === batch.target &&
      new Set(batch.topics).size === batch.target,
    `Invalid batch size ${file}`,
  );
  for (const id of batch.topics) ensure(catalogue.has(id), `Unknown batch topic ${file}/${id}`);
  batches.push(batch);
}
ensure(new Set(batches.map((b) => b.id)).size === batches.length, 'Duplicate batch IDs');
const batchedTopics = batches.flatMap((b) => b.topics);
ensure(
  new Set(batchedTopics).size === batchedTopics.length,
  'Topic belongs to multiple writing batches',
);
ensure(batches.length === 20, 'Expected 20 writing batches');
ensure(batchedTopics.length === catalogue.size, 'Every catalogue topic needs a writing batch');
for (const locale of ['zh', 'en'] as const) {
  const titles = [...catalogue.values()].map((t) => t[locale].toLowerCase());
  ensure(new Set(titles).size === titles.length, `Duplicate ${locale} catalogue titles`);
}
for (const [topic, dependencies] of Object.entries(prerequisites)) {
  ensure(catalogue.has(topic), `Unknown prerequisite owner ${topic}`);
  ensure(new Set(dependencies).size === dependencies.length, `Duplicate prerequisites ${topic}`);
  for (const id of dependencies) ensure(catalogue.has(id), `Unknown prerequisite ${id}`);
}
const visiting = new Set<string>(),
  visited = new Set<string>();
function visit(id: string, path: string[] = []) {
  if (visiting.has(id)) {
    errors.push(`Prerequisite cycle: ${[...path, id].join(' -> ')}`);
    return;
  }
  if (visited.has(id)) return;
  visiting.add(id);
  for (const next of prerequisites[id] ?? []) visit(next, [...path, id]);
  visiting.delete(id);
  visited.add(id);
}
for (const id of catalogue.keys()) visit(id);
for (const [a, b] of relatedPairs)
  ensure(a !== b && catalogue.has(a) && catalogue.has(b), `Invalid related pair ${a}/${b}`);
for (const edge of historicalInfluences) {
  ensure(
    edge.from !== edge.to && catalogue.has(edge.from) && catalogue.has(edge.to),
    `Invalid influence ${edge.from}/${edge.to}`,
  );
  ensure(sourceIds.has(edge.source), `Unsourced influence ${edge.from}/${edge.to}`);
}
ensure(sourceIds.size === sources.length, 'Duplicate source IDs');
for (const s of sources) {
  try {
    ensure(['https:', 'http:'].includes(new URL(s.url).protocol), `Unsafe source URL ${s.id}`);
  } catch {
    errors.push(`Invalid source URL ${s.id}`);
  }
}
for (const v of volumes)
  for (const id of v.sources) ensure(sourceIds.has(id), `Unknown candidate source ${id}`);
const articles: {
  topic: string;
  locale: string;
  review: string;
  file: string;
  anchors: string[];
  code: string[];
  sources: string[];
  equations: string[];
}[] = [];
function walk(dir: string): string[] {
  return readdirSync(dir, { withFileTypes: true }).flatMap((e) =>
    e.isDirectory() ? walk(join(dir, e.name)) : e.name.endsWith('.mdx') ? [join(dir, e.name)] : [],
  );
}
for (const file of walk('src/content/articles')) {
  const text = readFileSync(file, 'utf8'),
    match = text.match(/^---\s*\n([\s\S]*?)\n---\s*\n/);
  if (!match) {
    errors.push(`Missing frontmatter ${file}`);
    continue;
  }
  let data: any;
  try {
    data = JSON.parse(match[1]);
  } catch {
    errors.push(`Frontmatter must be a JSON object (valid YAML) in ${file}`);
    continue;
  }
  const body = text.slice(match[0].length);
  ensure(catalogue.has(data.topic), `Unknown article topic ${file}`);
  const guide = (guides as Record<string, { sources: string[] }>)[data.topic];
  ensure(guide, `Written article needs topic-specific objectives and sources: ${file}`);
  ensure(quizzes[data.topic], `Written article needs a knowledge check: ${file}`);
  ensure(['zh', 'en'].includes(data.locale), `Invalid locale ${file}`);
  ensure(file.includes(`/${data.locale}/`), `Locale path mismatch ${file}`);
  ensure(data.title && data.description, `Missing title or description ${file}`);
  ensure(['concept', 'history', 'engineering'].includes(data.kind), `Unknown article kind ${file}`);
  ensure(['written', 'checked'].includes(data.review), `Invalid review state ${file}`);
  ensure(
    data.review !== 'checked' || (data.reviewedAt && data.reviewMethod),
    `Checked article needs review evidence ${file}`,
  );
  if (data.review === 'checked') {
    const record = (
      reviewRecords as Record<
        string,
        {
          topic: string;
          reviewedAt: string;
          sourceChecks: { source: string }[];
          files: Record<string, string>;
          dependencies?: Record<string, string>;
        }
      >
    )[data.reviewRecord];
    ensure(
      record && record.topic === data.topic && record.reviewedAt === data.reviewedAt,
      `Missing or mismatched technical review ${file}`,
    );
    if (record) {
      ensure(
        record.files[data.locale] === createHash('sha256').update(text).digest('hex'),
        `Article changed after its recorded review: ${file}`,
      );
      for (const [path, hash] of Object.entries(record.dependencies ?? {})) {
        const safePath =
          (path.startsWith('src/') || path.startsWith('public/examples/')) &&
          !path.split('/').includes('..');
        ensure(safePath && existsSync(path), `Missing review dependency ${file}/${path}`);
        if (safePath && existsSync(path))
          ensure(
            createHash('sha256').update(readFileSync(path)).digest('hex') === hash,
            `Illustration or component changed after its recorded review: ${path}`,
          );
      }
      ensure(
        new Set(record.sourceChecks.map((s) => s.source)).size >= 2,
        `Insufficient reviewed sources ${file}`,
      );
      for (const check of record.sourceChecks)
        ensure(
          sourceIds.has(check.source) && data.sources.includes(check.source),
          `Invalid reviewed source ${file}/${check.source}`,
        );
    }
  }
  ensure(
    Array.isArray(data.sources) && new Set(data.sources).size >= 2,
    `At least two distinct references needed ${file}`,
  );
  for (const id of data.sources ?? [])
    ensure(sourceIds.has(id), `Unknown reference ${id} in ${file}`);
  const anchors = [...body.matchAll(/<h2 id="([a-z-]+)">/g)].map((m) => m[1]);
  for (const anchor of [
    'intuition',
    'theory',
    'implementation',
    'limitations',
    'exercises',
    'research',
  ])
    ensure(anchors.includes(anchor), `Missing section ${anchor} in ${file}`);
  ensure(anchors.length === new Set(anchors).size, `Duplicate anchors ${file}`);
  ensure(body.length >= 1500, `Article is too short for structural acceptance ${file}`);
  ensure(!/\b(TODO|FIXME|Lorem ipsum)\b/.test(body), `Placeholder found ${file}`);
  ensure(!data.lab || labs.some((l) => l.id === data.lab), `Unknown lab in ${file}`);
  articles.push({
    topic: data.topic,
    locale: data.locale,
    review: data.review,
    file,
    anchors,
    code: [...body.matchAll(/```python\n([\s\S]*?)```/g)].map((m) => m[1].trim()),
    sources: [...(data.sources ?? [])].sort(),
    equations: [...body.matchAll(/\$\$([\s\S]*?)\$\$/g)].map((m) => m[1].replace(/\s+/g, '')),
  });
}
const articleKeys = new Set(articles.map((a) => `${a.locale}/${a.topic}`));
ensure(articleKeys.size === articles.length, 'Duplicate topic/locale articles');
const bilingual = [...catalogue.keys()].filter((id) =>
  ['zh', 'en'].every((l) => articleKeys.has(`${l}/${id}`)),
);
for (const id of new Set(articles.map((a) => a.topic))) {
  const pair = articles.filter((a) => a.topic === id);
  ensure(pair.length === 2, `Missing translation ${id}`);
  if (pair.length === 2) {
    ensure(
      JSON.stringify(pair[0].anchors) === JSON.stringify(pair[1].anchors),
      `Anchor mismatch ${id}`,
    );
    ensure(
      JSON.stringify(pair[0].code) === JSON.stringify(pair[1].code),
      `Code mismatch between translations ${id}`,
    );
    ensure(
      JSON.stringify(pair[0].sources) === JSON.stringify(pair[1].sources),
      `Reference mismatch ${id}`,
    );
    ensure(
      JSON.stringify(pair[0].equations) === JSON.stringify(pair[1].equations),
      `Display equation mismatch ${id}`,
    );
  }
}
for (const l of labs) ensure(catalogue.has(l.topic), `Lab references unknown topic ${l.id}`);
ensure(labs.length === edition.labs, 'Expected 24 labs');
for (const e of timeline) {
  const dateIssue = timelineDateIssue(e, edition.cutoff);
  ensure(!dateIssue, `Invalid timeline date ${e.id}: ${dateIssue}`);
  for (const id of e.topics) ensure(catalogue.has(id), `Timeline topic missing ${id}`);
  for (const id of e.sources) ensure(sourceIds.has(id), `Timeline source missing ${id}`);
  ensure(e.sources.length > 0, `Unsourced event ${e.id}`);
  ensure(
    Array.isArray(e.directions) &&
      e.directions.length > 0 &&
      new Set(e.directions).size === e.directions.length &&
      e.directions.every((direction) => Object.hasOwn(timelineDirections, direction)),
    `Missing or invalid timeline directions ${e.id}`,
  );
  if (e.date) ensure(e.date <= edition.cutoff, `Date beyond cutoff ${e.id}`);
}
for (const p of paths)
  for (const stage of p.stages)
    for (const id of stage.topics) ensure(catalogue.has(id), `Learning path topic missing ${id}`);
ensure(new Set(timeline.map((e) => e.id)).size === timeline.length, 'Duplicate timeline IDs');
const plainEvents = JSON.parse(readFileSync('src/data/timeline-plain.json', 'utf8')) as Record<
  string,
  { zh: string; en: string }
>;
for (const e of timeline)
  ensure(plainEvents[e.id]?.zh && plainEvents[e.id]?.en, `Event ${e.id} has no plain sentence`);
for (const id of Object.keys(plainEvents))
  ensure(
    timeline.some((e) => e.id === id),
    `Plain sentence for unknown event ${id}`,
  );
ensure(new Set(projects.map((p) => p.id)).size === projects.length, 'Duplicate project IDs');
const checked = bilingual.filter((id) =>
  articles.filter((a) => a.topic === id).every((a) => a.review === 'checked'),
);
const paperReviews = inspectResearch(
  research,
  papers,
  sources,
  JSON.parse(
    readFileSync('editorial/learning-studio/paper-reviews/manifest.json', 'utf8'),
  ) as ResearchManifest,
);
errors.push(...paperReviews.errors);
const report = {
  editionCutoff: edition.cutoff,
  targets: edition,
  actual: {
    catalogueTopics: catalogue.size,
    bilingualTopics: bilingual.length,
    articles: articles.length,
    technicallyCheckedTopics: checked.length,
    timelineRecords: timeline.length,
    // The long guides of docs/governance/templates/companions.md; the short ones for beginners are counted apart (D015).
    paperGuides: paperReviews.count,
    shortPaperGuides: papers.length,
    labs: labs.length,
    projectBaselines: projects.length,
    projectDownloads: projects.filter((p) => existsSync(`public/projects/${p.id}.zip`)).length,
    topicGuides: Object.keys(guides).length,
    knowledgeChecks: Object.keys(quizzes).length,
  },
  volumes: volumes.map((v) => ({
    id: v.id,
    target: v.target,
    written: bilingual.filter((id) => catalogue.get(id)!.volume === v.id).length,
  })),
  batches: batches.map((batch) => ({
    id: batch.id,
    target: batch.target,
    written: batch.topics.filter((id) => bilingual.includes(id)),
    technicallyChecked: batch.topics.filter((id) => checked.includes(id)),
    reviewPending: batch.topics.filter((id) => bilingual.includes(id) && !checked.includes(id)),
    remaining: batch.topics.filter((id) => !bilingual.includes(id)),
  })),
  complete: false,
  structuralErrors: errors,
};
const complete =
  errors.length === 0 &&
  checked.length === edition.topics &&
  timeline.length >= edition.timeline &&
  report.actual.paperGuides >= edition.papers &&
  labs.length === edition.labs &&
  report.actual.projectDownloads === edition.projects;
report.complete = complete;
// Public preview gate (D010). It never relaxes the full-edition gate above:
// every written topic must be checked, writing batches must be complete in order
// (no partially written batch), and timeline, labs and project targets must be met.
// Paper guides and the remaining batches are reported as outstanding.
const batchStatus = [...batches]
  .sort((a, b) => a.id.localeCompare(b.id))
  .map((b) => b.topics.filter((id) => bilingual.includes(id)).length);
const completeBatches = batchStatus.findIndex((n) => n !== 50);
const preview = {
  completeBatches: completeBatches === -1 ? batchStatus.length : completeBatches,
  // Written batches form a whole prefix: 50,50,...,50,0,...,0.
  orderedBatches: batchStatus.every(
    (n, i) => (n === 50 && batchStatus.slice(0, i).every((m) => m === 50)) || n === 0,
  ),
  allWrittenChecked: checked.length === bilingual.length,
  outstanding: {
    topics: edition.topics - bilingual.length,
    paperGuides: edition.papers - report.actual.paperGuides,
  },
};
const previewReady =
  errors.length === 0 &&
  preview.completeBatches >= 1 &&
  preview.orderedBatches &&
  preview.allWrittenChecked &&
  timeline.length >= edition.timeline &&
  labs.length === edition.labs &&
  report.actual.projectDownloads === edition.projects;
if (process.argv.includes('--report'))
  writeFileSync('docs/coverage.json', JSON.stringify(report, null, 2) + '\n');
console.log(
  JSON.stringify(
    process.argv.includes('--preview')
      ? { structuralErrors: errors, actual: report.actual, complete, preview, previewReady }
      : { structuralErrors: errors, actual: report.actual, complete },
    null,
    2,
  ),
);
if (process.argv.includes('--preview') && !previewReady) {
  console.error(
    'Public preview blocked: needs whole writing batches, every written topic checked, and timeline/lab/project targets.',
  );
  process.exitCode = 1;
}
if (process.argv.includes('--release') && !complete) {
  console.error(
    'Full-edition release blocked: editorial and coverage targets are not yet complete.',
  );
  process.exitCode = 1;
}
if (errors.length) process.exitCode = 1;

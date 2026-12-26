import { it, expect, describe } from 'vitest';
import { readFileSync } from 'node:fs';
import { atlasVolume } from '../src/lib/atlas-data';
import {
  subjects,
  subjectFor,
  emptyFilter,
  inSection,
  readFilters,
  filterLink,
  searchKey,
  shortMeaning,
  shelves,
} from '../src/lib/subject-families';
import { volumes, groups } from '../src/data/volumes';
import { topics } from '../src/lib/catalogue';
import { plainWords } from '../src/lib/plain-words';
const read = (query: string) => readFilters(new URLSearchParams(query));
const sections = volumes.map((v) => ({
  volume: v.id,
  group: String(v.group),
  subject: subjects[subjectFor(v.id)].id,
}));
describe('The encyclopedia index', () => {
  it('preserves the two existing classifications while covering 24 volumes exactly once', () => {
    expect(subjects).toHaveLength(9);
    expect(subjects.flatMap((s) => s.volumes).sort()).toEqual(volumes.map((v) => v.id).sort());
    for (const [i] of groups.entries()) {
      expect(sections.filter((s) => inSection(s, read('group=' + i))).map((s) => s.volume)).toEqual(
        volumes.filter((v) => v.group === i).map((v) => v.id),
      );
    }
    for (const s of subjects)
      expect(
        sections
          .filter((v) => inSection(v, read('subject=' + s.id)))
          .map((v) => v.volume)
          .sort(),
      ).toEqual([...s.volumes].sort());
  });
  it('rejects unknown filter keys, invalid selections, and dangerous object keys', () => {
    expect(
      read('group=99&subject=fake&volume=fake&shelf=other&level=constructor&kind=__proto__'),
    ).toEqual(emptyFilter);
    expect(read('q=' + 'a'.repeat(200)).q).toHaveLength(160);
    expect(read('group=0&subject=systems&volume=math')).toEqual({ ...emptyFilter, volume: 'math' });
    expect(read('group=2&subject=systems')).toEqual({ ...emptyFilter, subject: 'systems' });
  });
  it('round trips saved, read, code and bilingual text filters', () => {
    for (const shelf of shelves) {
      const f = {
        ...emptyFilter,
        shelf,
        q: 'SVD  奇异值分解',
        volume: 'math',
        kind: 'concept',
        level: 'intermediate',
      };
      expect(readFilters(filterLink(f))).toEqual(f);
    }
    expect(searchKey(' ＫＶ   cache　KV‑cache ')).toBe('kv cache kv-cache');
    expect(searchKey('Ｔ＋１')).toBe('t+1');
  });
  it('preserves decimal points and at most one sentence when splitting an excerpt', () => {
    expect(shortMeaning('一个词。第二句。')).toBe('一个词。');
    expect(shortMeaning('It costs 2.5 units. Another fact follows.')).toBe('It costs 2.5 units.');
    expect(shortMeaning('One sentence')).toBe('One sentence');
  });
  it('each preview has the authored example, reason, reading lesson and full prerequisite list in both languages', () => {
    const catalogue = readFileSync('src/data/catalogue.txt', 'utf8')
      .split('\n')
      .filter((s) => s.includes('|'));
    const keys: string[] = [];
    for (const { id, target } of volumes) {
      const en = atlasVolume(id, 'en'),
        zh = atlasVolume(id, 'zh');
      const entries = topics.filter((t) => t.volume === id);
      expect(Object.keys(zh)).toEqual(Object.keys(en));
      expect(entries.length).toBe(target);
      for (const t of entries) {
        const key = t.id;
        keys.push(key);
        expect(en[key]?.lesson?.id).toBe(zh[key]?.lesson?.id);
        for (const locale of ['en', 'zh'] as const) {
          const info = (locale === 'zh' ? zh : en)[key];
          expect(info.example.trim()).toBeTruthy();
          expect(info.why.trim()).toBeTruthy();
          expect(info.example).toBe(plainWords[key]![locale].like);
          expect(info.before.map((v) => v[0])).toEqual(t.prerequisites);
          expect(info.lesson?.id ?? null).toBe(plainWords[key]!.lesson);
        }
      }
    }
    expect(keys).toEqual(catalogue.map((l) => l.split('|')[0]));
    expect(new Set(keys).size).toBe(1000);
  });
});

import { globSync } from 'node:fs';
import { thumbnail, coverSheet } from '../src/lib/diagram-covers';
import { type Scene, states } from '../src/lib/diagram-frame';
describe('Preview sheets', () => {
  const scenes = globSync('public/anim/*/*.json')
    .sort()
    .map((f) => ({ path: f.slice(6), scene: JSON.parse(readFileSync(f, 'utf8')) as Scene }));
  it('preserves the coordinates of every line and renders a nonempty tile for all saved scenes', () => {
    expect(scenes.length).toBe(1203);
    for (const { path, scene } of scenes) {
      const { view, body } = thumbnail(scene, path);
      expect(view.split(' ').map(Number).every(Number.isFinite), path).toBe(true);
      expect(body, path).toMatch(/^<(path|line|circle|polyline|rect)\s/);
      expect(body, path).not.toMatch(/undefined|Infinity|NaN|<script|<text|style=|url\(/);
      const lines = body.match(/<line [^>]+>/g) ?? [];
      for (const line of lines)
        for (const key of ['x1', 'y1', 'x2', 'y2']) expect(line, path).toContain(key + '="');
    }
  });
  it('fits the last partially filled row with a uniform viewBox', () => {
    const sheet = coverSheet(scenes.slice(0, 13));
    expect(sheet).toContain('viewBox="0 0 1500 510"');
    expect(sheet.match(/<svg x="/g)).toHaveLength(13);
    expect(sheet).toContain('x="615" y="352"');
  });
  it('paints the zero-cost reference without rewriting the archived JSON', () => {
    const { scene, path } = scenes.find((d) => d.path.includes('evolutionary-computation/'))!;
    const frame = states(scene, path).at(-1)!;
    expect(frame['goal-ln'].stroke).toBe('#8b97ad');
    expect(frame['goal-ln'].y1).toEqual(frame['goal-ln'].y2);
    expect(scene.els.find((e) => e.id === 'goal-ln')?.a.stroke).toBe(10);
  });
});

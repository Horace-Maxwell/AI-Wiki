import type { Locale } from './types';
export const resourceKinds = {
  explainer: { en: 'Explainer', zh: '图解' },
  example: { en: 'Quick example', zh: '小例子' },
  exercise: { en: 'Code repair', zh: '调试练习' },
  lesson: { en: 'Lesson', zh: '课程' },
  lab: { en: 'Lab', zh: '实验' },
  project: { en: 'Project', zh: '项目' },
  paper: { en: 'Paper', zh: '论文' },
  event: { en: 'History', zh: '历史' },
  course: { en: 'External course', zh: '外部课程' },
  path: { en: 'Path', zh: '路线' },
  video: { en: 'Video lesson', zh: '视频课' },
  study: { en: 'Skill check', zh: '自测路线' },
};
export type Kind = keyof typeof resourceKinds;
export type Resource = {
  kind: Kind;
  title: string;
  other: string;
  href: string;
  summary: string;
  keywords: string;
  topics: string[];
};
export type Activity = Pick<Resource, 'kind' | 'title' | 'href'>;
const clean = (s: string) =>
  s
    .normalize('NFKC')
    .toLowerCase()
    .replace(/[\s\-_.·/]+/gu, ' ')
    .trim();
export function resourceMatches(
  resources: Resource[],
  query: string,
  kind: string,
  articles: {
    id: string;
    title: string;
    otherTitle: string;
    aliases: string[];
    volume: string;
    level: string;
  }[],
  volume: string,
  level: string,
) {
  const raw = query.trim().replace(/^"(.+)"$/, '$1');
  const q = clean(raw);
  const terms = q.split(' ').filter(Boolean);
  const eligible = new Set(
    articles
      .filter((a) => (!level || a.level === level) && (!volume || a.volume === volume))
      .map((a) => a.id),
  );
  const related = new Set<string>();
  if (q)
    for (const article of articles)
      if ([article.title, article.otherTitle, ...article.aliases].some((s) => clean(s) === q))
        related.add(article.id);
  const rows = resources.flatMap((r) => {
    if (kind && r.kind !== kind) return [];
    if ((volume || level) && !r.topics.some((t) => eligible.has(t))) return [];
    const names = [r.title, r.other].map(clean);
    const text = clean([r.title, r.other, r.keywords, r.summary].join(' '));
    const rank = !q
      ? 0
      : names.some((s) => s === q)
        ? 8
        : names.some((s) => s.startsWith(q))
          ? 7
          : names.some((s) => s.includes(q))
            ? 6
            : clean(r.keywords).includes(q)
              ? 5
              : text.includes(q)
                ? 4
                : terms.every((t) => text.includes(t)) && !query.startsWith('"')
                  ? 3
                  : r.topics.some((t) => related.has(t))
                    ? 2
                    : 0;
    return q && !rank ? [] : [{ rank, r }];
  });
  return rows.sort((a, b) => b.rank - a.rank).map((x) => x.r);
}
export const resourceLabel = (kind: Kind, locale: Locale) => resourceKinds[kind][locale];

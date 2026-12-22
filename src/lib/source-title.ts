/**
 * Source records mark a partial reading in the title ("… — scoped", "… v2, scoped (§3)").
 * That marker is for our own checks; readers get the plain title.
 */
export function sourceTitle(title: string): string {
  return title
    .replace(/\s*—\s*(?:fixed )?scoped\b(?:(?! — ).)*\breading(?: of .*)?$/, '')
    .replace(/,?\s+scoped(?: reading)?(?:\s*\([^)]*§[^)]*\))?$/, '')
    .replace(/\s*—$/, '')
    .replace(/\bscoped /, '');
}

const kinds = {
  paper: { zh: '论文', en: 'paper' },
  archive: { zh: '档案', en: 'archive' },
  book: { zh: '书', en: 'book' },
  documentation: { zh: '文档', en: 'documentation' },
  course: { zh: '课程', en: 'course' },
  project: { zh: '开源项目', en: 'open-source project' },
};
export const sourceKind = (kind: keyof typeof kinds, locale: 'zh' | 'en') => kinds[kind][locale];

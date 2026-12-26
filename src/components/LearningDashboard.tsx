import { useEffect, useRef, useState } from 'react';
import { pathStops } from '../data/paths';
import { stages } from '../data/study';
import { repairs } from '../data/repairs';
import {
  bookmarkLesson,
  emptyProgress,
  exportLimit,
  loadProgress,
  parseProgress,
  saveProgress,
} from '../lib/progress';
import type { Locale } from '../lib/types';
interface Entry {
  id: string;
  title: string;
  href: string;
}
export default function LearningDashboard({
  locale,
  entries,
  noteTitles,
  knownIds,
  projectIds,
  lessonIds,
}: {
  locale: Locale;
  entries: Entry[];
  noteTitles: Record<string, string>;
  knownIds: string[];
  projectIds: string[];
  lessonIds: string[];
}) {
  const zh = locale === 'zh';
  const [p, setP] = useState(emptyProgress),
    [message, setMessage] = useState(''),
    [tab, setTab] = useState<'bookmarks' | 'read'>('bookmarks');
  const [filter, query] = useState('');
  const titles = {
    ...noteTitles,
    ...Object.fromEntries(entries.map((e) => ['wiki/' + e.id, e.title])),
  };
  const found = Object.entries(p.notes ?? {}).filter(
    ([id, note]) =>
      Object.hasOwn(titles, id) &&
      (titles[id] + ' ' + note).toLowerCase().includes(filter.trim().toLowerCase()),
  );
  const file = useRef<HTMLInputElement>(null);
  useEffect(() => {
    const refresh = () => setP(loadProgress());
    refresh();
    window.addEventListener('storage', refresh);
    window.addEventListener('aiwiki:progress', refresh);
    return () => {
      window.removeEventListener('storage', refresh);
      window.removeEventListener('aiwiki:progress', refresh);
    };
  }, []);
  function download() {
    const blob = new Blob([JSON.stringify(p, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob),
      a = document.createElement('a');
    a.href = url;
    a.download = 'ai-wiki-learning.json';
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  async function upload(f: File | undefined) {
    if (!f) return;
    try {
      if (f.size > exportLimit) throw Error('size');
      const data = parseProgress(JSON.parse(await f.text()));
      const known = new Set(knownIds);
      if (
        [...data.read, ...data.bookmarks, ...Object.keys(data.quizzes)].some((id) => !known.has(id))
      )
        throw Error('topic');
      if (Object.keys(data.projects).some((id) => !projectIds.includes(id))) throw Error('project');
      if ([...data.lessons, ...(data.lessonBookmarks ?? [])].some((id) => !lessonIds.includes(id)))
        throw Error('lesson');
      if (
        Object.keys(data.outputs ?? {}).some(
          (id) => !lessonIds.includes(id) || id === 'what-ai-does',
        )
      )
        throw Error('lesson output');
      if (Object.keys(data.repairs ?? {}).some((id) => !repairs.some((r) => r.id === id)))
        throw Error('repair');
      if (Object.keys(data.pathChecks ?? {}).some((id) => !pathStops.some((s) => s.id === id)))
        throw Error('path');
      if (Object.keys(data.checkpoints ?? {}).some((id) => !stages.some((s) => s.id === id)))
        throw Error('checkpoint');
      if (Object.keys(data.notes ?? {}).some((id) => !Object.hasOwn(titles, id)))
        throw Error('note');
      if (!saveProgress(data)) throw Error('storage');
      setP(data);
      setMessage(zh ? '学习记录已导入。' : 'Learning progress imported.');
    } catch {
      setMessage(
        zh
          ? '导入失败：请使用本网站导出的版本 1 JSON 文件（不超过 1 MB）。原有记录未被替换。'
          : 'Import failed. Use a version 1 JSON export from this site (up to 1 MB). Existing records were not replaced.',
      );
    }
    if (file.current) file.current.value = '';
  }
  const programming = lessonIds.filter((id) => id !== 'what-ai-does');
  const nextOutput =
    programming.find((id) => p.outputs?.[id] === false) ??
    programming.find((id) => !p.outputs?.[id]);
  const visible = entries.filter((e) => p[tab].includes(e.id));
  return (
    <>
      <div className="lab-stats">
        <div className="lab-stat">
          <strong>
            {p.lessons.length} / {lessonIds.length}
          </strong>
          <span>{zh ? '学完的课' : 'Lessons done'}</span>
        </div>
        <div className="lab-stat">
          <strong>{p.read.length}</strong>
          <span>{zh ? '已读主题' : 'Read topics'}</span>
        </div>
        <div className="lab-stat">
          <strong>{p.bookmarks.length}</strong>
          <span>{zh ? '收藏主题' : 'Bookmarks'}</span>
        </div>
        <div className="lab-stat">
          <strong>{Object.values(p.quizzes).filter(Boolean).length}</strong>
          <span>{zh ? '通过的知识检查' : 'Knowledge checks passed'}</span>
        </div>
        <div className="lab-stat">
          <strong>{Object.values(p.projects).filter(Boolean).length}</strong>
          <span>{zh ? '自己标记达标的项目' : 'Self-marked project completions'}</span>
        </div>
      </div>
      <p>
        <a
          href={`/${locale}/${(pathStops.find((s) => !p.pathChecks?.[s.id]) ?? pathStops[0]!).href}`}
        >
          {zh ? '路线自测答对' : 'Path checks correct'} ·{' '}
          {pathStops.filter((s) => p.pathChecks?.[s.id]).length} / {pathStops.length} →
        </a>
      </p>
      <p>
        <a
          href={`/${locale}/study/${stages.find((s) => !p.checkpoints?.[s.id])?.id ?? stages[0]!.id}/`}
        >
          {zh ? '动手学 AI · 自测答对' : 'Step-by-step checks correct'} ·{' '}
          {Object.values(p.checkpoints ?? {}).filter(Boolean).length} / {stages.length} →
        </a>
      </p>
      <p>
        <a
          href={
            nextOutput ? `/${locale}/learn/${nextOutput}/#practice` : `/${locale}/learn/practice/`
          }
        >
          {zh ? '随堂编程 · 输出相符' : 'Lesson programs with matching output'} ·{' '}
          {programming.filter((id) => p.outputs?.[id]).length} / {programming.length} →
        </a>
      </p>
      <p>
        <a href={`/${locale}/explainers/code-review/`}>
          {zh ? '编程练习通过' : 'Code repair tests passed'} ·{' '}
          {Object.values(p.repairs ?? {}).filter(Boolean).length} / {repairs.length} →
        </a>
      </p>
      <p>
        <a className="button primary" href={`/${locale}/learn/practice/`}>
          {zh ? '练一练学过的内容' : 'Practise what you learned'}
        </a>
      </p>
      <p className="notice">
        {zh
          ? '学习记录与笔记只保存在当前浏览器，清除网站数据会删除它们。共用这台设备的人也可能看到。导出文件包含笔记，请妥善保管。导入会替换当前记录。阅读、测验和项目分别计数，读完一篇不等于掌握了它。'
          : 'Progress and notes stay in this browser. Anyone sharing this browser profile can read them. Clearing site data erases them. Exports include your notes, so keep the file private. Import replaces current progress. Reading, checks and projects count separately.'}
      </p>
      <div className="toolbar">
        <button className="button" onClick={download}>
          {zh ? '导出学习记录' : 'Export progress'}
        </button>
        <button className="button" onClick={() => file.current?.click()}>
          {zh ? '导入学习记录' : 'Import progress'}
        </button>
        <input
          hidden
          type="file"
          accept=".json,application/json"
          ref={file}
          onChange={(e) => void upload(e.target.files?.[0])}
        />
      </div>
      <p role="status" className="status-line">
        {message}
      </p>
      {!!p.lessonBookmarks?.length && (
        <section id="saved-lessons" className="notebook-list">
          <h2>
            {zh ? '收藏的课程' : 'Saved lessons'} <span>({p.lessonBookmarks.length})</span>
          </h2>
          {p.lessonBookmarks
            .filter((id) => lessonIds.includes(id))
            .map((id) => (
              <div className="topic-item" key={id}>
                <a href={`/${locale}/learn/${id}/`}>{noteTitles['learn/' + id]}</a>
                <button
                  type="button"
                  className="button small"
                  onClick={() => {
                    if (!bookmarkLesson(id))
                      setMessage(
                        zh ? '浏览器未能保存此更改。' : 'The browser could not save this change.',
                      );
                  }}
                >
                  {zh ? '移除' : 'Remove'}
                </button>
              </div>
            ))}
        </section>
      )}
      <section className="notebook-list" id="notes">
        <h2>
          {zh ? '我的笔记' : 'Study notes'} <span>({Object.keys(p.notes ?? {}).length})</span>
        </h2>
        {Object.keys(p.notes ?? {}).length > 0 ? (
          <>
            <label>
              {zh ? '查找标题或笔记内容' : 'Find a title or note'}
              <input
                className="field"
                value={filter}
                type="search"
                onChange={(e) => query(e.target.value)}
              />
            </label>
            {!found.length && <p role="status">{zh ? '没有匹配的笔记。' : 'No matching notes.'}</p>}
            {found.map(([id, note]) => (
              <div key={id}>
                <a href={`/${locale}/${id}/#notebook`}>{titles[id]} →</a>
                <p dir="auto">{note}</p>
              </div>
            ))}
          </>
        ) : (
          <p>
            {zh
              ? '在课程、图解、文章、实验、项目和论文页打开「记笔记」。中英文页面共用同一条笔记。'
              : 'Open “Study note” on a lesson, explainer, article, lab, project or paper. The two translations share one note.'}
          </p>
        )}
      </section>
      <nav className="article-tabs">
        <button
          className="button link"
          aria-pressed={tab === 'bookmarks'}
          onClick={() => setTab('bookmarks')}
        >
          {zh ? '我的收藏' : 'Bookmarks'}
        </button>
        <button
          className="button link"
          aria-pressed={tab === 'read'}
          onClick={() => setTab('read')}
        >
          {zh ? '已读主题' : 'Read topics'}
        </button>
      </nav>
      <div className="topic-list">
        {visible.length ? (
          visible.map((e) => (
            <div className="topic-item" key={e.id}>
              <a href={e.href}>{e.title}</a>
              <button
                className="button small"
                onClick={() => {
                  const next = { ...p, [tab]: p[tab].filter((id) => id !== e.id) };
                  setP(next);
                  if (!saveProgress(next))
                    setMessage(
                      zh ? '浏览器未能保存此更改。' : 'The browser could not save this change.',
                    );
                }}
              >
                {zh ? '移除' : 'Remove'}
              </button>
            </div>
          ))
        ) : (
          <div className="empty-state">
            {zh
              ? '还没有记录。打开一篇文章，收藏它或标记已读。'
              : 'Nothing here yet. Open an article and bookmark it or mark it as read.'}
            <p>
              <a href={`/${locale}/catalogue/?status=ready`}>
                {zh ? '浏览百科' : 'Browse the encyclopedia'} →
              </a>
            </p>
          </div>
        )}
      </div>
    </>
  );
}

import { useEffect, useRef, useState } from 'react';
import { emptyProgress, loadProgress, parseProgress, saveProgress } from '../lib/progress';
import type { Locale } from '../lib/types';
interface Entry {
  id: string;
  title: string;
  href: string;
}
export default function LearningDashboard({
  locale,
  entries,
  knownIds,
  projectIds,
  lessonIds,
}: {
  locale: Locale;
  entries: Entry[];
  knownIds: string[];
  projectIds: string[];
  lessonIds: string[];
}) {
  const zh = locale === 'zh';
  const [p, setP] = useState(emptyProgress),
    [message, setMessage] = useState(''),
    [tab, setTab] = useState<'bookmarks' | 'read'>('bookmarks');
  const file = useRef<HTMLInputElement>(null);
  useEffect(() => {
    const refresh = () => setP(loadProgress());
    refresh();
    window.addEventListener('storage', refresh);
    return () => window.removeEventListener('storage', refresh);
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
      if (f.size > 1024 * 1024) throw Error('size');
      const data = parseProgress(JSON.parse(await f.text()));
      const known = new Set(knownIds);
      if (
        [...data.read, ...data.bookmarks, ...Object.keys(data.quizzes)].some((id) => !known.has(id))
      )
        throw Error('topic');
      if (Object.keys(data.projects).some((id) => !projectIds.includes(id))) throw Error('project');
      if (data.lessons.some((id) => !lessonIds.includes(id))) throw Error('lesson');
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
        <a className="button primary" href={`/${locale}/learn/practice/`}>
          {zh ? '练一练学过的内容' : 'Practise what you learned'}
        </a>
      </p>
      <p className="notice">
        {zh
          ? '记录只保存在当前浏览器里，不会上传到任何服务器，别人看不到。换设备、换浏览器或清除浏览器数据后记录会消失，可以先导出备份，再在新设备上导入。已读、测验与项目分别记录；阅读进度不代表专业资格。导入会替换当前记录。'
          : 'Progress is saved only in this browser. Nothing is uploaded to any server and no one else can see it. It does not follow you to another device or browser, and clearing browser data removes it, so export a backup and import it where you need it. Reading, checks, and projects are tracked separately; reading progress is not a professional credential. Import replaces current progress.'}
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

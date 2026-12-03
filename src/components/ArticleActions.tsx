import { useEffect, useState } from 'react';
import { loadProgress, toggleProgress, emptyProgress } from '../lib/progress';
import type { Locale } from '../lib/types';
export default function ArticleActions({ id, locale }: { id: string; locale: Locale }) {
  const [p, setP] = useState(emptyProgress),
    [notice, setNotice] = useState('');
  const zh = locale === 'zh';
  useEffect(() => {
    const update = () => setP(loadProgress());
    update();
    window.addEventListener('aiwiki:progress', update);
    window.addEventListener('storage', update);
    return () => {
      window.removeEventListener('aiwiki:progress', update);
      window.removeEventListener('storage', update);
    };
  }, []);
  function toggle(field: 'read' | 'bookmarks') {
    const result = toggleProgress(field, id);
    setP(result.progress);
    setNotice(
      result.saved
        ? ''
        : zh
          ? '浏览器无法保存，当前更改仅在此页面有效。'
          : 'Browser storage is unavailable. This change only lasts on this page.',
    );
  }
  const localOnly = zh
    ? '只保存在这个浏览器里，不会上传，别人看不到'
    : 'Saved only in this browser. Nothing is uploaded and no one else can see it.';
  return (
    <>
      <div className="article-actions">
        <button onClick={() => document.getElementById('prerequisites')?.scrollIntoView()}>
          ▱ {zh ? '先修知识' : 'Prerequisites'}
        </button>
        <button
          aria-pressed={p.bookmarks.includes(id)}
          title={localOnly}
          onClick={() => toggle('bookmarks')}
        >
          <span aria-hidden="true">{p.bookmarks.includes(id) ? '★' : '☆'}</span>{' '}
          {zh
            ? p.bookmarks.includes(id)
              ? '已收藏'
              : '收藏'
            : p.bookmarks.includes(id)
              ? 'Bookmarked'
              : 'Bookmark'}
        </button>
        <button aria-pressed={p.read.includes(id)} title={localOnly} onClick={() => toggle('read')}>
          <span aria-hidden="true">{p.read.includes(id) ? '☑' : '☐'}</span>{' '}
          {zh
            ? p.read.includes(id)
              ? '已读'
              : '标记已读'
            : p.read.includes(id)
              ? 'Read'
              : 'Mark as read'}
        </button>
      </div>
      {notice && (
        <p className="status-line" role="status">
          {notice}
        </p>
      )}
    </>
  );
}
